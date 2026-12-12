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

from . import analysis, candidates as cg, device as dv, flow, pins as pinplan


def load_demand(path, ports_csv=None):
    kv = flow.read_kv(path)
    i = lambda k: int(float(kv.get(k, 0) or 0))
    nsl = max(i("slices"), 1)
    # lut_util / ff_util: Vivado's own post-synthesis utilisation (preferred);
    # the cell-count fallback over-counts LUTRAM macros
    luts = i("lut_util") or (i("luts") + 2 * i("lutram"))
    d = cg.Demand(luts=luts, ffs=i("ff_util") or i("ffs"),
                  bram36=i("ramb36") + (i("ramb18") + 1) // 2, dsp=i("dsp"), lut_mem=i("lut_mem"),
                  lut_per_slice=(i("lut_elements") / nsl) or 4.0,
                  ff_per_slice=(i("flipflops") / nsl) or 8.0)
    if ports_csv and Path(ports_csv).exists():
        with open(ports_csv, newline="") as fh:
            d.io_crs = sorted({r["cr"] for r in csv.DictReader(fh) if r.get("cr")})
    return d, kv


SITES = "sites_v2.csv"
IOPINS = "iopins_v2.csv"  # v2: clock-capable pins also found from PIN_FUNC (v1 found none on US+)   # v2: block RAM selected by site name (v1 missed RAMB36 on 7-series)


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


OUTPUTS = ("best_pblock.xdc", "best.bit", "best.bin", "summary.json", "report.md", "results.csv",
           "candidates.csv", "BOARD_SAFETY.txt")


def parse_clocks(specs):
    """--clock PORT=NS [PORT=NS ...] -> [(port, period)], validated (Q8)."""
    out = []
    for c in specs or []:
        if "=" not in c:
            sys.exit(f"cafe: --clock expects PORT=PERIOD_NS, got '{c}'")
        port, per = c.split("=", 1)
        try:
            v = float(per)
        except ValueError:
            sys.exit(f"cafe: --clock {c}: period is not a number")
        if not port or v <= 0:
            sys.exit(f"cafe: --clock {c}: need a port name and a positive period")
        out.append((port, v))
    return out


def family(part):
    p = (part or "").lower()
    if p.startswith(("xc7", "xa7", "xq7")):
        return "7series"
    if p.startswith(("xczu", "xcau", "xcku", "xcvu", "xcu", "xck2", "xcsu", "xqzu", "xazu")):
        return "ultrascale"
    return "unknown"


# config modes a family supports (SPIx8 is UltraScale(+) only, review B19)
FAMILY_MODES = {"7series": {"SPIx1", "SPIx2", "SPIx4", "BPI16", "SMAP32"},
                "ultrascale": {"SPIx1", "SPIx2", "SPIx4", "SPIx8", "BPI16", "SMAP32"}}


def validate(a):
    if a.synthetic_pins and a.io == "near":
        sys.exit("cafe: --synthetic-pins fixes the pins; use it with --io keep")
    for f in a.fills:
        if not 0 < f <= 1:
            sys.exit(f"cafe: --fills values must be in (0, 1], got {f}")
    if a.k < 0:
        sys.exit("cafe: -k must be >= 0")
    if a.route_top < 0 or a.contain_top < 0:
        sys.exit("cafe: --route-top and --contain-top must be >= 0")
    if a.jobs < 1:
        sys.exit("cafe: -j must be >= 1")
    for kv in a.bit_prop or []:
        if "=" not in kv:
            sys.exit(f"cafe: --bit-prop expects PROPERTY=VALUE, got '{kv}'")
    for g in a.generic or []:
        if "=" not in g:
            sys.exit(f"cafe: --generic expects NAME=VALUE, got '{g}'")


def cmd_optimize(a):
    validate(a)
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    # outputs of an earlier run must never survive into this one (review B2)
    for f in OUTPUTS:
        (out / f).unlink(missing_ok=True)
    log = lambda m: print(f"[cafe] {m}", flush=True)
    warnings = []
    fixed_xdc = []          # constraints every run gets (synthetic pin plan)
    bit_props = {}
    if a.config_mode:
        bit_props.update(analysis.CONFIG_MODE_PROPS[a.config_mode])
    for kv in a.bit_prop or []:
        k, v = kv.split("=", 1)
        bit_props[k] = v
    clocks = parse_clocks(a.clock)

    # ---------------------------------------------------------------- prepare
    if a.mock:
        dev = dv.synthetic()
        dem = cg.Demand(luts=a.mock_luts, ffs=a.mock_luts, bram36=a.mock_bram, dsp=a.mock_dsp,
                        lut_per_slice=4, ff_per_slice=8, io_crs=["X0Y1"] if a.io == "keep" else [])
        kv = {"part": dev.part}
        runner = flow.Mock(dev, dem, seed=a.seed)
        synth_dcp = "mock.dcp"
        vivado_version = "mock"
        prep_key = f"mock:{a.seed}:{a.mock_luts}:{a.mock_bram}:{a.mock_dsp}"
        unconstrained_ports = 0 if a.io == "keep" else 3
    else:
        viv = flow.Vivado(a.vivado, timeout=a.timeout or None)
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
        if clocks:
            x = pdir / "cafe_clock.xdc"
            pdir.mkdir(parents=True, exist_ok=True)
            x.write_text("".join(f"create_clock -period {per} -name {port} [get_ports {{{port}}}]\n"
                                 for port, per in clocks))
            job["xdc"].append(str(x))
        # reuse the synthesis only if nothing it depends on changed: the job, the
        # CONTENT of every source/constraint/checkpoint file, the prepare script
        # and the Vivado installation (review B1)
        inputs = list(job.get("sources", [])) + list(job["xdc"]) + ([job["dcp"]] if a.dcp else [])
        prep_key = flow.content_key(job, inputs + [flow.TCL_DIR / "cafe_prepare.tcl"],
                                    [flow.vivado_identity(a.vivado)])
        key_file = pdir / "KEY"
        if (pdir / "DONE").exists() and (pdir / "synth.dcp").exists() and not a.fresh \
                and key_file.exists() and key_file.read_text().strip() == prep_key \
                and (Path(job["device_csv"]).exists() or (cache_dir(a.part or "unknown") / SITES).exists()):
            log("prepare: inputs unchanged, reusing the previous synthesis")
        else:
            log("prepare: synthesis and device export ...")
            key_file.unlink(missing_ok=True)
            okp, t = viv.run("cafe_prepare.tcl", flow.write_job(pdir, job), "prepare.log")
            if not okp:
                sys.exit(f"cafe: prepare failed, see {pdir}/FAILED and prepare.log")
            key_file.write_text(prep_key + "\n")
            log(f"prepare: done in {t:.0f} s")
        dem, kv = load_demand(pdir / "demand.txt", pdir / "ports.csv")
        part = kv.get("part", a.part)
        fam = family(part)
        if a.config_mode and fam in FAMILY_MODES and a.config_mode not in FAMILY_MODES[fam]:
            sys.exit(f"cafe: --config-mode {a.config_mode} is not supported by {part}")
        with open(pdir / "ports.csv", newline="") as fh:
            unconstrained_ports = sum(1 for r in csv.DictReader(fh) if not r.get("pin"))
        if a.synthetic_pins:
            iop = next((p / IOPINS for p in (Path(job["device_csv"]).parent, cache_dir(part), pdir)
                        if (p / IOPINS).exists()), None)
            if iop is None:
                sys.exit(f"cafe: --synthetic-pins needs {IOPINS} from the prepare step (run once with --fresh)")
            text, used = pinplan.plan(*pinplan.load(pdir / "ports.csv", iop), a.synthetic_pins)
            (pdir / "synthetic_pins.xdc").write_text(text)
            fixed_xdc.append(str(pdir / "synthetic_pins.xdc"))
            dem.io_crs = used
            unconstrained_ports = 0
            log(f"synthetic pin plan '{a.synthetic_pins}': pins fixed in {', '.join(used)} for every run")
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
        warnings.append("--io near: cafe chose the pins of unconstrained ports itself (see pins in best_pblock.xdc). "
                        "They are NOT your board's pins - use this only when the pinout is still free.")
    if unconstrained_ports and a.allow_unplaced_io:
        warnings.append(f"{unconstrained_ports} top-level port(s) have no pin constraint; DRC NSTD-1/UCIO-1 were "
                        "downgraded (--allow-unplaced-io), so the bitstreams are for size measurement only and "
                        "are NOT safe to load on a board.")
    elif unconstrained_ports and not a.mock:
        log(f"note: {unconstrained_ports} port(s) have no pin constraint - Vivado will refuse to write a bitstream "
            "(DRC UCIO-1) unless you constrain them or pass --allow-unplaced-io (measurement only, not board-safe)")

    # ---------------------------------------------------------------- candidates
    cs = cg.generate(dev, dem, fills=a.fills, max_rows=a.max_rows, io_weight=a.io_weight)
    analysis.write_csv(out / "candidates.csv", [c.row() for c in cs])
    if not cs:
        log("no feasible floorplan (the design does not fit any aligned rectangle); only the baseline is run")
    chosen = cg.pick(cs, a.k, a.fills)
    extra = [] if a.contain_routing else cg.contain_variants(chosen, a.contain_top)
    allc = chosen + extra
    screen = bool(a.route_top) and len(chosen) > a.route_top
    log(f"{len(cs)} feasible floorplans, evaluating {len(chosen)}"
        + (f" (+{len(extra)} with CONTAIN_ROUTING)" if extra else "") + " + baseline"
        + (f"; all placed, the {a.route_top} with the smallest placed footprint routed" if screen else "")
        + f", {a.jobs} parallel jobs")

    # ---------------------------------------------------------------- evaluate
    # an item is a Candidate, None (baseline) or a str (baseline with that place directive)
    def cid_of(c):
        return "free" if c is None else ("free_" + c if isinstance(c, str) else c.cid)

    impl_sha = flow.content_key({}, [flow.TCL_DIR / "cafe_impl.tcl"])

    def job_for(c, jd):
        """The job of one item; the floorplan is written to <jd>/pblock.xdc with
        the same text that best_pblock.xdc will contain."""
        cand = c if isinstance(c, cg.Candidate) else None
        xdc = cg.pblock_xdc(cand.ranges, a.contain_routing or cand.contain) if cand else ""
        j = {"dcp": synth_dcp, "xdc_files": list(fixed_xdc) + ([str(jd / "pblock.xdc")] if xdc else []),
             "place_directive": c if isinstance(c, str) else a.place_directive, "route_directive": a.route_directive,
             "opt_directive": a.opt_directive, "phys_opt": a.phys_opt, "bit_props": bit_props,
             "uncompressed": int(a.uncompressed), "keep_dcp": int(a.keep_dcp),
             "allow_unplaced_io": int(a.allow_unplaced_io), "netlist_check": int(not a.no_netlist_check),
             # not used by Tcl - they make a finished job stale when the synthesis,
             # the floorplan text or the implementation script change
             "prepare_key": prep_key, "impl_sha": impl_sha,
             "xdc_sha": flow.content_key({"xdc": xdc}, fixed_xdc)}
        if cand is not None and a.io == "near":
            j["io_near_cr"] = cand.crs[0] if cand.crs else ""
        return j, xdc

    STALE = ("DONE", "FAILED", "PLACED", "result.txt", "wall.txt", "result_place.txt", "pins.xdc", "cafe.bit", "cafe.bin",
             "placed.dcp", "job_route.tcl", "netlist_opt.v", "netlist_route.v")

    def one(c, stage="full"):
        """stage full: opt+place+route+bitstream; place: stop after placement
        (screening, --route-top); route: continue from placed.dcp."""
        cid = cid_of(c)
        jd = out / "jobs" / cid
        job, xdc = job_for(c, jd)
        if stage == "place":
            job["stop_after"] = "place"
        if stage == "route":
            # the placed checkpoint holds pins, floorplan and clocks; the keys
            # after the place job's hash only matter after routing
            rjob = {"placed_dcp": str(jd / "placed.dcp"), "place_job": flow.content_key({"t": (jd / "job.tcl").read_text()}, []),
                    **{k: job[k] for k in ("bit_props", "uncompressed", "keep_dcp", "allow_unplaced_io", "netlist_check")}}
            text = flow.job_text(rjob)
            if (jd / "DONE").exists() and not a.fresh and (jd / "job_route.tcl").exists() \
                    and (jd / "job_route.tcl").read_text() == text:
                return cid, True
            for stale in ("DONE", "FAILED", "cafe.bit", "cafe.bin", "netlist_route.v"):
                (jd / stale).unlink(missing_ok=True)
            if (jd / "result_place.txt").exists():      # drop the numbers of an earlier route attempt
                shutil.copy(jd / "result_place.txt", jd / "result.txt")
            jf = flow.write_job(jd, rjob, "job_route.tcl")
            if a.mock:
                okj, t = runner.implement(c, jd)
            else:
                okj, t = runner.run("cafe_impl.tcl", jf, "impl_route.log")
            log(f"{cid}: routed {'ok' if okj else 'FAILED'} ({t:.0f} s)")
            with open(jd / "wall.txt", "a") as fh:
                fh.write(f"wall_route={t:.1f}\n")
            return cid, okj
        # reuse a finished job only if it is exactly the same job
        text = flow.job_text(job)
        same = (jd / "job.tcl").exists() and (jd / "job.tcl").read_text() == text and not a.fresh
        if same and (jd / "DONE").exists():
            return cid, True
        if same and stage == "place" and (jd / "PLACED").exists() and (jd / "placed.dcp").exists():
            return cid, True
        for stale in STALE:
            (jd / stale).unlink(missing_ok=True)
        jd.mkdir(parents=True, exist_ok=True)
        if xdc:
            (jd / "pblock.xdc").write_text(xdc)
        jf = flow.write_job(jd, job)
        if a.mock:
            cand = c if isinstance(c, cg.Candidate) else None
            okj, t = (runner.place if stage == "place" else runner.implement)(cand, jd)
        else:
            okj, t = runner.run("cafe_impl.tcl", jf, "impl.log")
        if stage == "place":
            okj = (jd / "PLACED").exists()
            if okj:
                shutil.copy(jd / "result.txt", jd / "result_place.txt")
        log(f"{cid}: {('placed ' if stage == 'place' else '') + ('ok' if okj else 'FAILED')} ({t:.0f} s)")
        # wall-clock time of the Vivado process (start-up and checkpoint loading included)
        (jd / "wall.txt").write_text(f"wall_{stage}={t:.1f}\n")
        return cid, okj

    items = [None] + list(a.baseline_directives or []) + allc
    routed = set()
    if screen:
        # idea 19 (S31): place every floorplan, route only the route_top ones with
        # the smallest placed footprint; baselines and CONTAIN_ROUTING variants in full
        stage_of = lambda c: "place" if (isinstance(c, cg.Candidate) and not c.contain) else "full"
        flow.parallel(lambda c: one(c, stage_of(c)), items, a.jobs)
        placed = []
        for c in chosen:
            jd = out / "jobs" / c.cid
            pc = analysis.fnum(flow.read_kv(jd / "result.txt").get("place_colcr"))
            if (jd / "DONE").exists() or ((jd / "PLACED").exists() and (jd / "placed.dcp").exists()):
                placed.append((pc if pc is not None else 1e18, c.cost, c))
        placed.sort(key=lambda t: (t[0], t[1]))
        top = [c for _, _, c in placed[:a.route_top]]
        routed = {c.cid for c in top}
        log("routing " + ", ".join(f"{c.cid} (placed footprint {int(p)})" for p, _, c in placed[:a.route_top]))
        flow.parallel(lambda c: one(c, "route"), top, a.jobs)
    else:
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
        r.update(flow.read_kv(jd / "wall.txt"))
        r["done"] = (jd / "DONE").exists()
        if screen and isinstance(c, cg.Candidate) and not c.contain:
            r["screened_out"] = int(c.cid not in routed)
        if not a.no_netlist_check:
            for k in ("opt", "route"):
                r[f"netlist_{k}_sha"] = flow.netlist_digest(jd / f"netlist_{k}.v")[0] or ""
                if not a.keep_netlists:
                    (jd / f"netlist_{k}.v").unlink(missing_ok=True)
        if not r["done"] and (jd / "FAILED").exists():
            lines = (jd / "FAILED").read_text(errors="replace").splitlines()
            r["error"] = (lines[0] if lines else "failed (empty FAILED file)")[:200]
        vivado_version = vivado_version or res.get("vivado_version", "")
        rows.append(r)

    # cafe chooses among its floorplans and the default baseline; the directive
    # baselines are only for comparison (best-of-N of the default tool)
    own = [r for r in rows if not r["cid"].startswith("free_")]
    best, floor = analysis.select(own, a.wns_tol, a.timing)
    hfloor = analysis.hold_floor(own, a.wns_tol)
    for r in rows:
        if r["cid"].startswith("free_"):
            r["feasible"] = analysis.feasible(r, floor, hfloor)
    dirs = [r for r in rows if r["cid"].startswith("free") and r.get("feasible")]
    best_dir = min(dirs, key=lambda r: analysis.fnum(r["bytes_compressed"])) if dirs else None
    fit_ = analysis.fit(rows)
    best_xdc = ""
    verify = None
    if best is not None and best["cid"] != "free":
        cb = next(c for c in allc if c.cid == best["cid"])
        best_xdc = deliverable_xdc(cb, out / "jobs" / cb.cid, a, bit_props, meta_part=kv.get("part", ""))
        (out / "best_pblock.xdc").write_text(best_xdc)
        if not a.no_verify:
            verify = run_verify(a, out, runner, synth_dcp, prep_key, impl_sha, best, floor, hfloor, log, fixed_xdc)
            if verify and not verify.get("ok"):
                warnings.append("the verification run of best_pblock.xdc did not reproduce a valid result: "
                                + verify.get("reason", ""))
    if best is not None:
        src = out / "jobs" / best["cid"] / "cafe.bin"
        if src.exists():
            shutil.copy(src, out / "best.bin")
        if (out / "jobs" / best["cid"] / "cafe.bit").exists():
            shutil.copy(out / "jobs" / best["cid"] / "cafe.bit", out / "best.bit")
    analysis.write_csv(out / "results.csv", rows)
    if unconstrained_ports and a.allow_unplaced_io and best is not None:
        (out / "BOARD_SAFETY.txt").write_text(
            "best.bit was written with DRC NSTD-1/UCIO-1 downgraded: some top-level ports have no pin\n"
            "constraint. It is for size measurement only. Do NOT load it on a board.\n")
    meta = {"design": a.top or (Path(a.dcp).stem if a.dcp else "mock"), "part": kv.get("part", ""),
            "vivado": vivado_version, "best_xdc": best_xdc, "warnings": warnings, "verify": verify,
            "timing_mode": a.timing,
            "demand": {"luts": dem.luts, "ffs": dem.ffs, "bram36": dem.bram36, "dsp": dem.dsp, "io_crs": dem.io_crs}}
    base = next(r for r in rows if r["cid"] == "free")
    if verify and verify.get("ok") and analysis.fnum(base.get("bytes_compressed")):
        verify["saving_pct"] = round(100 * (1 - verify["bytes"] / analysis.fnum(base["bytes_compressed"])), 2)
    summary = {"best": best["cid"] if best else None,
               "best_bytes": analysis.fnum(best["bytes_compressed"]) if best else None,
               "baseline_bytes": analysis.fnum(base.get("bytes_compressed")),
               "baseline_wns": analysis.fnum(base.get("wns")),
               "best_wns": analysis.fnum(best.get("wns")) if best else None,
               "n_candidates": len(cs), "n_evaluated": len(chosen), "fit": fit_,
               "best_directive_baseline": best_dir["cid"] if best_dir else None,
               "best_directive_bytes": analysis.fnum(best_dir["bytes_compressed"]) if best_dir else None,
               "verify": verify, "timing_mode": a.timing, "warnings": warnings,
               "board_safe": not (unconstrained_ports and a.allow_unplaced_io) and a.io != "near"}
    if not a.no_netlist_check:
        summary["netlist"] = analysis.netlist_summary(rows, best)
        meta["netlist"] = summary["netlist"]
        n = summary["netlist"]
        if n.get("best_opt_same") is False:
            warnings.append("the netlist after opt_design of the chosen floorplan differs from the baseline's - "
                            "check the function (tools/netlist_cosim.py, run cafe with --keep-netlists)")
    if screen:
        summary["route_top"] = a.route_top
        summary["routed"] = sorted(routed)
    if summary["best_bytes"] and summary["baseline_bytes"]:
        summary["saving_pct"] = round(100 * (1 - summary["best_bytes"] / summary["baseline_bytes"]), 2)
    analysis.report(out / "report.md", meta, rows, best, floor, cs, fit_)
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    log(f"best: {summary['best']}  saving: {summary.get('saving_pct', '?')} %  -> {out / 'report.md'}")
    return summary


def deliverable_xdc(cand, jd, a, bit_props, meta_part=""):
    """best_pblock.xdc: everything that defined the measured configuration -
    pins chosen with --io near, the floorplan (incl. CONTAIN_ROUTING) and the
    bitstream properties (COMPRESS, CONFIG_MODE ...) - review B3/B6."""
    parts = [f"# cafe best floorplan for {meta_part}: rows={cand.rows} fill={cand.fill:.2f} "
             f"est_colcr={cand.colcr}\n"]
    pins = jd / "pins.xdc"
    if pins.exists():
        parts.append(pins.read_text())
    parts.append(cg.pblock_xdc(cand.ranges, a.contain_routing or cand.contain))
    props = {"BITSTREAM.GENERAL.COMPRESS": "TRUE"}
    props.update(bit_props)
    parts.append("".join(f"set_property {k} {v} [current_design]\n" for k, v in props.items()))
    return "".join(parts)


def run_verify(a, out, runner, synth_dcp, prep_key, impl_sha, best, floor, hfloor, log, fixed_xdc=()):
    """Implement the delivered best_pblock.xdc on its own (no io_near, no ranges):
    the number in the report is then the one the user gets."""
    jd = out / "jobs" / "verify"
    xdc_path = out / "best_pblock.xdc"
    job = {"dcp": synth_dcp, "xdc_files": list(fixed_xdc) + [str(xdc_path)], "place_directive": a.place_directive,
           "route_directive": a.route_directive, "opt_directive": a.opt_directive, "phys_opt": a.phys_opt,
           "allow_unplaced_io": int(a.allow_unplaced_io), "prepare_key": prep_key, "impl_sha": impl_sha,
           "netlist_check": int(not a.no_netlist_check),
           "xdc_sha": flow.content_key({}, [xdc_path] + list(fixed_xdc))}
    text = "set JOB " + flow.tcl(job) + "\n"
    if not ((jd / "DONE").exists() and (jd / "job.tcl").exists() and (jd / "job.tcl").read_text() == text):
        for stale in ("DONE", "FAILED", "result.txt"):
            (jd / stale).unlink(missing_ok=True)
        jf = flow.write_job(jd, job)
        if a.mock:
            okj, t = True, 0.0
            (jd / "result.txt").write_text((out / "jobs" / best["cid"] / "result.txt").read_text())
            (jd / "DONE").write_text("")
        else:
            okj, t = runner.run("cafe_impl.tcl", jf, "impl.log")
        log(f"verify: {'ok' if okj else 'FAILED'} ({t:.0f} s)")
    r = {"cid": "verify", **flow.read_kv(jd / "result.txt"), "done": (jd / "DONE").exists()}
    sha = flow.netlist_digest(jd / "netlist_route.v")[0]
    if not a.keep_netlists:
        for k in ("opt", "route"):
            (jd / f"netlist_{k}.v").unlink(missing_ok=True)
    if not analysis.feasible(r, floor, hfloor):
        reason = "no valid result" if not analysis.ok(r) else f"timing (WNS {r.get('wns')}, WHS {r.get('whs')})"
        return {"ok": False, "reason": reason}
    b = analysis.fnum(r["bytes_compressed"])
    return {"ok": True, "bytes": b, "wns": r.get("wns"), "whs": r.get("whs"),
            "saving_pct": None, "selection_bytes": analysis.fnum(best["bytes_compressed"]),
            "netlist_route_sha": sha or "",
            "same_bytes": int(b == analysis.fnum(best["bytes_compressed"]))}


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
    src.add_argument("--clock", nargs="+", help="PORT=PERIOD_NS [PORT=PERIOD_NS ...]: add create_clock constraints")
    src.add_argument("--generic", nargs="+", help="NAME=VALUE")
    src.add_argument("--include-dir", nargs="+")
    o.add_argument("-o", "--out", default="cafe_out")
    o.add_argument("-j", "--jobs", type=int, default=4)
    common(o)
    o.add_argument("--io", choices=["keep", "near"], default="keep",
                   help="keep: leave pins as constrained; near: pin unconstrained ports next to the rectangle")
    o.add_argument("--io-weight", type=float, default=0.5)
    o.add_argument("--synthetic-pins", choices=["scatter", "far", "near"],
                   help="evaluation only: fix the pins of all unconstrained ports with a generated plan for every run")
    o.add_argument("--contain-routing", action="store_true", help="set CONTAIN_ROUTING on every floorplan")
    o.add_argument("--contain-top", type=int, default=0, metavar="N",
                   help="also evaluate the N cheapest floorplans with CONTAIN_ROUTING as extra candidates (idea 25)")
    o.add_argument("--route-top", type=int, default=0, metavar="K",
                   help="place all floorplans, route only the K with the smallest placed footprint (idea 19; 0 = route all)")
    o.add_argument("--no-netlist-check", action="store_true",
                   help="do not write and hash the functional netlists (after opt_design and after routing)")
    o.add_argument("--keep-netlists", action="store_true",
                   help="keep netlist_opt.v / netlist_route.v in every job folder (for tools/netlist_cosim.py)")
    o.add_argument("--wns-tol", type=float, default=0.0, help="accepted negative slack (ns)")
    o.add_argument("--timing", choices=["met", "no-worse"], default="met",
                   help="met: WNS >= 0 (or >= the baseline's if it fails); no-worse: WNS >= baseline WNS")
    o.add_argument("--allow-unplaced-io", action="store_true",
                   help="downgrade DRC NSTD-1/UCIO-1 so designs without pin constraints get a bitstream "
                        "(size measurement only - NOT safe for a board)")
    o.add_argument("--no-verify", action="store_true",
                   help="skip the final run that implements the delivered best_pblock.xdc on its own")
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
    o.add_argument("--timeout", type=float, default=6 * 3600, help="seconds per Vivado job (default 6 h; 0 = none)")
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
