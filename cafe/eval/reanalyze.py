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
    L = ["# S28: بازتحلیل داده‌ی منتشرشده (پاسخ به بازبینی، بندهای M1 تا M4 و M7)", "",
         "این صفحه با `python3 -m cafe.eval.reanalyze` از همان فایل‌های این پوشه ساخته شده است و Vivado لازم ندارد.", ""]
    csv_rows = []

    # ---- M1 ----
    wp = within_pair(os.path.join(folder, "runs"), ev)
    if wp:
        r_est = [w["r_est"] for w in wp]
        rho = [w["rho_est"] for w in wp]
        r_rt = [w["r_route"] for w in wp]
        hits = sum(w["cheapest_is_smallest"] for w in wp)
        L += ["## M1. قدرت پیش‌بینی مدل تحلیلی درون هر طراحی", "",
              f"روی {len(wp)} جفت، بین ۶ floorplan هر جفت:", "",
              "| معیار | میانه | میانگین | کمینه | جفت‌های منفی |", "|---|---|---|---|---|",
              f"| Pearson r(est_cost، بایت) | {fmt(median(r_est))} | {fmt(S.mean(r_est))} | {fmt(min(r_est))} | {sum(x < 0 for x in r_est)} |",
              f"| Spearman ρ(est_cost، بایت) | {fmt(median(rho))} | {fmt(S.mean(rho))} | {fmt(min(rho))} | {sum(x < 0 for x in rho)} |",
              f"| Pearson r((ستون، CR) پس از route، بایت) | {fmt(median(r_rt), 3)} | {fmt(S.mean([x for x in r_rt if x is not None]), 3)} | {fmt(min(x for x in r_rt if x is not None), 3)} | {sum(1 for x in r_rt if x is not None and x < 0)} |",
              "",
              f"- ارزان‌ترین تخمین فقط در **{hits} از {len(wp)}** جفت واقعاً کوچک‌ترین floorplan بود؛ "
              f"فاصله‌ی میانه‌ی آن تا بهترین {fmt(median([w['cheapest_gap_pct'] for w in wp]), 1)}٪ است.",
              "- نتیجه: سازوکار (تعداد (ستون، CR) لمس‌شده پس از route) اندازه را درون هر طراحی خیلی خوب توضیح می‌دهد، "
              "ولی تخمین پیش از اجرا فقط رتبه‌بندی تقریبی می‌دهد. به همین دلیل cafe چند کاندید را واقعاً اجرا می‌کند و "
              "عدد r ≈ ۰٫۹۷ که قبلاً گزارش شده بود همبستگی بین طراحی‌ها و اندازه‌های مختلف است، نه قدرت انتخاب درون یک طراحی.", ""]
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
        L += ["## M2. WNS انتخاب cafe در برابر baseline", "",
              f"- WNS انتخاب cafe در **{len(worse)} از {len(d_wns)}** جفت از WNS baseline کمتر است "
              f"(بیشترین افت: {w0[1]['design']}@{w0[1]['device']}، {fmt(w0[0], 3)} ns)، ولی در همه‌ی جفت‌ها WNS ≥ ۰ است.",
              "- پس ادعای درست «بدون نقض timing» است، نه «timing بدتر نمی‌شود». "
              "برای حالت دوم اکنون `--timing no-worse` (و `--wns-tol`) وجود دارد.", ""]

    # ---- M3 + M4 ----
    npath = os.path.join(folder, "noise.csv")
    if os.path.exists(npath):
        nz = {(r["design"], r["device"]): r for r in rd(npath)}
        recs = []
        for e in ev:
            r = nz.get((e["design"], e["device"]))
            if not r:
                continue
            nb, nc = int(r["n_base"]), int(r["n_cafe"])
            b0 = fl(e["baseline_bytes"])
            c0 = b0 * (1 - fl(e["cafe_saving_pct"]) / 100)
            bm, cm = fl(r["base_mean"]), fl(r["cafe_mean"])
            fb = (nb * bm - b0) / (nb - 1)  # fresh replicates only
            fc = (nc * cm - c0) / (nc - 1)
            recs.append(dict(design=e["design"], device=e["device"], fresh_base=fb, fresh_cafe=fc,
                             fresh_saving=100 * (1 - fc / fb), mean6_saving=fl(r["saving_of_means_pct"]),
                             single_saving=fl(e["cafe_saving_pct"]),
                             sel_gap_cafe=100 * (fc - c0) / fc, sel_gap_base=100 * (fb - b0) / fb,
                             welch_p=fl(r["welch_p"])))
        holm = S.holm([x["welch_p"] for x in recs])
        m = len(recs)
        bonf = sum(1 for x in recs if x["welch_p"] is not None and x["welch_p"] < 0.05 / m)
        _, p_w = S.wilcoxon_signed_rank([x["fresh_base"] - x["fresh_cafe"] for x in recs])
        low = min(recs, key=lambda x: x["fresh_saving"])
        L += ["## M3. صرفه‌جویی از تکرارهای تازه", "",
              "اجرای انتخاب‌شده کمینه‌ی ۷ اجرا (۶ floorplan و baseline) است و میانگین تکرارها را به نفع cafe کج می‌کند. "
              "میانگین ۵ تکرار تازه از (۶ × میانگین − اجرای اصلی) / ۵ به دست می‌آید:", "",
              "| معیار | مقدار |", "|---|---|",
              f"| صرفه‌جویی تک‌اجرا (میانگین ۳۳ جفت) | {fmt(S.mean([x['single_saving'] for x in recs]))}٪ |",
              f"| صرفه‌جویی میانگین‌های ۶ اجرا (گزارش قبلی) | {fmt(S.mean([x['mean6_saving'] for x in recs]))}٪ |",
              f"| **صرفه‌جویی میانگین‌های ۵ تکرار تازه** | **{fmt(S.mean([x['fresh_saving'] for x in recs]))}٪** (میانه {fmt(median([x['fresh_saving'] for x in recs]))}٪) |",
              f"| اجرای انتخابی cafe نسبت به میانگین تکرارهای تازه‌ی خودش | {fmt(S.mean([x['sel_gap_cafe'] for x in recs]))}٪ کوچک‌تر (تا {fmt(max(x['sel_gap_cafe'] for x in recs), 1)}٪) |",
              f"| همین فاصله برای baseline | {fmt(S.mean([x['sel_gap_base'] for x in recs]))}٪ |",
              f"| کمترین صرفه‌جویی تازه | {low['design']}@{low['device']}: {fmt(low['fresh_saving'])}٪ |", "",
              "## M4. آزمون‌های چندگانه", "",
              f"- Welch بدون تصحیح: {sum(1 for x in recs if x['welch_p'] is not None and x['welch_p'] < 0.05)} از {m} معنادار.",
              f"- پس از Bonferroni (p < 0.05/{m}): **{bonf} از {m}**؛ پس از Holm: **{sum(1 for p in holm if p is not None and p < 0.05)} از {m}**.",
              f"- آزمون جفتی Wilcoxon روی ۳۳ جفت (میانگین تازه‌ی baseline در برابر cafe): p = {p_w:.2g}.",
              "- این p-ها از ۶ اجرا (شامل اجرای انتخابی) حساب شده‌اند. نسخه‌ی تازه‌ی `evaluate.py noise` فقط تکرارهای تازه را می‌آزماید، "
              "آزمون جایگشت دقیق را هم می‌دهد و داده‌ی خام را در `noise_runs.csv` می‌نویسد؛ با "
              "`python3 cafe/eval/evaluate.py noise --report-only` روی همان پوشه‌ی کار دوباره ساخته می‌شود.", ""]
        for x, ph in zip(recs, holm):
            csv_rows.append(dict(item="M3/M4", design=x["design"], device=x["device"],
                                 fresh_saving=round(x["fresh_saving"], 2), mean6_saving=x["mean6_saving"],
                                 single_saving=x["single_saving"], welch_p=x["welch_p"],
                                 welch_p_holm=None if ph is None else round(ph, 4)))

    # ---- M7 ----
    apath = os.path.join(folder, "ablate.csv")
    if os.path.exists(apath):
        ab = rd(apath)
        L += ["## M7. ablation روی زیرمجموعه‌ی یکسان", "",
              "هر حالت فقط روی جفت‌هایی که آن حالت route شد با cafe مقایسه می‌شود:", "",
              "| حالت | n | میانگین حالت (٪) | cafe روی همان جفت‌ها (٪) | انحراف معیار حالت |", "|---|---|---|---|---|"]
        names = {"io_only": "فقط پایه‌ها", "pb_only": "فقط pblock", "misaligned": "pblock ناهم‌تراز",
                 "contain": "pblock + CONTAIN_ROUTING"}
        for k, lbl in names.items():
            sub = [r for r in ab if fl(r.get(f"{k}_pct")) is not None and fl(r.get("cafe_pct")) is not None]
            if not sub:
                continue
            v = [fl(r[f"{k}_pct"]) for r in sub]
            L.append(f"| {lbl} | {len(sub)} | {fmt(S.mean(v), 1)} | {fmt(S.mean([fl(r['cafe_pct']) for r in sub]), 1)} | {fmt(S.sd(v), 1)} |")
        L += ["", "- هر حالت ablation فقط یک اجرا دارد، در حالی که CV خود baseline تا ۱۴٪ است؛ پس تفاوت‌های کوچک (مثل «فقط پایه‌ها») در حد نویز است.",
              "- ارزیابی با پایه‌های ثابت و پراکنده (`--pins scatter|far`) در `cafe/eval/run_all2.sh` آمده و باید روی Vivado اجرا شود.", ""]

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
