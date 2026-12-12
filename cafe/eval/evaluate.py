"""S28 - evaluation of cafe on 11 designs x 3 devices.

For every (design, device):
  1. calibration: one unconstrained implementation at a relaxed clock; the
     target period is (relaxed period - WNS) x 1.10, i.e. the design meets
     timing with ~10 % margin without a floorplan (the realistic case);
  2. cafe at that period: 6 floorplans + the default baseline, plus 4
     unconstrained runs with other place directives (best-of-N baseline).
Afterwards `report` builds eval.csv and report.md with:
  default baseline, best-of-directives, cafe, analytic-only (cheapest
  floorplan, no Vivado selection), oracle (smallest feasible of all runs).

    python3 cafe/eval/evaluate.py run -j 6 [--only 'mix2@*'] [--mock]
    python3 cafe/eval/evaluate.py report
Results: cafe_runs/eval/<design>@<device>/..., cafe_runs/eval/report.md
"""
import argparse
import csv
import fnmatch
import json
import random
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cafe import analysis, candidates as CG, stats as S  # noqa: E402

R = ROOT / "experiments" / "rtl"
TP = R / "third_party"
REAL = [R / "real_top.v", TP / "picorv32/picorv32.v", TP / "sha256/sha256_core.v",
        TP / "sha256/sha256_k_constants.v", TP / "sha256/sha256_w_mem.v", TP / "aes/aes_core.v",
        TP / "aes/aes_encipher_block.v", TP / "aes/aes_decipher_block.v", TP / "aes/aes_key_mem.v",
        TP / "aes/aes_sbox.v", TP / "aes/aes_inv_sbox.v"]
TOP2 = [R / "top2.v", R / "lane.v"]

# name: (top, sources, generics, needs a BRAM init file)
DESIGNS = {
    "pico4":   ("real_top", REAL, {"CORE": 0, "N": 4, "P_MUL": 1, "P_DIV": 1}, False),
    "sha4":    ("real_top", REAL, {"CORE": 1, "N": 4}, False),
    "aes2":    ("real_top", REAL, {"CORE": 2, "N": 2}, False),
    "mix1":    ("real_top", REAL, {"CORE": 3, "N": 1, "P_MUL": 1}, False),
    "mix2":    ("real_top", REAL, {"CORE": 3, "N": 2, "P_MUL": 1, "P_DIV": 1}, False),
    "logic_s": ("top2", TOP2, {"LANES": 150, "HETERO": 1}, False),
    "logic_l": ("top2", TOP2, {"LANES": 450, "HETERO": 1}, False),
    "dsp":     ("top2", TOP2, {"LANES": 60, "MULT_LANES": 48}, False),
    "bram":    ("top2", TOP2, {"LANES": 60, "NBRAM": 32, "MEM_N": 8, "MEM_DEPTH": 1024, "MEM_STYLE": 0}, True),
    "lutram":  ("top2", TOP2, {"LANES": 60, "MEM_N": 24, "MEM_DEPTH": 256, "MEM_STYLE": 1, "SR_N": 96}, False),
    "io_wide": ("top2", TOP2, {"LANES": 150, "IO_W": 32}, False),
}
DEVICES = {
    "a100t": ("xc7a100tcsg324-1", 10.0),
    "a200t": ("xc7a200tfbg484-1", 10.0),
    "zu3eg": ("xczu3eg-sbva484-1-e", 5.0),
    # other AMD families (docs/ideas_report.md, "other families"); not in the default set
    "s50":   ("xc7s50csga324-1", 10.0),        # Spartan-7
    "k70t":  ("xc7k70tfbg484-1", 10.0),        # Kintex-7
    "z020":  ("xc7z020clg400-1", 10.0),        # Zynq-7000 PL
    "ku035": ("xcku035-fbva676-1-c", 5.0),     # Kintex UltraScale
    "au15p": ("xcau15p-ffvb676-1-e", 5.0),     # Artix UltraScale+
    "ku3p":  ("xcku3p-ffva676-1-e", 5.0),      # Kintex UltraScale+
}
CORE_DEVICES = ["a100t", "a200t", "zu3eg"]
FAMILY_DEVICES = ["s50", "k70t", "z020", "ku035", "au15p", "ku3p"]
DIRECTIVES = ["Explore", "ExtraNetDelay_high", "AltSpreadLogic_high", "ExtraTimingOpt"]
OUT = ROOT / "cafe_runs" / "eval"


def write_mem(path, words=32 * 1024, seed=1):
    rnd = random.Random(seed)
    path.write_text("".join(f"{rnd.getrandbits(32):08x}\n" for _ in range(words)))


def cafe(args, log):
    cmd = [sys.executable, "-m", "cafe", "optimize"] + [str(x) for x in args]
    with open(log, "a") as fh:
        fh.write(" ".join(cmd) + "\n")
        fh.flush()
        rc = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT).returncode
    return rc


def run_pair(name, dev, a):
    top, srcs, gen, mem = DESIGNS[name]
    part, relaxed = DEVICES[dev]
    d = OUT / f"{name}@{dev}"
    d.mkdir(parents=True, exist_ok=True)
    srcs = [str(s) for s in srcs]
    if mem:
        mf = d / "bram_init.mem"
        if not mf.exists():
            write_mem(mf)
        srcs.append(str(mf))
    common = ["--rtl", *srcs, "--top", top, "--part", part, "--generic", *[f"{k}={v}" for k, v in gen.items()],
              "--io", "keep" if a.pins else "near", "--allow-unplaced-io", "-j", a.jobs]
    if getattr(a, "io_weight", None) is not None:
        common += ["--io-weight", a.io_weight]
    if a.pins:
        common += ["--synthetic-pins", a.pins]
    if a.vivado:
        common += ["--vivado", a.vivado]
    if a.mock:
        common = ["--mock", "-j", a.jobs, "--seed", abs(hash((name, dev))) % 1000]
    common += shlex.split(getattr(a, "cafe_args", "") or "")
    log = d / "eval.log"
    # 1. calibration
    cal = d / "calib"
    shared = ROOT / "cafe_runs" / "eval" / f"{name}@{dev}" / "calib"      # one calibration for every set
    # (not with fixed pins: the pins change the achievable clock)
    if not (cal / "summary.json").exists() and (shared / "summary.json").exists() and not a.mock and not a.pins:
        cal = shared
    if not (cal / "summary.json").exists():
        print(f"[eval] {name}@{dev}: calibration at {relaxed} ns", flush=True)
        cafe(common + ["--clock", f"clk={relaxed}", "-k", 0, "-o", cal], log)
    s = json.loads((cal / "summary.json").read_text()) if (cal / "summary.json").exists() else {}
    wns = s.get("baseline_wns")
    if wns is None:
        print(f"[eval] {name}@{dev}: calibration FAILED, see {log}", flush=True)
        return
    period = round(max(1.0, (relaxed - wns) * a.margin), 2)
    (d / "period.txt").write_text(f"{period}\n")
    # 2. cafe + directive baselines (--redo: re-run the selection; finished jobs are reused)
    if a.redo and (d / "cafe" / "summary.json").exists():
        (d / "cafe" / "summary.json").unlink()
    if a.reprepare and (d / "cafe" / "prepare" / "DONE").exists():
        (d / "cafe" / "prepare" / "DONE").unlink()          # re-synthesise: demand is measured again
    if not (d / "cafe" / "summary.json").exists():
        print(f"[eval] {name}@{dev}: cafe at {period} ns (calibration WNS {wns} at {relaxed} ns)", flush=True)
        dirs = [] if getattr(a, "no_directives", False) else ["--baseline-directives", *DIRECTIVES]
        cafe(common + ["--clock", f"clk={period}", "-k", a.k, *dirs,
                       "--uncompressed", "-o", d / "cafe"], log)
    s2 = d / "cafe" / "summary.json"
    print(f"[eval] {name}@{dev}: {'done' if s2.exists() else 'FAILED'}", flush=True)


def f(x):
    return analysis.fnum(x)


def collect():
    recs = []
    for d in sorted(OUT.glob("*@*")):
        res = d / "cafe" / "results.csv"
        if not res.exists():
            continue
        name, dev = d.name.split("@")
        rows = list(csv.DictReader(open(res)))
        for r in rows:
            r["done"] = r.get("done") == "True"
        own = [r for r in rows if not r["cid"].startswith("free_")]
        best, floor = analysis.select(own, 0.0)
        feas = lambda r: analysis.ok(r) and f(r.get("wns")) is not None and f(r["wns"]) >= floor
        base = next((r for r in rows if r["cid"] == "free"), None)
        dirs = [r for r in rows if r["cid"].startswith("free") and feas(r)]
        bdir = min(dirs, key=lambda r: f(r["bytes_compressed"])) if dirs else None
        cands = [r for r in rows if not r["cid"].startswith("free")]
        cheap = min(cands, key=lambda r: (f(r.get("est_cost")) or 1e9, r["cid"])) if cands else None
        allf = [r for r in rows if feas(r)]
        orc = min(allf, key=lambda r: f(r["bytes_compressed"])) if allf else None
        b0 = f(base["bytes_compressed"]) if base and analysis.ok(base) else None
        pct = lambda r: round(100 * (1 - f(r["bytes_compressed"]) / b0), 2) if (r and b0) else None
        fit_ = analysis.fit(rows)
        rec = {"design": name, "device": dev, "period_ns": (d / "period.txt").read_text().strip() if (d / "period.txt").exists() else "",
               "lut_util": "", "baseline_bytes": b0, "baseline_wns": f(base.get("wns")) if base else None,
               "baseline_all_colcr": base.get("all_colcr") if base else None,
               "uncompressed_bytes": base.get("bytes_uncompressed") if base else None,
               "bestdir_cid": bdir["cid"] if bdir else None, "bestdir_saving_pct": pct(bdir),
               "cafe_cid": best["cid"] if best else None, "cafe_saving_pct": pct(best),
               "cafe_wns": f(best.get("wns")) if best else None,
               "cafe_power_w": f(best.get("power_w")) if best else None, "baseline_power_w": f(base.get("power_w")) if base else None,
               "analytic_cid": cheap["cid"] if cheap else None,
               "analytic_saving_pct": pct(cheap) if cheap and feas(cheap) else None,
               "analytic_feasible": bool(cheap and feas(cheap)),
               "oracle_cid": orc["cid"] if orc else None, "oracle_saving_pct": pct(orc),
               "n_feasible_floorplans": sum(1 for r in cands if feas(r)), "n_floorplans": len(cands),
               "fit_r": round(fit_["r"], 3) if fit_ else None,
               "dir_spread_pct": None}
        fr = [f(r["bytes_compressed"]) for r in rows if r["cid"].startswith("free") and analysis.ok(r)]
        if len(fr) > 1:
            rec["dir_spread_pct"] = round(100 * (max(fr) - min(fr)) / min(fr), 1)
        # uncompressed share
        if rec["uncompressed_bytes"] and best:
            rec["cafe_vs_uncompressed_pct"] = round(100 * f(best["bytes_compressed"]) / f(rec["uncompressed_bytes"]), 1)
        recs.append(rec)
    return recs


def mean(v):
    v = [x for x in v if x is not None]
    return (sum(v) / len(v), len(v)) if v else (None, 0)


def report():
    recs = collect()
    if not recs:
        print("no results yet")
        return
    analysis.write_csv(OUT / "eval.csv", recs)
    L = ["# S28: cafe evaluation", "",
         f"{len(recs)} (design, device) pairs. The clock period of each pair is set so that the baseline without a floorplan meets timing with about 10% margin.",
         "Savings are relative to the default baseline (no floorplan, default directive) and count only valid runs: fully routed and WNS and WHS ≥ 0 (or, if the baseline is negative, not worse than it). WNS may be lower than the baseline; see the WNS columns.", "",
         "| Method | Mean saving (%) | Min | Max | n |", "|---|---|---|---|---|"]
    for k, lab in (("bestdir_saving_pct", "Best of 5 directives (no floorplan)"),
                   ("analytic_saving_pct", "Analytic model only (cheapest floorplan, no selection)"),
                   ("cafe_saving_pct", "**cafe**"), ("oracle_saving_pct", "oracle (smallest valid of all runs)")):
        v = [r[k] for r in recs if r.get(k) is not None]
        m, n = mean(v)
        L.append(f"| {lab} | {m:.1f} | {min(v):.1f} | {max(v):.1f} | {n} |" if v else f"| {lab} | - | - | - | 0 |")
    an = [r for r in recs if r["analytic_cid"]]
    L += ["", f"The cheapest floorplan (no Vivado) did not violate timing in {sum(r['analytic_feasible'] for r in an)} of {len(an)} pairs.", "",
          "| Design | Device | Period (ns) | baseline (B) | WNS | Best directive (%) | cafe (%) | cafe WNS | oracle (%) | model r | Directive spread (%) | Valid/total floorplans |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        g = lambda k: "" if r.get(k) is None else r[k]
        L.append(f"| {r['design']} | {r['device']} | {r['period_ns']} | {int(r['baseline_bytes']) if r['baseline_bytes'] else ''} | {g('baseline_wns')} | "
                 f"{g('bestdir_saving_pct')} | **{g('cafe_saving_pct')}** | {g('cafe_wns')} | {g('oracle_saving_pct')} | {g('fit_r')} | {g('dir_spread_pct')} | {r['n_feasible_floorplans']}/{r['n_floorplans']} |")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    print((OUT / "report.md").read_text())


# ----------------------------------------------------------------------------- follow-up studies
def _pairs_done(only):
    for d in sorted(OUT.glob("*@*")):
        if not any(fnmatch.fnmatch(d.name, pat) for pat in only):
            continue
        res, summ = d / "cafe" / "results.csv", d / "cafe" / "summary.json"
        if res.exists() and summ.exists():
            rows = {r["cid"]: r for r in csv.DictReader(open(res))}
            yield d, rows, json.loads(summ.read_text())


def _run_jobs(jobs, a, tag):
    from cafe import flow
    viv = flow.Vivado(a.vivado or "vivado")
    if not viv.available():
        sys.exit("vivado not found - source settings64.sh first")

    impl_sha = flow.content_key({}, [flow.TCL_DIR / "cafe_impl.tcl"])

    def one(item):
        jd, job = item
        job = dict(job)
        # floorplans go through the same XDC text as cafe's own jobs (review B3)
        xdc = CG.pblock_xdc(job.pop("ranges", []), bool(job.pop("contain_routing", 0)))
        job["xdc_files"] = [str(jd / "pblock.xdc")] if xdc else []
        job["allow_unplaced_io"] = 1          # evaluation designs have no board pinout
        job["impl_sha"] = impl_sha
        job["xdc_sha"] = flow.content_key({"xdc": xdc})
        text = "set JOB " + flow.tcl(job) + "\n"
        if (jd / "DONE").exists() and (jd / "job.tcl").exists() and (jd / "job.tcl").read_text() == text:
            return
        for stale in ("DONE", "FAILED", "result.txt", "pins.xdc"):
            (jd / stale).unlink(missing_ok=True)
        jd.mkdir(parents=True, exist_ok=True)
        if xdc:
            (jd / "pblock.xdc").write_text(xdc)
        okj, t = viv.run("cafe_impl.tcl", flow.write_job(jd, job), "impl.log")
        print(f"[{tag}] {jd.parent.parent.name}/{jd.name}: {'ok' if okj else 'FAILED'} ({t:.0f} s)", flush=True)

    print(f"[{tag}] {len(jobs)} jobs, {a.jobs} in parallel", flush=True)
    flow.parallel(one, jobs, a.jobs)


def _res(jd):
    from cafe import flow
    r = flow.read_kv(jd / "result.txt")
    r["done"] = (jd / "DONE").exists()
    return r


welch = S.welch


def cmd_noise(a):
    """Replicates: the baseline and the cafe floorplan, each implemented N more times
    with the clock period loosened by 0.2 % steps (Vivado has no placer seed; a tiny
    change of the constraint gives an independent placement)."""
    jobs, plan = [], []
    for d, rows, summ in _pairs_done(a.only):
        period = float((d / "period.txt").read_text())
        dcp = str(d / "cafe" / "prepare" / "synth.dcp")
        best = rows.get(summ.get("best") or "free", rows["free"])
        plan.append((d, rows, best))
        for i in range(1, a.n + 1):
            p_i = round(period * (1 + 0.002 * i), 4)
            jobs.append((d / "noise" / f"base_{i}", {"dcp": dcp, "ranges": [], "clock_period": p_i}))
            if best["cid"] != "free":
                jobs.append((d / "noise" / f"cafe_{i}", {"dcp": dcp, "ranges": best["ranges"].split(), "clock_period": p_i,
                                                         "io_near_cr": (best.get("crs") or "").split()[0]}))
    if not a.report_only:
        _run_jobs(jobs, a, "noise")
    recs, raw = [], []
    for d, rows, best in plan:
        name, dev = d.name.split("@")

        def grab(prefix):
            out_ = []
            for i in range(1, a.n + 1):
                r = _res(d / "noise" / f"{prefix}_{i}")
                if analysis.ok(r):
                    out_.append((i, f(r["bytes_compressed"]), f(r.get("wns")), f(r.get("whs"))))
            return out_
        fb = grab("base")
        fc = grab("cafe") if best["cid"] != "free" else fb
        b0, c0 = f(rows["free"].get("bytes_compressed")), f(best.get("bytes_compressed"))
        for i, b_, w_, h_ in fb:
            raw.append({"design": name, "device": dev, "group": "base", "replicate": i, "bytes": b_, "wns": w_, "whs": h_})
        if best["cid"] != "free":
            for i, b_, w_, h_ in fc:
                raw.append({"design": name, "device": dev, "group": "cafe", "replicate": i, "bytes": b_, "wns": w_, "whs": h_})
        bb, cb = [x[1] for x in fb], [x[1] for x in fc]
        if len(bb) < 2 or len(cb) < 2:
            continue
        mb, mc = S.mean(bb), S.mean(cb)
        # FRESH replicates only: the original cafe run was the minimum of 7 and is
        # left out of every statistic below (review M3)
        diff = best["cid"] != "free"
        t, df, pw = S.welch(bb, cb) if diff else (None, None, None)
        pp = S.permutation_test(bb, cb) if diff else None
        recs.append({"design": name, "device": dev, "n_base": len(bb), "n_cafe": len(cb),
                     "base_mean": round(mb), "base_cv_pct": round(100 * S.sd(bb) / mb, 1),
                     "base_min": min(bb), "base_max": max(bb),
                     "cafe_mean": round(mc), "cafe_cv_pct": round(100 * S.sd(cb) / mc, 1),
                     "cafe_min": min(cb), "cafe_max": max(cb),
                     "saving_of_means_pct": round(100 * (1 - mc / mb), 2),
                     "single_run_saving_pct": round(100 * (1 - c0 / b0), 2) if b0 and c0 else None,
                     "worst_cafe_vs_best_base_pct": round(100 * (1 - max(cb) / min(bb)), 1),
                     "welch_t": None if t is None else round(t, 2), "welch_p": pw, "perm_p": pp,
                     "base_wns_min": min(x[2] for x in fb), "cafe_wns_min": min(x[2] for x in fc),
                     "cafe_timing_fail": sum(1 for x in fc if x[2] < 0 or (x[3] is not None and x[3] < 0)),
                     "base_timing_fail": sum(1 for x in fb if x[2] < 0 or (x[3] is not None and x[3] < 0))})
    for key in ("welch_p", "perm_p"):
        adj = S.holm([r[key] for r in recs])
        for r, p_ in zip(recs, adj):
            r[key + "_holm"] = p_
    for r in recs:
        for key in ("welch_p", "perm_p", "welch_p_holm", "perm_p_holm"):
            if r[key] is not None:
                r[key] = float(f"{r[key]:.3g}")
    analysis.write_csv(OUT / "noise.csv", recs)
    analysis.write_csv(OUT / "noise_runs.csv", raw)
    # campaign level: is the saving consistent across the pairs? (paired over pairs)
    _, p_pairs = S.wilcoxon_signed_rank([r["base_mean"] - r["cafe_mean"] for r in recs]) if recs else (None, None)
    L = ["# Replicates: statistical significance of the cafe saving", "",
         f"For every pair, the baseline and cafe's chosen floorplan were each implemented {a.n} more times; "
         f"the clock period is 0.2% looser in each replicate (0.2% to {0.2 * a.n:.1f}%). "
         "cafe's original run is not in any statistic, because it is the minimum of 7 runs and has a selection bias. "
         "Tests: Welch and exact permutation (two-sided). p-values are Holm-corrected over all pairs. Raw data: `noise_runs.csv`.", "",
         "| Design | Device | n | baseline mean (B) | CV% | cafe mean (B) | CV% | Saving of the means (%) | Single run (%) | Worst cafe / best baseline (%) | Welch p (Holm) | Permutation p (Holm) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        L.append(f"| {r['design']} | {r['device']} | {r['n_base']}/{r['n_cafe']} | {r['base_mean']} | {r['base_cv_pct']} | {r['cafe_mean']} | {r['cafe_cv_pct']} | "
                 f"**{r['saving_of_means_pct']}** | {r['single_run_saving_pct']} | {r['worst_cafe_vs_best_base_pct']} | "
                 f"{r['welch_p']} ({r['welch_p_holm']}) | {r['perm_p']} ({r['perm_p_holm']}) |")
    if recs:
        sv = [r["saving_of_means_pct"] for r in recs]
        cnt = lambda k: sum(1 for r in recs if r[k] is not None and r[k] < 0.05 and r["saving_of_means_pct"] > 0)
        L += ["", f"- Mean saving (fresh replicates): **{S.mean(sv):.1f}%** (median {sorted(sv)[len(sv) // 2]:.1f}%).",
              f"- Significant with Welch (p < 0.05): {cnt('welch_p')} of {len(recs)}; after Holm correction: {cnt('welch_p_holm')}.",
              f"- Significant with the exact permutation test: {cnt('perm_p')}; after Holm: {cnt('perm_p_holm')}. "
              f"(With 5 against 5 runs the smallest possible p is 0.0079.)",
              f"- At campaign level (Wilcoxon signed-rank on the means of {len(recs)} pairs): p = {p_pairs:.2g}.",
              "- The replicates are not independent random samples (regular clock steps); these tests measure placement spread, not a random sample of all environments."]
    (OUT / "noise.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def cmd_ablate(a):
    """What each ingredient of the cafe floorplan contributes (one implementation each):
    io_only     no pblock, but pins fixed where cafe puts them
    pb_only     the pblock, pins left to Vivado
    misaligned  the same rectangle shifted by half a clock-region row
    contain     the pblock with CONTAIN_ROUTING"""
    from cafe import candidates as cg2, device as dv
    from cafe.cli import SITES, cache_dir
    jobs, plan = [], []
    devs = {}
    for d, rows, summ in _pairs_done(a.only):
        best = rows.get(summ.get("best") or "free")
        if best is None or best["cid"] == "free":
            continue
        dcp = str(d / "cafe" / "prepare" / "synth.dcp")
        cr = (best.get("crs") or "").split()[0]
        rng = best["ranges"].split()
        v = {"io_only": {"dcp": dcp, "ranges": [], "io_near_cr": cr},
             "pb_only": {"dcp": dcp, "ranges": rng},
             "contain": {"dcp": dcp, "ranges": rng, "io_near_cr": cr, "contain_routing": 1}}
        part = DEVICES[d.name.split("@")[1]][0]
        sites = cache_dir(part) / SITES
        if sites.exists():
            dev = devs.setdefault(part, dv.load(sites, part))
            x0, x1, y0, y1, k = (int(float(best[c])) for c in ("x0", "x1", "y0", "y1", "rows"))
            h = (y1 - y0 + 1) // max(k, 1)
            sh = h // 2 if y1 + h // 2 <= dev.ymax else (-(h // 2) if y0 - h // 2 >= 0 else 0)
            if sh:
                _, hd = dev.sites_in_box(x0, x1, y0 + sh, y1 + sh)
                v["misaligned"] = {"dcp": dcp, "io_near_cr": cr,
                                   "ranges": [f"SLICE_X{x0}Y{y0 + sh}:SLICE_X{x1}Y{y1 + sh}"] + cg2._hard_ranges(hd)}
        plan.append((d, rows, best, list(v)))
        jobs += [(d / "ablate" / name, job) for name, job in v.items()]
    if not a.report_only:
        _run_jobs(jobs, a, "ablate")
    recs = []
    for d, rows, best, names in plan:
        b0 = f(rows["free"].get("bytes_compressed"))
        if not b0:
            continue
        name, dev = d.name.split("@")
        rec = {"design": name, "device": dev, "baseline_bytes": b0, "baseline_wns": f(rows["free"].get("wns")),
               "cafe_pct": round(100 * (1 - f(best["bytes_compressed"]) / b0), 1), "cafe_wns": f(best.get("wns"))}
        for n in ("io_only", "pb_only", "misaligned", "contain"):
            r = _res(d / "ablate" / n) if n in names else {}
            ok_ = r.get("done") and f(r.get("bytes_compressed")) is not None and int(f(r.get("route_errors")) or 0) == 0
            rec[n + "_pct"] = round(100 * (1 - f(r["bytes_compressed"]) / b0), 1) if ok_ else None
            rec[n + "_wns"] = f(r.get("wns")) if ok_ else None
            rec[n + "_status"] = "ok" if ok_ else ("not run" if n not in names else (r.get("error", "failed")[:60]))
        recs.append(rec)
    analysis.write_csv(OUT / "ablate.csv", recs)
    L = ["# Ablation (one component at a time)", "",
         "Percentages are the compressed-bitstream saving relative to the default baseline (negative means larger). WNS in parentheses.", "",
         "| Design | Device | full cafe | pins only (no pblock) | pblock only (pins free) | misaligned pblock | CONTAIN_ROUTING |",
         "|---|---|---|---|---|---|---|"]
    cell = lambda r, n: f"{r[n + '_pct']} ({r[n + '_wns']})" if r.get(n + "_pct") is not None else r.get(n + "_status", "")
    for r in recs:
        L.append(f"| {r['design']} | {r['device']} | **{r['cafe_pct']}** ({r['cafe_wns']}) | {cell(r, 'io_only')} | {cell(r, 'pb_only')} | {cell(r, 'misaligned')} | {cell(r, 'contain')} |")
    if recs:
        L.append("| **Mean** | | " + " | ".join(
            (lambda v: f"{sum(v) / len(v):.1f} (n={len(v)})" if v else "-")([r[k] for r in recs if r.get(k) is not None])
            for k in ("cafe_pct", "io_only_pct", "pb_only_pct", "misaligned_pct", "contain_pct")) + " |")
    (OUT / "ablate.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("-j", "--jobs", type=int, default=6)
    r.add_argument("-k", type=int, default=6)
    r.add_argument("--only", nargs="+", default=["*"], help="fnmatch on design@device")
    r.add_argument("--vivado")
    r.add_argument("--mock", action="store_true")
    r.add_argument("--redo", action="store_true", help="re-run cafe for the selected pairs (finished jobs are reused)")
    r.add_argument("--reprepare", action="store_true", help="also re-synthesise (demand is measured again)")
    r.add_argument("--margin", type=float, default=1.10, help="clock period = Fmax period x margin (1.0 = no slack)")
    r.add_argument("--pins", choices=["scatter", "far", "near"],
                   help="fixed synthetic pin plan for every run (cafe --io keep); default: cafe places pins (--io near)")
    r.add_argument("--io-weight", type=float, help="cafe --io-weight (default: cafe's own)")
    r.add_argument("--no-directives", action="store_true", help="skip the 4 extra place-directive baselines")
    r.add_argument("--cafe-args", default="", help='extra cafe options, e.g. --cafe-args="--route-top 2"')
    for nm, hlp in (("noise", cmd_noise.__doc__), ("ablate", cmd_ablate.__doc__)):
        q = sub.add_parser(nm, help=hlp)
        q.add_argument("-j", "--jobs", type=int, default=6)
        q.add_argument("--only", nargs="+", default=["*"])
        q.add_argument("--vivado")
        q.add_argument("-n", type=int, default=5, help="replicates (noise)")
        q.add_argument("--report-only", action="store_true")
    sub.add_parser("report")
    sub.add_parser("list")
    p.add_argument("--set", default="eval", help="result set = folder under cafe_runs/ (default eval)")
    p.add_argument("--devices", default=",".join(CORE_DEVICES),
                   help="comma-separated device keys (default: %s); 'families' = %s" % (",".join(CORE_DEVICES), ",".join(FAMILY_DEVICES)))
    p.add_argument("--designs", default=",".join(DESIGNS), help="comma-separated design names (default: all 11)")
    a = p.parse_args()
    global OUT
    OUT = ROOT / "cafe_runs" / a.set
    if a.cmd == "noise":
        return cmd_noise(a)
    if a.cmd == "ablate":
        return cmd_ablate(a)
    devs = FAMILY_DEVICES if a.devices == "families" else a.devices.split(",")
    bad = [x for x in devs if x not in DEVICES] + [x for x in a.designs.split(",") if x not in DESIGNS]
    if bad:
        sys.exit("unknown device/design: " + " ".join(bad))
    pairs = [(n, d) for d in devs for n in a.designs.split(",")]
    if a.cmd == "list":
        for n, d in pairs:
            print(f"{n}@{d}")
        return
    if a.cmd == "report":
        return report()
    if a.mock:
        OUT = OUT.parent / (a.set + "_mock")
    for n, d in pairs:
        if any(fnmatch.fnmatch(f"{n}@{d}", pat) for pat in a.only):
            run_pair(n, d, a)
    report()


if __name__ == "__main__":
    main()
