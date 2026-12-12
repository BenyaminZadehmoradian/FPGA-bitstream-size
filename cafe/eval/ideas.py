"""S32 - Vivado studies of the ideas in docs/ideas_report.md, on the S28 pairs.

Every job re-uses a pair's synthesis checkpoint (cafe_runs/<src>/<pair>/cafe/prepare/
synth.dcp), clock period and cafe's chosen floorplan, and is measured by
cafe_impl.tcl itself (wrapped by ideas_impl.tcl for the place hooks), so the numbers
are directly comparable with S28.

  hooks   ideas 1, 2, 4 - per pair:
            ctrl        cafe's floorplan again, no hook (determinism check)
            combo       floorplan + brampack + trim 0 % + clean-up 2 in one run      (combined idea C5)
            ebd / febd  floorplan / baseline with BITSTREAM.SEU.ESSENTIALBITS: essential bits and
                        frames from Vivado's .ebd                                     (idea 23)
            cl2 / cl8   floorplan + post-place clean-up of buckets with <= 2 / 8 used slices  (idea 1)
            fcl2 / fcl8 baseline (no floorplan) + the same clean-up                          (idea 1)
            tr0 / tr15  floorplan, slice columns used <= 0 % / 15 % removed, placed again      (idea 2)
            bp / fbp    floorplan / baseline + block RAM packed into the fewest columns         (idea 4,
                        only designs with block RAM)
  reps    idea 14 (early stopping between candidates): every floorplan of cafe's six and
          the baseline, N replicates each (clock period +0.2 % steps, as `evaluate.py noise`)
  k18     idea 6: analysis of `evaluate.py --set k18 run -k 18` (18 floorplans per pair):
          how close does a sequential, model-guided choice of 6 come to the best of 18,
          compared with cafe's fixed choice of the 6 cheapest estimates and with random 6
  app     idea 18: cafe::optimize from inside Vivado (cafe/tcl/cafe.tcl) on a pair's
          synthesis checkpoint; same result as the command line?
  report  results/S32_ideas_vivado/{hooks,reps,k18,app}.csv and report.md

    python3 cafe/eval/ideas.py hooks -j 6 [--only "bram@*"] [--src eval2]
    python3 cafe/eval/ideas.py reps  -j 6 -n 3 --only pico4@a100t sha4@a200t ...
    python3 cafe/eval/ideas.py app   --only aes2@a100t ...
    python3 cafe/eval/ideas.py report
"""
import argparse
import csv
import fnmatch
import json
import math
import random
import statistics as st
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cafe import analysis, candidates as CG, flow  # noqa: E402

RUNS = ROOT / "cafe_runs"
RES = ROOT / "results" / "S32_ideas_vivado"
BRAM_DESIGNS = ("bram", "mix1", "mix2", "pico4")
f = analysis.fnum


# ----------------------------------------------------------------------------- pairs and jobs
def pairs(src, only):
    for d in sorted((RUNS / src).glob("*@*")):
        if not any(fnmatch.fnmatch(d.name, p) for p in only):
            continue
        res, summ = d / "cafe" / "results.csv", d / "cafe" / "summary.json"
        if res.exists() and summ.exists() and (d / "period.txt").exists():
            rows = {r["cid"]: r for r in csv.DictReader(open(res))}
            yield d, rows, json.loads(summ.read_text())


def run_jobs(jobs, a, tag, script="ideas_impl.tcl"):
    viv = flow.Vivado(a.vivado or "vivado")
    if not viv.available():
        sys.exit("vivado not found - source settings64.sh first")
    sha = flow.content_key({}, [flow.TCL_DIR / "cafe_impl.tcl", flow.TCL_DIR / script])

    def one(item):
        jd, job = item
        job = dict(job)
        xdc = CG.pblock_xdc(job.pop("ranges", []), False)
        job["xdc_files"] = [str(jd / "pblock.xdc")] if xdc else []
        job["allow_unplaced_io"] = 1
        job["impl_sha"] = sha
        text = "set JOB " + flow.tcl(job) + "\n"
        if (jd / "DONE").exists() and (jd / "job.tcl").exists() and (jd / "job.tcl").read_text() == text:
            return
        for stale in ("DONE", "FAILED", "result.txt", "pins.xdc", "usage.csv"):
            (jd / stale).unlink(missing_ok=True)
        jd.mkdir(parents=True, exist_ok=True)
        if xdc:
            (jd / "pblock.xdc").write_text(xdc)
        okj, t = viv.run(script, flow.write_job(jd, job), "impl.log")
        print(f"[{tag}] {jd.parent.parent.name}/{jd.name}: {'ok' if okj else 'FAILED'} ({t:.0f} s)", flush=True)

    print(f"[{tag}] {len(jobs)} jobs, {a.jobs} in parallel", flush=True)
    flow.parallel(one, jobs, a.jobs)


def res(jd):
    r = flow.read_kv(jd / "result.txt")
    r["done"] = (jd / "DONE").exists()
    return r


def base_job(d, best, period, with_floorplan=True):
    job = {"dcp": str(d / "cafe" / "prepare" / "synth.dcp"), "uncompressed": 0}
    if period is not None:            # replicates only; the hook jobs keep the synthesis clock exactly
        job["clock_period"] = period
    if with_floorplan and best["cid"] != "free":
        job["ranges"] = best["ranges"].split()
        crs = (best.get("crs") or "").split()
        if crs:
            job["io_near_cr"] = crs[0]
    return job


HOOKS = {
    "ctrl": (True, [], []),
    "cl2": (True, [], [["cleanup", 2]]),
    "cl8": (True, [], [["cleanup", 8]]),
    "fcl2": (False, [], [["cleanup", 2]]),
    "fcl8": (False, [], [["cleanup", 8]]),
    "tr0": (True, [], [["trim", 0.0]]),
    "tr15": (True, [], [["trim", 0.15]]),
    "bp": (True, ["brampack"], []),
    "fbp": (False, ["brampack"], []),
    # combined idea C5: BRAM packing + non-rectangular trim + clean-up in one run
    "combo": (True, ["brampack"], [["trim", 0.0], ["cleanup", 2]]),
    # idea 23: essential bits (SEU-sensitive configuration bits) with and without the floorplan
    "ebd": (True, [], []),
    "febd": (False, [], []),
}
EBD_PROPS = {"BITSTREAM.SEU.ESSENTIALBITS": "YES"}


def cmd_hooks(a):
    jobs = []
    for d, rows, summ in pairs(a.src, a.only):
        best = rows.get(summ.get("best") or "free", rows["free"])
        period = None
        name = d.name.split("@")[0]
        for k, (fp, pre, post) in HOOKS.items():
            if k in ("bp", "fbp") and name not in BRAM_DESIGNS:
                continue
            if k == "combo" and name not in BRAM_DESIGNS:
                pre = []
            if fp and best["cid"] == "free":
                continue
            job = base_job(d, best, period, fp)
            job["idea_pre"] = pre
            job["idea_post"] = post
            if k in ("ebd", "febd"):
                job["bit_props"] = dict(EBD_PROPS)
            jobs.append((d / "ideas" / k, job))
    run_jobs(jobs, a, "hooks")


def cmd_reps(a):
    jobs = []
    for d, rows, summ in pairs(a.src, a.only):
        period = float((d / "period.txt").read_text())
        for cid, r in rows.items():
            if cid.startswith("free_"):
                continue
            for i in range(1, a.n + 1):
                job = base_job(d, r, round(period * (1 + 0.002 * i), 4), cid != "free")
                job["idea_pre"], job["idea_post"] = [], []
                jobs.append((d / "reps" / f"{cid}_{i}", job))
    run_jobs(jobs, a, "reps")


def cmd_app(a):
    """idea 18: run cafe from inside Vivado on the pair's synthesis checkpoint"""
    for d, rows, summ in pairs(a.src, a.only):
        out = d / "app"
        out.mkdir(exist_ok=True)
        tcl = out / "app_run.tcl"
        tcl.write_text(
            f"open_checkpoint {{{d / 'cafe' / 'prepare' / 'synth.dcp'}}}\n"
            f"source {{{ROOT / 'cafe' / 'tcl' / 'cafe.tcl'}}}\n"
            f"cafe::optimize -k 6 -j {a.jobs} -out {{{out / 'cafe'}}} --io near --allow-unplaced-io "
            f"--clock clk={float((d / 'period.txt').read_text())} --uncompressed\n")
        print(f"[app] {d.name}", flush=True)
        with open(out / "stdout.txt", "w") as fh:
            subprocess.run([a.vivado or "vivado", "-mode", "batch", "-nojournal", "-log", "app.log",
                            "-source", str(tcl)], cwd=out, stdout=fh, stderr=subprocess.STDOUT)


# ----------------------------------------------------------------------------- report
def feasible(r, floor):
    return analysis.ok(r) and f(r.get("wns")) is not None and f(r["wns"]) >= floor and \
        (f(r.get("whs")) is None or f(r["whs"]) >= 0)


def floor_of(rows):
    w = f(rows["free"].get("wns"))
    return 0.0 if w is None or w >= 0 else w


def ebd_counts(jd, fw):
    """essential bits and essential frames from Vivado's .ebd (one 32-bit word per line)"""
    f = next(iter(sorted(Path(jd).glob("*.ebd"))), None)
    if f is None:
        return None
    words = [ln.strip() for ln in open(f, errors="replace") if len(ln.strip()) == 32 and set(ln.strip()) <= {"0", "1"}]
    bits = sum(w.count("1") for w in words)
    frames = sum(1 for i in range(0, len(words), fw) if any("1" in w for w in words[i:i + fw]))
    return bits, frames, len(words) // fw


def rep_hooks(src, L):
    recs = []
    for d, rows, summ in pairs(src, ["*"]):
        if not (d / "ideas").exists():
            continue
        best = rows.get(summ.get("best") or "free", rows["free"])
        b0 = f(rows["free"]["bytes_compressed"])
        fl = floor_of(rows)
        rec = {"pair": d.name, "baseline_bytes": b0, "cafe_bytes": f(best["bytes_compressed"]),
               "cafe_colcr": f(best.get("all_colcr")), "base_colcr": f(rows["free"].get("all_colcr"))}
        for k in HOOKS:
            r = res(d / "ideas" / k)
            if not r["done"] and not (d / "ideas" / k / "FAILED").exists():
                continue
            ok_ = feasible(r, fl)
            rec[k + "_bytes"] = f(r.get("bytes_compressed")) if r["done"] else None
            rec[k + "_colcr"] = f(r.get("all_colcr"))
            rec[k + "_wns"] = f(r.get("wns"))
            rec[k + "_feasible"] = int(ok_)
            for x in ("idea_cleanup_cells", "idea_trim_cols", "idea_brampack_cols", "idea_bram_cols_used"):
                if x in r:
                    rec[k + "_" + x[5:]] = r[x]
            if k in ("ebd", "febd"):
                e = ebd_counts(d / "ideas" / k, 93 if "zu" in d.name or "au" in d.name or "ku" in d.name else 101)
                if e:
                    rec[k + "_ess_bits"], rec[k + "_ess_frames"], rec[k + "_frames"] = e
        recs.append(rec)
    if not recs:
        return []
    analysis.write_csv(RES / "hooks.csv", recs)
    L += ["## Ideas 1, 2, 4 — place hooks on the S28 pairs", "",
          "Change of the compressed size relative to the reference run (negative = smaller). "
          "Reference: cafe's floorplan for ctrl/cl*/tr*/bp; the default baseline for fcl*/fbp. "
          "Only timing-feasible runs (routed, WNS ≥ floor, WHS ≥ 0) are counted.", "",
          "| variant | pairs run | feasible | median change | mean change | runs smaller than reference |",
          "|---|---|---|---|---|---|"]
    for k in HOOKS:
        if k in ("ebd", "febd"):
            continue
        ref = "baseline_bytes" if k.startswith("f") else "cafe_bytes"
        v = [100 * (r[k + "_bytes"] / r[ref] - 1) for r in recs
             if r.get(k + "_feasible") and r.get(k + "_bytes") and r.get(ref)]
        n = sum(1 for r in recs if k + "_feasible" in r)
        nf = sum(1 for r in recs if r.get(k + "_feasible"))
        if not n:
            continue
        L.append("| %s | %d | %d | %s | %s | %d |" % (
            k, n, nf, "%+.2f%%" % st.median(v) if v else "-", "%+.2f%%" % st.mean(v) if v else "-",
            sum(x < 0 for x in v)))
    L.append("")
    ess = [r for r in recs if r.get("ebd_ess_frames") and r.get("febd_ess_frames")]
    if ess:
        fr = [100 * (r["ebd_ess_frames"] / r["febd_ess_frames"] - 1) for r in ess]
        bi = [100 * (r["ebd_ess_bits"] / r["febd_ess_bits"] - 1) for r in ess]
        L += ["## Idea 23 — essential bits (SEU-sensitive bits, Vivado .ebd) with cafe's floorplan vs baseline", "",
              "| measure | pairs | median change | mean change | pairs with fewer |", "|---|---|---|---|---|",
              "| essential frames (frames holding at least one essential bit) | %d | %+.1f%% | %+.1f%% | %d |" % (
                  len(ess), st.median(fr), st.mean(fr), sum(x < 0 for x in fr)),
              "| essential bits | %d | %+.1f%% | %+.1f%% | %d |" % (len(ess), st.median(bi), st.mean(bi), sum(x < 0 for x in bi)),
              "", "Fewer essential frames shorten frame-by-frame scrubbing (repair time); fewer essential bits lower "
              "the chance that an upset matters (Schmidt et al. 2017; Mousavi et al. 2023).", ""]
    return recs


def rep_reps(src, L):
    recs = []
    rnd = random.Random(7)
    out = []
    for d, rows, summ in pairs(src, ["*"]):
        if not (d / "reps").exists():
            continue
        fl = floor_of(rows)
        reps = {}
        for jd in sorted((d / "reps").iterdir()):
            cid, i = jd.name.rsplit("_", 1)
            r = res(jd)
            if analysis.ok(r):
                reps.setdefault(cid, []).append((f(r["bytes_compressed"]), feasible(r, fl)))
                recs.append({"pair": d.name, "cid": cid, "rep": i, "bytes": f(r["bytes_compressed"]),
                             "wns": f(r.get("wns")), "feasible": int(feasible(r, fl))})
        cands = {c: v for c, v in reps.items() if c != "free" and v and all(x[1] for x in v)}
        if len(cands) < 2:
            continue
        mean = {c: st.mean(x[0] for x in v) for c, v in cands.items()}
        true = min(mean, key=mean.get)
        n = min(len(v) for v in cands.values())
        # (a) cafe today: one run per candidate, keep the smallest
        one = []
        sh = []
        for _ in range(200):
            pickc = min(cands, key=lambda c: rnd.choice(cands[c])[0])
            one.append(100 * (mean[pickc] / mean[true] - 1))
            # (b) successive halving with the same first round, then 2nd/3rd replicates only for the better half
            alive = list(cands)
            used = 0
            seen = {c: [] for c in cands}
            order = {c: rnd.sample(cands[c], len(cands[c])) for c in cands}
            for rr in range(n):
                for c in alive:
                    seen[c].append(order[c][rr][0])
                    used += 1
                alive = sorted(alive, key=lambda c: st.mean(seen[c]))[:max(1, math.ceil(len(alive) / 2))]
            sh.append((100 * (mean[alive[0]] / mean[true] - 1), used))
        out.append({"pair": d.name, "candidates": len(cands), "replicates": n,
                    "single_run_regret_pct": round(st.mean(one), 3),
                    "halving_regret_pct": round(st.mean(x[0] for x in sh), 3),
                    "halving_runs": round(st.mean(x[1] for x in sh), 1),
                    "all_replicates_runs": n * len(cands)})
    if not recs:
        return []
    analysis.write_csv(RES / "reps.csv", recs)
    analysis.write_csv(RES / "reps_summary.csv", out)
    L += ["## Idea 14 — replicates of every floorplan (successive halving)", "",
          "Regret = size of the chosen floorplan's mean over its replicates relative to the floorplan with "
          "the smallest mean (%). 200 random orders of the measured replicates.", "",
          "| pair | floorplans | replicates | one run each: regret | halving: regret | halving: runs | all replicates: runs |",
          "|---|---|---|---|---|---|---|"]
    for o in out:
        L.append("| %s | %d | %d | %.2f%% | %.2f%% | %.1f | %d |" % (
            o["pair"], o["candidates"], o["replicates"], o["single_run_regret_pct"], o["halving_regret_pct"],
            o["halving_runs"], o["all_replicates_runs"]))
    L.append("")
    return out


def rep_k18(src, L):
    out = []
    for d, rows, summ in pairs(src, ["*"]):
        fl = floor_of(rows)
        cand = [r for c, r in rows.items() if not c.startswith("free")]
        feas = [r for r in cand if feasible(r, fl)]
        if len(cand) < 12 or not feas:
            continue
        b0 = f(rows["free"]["bytes_compressed"])
        sav = lambda r: 100 * (1 - f(r["bytes_compressed"]) / b0) if feasible(r, fl) else 0.0
        best = max(sav(r) for r in cand)
        cheap = sorted(cand, key=lambda r: (f(r["est_cost"]), r["cid"]))
        fixed6 = max(sav(r) for r in cheap[:6])
        rnd = random.Random(3)
        rand6 = st.mean(max(sav(r) for r in rnd.sample(cand, 6)) for _ in range(500))

        # sequential: start with the 2 cheapest estimates; then a k-NN surrogate on
        # (fill, rows, x centre, y centre, est_cost) picks the next candidate
        def feat(r):
            return [f(r["fill_target"]), f(r["rows"]), (f(r["x0"]) + f(r["x1"])) / 2, (f(r["y0"]) + f(r["y1"])) / 2,
                    f(r["est_cost"])]
        X = {r["cid"]: feat(r) for r in cand}
        sc = [max(abs(X[c][i]) for c in X) or 1 for i in range(5)]
        dist = lambda p, q: math.sqrt(sum(((X[p][i] - X[q][i]) / sc[i]) ** 2 for i in range(5)))
        tried = [cheap[0]["cid"], cheap[1]["cid"]]
        val = {r["cid"]: sav(r) for r in cand}
        while len(tried) < 6:
            rest = [c for c in X if c not in tried]
            def pred(c):
                nn = sorted(tried, key=lambda t: dist(c, t))[:2]
                w = [1 / (dist(c, t) + 1e-6) for t in nn]
                return sum(wi * val[t] for wi, t in zip(w, nn)) / sum(w) + 0.5 * min(dist(c, t) for t in tried)
            tried.append(max(rest, key=pred))
        seq6 = max(val[c] for c in tried)
        out.append({"pair": d.name, "floorplans": len(cand), "best_of_all_pct": round(best, 2),
                    "fixed6_pct": round(fixed6, 2), "sequential6_pct": round(seq6, 2), "random6_pct": round(rand6, 2)})
    if not out:
        return []
    analysis.write_csv(RES / "k18.csv", out)
    L += ["## Idea 6 — sequential choice of 6 floorplans out of 18 implemented", "",
          "| pair | floorplans | best of all (%) | cafe fixed 6 (%) | sequential 6 (%) | random 6 (%) |", "|---|---|---|---|---|---|"]
    for o in out:
        L.append("| %s | %d | %.2f | %.2f | %.2f | %.2f |" % (o["pair"], o["floorplans"], o["best_of_all_pct"],
                                                         o["fixed6_pct"], o["sequential6_pct"], o["random6_pct"]))
    L.append("")
    return out


def rep_app(src, L):
    out = []
    for d, rows, summ in pairs(src, ["*"]):
        s2 = d / "app" / "cafe" / "summary.json"
        if not (d / "app").exists():
            continue
        cli = rows.get(summ.get("best") or "free", {})
        app = {}
        if s2.exists():
            sj = json.loads(s2.read_text())
            app = {r["cid"]: r for r in csv.DictReader(open(d / "app" / "cafe" / "results.csv"))}.get(sj.get("best") or "free", {})
        out.append({"pair": d.name, "cli_best": summ.get("best"), "cli_bytes": f(cli.get("bytes_compressed")),
                    "app_best": app.get("cid"), "app_bytes": f(app.get("bytes_compressed")),
                    "same": int(bool(app) and app.get("cid") == summ.get("best")
                                and f(app.get("bytes_compressed")) == f(cli.get("bytes_compressed")))})
    if not out:
        return []
    analysis.write_csv(RES / "app.csv", out)
    L += ["## Idea 18 — cafe from inside Vivado (cafe::optimize) vs command line", "",
          "| pair | CLI choice | CLI bytes | Vivado-app choice | app bytes | identical |", "|---|---|---|---|---|---|"]
    for o in out:
        L.append("| %s | %s | %s | %s | %s | %s |" % (o["pair"], o["cli_best"], o["cli_bytes"], o["app_best"],
                                                     o["app_bytes"], "yes" if o["same"] else "no"))
    L.append("")
    return out


def cmd_report(a):
    RES.mkdir(parents=True, exist_ok=True)
    L = ["# S32 — Vivado studies of ideas 1, 2, 4, 6, 14, 18", "",
         "> `python3 cafe/eval/ideas.py report`; jobs measured by cafe_impl.tcl (wrapped by ideas_impl.tcl).", ""]
    rep_hooks(a.src, L)
    rep_reps(a.src, L)
    rep_k18(a.k18_set, L)
    rep_app(a.src, L)
    (RES / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["hooks", "reps", "app", "report"])
    p.add_argument("-j", "--jobs", type=int, default=6)
    p.add_argument("-n", type=int, default=3, help="replicates per floorplan (reps)")
    p.add_argument("--only", nargs="+", default=["*"])
    p.add_argument("--src", default="eval2", help="result set the pairs come from (default eval2 = campaign 2, current code)")
    p.add_argument("--k18-set", default="k18", help="result set of `evaluate.py --set k18 run -k 18` (idea 6)")
    p.add_argument("--vivado")
    a = p.parse_args()
    {"hooks": cmd_hooks, "reps": cmd_reps, "app": cmd_app, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
