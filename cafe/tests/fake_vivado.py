#!/usr/bin/env python3
"""A stand-in for `vivado -mode batch -source <script> -tclargs job.tcl` used by
the end-to-end tests. It reads the job with tclsh (exactly as Vivado would),
then writes the same files the real scripts write.

Behaviour knobs (environment):
  FAKE_WHS        hold slack of floorplan runs (default 0.05)
  FAKE_FREE_SMALL 1 = the unconstrained baseline gets the smallest bitstream
  FAKE_NO_ROUTE   1 = do not report any routing result (fail-closed test)
  FAKE_LOG        file to which one line per run is appended
  FAKE_CONTAIN    "better" = CONTAIN_ROUTING runs are 10 % smaller; "fail" = they do not route
  FAKE_NETLIST_DIFF 1 = the post-route netlist of floorplan runs differs from the baseline's
"""
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cafe import device as dv  # noqa: E402

LISTS = ("xdc_files", "sources", "xdc")


def read_job(path):
    tcl = ('source {%s}\nforeach {k v} $JOB {\n'
           '  if {$k in {%s}} { foreach e $v { puts "$k\\t$e" } } else { puts "$k\\t[string map {"\\n" " "} $v]" }\n}\n'
           % (path, " ".join(LISTS)))
    out = subprocess.run(["tclsh"], input=tcl, capture_output=True, text=True, check=True).stdout
    job = {k: [] for k in LISTS}
    for line in out.splitlines():
        k, _, v = line.partition("\t")
        if k in LISTS:
            job[k].append(v)
        else:
            job[k] = v
    return job


def digest(paths):
    h = hashlib.sha256()
    for p in paths:
        p = Path(p)
        h.update(p.read_bytes() if p.is_file() else b"-")
    return h.hexdigest()[:16]


def prepare(job, d):
    (d / "synth.dcp").write_text("synth of " + digest(job["sources"] + job["xdc"] + ([job["dcp"]] if job.get("dcp") else [])))
    (d / "demand.txt").write_text("part=mock7a\nslices=16000\nlut_elements=64000\nflipflops=128000\n"
                                  "luts=6000\nlutram=0\nsrl=0\nffs=6000\nramb36=4\nramb18=0\ndsp=4\nuram=0\n"
                                  "lut_util=6000\nff_util=6000\nlut_mem=200\nclocks=1\nclock_period=10\n")
    (d / "ports.csv").write_text("port,direction,pin,cr,is_clock\nclk,IN,,,1\ndin[0],IN,,,0\ndout[0],OUT,,,0\n")
    dev = dv.synthetic()
    sites = Path(job.get("device_csv") or d / "sites.csv")
    sites.parent.mkdir(parents=True, exist_ok=True)
    if not sites.exists():
        with open(sites, "w") as fh:
            fh.write("site,type,x,y,rpm_x,rpm_y,tile_col,cr\n")
            for s in dev.slices:
                t = "SLICEM" if s.x % 4 == 1 else "SLICEL"
                fh.write(f"{s.name},{t},{s.x},{s.y},{s.rpm_x},{s.rpm_y},{s.tile_col},{s.cr}\n")
            for s in dev.hard:
                fh.write(f"{s.name},{s.type},{s.x},{s.y},{s.rpm_x},{s.rpm_y},{s.tile_col},{s.cr}\n")
    iop = sites.parent / "iopins_v2.csv"
    if not iop.exists():
        rows = ["pin,site,bank,cr,clock_capable,func"]
        for b, cr in ((14, "X0Y0"), (15, "X0Y3"), (34, "X1Y1")):
            for k in range(8):
                rows.append(f"P{b}_{k},IOB_X0Y{b * 10 + k},{b},{cr},{1 if k == 0 else 0},IO_L{k}P_T0_{b}")
        iop.write_text("\n".join(rows) + "\n")


NETLIST = "// Date: {date}\nmodule top(clk);\n  (* KEEP *) LUT2 #(.INIT(4'h{init})) u (.I0(clk));\nendmodule\n"


def impl(job, d):
    placed = job.get("placed_dcp")
    if placed:
        # second stage: the floorplan is in the checkpoint (here: in pblock.xdc next to it)
        xdcs = [p.read_text() for p in (d / "pblock.xdc", d / "pins.xdc") if p.is_file()]
    else:
        xdcs = [Path(x).read_text() for x in job["xdc_files"] if Path(x).is_file()]
    text = "\n".join(xdcs)
    m = re.search(r"SLICE_X(\d+)Y(\d+):SLICE_X(\d+)Y(\d+)", text)
    dcp = read_job(d / "job.tcl")["dcp"] if placed else job["dcp"]     # the place stage's synthesis
    seed = int(digest([dcp]), 16) % 997
    if m:
        x0, y0, x1, y1 = map(int, m.groups())
        size = 400_000 + 300 * (x1 - x0 + 1) * (y1 - y0 + 1) // 50 + seed
        whs = float(os.environ.get("FAKE_WHS", "0.05"))
    else:
        size = 300_000 if os.environ.get("FAKE_FREE_SMALL") == "1" else 2_000_000 + seed
        whs = 0.05
    res = {"part": "mock7a", "vivado_version": "fake", "wns": "0.400", "whs": f"{whs:.3f}",
           "ths": "0.000" if whs >= 0 else "-1.000", "tns": "0.000", "bytes_compressed": size,
           "unconstrained_ports": 0 if "PACKAGE_PIN" in text else 2}
    if os.environ.get("FAKE_NO_ROUTE") != "1":
        res.update(route_errors=0, unrouted=0, route_bad_nets=0)
    if "CONTAIN_ROUTING" in text:
        res["contain_routing_seen"] = 1
        if os.environ.get("FAKE_CONTAIN") == "better":
            res["bytes_compressed"] = int(size * 0.9)
        elif os.environ.get("FAKE_CONTAIN") == "fail":
            res["route_errors"] = 7
    res["place_colcr"] = size // 10_000
    if job.get("netlist_check") == "1":
        if not placed:
            (d / "netlist_opt.v").write_text(NETLIST.format(date=d.name, init="8"))
        diff = m and os.environ.get("FAKE_NETLIST_DIFF") == "1"
        if job.get("stop_after") != "place":
            (d / "netlist_route.v").write_text(NETLIST.format(date=d.name, init="e" if diff else "8"))
    if job.get("stop_after") == "place":
        (d / "result.txt").write_text(f"part=mock7a\nplace_colcr={res['place_colcr']}\nt_opt=1\nt_place=2\n")
        (d / "placed.dcp").write_text("placed")
        (d / "PLACED").write_text("")
        return False
    if placed:
        res = {k: v for k, v in res.items() if k != "place_colcr"}
        res["routed_from"] = "placed.dcp"
        with open(d / "result.txt", "a") as fh:
            fh.write("".join(f"{k}={v}\n" for k, v in res.items()))
        (d / "cafe.bit").write_bytes(b"\0" * 8)
        (d / "cafe.bin").write_bytes(b"\0" * 8)
        (d / "placed.dcp").unlink(missing_ok=True)          # as cafe_impl.tcl does
        return True
    if job.get("io_near_cr"):
        (d / "pins.xdc").write_text("set_property PACKAGE_PIN Z1 [get_ports {din[0]}]\n"
                                    "set_property IOSTANDARD LVCMOS18 [get_ports {din[0]}]\n")
    (d / "result.txt").write_text("".join(f"{k}={v}\n" for k, v in res.items()))
    (d / "cafe.bit").write_bytes(b"\0" * 8)
    (d / "cafe.bin").write_bytes(b"\0" * 8)
    return True


def main():
    argv = sys.argv[1:]
    script = Path(argv[argv.index("-source") + 1]).name
    jobfile = Path(argv[argv.index("-tclargs") + 1])
    d = jobfile.parent
    job = read_job(jobfile)
    if os.environ.get("FAKE_LOG"):
        with open(os.environ["FAKE_LOG"], "a") as fh:
            fh.write(f"{script} {d.name}\n")
    if script == "cafe_prepare.tcl":
        prepare(job, d)
        (d / "DONE").write_text("")
    elif impl(job, d):
        (d / "DONE").write_text("")


if __name__ == "__main__":
    main()
