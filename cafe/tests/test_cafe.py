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
        assert c.x0 % 2 == 0 and c.x1 % 2 == 1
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
        {"cid": "free", "done": True, "bytes_compressed": "1000", "wns": "-0.2"},
        {"cid": "c0", "done": True, "bytes_compressed": "500", "wns": "-0.5"},
        {"cid": "c1", "done": True, "bytes_compressed": "600", "wns": "-0.1"},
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
