"""Offline tests (no Vivado):  python3 -m pytest cafe/tests   or   python3 cafe/tests/test_cafe.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from cafe import analysis, candidates as cg, device as dv, flow
from cafe.cli import main


def dev():
    return dv.synthetic()


def test_device_rows():
    d = dev()
    assert d.n_cr_rows == 4
    assert d.cr_rows[0] == (0, 49) and d.cr_rows[3] == (150, 199)


def test_candidates_feasible():
    d = dev()
    dem = cg.Demand(luts=5000, ffs=7000, bram36=10, dsp=12)
    cs = cg.generate(d, dem)
    assert cs, "no candidates"
    for c in cs:
        need = dem.slices(c.fill_target)
        assert c.slices >= need
        sl, hd = d.sites_in_box(c.x0, c.x1, c.y0, c.y1)
        assert len(sl) == c.slices
        assert sum(h.prefix == "RAMB36" for h in hd) >= dem.bram36
        assert sum(h.prefix.startswith("DSP") for h in hd) >= dem.dsp
        # aligned to whole clock-region rows and whole CLBs
        assert (c.y0, c.y1) == (d.cr_rows[c.r0][0], d.cr_rows[c.r0 + c.rows - 1][1])
        assert d.tile_first[c.x0] and d.tile_last[c.x1]
    costs = [c.cost for c in cs]
    assert costs == sorted(costs)


def test_pick_diverse():
    d = dev()
    cs = cg.generate(d, cg.Demand(luts=6000, ffs=6000, bram36=4, dsp=4))
    p = cg.pick(cs, 6)
    assert len(p) == 6
    assert len({c.fill_target for c in p}) >= 3


def test_io_penalty_prefers_pin_region():
    d = dev()
    dem = cg.Demand(luts=3000, ffs=3000, io_crs=["X0Y3"])
    best = cg.generate(d, dem)[0]
    assert "X0Y3" in best.crs


def test_too_big_has_no_candidates():
    d = dev()
    assert cg.generate(d, cg.Demand(luts=10 ** 7, ffs=0)) == []


def test_tcl_quote():
    assert flow.tcl({"a": [1, "x y"], "b": "SLICE_X0Y0:SLICE_X1Y1"}) == "{a {1 {x y}} b SLICE_X0Y0:SLICE_X1Y1}"
    assert flow.tcl("") == "{}"


def test_select_respects_baseline_timing():
    rows = [
        {"cid": "free", "done": True, "bytes_compressed": "1000", "wns": "-0.2", "route_errors": "0"},
        {"cid": "c0", "done": True, "bytes_compressed": "500", "wns": "-0.5", "route_errors": "0"},
        {"cid": "c1", "done": True, "bytes_compressed": "600", "wns": "-0.1", "route_errors": "0"},
        {"cid": "c2", "done": True, "bytes_compressed": "400", "wns": "0.3", "route_errors": "3"},
    ]
    best, floor = analysis.select(rows, 0.0)
    assert best["cid"] == "c1" and floor == -0.2


def test_mock_end_to_end():
    with tempfile.TemporaryDirectory() as t:
        s = main(["optimize", "--mock", "-o", t, "-j", "2", "-k", "5"])
        assert s["best"] and s["best"] != "free"
        assert s["saving_pct"] > 20
        assert s["fit"]["r"] > 0.8
        assert (Path(t) / "best_pblock.xdc").exists()
        assert json.loads((Path(t) / "summary.json").read_text())["n_evaluated"] == 5


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)


# ----------------------------------------------------------------------------- review regressions
def test_tcl_quote_round_trip():
    """B15: every string survives a trip through a Tcl list (needs tclsh)."""
    import shutil
    import subprocess
    if shutil.which("tclsh") is None:
        return
    vals = ["abc", "a b", "}{", "a}b{c", "x\\", "{a b}", "a$b[c]", "", " ", "new\nline", "a;b", '"q"',
            "{", "}", "a{b}c", "a\\{b", "tab\there", "{}{}", "\\\\", 'x"y{', "end\\"]
    script = "set L " + flow.tcl(vals) + '\nforeach e $L { puts [string map {"\\n" "<NL>" "\\t" "<TAB>"} $e] }\n'
    got = subprocess.run(["tclsh"], input=script, capture_output=True, text=True).stdout.splitlines()
    assert got == [v.replace("\n", "<NL>").replace("\t", "<TAB>") for v in vals]


def test_mock_is_deterministic_across_parallelism():
    """B13: the result must not depend on -j / thread scheduling."""
    with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
        a = main(["optimize", "--mock", "-o", t1, "-j", "1", "--seed", "7"])
        b = main(["optimize", "--mock", "-o", t2, "-j", "6", "--seed", "7"])
        assert (a["best"], a["best_bytes"]) == (b["best"], b["best_bytes"])


def test_ultrascale_single_slice_tiles():
    """B10: with one SLICE column per CLB tile every column may start and end a rectangle."""
    d = dv.Device(part="us")
    for x in range(8):
        for y in range(120):
            d.slices.append(dv.Site(f"SLICE_X{x}Y{y}", "SLICEL", x, y, x, y, 10 + 2 * x, f"X0Y{y // 60}"))
    d.build()
    assert all(d.tile_first[x] and d.tile_last[x] for x in d.xs)
    cs = cg.generate(d, cg.Demand(luts=40, ffs=40, lut_per_slice=8, ff_per_slice=16))
    assert any(c.x0 % 2 for c in cs) and any(c.x1 % 2 == 0 for c in cs)   # impossible with the old parity rule


def test_slicem_capacity():
    """B9: LUTs used as memory need SLICEM sites."""
    d = dev()
    for s in d.slices:
        s.type = "SLICEM" if s.x % 4 == 1 else "SLICEL"
    d.build()
    base = cg.Demand(luts=2000, ffs=2000)
    mem = cg.Demand(luts=2000, ffs=2000, lut_mem=1800)
    w0 = min(c.x1 - c.x0 for c in cg.generate(d, base) if c.rows == 1)
    w1 = min(c.x1 - c.x0 for c in cg.generate(d, mem) if c.rows == 1)
    assert w1 > w0
    for c in cg.generate(d, mem):
        sl, _ = d.sites_in_box(c.x0, c.x1, c.y0, c.y1)
        assert sum(s.is_slicem for s in sl) >= mem.slicems(c.fill_target)


def test_pin_plans():
    from cafe import pins
    ports = [{"port": "clk", "direction": "IN", "pin": "", "is_clock": "1"}] + \
            [{"port": f"d[{i}]", "direction": "IN", "pin": "", "is_clock": "0"} for i in range(6)]
    io = [{"pin": f"P{b}_{k}", "bank": str(b), "cr": cr, "clock_capable": "1" if k == 0 else "0"}
          for b, cr in ((14, "X0Y0"), (15, "X0Y3"), (34, "X1Y1")) for k in range(5)]
    x, crs = pins.plan(ports, io, "scatter")
    assert len(crs) == 3 and x.count("PACKAGE_PIN") == 7
    x, crs = pins.plan(ports, io, "far")
    assert x.count("PACKAGE_PIN") == 7


def test_pins_usplus_clock_from_pin_function():
    """S28 pins_scatter io_wide@zu3eg: IS_CLK_CAPABLE is empty on US+, so every
    pin had clock_capable=0, the 64 data ports took the GC pins and clk was left
    unplaceable. The pin function must mark GC/HDGC pins, and a plan with no
    clock-capable pin left must fail instead of leaving the clock unconstrained."""
    from cafe import pins
    io = []
    for b, cr in (("26", "X0Y2"), ("65", "X1Y1")):
        for k in range(12):
            fn = f"IO_L{k}P_T0U_N0_{'GC_' if k < 2 else ''}{b}" if b == "65" else f"IO_L{k}P_{'HDGC_' if k < 2 else ''}AD{k}P_{b}"
            io.append({"pin": f"{b}_{k}", "bank": b, "cr": cr, "clock_capable": "0", "func": fn})
    ports = [{"port": f"d[{i}]", "direction": "IN", "pin": "", "is_clock": "0"} for i in range(18)]
    ports.append({"port": "clk", "direction": "IN", "pin": "", "is_clock": "1"})
    xdc, _ = pins.plan(ports, io, "scatter")
    clk_pin = [l for l in xdc.splitlines() if "PACKAGE_PIN" in l and "{clk}" in l]
    assert clk_pin and any(f"{b}_{k} " in clk_pin[0] for b in ("26", "65") for k in (0, 1))
    data_pins = [l.split()[2] for l in xdc.splitlines() if "PACKAGE_PIN" in l and "{d[" in l]
    assert not any(p.endswith(("_0", "_1")) for p in data_pins)
    # more data ports than non-clock pins + no clock pin left -> explicit error
    ports_big = [{"port": f"d[{i}]", "direction": "IN", "pin": "", "is_clock": "0"} for i in range(20)]
    ports_big.append({"port": "clk", "direction": "IN", "pin": "", "is_clock": "1"})
    io_noflag = [dict(p, func="IO_X") for p in io]
    try:
        pins.plan(ports_big, io_noflag, "scatter")
    except ValueError:
        pass
    else:
        raise AssertionError("expected an error when the clock cannot get a clock-capable pin")


def test_pins_clock_on_p_side_and_small_package():
    """S28 pins_far @zu3eg: clk landed on IO_L12N_..._GC_66 (DRC PLIO-9, N-type CCIO),
    and io_wide (64 data ports) did not fit in the 62 non-CC pins of sbva484."""
    from cafe import pins
    io = []
    for k in range(6):
        io.append({"pin": f"F{k}", "bank": "66", "cr": "X1Y2", "clock_capable": "1" if k < 2 else "0",
                   "func": f"IO_L12{'N' if k == 0 else 'P'}_T1U_N11_{'GC_' if k < 2 else ''}66"})
    for k in range(10):
        io.append({"pin": f"N{k}", "bank": "65", "cr": "X1Y1", "clock_capable": "1" if k < 4 else "0",
                   "func": f"IO_L{k}P_T0U_N0_{'GC_' if k < 4 else ''}65"})
    ports = [{"port": "clk", "direction": "IN", "pin": "", "is_clock": "1"},
             {"port": "d[0]", "direction": "IN", "pin": "", "is_clock": "0"}]
    xdc, _ = pins.plan(ports, io, "far")
    assert "PACKAGE_PIN F1 [get_ports {clk}]" in xdc       # P side in the far bank, not F0 (N side)
    many = [{"port": f"d[{i}]", "direction": "IN", "pin": "", "is_clock": "0"} for i in range(14)]
    xdc, _ = pins.plan([ports[0]] + many, io, "scatter")   # 15 ports on 16 pins: data must use CC pins too
    assert xdc.count("PACKAGE_PIN") == 15
