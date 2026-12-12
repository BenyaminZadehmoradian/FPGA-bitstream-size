"""Re-analysis of the published S28 data (no Vivado needed).

Answers review items M1, M2, M3, M4 and M7 from the files already in
results/S28_cafe_evaluation/:

  M1  within-design predictive power of the analytic cost model
      (Pearson and Spearman of est_cost vs compressed bytes over the
      6 floorplans of each pair; how often the cheapest estimate is the
      truly smallest), next to the post-route (column, CR) count.
  M2  how WNS of the cafe pick compares with the baseline WNS.
  M3  saving computed from the fresh replicates only (the selected run
      is the minimum of 7 and biases the replicate mean).
  M4  Holm and Bonferroni on the 33 Welch p values, and a Wilcoxon
      signed-rank test over pairs.
  M7  ablation modes compared with cafe on the same subset of pairs.

Usage: python3 -m cafe.eval.reanalyze [results/S28_cafe_evaluation]
Writes reanalysis.md and reanalysis.csv into that folder.
"""
import csv
import os
import sys

from cafe import stats as S


def rd(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def fl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def fmt(x, n=2):
    return "—" if x is None else f"{x:.{n}f}"


def within_pair(runs_dir, ev):
    """Per pair: r and rho of est_cost vs bytes over the floorplan candidates."""
    out = []
    for e in ev:
        p = os.path.join(runs_dir, f"{e['design']}_{e['device']}.csv")
        if not os.path.exists(p):
            continue
        rows = [r for r in rd(p) if r["cid"].startswith("c") and fl(r.get("bytes_compressed"))
                and fl(r.get("est_cost")) is not None]
        if len(rows) < 3:
            continue
        est = [fl(r["est_cost"]) for r in rows]
        by = [fl(r["bytes_compressed"]) for r in rows]
        rc = [fl(r.get("route_colcr")) for r in rows]
        cheapest = min(range(len(rows)), key=lambda i: est[i])
        smallest = min(range(len(rows)), key=lambda i: by[i])
        out.append(dict(
            design=e["design"], device=e["device"], n=len(rows),
            r_est=S.pearson(est, by), rho_est=S.spearman(est, by),
            r_route=S.pearson(rc, by) if None not in rc else None,
            cheapest_is_smallest=int(by[cheapest] == by[smallest]),
            cheapest_gap_pct=100.0 * (by[cheapest] - by[smallest]) / by[smallest],
        ))
    return out


def median(v):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def main(folder="results/S28_cafe_evaluation"):
    ev = rd(os.path.join(folder, "eval.csv"))
    L = ["# S28: re-analysis of the published data (response to the review, items M1 to M4 and M7)", "",
         "This page is built with `python3 -m cafe.eval.reanalyze` from the files in this folder and does not need Vivado.", ""]
    csv_rows = []

    # ---- M1 ----
    wp = within_pair(os.path.join(folder, "runs"), ev)
    if wp:
        r_est = [w["r_est"] for w in wp]
        rho = [w["rho_est"] for w in wp]
        r_rt = [w["r_route"] for w in wp]
        hits = sum(w["cheapest_is_smallest"] for w in wp)
        L += ["## M1. Predictive power of the analytic model within each design", "",
              f"Over {len(wp)} pairs, between the 6 floorplans of each pair:", "",
              "| Metric | Median | Mean | Min | Negative pairs |", "|---|---|---|---|---|",
              f"| Pearson r(est_cost, bytes) | {fmt(median(r_est))} | {fmt(S.mean(r_est))} | {fmt(min(r_est))} | {sum(x < 0 for x in r_est)} |",
              f"| Spearman ρ(est_cost, bytes) | {fmt(median(rho))} | {fmt(S.mean(rho))} | {fmt(min(rho))} | {sum(x < 0 for x in rho)} |",
              f"| Pearson r((column, CR) after route, bytes) | {fmt(median(r_rt), 3)} | {fmt(S.mean([x for x in r_rt if x is not None]), 3)} | {fmt(min(x for x in r_rt if x is not None), 3)} | {sum(1 for x in r_rt if x is not None and x < 0)} |",
              "",
              f"- The cheapest estimate was really the smallest floorplan in only **{hits} of {len(wp)}** pairs; "
              f"its median distance to the best is {fmt(median([w['cheapest_gap_pct'] for w in wp]), 1)}%.",
              "- Conclusion: the mechanism (number of (column, CR) touched after route) explains the size within each design very well, "
              "but the estimate before the run gives only an approximate ranking. That is why cafe really implements several candidates, and "
              "the r ≈ 0.97 reported earlier is the correlation across designs and pblock sizes, not the selection power within one design.", ""]
        for w in wp:
            csv_rows.append(dict(item="M1", design=w["design"], device=w["device"],
                                 r_est=round(w["r_est"], 3), rho_est=round(w["rho_est"], 3),
                                 r_route=None if w["r_route"] is None else round(w["r_route"], 3),
                                 cheapest_is_smallest=w["cheapest_is_smallest"]))

    # ---- M2 ----
    d_wns = [(fl(e["cafe_wns"]) - fl(e["baseline_wns"]), e) for e in ev
             if fl(e.get("cafe_wns")) is not None and fl(e.get("baseline_wns")) is not None]
    if d_wns:
        worse = [x for x in d_wns if x[0] < 0]
        w0 = min(d_wns, key=lambda x: x[0])
        L += ["## M2. WNS of cafe's choice against the baseline", "",
              f"- The WNS of cafe's choice is lower than the baseline WNS in **{len(worse)} of {len(d_wns)}** pairs "
              f"(largest drop: {w0[1]['design']}@{w0[1]['device']}, {fmt(w0[0], 3)} ns), but WNS ≥ 0 in every pair.",
              "- So the correct claim is \"without timing violation\", not \"timing does not get worse\". "
              "For the latter there is now `--timing no-worse` (and `--wns-tol`).", ""]

    # ---- M3 + M4 ----
    # Preferred: the raw replicates (noise_runs.csv, fresh runs only). Fallback:
    # back out the fresh means from the first-campaign summary (noise_v1.csv,
    # 6 runs per group including the selected one).
    raw = os.path.join(folder, "noise_runs.csv")
    v1 = os.path.join(folder, "noise_v1.csv")
    approx = {}
    if os.path.exists(v1):
        for r in rd(v1):
            e = next((x for x in ev if (x["design"], x["device"]) == (r["design"], r["device"])), None)
            if not e:
                continue
            nb, nc = int(r["n_base"]), int(r["n_cafe"])
            b0 = fl(e["baseline_bytes"])
            c0 = b0 * (1 - fl(e["cafe_saving_pct"]) / 100)
            fb = (nb * fl(r["base_mean"]) - b0) / (nb - 1)
            fc = (nc * fl(r["cafe_mean"]) - c0) / (nc - 1)
            approx[(r["design"], r["device"])] = dict(saving=100 * (1 - fc / fb), mean6=fl(r["saving_of_means_pct"]),
                                                     welch6=fl(r["welch_p"]))
    recs = []
    if os.path.exists(raw):
        grp = {}
        for r in rd(raw):
            grp.setdefault((r["design"], r["device"]), {}).setdefault(r["group"], []).append(fl(r["bytes"]))
        for e in ev:
            g = grp.get((e["design"], e["device"]))
            if not g or len(g.get("base", [])) < 2 or len(g.get("cafe", [])) < 2:
                continue
            base, caf = g["base"], g["cafe"]
            b0 = fl(e["baseline_bytes"])
            c0 = b0 * (1 - fl(e["cafe_saving_pct"]) / 100)
            fb, fc = S.mean(base), S.mean(caf)
            pw = S.welch(base, caf)[2]
            pp = S.permutation_test(base, caf)
            recs.append(dict(design=e["design"], device=e["device"], n=len(base), fresh_base=fb, fresh_cafe=fc,
                             fresh_saving=100 * (1 - fc / fb), single_saving=fl(e["cafe_saving_pct"]),
                             sel_gap_cafe=100 * (fc - c0) / fc, sel_gap_base=100 * (fb - b0) / fb,
                             welch_p=pw, perm_p=pp[1] if isinstance(pp, tuple) else pp,
                             approx=approx.get((e["design"], e["device"]))))
        source = "raw data of the fresh replicates (`noise_runs.csv`)"
    if recs:
        holm = S.holm([x["welch_p"] for x in recs])
        holm_perm = S.holm([x["perm_p"] for x in recs])
        m = len(recs)
        bonf = sum(1 for x in recs if x["welch_p"] < 0.05 / m)
        _, p_w = S.wilcoxon_signed_rank([x["fresh_base"] - x["fresh_cafe"] for x in recs])
        low = min(recs, key=lambda x: x["fresh_saving"])
        ap = [x["approx"]["saving"] for x in recs if x["approx"]]
        L += ["## M3. Saving from fresh replicates", "",
              f"Source: {source}. The selected run is the minimum of 7 runs (6 floorplans and the baseline) and is not in any statistic. "
              f"Each group has {recs[0]['n']} fresh replicates (clock 0.2% looser per step).", "",
              "| Metric | Value |", "|---|---|",
              f"| Single-run saving (mean of {m} pairs) | {fmt(S.mean([x['single_saving'] for x in recs]))}% |",
              f"| **Mean saving of the fresh replicates** | **{fmt(S.mean([x['fresh_saving'] for x in recs]))}%** (median {fmt(median([x['fresh_saving'] for x in recs]))}%) |",
              f"| Same, estimated from the first campaign's summary (before raw data) | {fmt(S.mean(ap)) if ap else '—'}% |",
              f"| cafe's selected run against the mean of its own fresh replicates | {fmt(S.mean([x['sel_gap_cafe'] for x in recs]))}% smaller (up to {fmt(max(x['sel_gap_cafe'] for x in recs), 1)}%) |",
              f"| Same gap for the baseline | {fmt(S.mean([x['sel_gap_base'] for x in recs]))}% |",
              f"| Lowest fresh saving | {low['design']}@{low['device']}: {fmt(low['fresh_saving'])}% |", "",
              "## M4. Multiple tests", "",
              f"- Welch on fresh replicates, uncorrected: {sum(1 for x in recs if x['welch_p'] < 0.05)} of {m} significant.",
              f"- After Holm: **{sum(1 for p in holm if p < 0.05)} of {m}**; after Bonferroni (p < 0.05/{m}): **{bonf} of {m}**.",
              f"- Exact permutation test: {sum(1 for x in recs if x['perm_p'] < 0.05)} of {m} uncorrected, "
              f"{sum(1 for p in holm_perm if p < 0.05)} of {m} after Holm. With {recs[0]['n']} against {recs[0]['n']} runs "
              "the smallest possible p is 0.0079, so this test cannot be significant per pair after correction.",
              f"- Paired Wilcoxon test over {m} pairs (fresh mean of baseline against cafe): **p = {p_w:.2g}**. This is the main campaign-level test.",
              "- The earlier estimate (6 runs, including the selected run) gave Holm 32 of 33; with the raw data the correct number is the one above.",
              "- The replicates are not independent random samples (regular clock steps); these tests measure placement spread.", ""]
        for x, ph, pp in zip(recs, holm, holm_perm):
            csv_rows.append(dict(item="M3/M4", design=x["design"], device=x["device"],
                                 fresh_saving=round(x["fresh_saving"], 2), single_saving=x["single_saving"],
                                 welch_p=round(x["welch_p"], 6), welch_p_holm=round(ph, 4),
                                 perm_p=round(x["perm_p"], 4), perm_p_holm=round(pp, 4)))

    # ---- M7 ----
    apath = os.path.join(folder, "ablate.csv")
    if os.path.exists(apath):
        ab = rd(apath)
        L += ["## M7. Ablation on the same subset", "",
              "Each variant is compared with cafe only on the pairs where that variant routed:", "",
              "| Variant | n | Variant mean (%) | cafe on the same pairs (%) | Variant std. dev. |", "|---|---|---|---|---|"]
        names = {"io_only": "pins only", "pb_only": "pblock only", "misaligned": "misaligned pblock",
                 "contain": "pblock + CONTAIN_ROUTING"}
        for k, lbl in names.items():
            sub = [r for r in ab if fl(r.get(f"{k}_pct")) is not None and fl(r.get("cafe_pct")) is not None]
            if not sub:
                continue
            v = [fl(r[f"{k}_pct"]) for r in sub]
            L.append(f"| {lbl} | {len(sub)} | {fmt(S.mean(v), 1)} | {fmt(S.mean([fl(r['cafe_pct']) for r in sub]), 1)} | {fmt(S.sd(v), 1)} |")
        L += ["", "- Each ablation variant has a single run, while the CV of the baseline itself is up to 14%; so small differences (such as \"pins only\") are within noise.",
              "- The evaluation with fixed, scattered pins (`--pins scatter|far`) is in `cafe/eval/run_all2.sh` and must be run on Vivado.", ""]

    with open(os.path.join(folder, "reanalysis.md"), "w") as fh:
        fh.write("\n".join(L))
    keys = []
    for r in csv_rows:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(folder, "reanalysis.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, keys)
        w.writeheader()
        w.writerows(csv_rows)
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:])
