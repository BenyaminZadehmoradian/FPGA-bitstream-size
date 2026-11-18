"""cafe - configuration-aware floorplanning for smaller FPGA bitstreams.

    python3 -m cafe optimize --rtl a.v b.v --top top --part xc7a100tcsg324-1 --xdc t.xdc -k 6 -j 4 -o out
    python3 -m cafe optimize --dcp post_synth.dcp -k 6 -j 4 -o out
    python3 -m cafe candidates --sites sites.csv --demand demand.txt     (ranking only, no Vivado)
    python3 -m cafe optimize --mock -o /tmp/cafe_mock                     (offline self-test)
"""
import argparse
import csv
import json
import os
import shutil
import sys
from pathlib import Path

from . import analysis, candidates as cg, device as dv, flow


def load_demand(path, ports_csv=None):
    kv = flow.read_kv(path)
    i = lambda k: int(float(kv.get(k, 0) or 0))
    nsl = max(i("slices"), 1)
    # lut_util / ff_util: Vivado's own post-synthesis utilisation (preferred);
    # the cell-count fallback over-counts LUTRAM macros
    luts = i("lut_util") or (i("luts") + 2 * i("lutram"))
    d = cg.Demand(luts=luts, ffs=i("ff_util") or i("ffs"),
                  bram36=i("ramb36") + (i("ramb18") + 1) // 2, dsp=i("dsp"),
                  lut_per_slice=(i("lut_elements") / nsl) or 4.0,
                  ff_per_slice=(i("flipflops") / nsl) or 8.0)
    if ports_csv and Path(ports_csv).exists():
        with open(ports_csv, newline="") as fh:
            d.io_crs = sorted({r["cr"] for r in csv.DictReader(fh) if r.get("cr")})
    return d, kv


SITES = "sites_v2.csv"   # v2: block RAM selected by site name (v1 missed RAMB36 on 7-series)


def cache_dir(part):
    base = Path(os.environ.get("CAFE_CACHE", Path(__file__).resolve().parents[1] / "cafe_runs" / "_devices"))
    return base / part


def cmd_candidates(a):
    dev = dv.load(a.sites)
    dem, _ = load_demand(a.demand, a.ports)
    cs = cg.generate(dev, dem, fills=a.fills, max_rows=a.max_rows)
    print(f"{len(cs)} feasible floorplans; picked for evaluation:")
    for c in cg.pick(cs, a.k, a.fills):
        print(f"  {c.cid} cost={c.cost:.0f} rows={c.rows} r0={c.r0} x={c.x0}..{c.x1} fill={c.fill:.2f}  {' '.join(c.ranges)}")
    if a.csv:
        analysis.write_csv(a.csv, [c.row() for c in cs])


def cmd_optimize(a):
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    log = lambda m: print(f"[cafe] {m}", flush=True)
    bit_props = {}
    if a.config_mode:
        bit_props.update(analysis.CONFIG_MODE_PROPS[a.config_mode])
    for kv in a.bit_prop or []:
        k, v = kv.split("=", 1)
        bit_props[k] = v

    # ---------------------------------------------------------------- prepare
    if a.mock:
        dev = dv.synthetic()
        dem = cg.Demand(luts=a.mock_luts, ffs=a.mock_luts, bram36=a.mock_bram, dsp=a.mock_dsp,
                        lut_per_slice=4, ff_per_slice=8, io_crs=["X0Y1"] if a.io == "keep" else [])
        kv = {"part": dev.part}
        runner = flow.Mock(dev, dem, seed=a.seed)
        synth_dcp = "mock.dcp"
        vivado_version = "mock"
    else:
        viv = flow.Vivado(a.vivado, timeout=a.timeout)
        if not viv.available():
            sys.exit(f"cafe: '{a.vivado}' not found - source Vivado's settings64.sh first")
        pdir = out / "prepare"
        job = {"device_csv": str(cache_dir(a.part or "unknown") / SITES) if a.part else str(pdir / SITES),
               "xdc": [str(Path(x).resolve()) for x in a.xdc or []]}
        if a.dcp:
            job["dcp"] = str(Path(a.dcp).resolve())
        else:
            if not (a.rtl and a.top and a.part):
                sys.exit("cafe: --rtl, --top and --part are required without --dcp")
            job.update(part=a.part, top=a.top, sources=[str(Path(f).resolve()) for f in a.rtl],
                       generics=dict(g.split("=", 1) for g in a.generic or []),
                       include_dirs=[str(Path(d).resolve()) for d in a.include_dir or []])
        if a.clock:
            port, per = a.clock.split("=")
            x = pdir / "cafe_clock.xdc"
            pdir.mkdir(parents=True, exist_ok=True)
            x.write_text(f"create_clock -period {per} -name {port} [get_ports {port}]\n")
            job["xdc"].append(str(x))
        if (pdir / "DONE").exists() and (pdir / "synth.dcp").exists() and not a.fresh \
                and (Path(job["device_csv"]).exists() or (cache_dir(a.part or "unknown") / SITES).exists()):
            log("prepare: reusing previous synthesis")
        else:
            log("prepare: synthesis and device export ...")
            okp, t = viv.run("cafe_prepare.tcl", flow.write_job(pdir, job), "prepare.log")
            if not okp:
                sys.exit(f"cafe: prepare failed, see {pdir}/FAILED and prepare.log")
            log(f"prepare: done in {t:.0f} s")
        dem, kv = load_demand(pdir / "demand.txt", pdir / "ports.csv")
        part = kv.get("part", a.part)
        sites = Path(job["device_csv"])
        if not sites.exists():
            sites = pdir / SITES
        cdir = cache_dir(part)
        if not (cdir / SITES).exists() and sites.exists():
            cdir.mkdir(parents=True, exist_ok=True)
            shutil.copy(sites, cdir / SITES)
        dev = dv.load(cdir / SITES if (cdir / SITES).exists() else sites, part)
        if int(float(kv.get("uram", 0) or 0)):
            log("WARNING: the design uses URAM; URAM columns are not modelled (they are left to Vivado)")
        synth_dcp = str(pdir / "synth.dcp")
        runner = viv
        vivado_version = ""
    if a.io == "near":
        dem.io_crs = []         # pins will follow the rectangle

    # ---------------------------------------------------------------- candidates
    cs = cg.generate(dev, dem, fills=a.fills, max_rows=a.max_rows, io_weight=a.io_weight)
    analysis.write_csv(out / "candidates.csv", [c.row() for c in cs])
    if not cs:
        log("no feasible floorplan (the design does not fit any aligned rectangle); only the baseline is run")
    chosen = cg.pick(cs, a.k, a.fills)
    log(f"{len(cs)} feasible floorplans, evaluating {len(chosen)} + baseline with {a.jobs} parallel jobs")

    # ---------------------------------------------------------------- evaluate
    # an item is a Candidate, None (baseline) or a str (baseline with that place directive)
    def cid_of(c):
        return "free" if c is None else ("free_" + c if isinstance(c, str) else c.cid)

    def job_for(c):
        cand = c if isinstance(c, cg.Candidate) else None
        j = {"dcp": synth_dcp, "ranges": cand.ranges if cand else [], "contain_routing": int(a.contain_routing),
             "place_directive": c if isinstance(c, str) else a.place_directive, "route_directive": a.route_directive,
             "opt_directive": a.opt_directive, "phys_opt": a.phys_opt, "bit_props": bit_props,
             "uncompressed": int(a.uncompressed), "keep_dcp": int(a.keep_dcp)}
        if cand is not None and a.io == "near":
            j["io_near_cr"] = cand.crs[0] if cand.crs else ""
        return j

    def one(c):
        cid = cid_of(c)
        jd = out / "jobs" / cid
        # reuse a finished job only if it is the same job (a re-generated candidate
        # list can give the same id to a different rectangle)
        text = "set JOB " + flow.tcl(job_for(c)) + "\n"
        if (jd / "DONE").exists() and not a.fresh and (jd / "job.tcl").exists() \
                and (jd / "job.tcl").read_text() == text:
            return cid, True
        for stale in ("DONE", "FAILED", "result.txt"):
            (jd / stale).unlink(missing_ok=True)
        jf = flow.write_job(jd, job_for(c))
        if a.mock:
            okj, t = runner.implement(c if isinstance(c, cg.Candidate) else None, jd)
        else:
            okj, t = runner.run("cafe_impl.tcl", jf, "impl.log")
        log(f"{cid}: {'ok' if okj else 'FAILED'} ({t:.0f} s)")
        return cid, okj

    items = [None] + list(a.baseline_directives or []) + chosen
    flow.parallel(one, items, a.jobs)

    rows = []
    for c in items:
        cid = cid_of(c)
        jd = out / "jobs" / cid
        r = {"cid": cid}
        if isinstance(c, str):
            r["place_directive"] = c
        if isinstance(c, cg.Candidate):
            r.update({k: v for k, v in c.row().items() if k != "cid"})
        res = flow.read_kv(jd / "result.txt")
        r.update(res)
        r["done"] = (jd / "DONE").exists()
        if not r["done"] and (jd / "FAILED").exists():
            r["error"] = (jd / "FAILED").read_text(errors="replace").splitlines()[0][:200]
        vivado_version = vivado_version or res.get("vivado_version", "")
        rows.append(r)

    # cafe chooses among its floorplans and the default baseline; the directive
    # baselines are only for comparison (best-of-N of the default tool)
    own = [r for r in rows if not r["cid"].startswith("free_")]
    best, floor = analysis.select(own, a.wns_tol)
    for r in rows:
        if r["cid"].startswith("free_"):
            r["feasible"] = analysis.ok(r) and analysis.fnum(r.get("wns"), 0.0) >= floor
    dirs = [r for r in rows if r["cid"].startswith("free") and r.get("feasible")]
    best_dir = min(dirs, key=lambda r: analysis.fnum(r["bytes_compressed"])) if dirs else None
    fit_ = analysis.fit(rows)
    best_xdc = ""
    if best is not None and best["cid"] != "free":
        cb = next(c for c in chosen if c.cid == best["cid"])
        best_xdc = cb.xdc()
        (out / "best_pblock.xdc").write_text(best_xdc)
    if best is not None:
        src = out / "jobs" / best["cid"] / "cafe.bin"
        if src.exists():
            shutil.copy(src, out / "best.bin")
        if (out / "jobs" / best["cid"] / "cafe.bit").exists():
            shutil.copy(out / "jobs" / best["cid"] / "cafe.bit", out / "best.bit")
    analysis.write_csv(out / "results.csv", rows)
    meta = {"design": a.top or (Path(a.dcp).stem if a.dcp else "mock"), "part": kv.get("part", ""),
            "vivado": vivado_version, "best_xdc": best_xdc,
            "demand": {"luts": dem.luts, "ffs": dem.ffs, "bram36": dem.bram36, "dsp": dem.dsp, "io_crs": dem.io_crs}}
    analysis.report(out / "report.md", meta, rows, best, floor, cs, fit_)
    base = next(r for r in rows if r["cid"] == "free")
    summary = {"best": best["cid"] if best else None,
               "best_bytes": analysis.fnum(best["bytes_compressed"]) if best else None,
               "baseline_bytes": analysis.fnum(base.get("bytes_compressed")),
               "baseline_wns": analysis.fnum(base.get("wns")),
               "best_wns": analysis.fnum(best.get("wns")) if best else None,
               "n_candidates": len(cs), "n_evaluated": len(chosen), "fit": fit_,
               "best_directive_baseline": best_dir["cid"] if best_dir else None,
               "best_directive_bytes": analysis.fnum(best_dir["bytes_compressed"]) if best_dir else None}
    if summary["best_bytes"] and summary["baseline_bytes"]:
        summary["saving_pct"] = round(100 * (1 - summary["best_bytes"] / summary["baseline_bytes"]), 2)
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    log(f"best: {summary['best']}  saving: {summary.get('saving_pct', '?')} %  -> {out / 'report.md'}")
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(prog="cafe", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(q):
        q.add_argument("-k", type=int, default=6, help="floorplans to implement (default 6)")
        q.add_argument("--fills", type=float, nargs="+", default=list(cg.DEFAULT_FILLS))
        q.add_argument("--max-rows", type=int, default=None, help="tallest rectangle in clock-region rows")

    c = sub.add_parser("candidates", help="rank floorplans only (no Vivado)")
    c.add_argument("--sites", required=True)
    c.add_argument("--demand", required=True)
    c.add_argument("--ports")
    c.add_argument("--csv")
    common(c)
    c.set_defaults(fn=cmd_candidates)

    o = sub.add_parser("optimize", help="synthesise, generate, implement, select")
    src = o.add_argument_group("design")
    src.add_argument("--rtl", nargs="+", help="HDL/mem sources")
    src.add_argument("--dcp", help="post-synthesis checkpoint instead of --rtl")
    src.add_argument("--top")
    src.add_argument("--part")
    src.add_argument("--xdc", nargs="+")
    src.add_argument("--clock", help="PORT=PERIOD_NS: add a create_clock")
    src.add_argument("--generic", nargs="+", help="NAME=VALUE")
    src.add_argument("--include-dir", nargs="+")
    o.add_argument("-o", "--out", default="cafe_out")
    o.add_argument("-j", "--jobs", type=int, default=4)
    common(o)
    o.add_argument("--io", choices=["keep", "near"], default="keep",
                   help="keep: leave pins as constrained; near: pin unconstrained ports next to the rectangle")
    o.add_argument("--io-weight", type=float, default=0.5)
    o.add_argument("--contain-routing", action="store_true")
    o.add_argument("--wns-tol", type=float, default=0.0, help="accepted negative slack (ns)")
    o.add_argument("--config-mode", choices=sorted(analysis.CONFIG_MODE_PROPS))
    o.add_argument("--bit-prop", nargs="+", help="PROPERTY=VALUE for write_bitstream")
    o.add_argument("--opt-directive", default="")
    o.add_argument("--place-directive", default="Default")
    o.add_argument("--route-directive", default="Default")
    o.add_argument("--baseline-directives", nargs="+", help="extra unconstrained runs with these place directives (comparison only)")
    o.add_argument("--phys-opt", default="")
    o.add_argument("--uncompressed", action="store_true", help="also write the uncompressed bitstream")
    o.add_argument("--keep-dcp", action="store_true")
    o.add_argument("--vivado", default="vivado")
    o.add_argument("--timeout", type=float, default=None, help="seconds per Vivado job")
    o.add_argument("--fresh", action="store_true", help="ignore finished jobs in --out")
    o.add_argument("--mock", action="store_true", help="offline self-test without Vivado")
    o.add_argument("--mock-luts", type=int, default=6000)
    o.add_argument("--mock-bram", type=int, default=6)
    o.add_argument("--mock-dsp", type=int, default=4)
    o.add_argument("--seed", type=int, default=1)
    o.set_defaults(fn=cmd_optimize)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    main()
