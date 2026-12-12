"""S31 (offline, no Vivado): ideas 5, 7, 8, 14 and 15 measured on the S28 runs.

Data: results/S28_cafe_evaluation/{runs,tight/runs}/*.csv (726 Vivado implementations:
66 (design, device, clock) sets, each with the default baseline, 4 other place
directives and 6 cafe floorplans) and noise_runs.csv (330 replicates).
Every number below is computed from those measured rows; models are evaluated
with leave-one-design-out (a design never appears in training and test at once).

    python3 -I experiments/analysis/ideas_offline.py [out_dir]
"""
import csv
import glob
import itertools
import math
import os
import random
import statistics as S
import sys
from pathlib import Path

import numpy as np
from scipy import stats
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[2]
S28 = ROOT / "results" / "S28_cafe_evaluation"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results" / "S31_ideas_offline"


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------ data
def load_sets():
    sets = []
    for tag, d in (("main", S28 / "runs"), ("tight", S28 / "tight" / "runs")):
        for f in sorted(glob.glob(str(d / "*.csv"))):
            design, dev = Path(f).stem.rsplit("_", 1)
            rows = list(csv.DictReader(open(f)))
            base = next(r for r in rows if r["cid"] == "free")
            b0 = fnum(base["bytes_compressed"])
            for r in rows:
                r["rel"] = fnum(r["bytes_compressed"]) / b0
                r["ok"] = r["done"] == "True" and r["feasible"] == "True"
            sets.append(dict(tag=tag, design=design, device=dev, rows=rows, base=base, b0=b0))
    return sets


FEATS = ["fill_target", "fill", "rows", "width", "height", "slices", "est_colcr", "io_penalty",
         "est_cost", "n_crs", "pb_cells", "io_pinned", "cells_per_slice", "est_colcr_rel"]


def features(r, s, with_base=False):
    x0, x1, y0, y1 = (fnum(r[k]) for k in ("x0", "x1", "y0", "y1"))
    v = dict(fill_target=fnum(r["fill_target"]), fill=fnum(r["fill"]), rows=fnum(r["rows"]),
             width=x1 - x0 + 1, height=y1 - y0 + 1, slices=fnum(r["slices"]), est_colcr=fnum(r["est_colcr"]),
             io_penalty=fnum(r["io_penalty"]) or 0.0, est_cost=fnum(r["est_cost"]),
             n_crs=len(r["crs"].split()), pb_cells=fnum(r["pb_cells"]), io_pinned=fnum(r["io_pinned"]) or 0.0)
    v["cells_per_slice"] = v["pb_cells"] / v["slices"]
    cands = [c for c in s["rows"] if not c["cid"].startswith("free")]
    v["est_colcr_rel"] = v["est_colcr"] / min(fnum(c["est_colcr"]) for c in cands)
    out = [v[k] for k in FEATS]
    if with_base:
        b = s["base"]
        out += [fnum(b["all_colcr"]), v["est_colcr"] / fnum(b["all_colcr"]), fnum(b["wns"]), fnum(b["power_w"])]
    return out


def cand_rows(s):
    return [r for r in s["rows"] if not r["cid"].startswith("free")]


# ------------------------------------------------------------------ idea 5 / 15: ranking floorplans before Vivado
def rank_eval(sets, pick):
    """pick(s) -> chosen candidate row. Returns top-1 hits and regret vs the best feasible floorplan."""
    hits, regret, n = 0, [], 0
    for s in sets:
        feas = [r for r in cand_rows(s) if r["ok"]]
        if not feas:
            continue
        best = min(feas, key=lambda r: r["rel"])
        c = pick(s)
        n += 1
        if c is best:
            hits += 1
        # an infeasible pick costs the whole cafe gain (the flow would have to build another one)
        regret.append(100 * ((c["rel"] if c["ok"] else 1.0) - best["rel"]))
    return dict(n=n, top1=hits, mean_regret_pp=round(S.mean(regret), 2), median_regret_pp=round(S.median(regret), 2),
                max_regret_pp=round(max(regret), 2))


def lodo_models(sets, with_base, train_filter=None, test_filter=None, extra_train=None, seed=0):
    """leave-one-design-out gradient boosting on rel size; returns {id(set): predictions}"""
    preds = {}
    designs = sorted({s["design"] for s in sets})
    for d in designs:
        tr = [s for s in sets if s["design"] != d and (train_filter is None or train_filter(s))]
        if extra_train:
            tr += [s for s in extra_train(d) if s not in tr]
        te = [s for s in sets if s["design"] == d and (test_filter is None or test_filter(s))]
        if not te or not tr:
            continue
        X = [features(r, s, with_base) for s in tr for r in cand_rows(s) if r["done"] == "True"]
        y = [r["rel"] for s in tr for r in cand_rows(s) if r["done"] == "True"]
        m = GradientBoostingRegressor(n_estimators=200, max_depth=2, learning_rate=0.05, subsample=0.8,
                                      random_state=seed).fit(X, y)
        for s in te:
            preds[id(s)] = dict(zip([r["cid"] for r in cand_rows(s)], m.predict([features(r, s, with_base) for r in cand_rows(s)])))
    return preds


def spearman_within(sets, score):
    rs = []
    for s in sets:
        c = [r for r in cand_rows(s) if r["done"] == "True"]
        if len(c) < 3:
            continue
        rho = stats.spearmanr([score(s, r) for r in c], [r["rel"] for r in c]).statistic
        if not math.isnan(rho):
            rs.append(rho)
    return round(S.median(rs), 3), len(rs)


def idea5(sets, L):
    L += ["## Idea 5 — predicting the floorplan's size before Vivado", "",
          "Choice of one floorplan per set without building any; regret = saving of the best feasible "
          "floorplan minus saving of the chosen one (percentage points of the baseline size); a chosen "
          "floorplan that later fails timing counts as losing the whole gain.", "",
          "| selector | sets | top-1 correct | mean regret (pp) | median | max | within-set Spearman (median) |",
          "|---|---|---|---|---|---|---|"]
    rnd = random.Random(1)
    res = {}
    res["random (mean of 200 draws)"] = None
    tops, regs = [], []
    for k in range(200):
        e = rank_eval(sets, lambda s: rnd.choice(cand_rows(s)))
        tops.append(e["top1"])
        regs.append(e["mean_regret_pp"])
    L.append("| random (mean of 200 draws) | %d | %.1f | %.2f | | | |" % (e["n"], S.mean(tops), S.mean(regs)))
    e = rank_eval(sets, lambda s: min(cand_rows(s), key=lambda r: (fnum(r["est_cost"]), r["cid"])))
    sp = spearman_within(sets, lambda s, r: fnum(r["est_cost"]))
    L.append("| cafe analytic cost (est_cost, today) | %d | %d | %.2f | %.2f | %.2f | %.3f (n=%d) |" % (
        e["n"], e["top1"], e["mean_regret_pp"], e["median_regret_pp"], e["max_regret_pp"], sp[0], sp[1]))
    res["est_cost"] = e
    for k in (2, 3):
        def pick_e(s, k=k):
            c = sorted(cand_rows(s), key=lambda r: (fnum(r["est_cost"]), r["cid"]))[:k]
            f = [r for r in c if r["ok"]]
            return min(f, key=lambda r: r["rel"]) if f else c[0]
        e = rank_eval(sets, pick_e)
        L.append("| cafe analytic cost, build top-%d of 6 | %d | %d | %.2f | %.2f | %.2f | |" % (
            k, e["n"], e["top1"], e["mean_regret_pp"], e["median_regret_pp"], e["max_regret_pp"]))
    for tag in ("main", "tight"):
        ss = [s for s in sets if s["tag"] == tag]
        e = rank_eval(ss, lambda s: min(cand_rows(s), key=lambda r: (fnum(r["est_cost"]), r["cid"])))
        L.append("| cafe analytic cost, %s campaign only | %d | %d | %.2f | %.2f | %.2f | |" % (
            tag, e["n"], e["top1"], e["mean_regret_pp"], e["median_regret_pp"], e["max_regret_pp"]))
    for wb, lab in ((False, "learned, pre-placement features only"), (True, "learned, + baseline run (cafe runs it anyway)")):
        P = lodo_models(sets, wb)
        e = rank_eval(sets, lambda s: min(cand_rows(s), key=lambda r: P[id(s)][r["cid"]]))
        sp = spearman_within(sets, lambda s, r: P[id(s)][r["cid"]])
        L.append("| %s | %d | %d | %.2f | %.2f | %.2f | %.3f (n=%d) |" % (
            lab, e["n"], e["top1"], e["mean_regret_pp"], e["median_regret_pp"], e["max_regret_pp"], sp[0], sp[1]))
        res[lab] = e
        # top-k: build the k best-predicted, keep the smallest feasible
        for k in (2, 3):
            def pick_k(s, k=k):
                c = sorted(cand_rows(s), key=lambda r: P[id(s)][r["cid"]])[:k]
                f = [r for r in c if r["ok"]]
                return min(f, key=lambda r: r["rel"]) if f else c[0]
            e = rank_eval(sets, pick_k)
            L.append("| %s, build top-%d of 6 | %d | %d | %.2f | %.2f | %.2f | |" % (
                lab, k, e["n"], e["top1"], e["mean_regret_pp"], e["median_regret_pp"], e["max_regret_pp"]))
    e = rank_eval(sets, lambda s: min([r for r in cand_rows(s) if r["ok"]] or cand_rows(s), key=lambda r: r["rel"]))
    L.append("| cafe today (build all 6, keep best feasible) | %d | %d | %.2f | | | |" % (e["n"], e["top1"], e["mean_regret_pp"]))
    L.append("")
    return res


# ------------------------------------------------------------------ idea 8: timing-risk classifier
def idea8(sets, L):
    designs = sorted({s["design"] for s in sets})
    y, p, lab = [], [], []
    for d in designs:
        tr = [s for s in sets if s["design"] != d]
        te = [s for s in sets if s["design"] == d]
        X = [features(r, s, True) for s in tr for r in cand_rows(s) if r["done"] == "True"]
        Y = [0 if r["ok"] else 1 for s in tr for r in cand_rows(s) if r["done"] == "True"]
        if sum(Y) == 0:
            continue
        m = GradientBoostingClassifier(n_estimators=200, max_depth=2, learning_rate=0.05, subsample=0.8,
                                       random_state=0).fit(X, Y)
        for s in te:
            for r in cand_rows(s):
                if r["done"] != "True":
                    continue
                y.append(0 if r["ok"] else 1)
                p.append(m.predict_proba([features(r, s, True)])[0][1])
                lab.append((s, r))
    n_bad = sum(y)
    auc = roc_auc_score(y, p)
    # threshold that skips the most floorplans while never skipping a set's winner
    winners = set()
    for s in sets:
        feas = [r for r in cand_rows(s) if r["ok"]]
        if feas:
            winners.add(id(min(feas, key=lambda r: r["rel"])))
    order = sorted(zip(p, y, lab), key=lambda t: -t[0])
    skipped = bad_skipped = 0
    for pr, yy, (s, r) in order:
        if id(r) in winners:
            break
        skipped += 1
        bad_skipped += yy
    L += ["## Idea 8 — predicting timing failure of a floorplan before building it", "",
          "Leave-one-design-out gradient boosting on the pre-placement features plus the baseline run "
          "(WNS, power, column x clock-region count). Label: floorplan rejected by cafe (unrouted or WNS/WHS below the floor).", "",
          "| measure | value |", "|---|---|",
          "| floorplans built | %d |" % len(y), "| rejected by timing | %d |" % n_bad,
          "| ROC AUC (leave-one-design-out) | %.3f |" % auc,
          "| floorplans that could be skipped without skipping any set's winner | %d of %d (%.1f%%) |" % (
              skipped, len(y), 100 * skipped / len(y)),
          "| of which really rejected by timing | %d of %d |" % (bad_skipped, n_bad), ""]
    return dict(auc=auc, n=len(y), bad=n_bad, skip=skipped, bad_skipped=bad_skipped)


# ------------------------------------------------------------------ idea 7: Pareto front
def dominated(a, b):
    """b dominates a (size smaller-or-equal, wns larger-or-equal, power smaller-or-equal, one strictly)"""
    ge = b[0] <= a[0] and b[1] >= a[1] and b[2] <= a[2]
    return ge and (b[0] < a[0] or b[1] > a[1] or b[2] < a[2])


def idea7(sets, L):
    rec = []
    for s in sets:
        pts = [r for r in s["rows"] if r["done"] == "True" and fnum(r["wns"]) is not None and int(fnum(r["route_errors"]) or 0) == 0]
        V = {r["cid"]: (r["rel"], fnum(r["wns"]), fnum(r["power_w"])) for r in pts}
        front = [c for c in V if not any(dominated(V[c], V[o]) for o in V if o != c)]
        base_wns = fnum(s["base"]["wns"])
        feas = [r for r in cand_rows(s) if r["ok"]]
        best = min(feas, key=lambda r: r["rel"]) if feas else None
        no_loss = [c for c in V if V[c][1] >= base_wns and V[c][0] < 1 and c != "free"]
        nl = min(no_loss, key=lambda c: V[c][0]) if no_loss else None
        rec.append(dict(set=s, front=len(front), n=len(V), best=best,
                        drop=best is not None and fnum(best["wns"]) < base_wns,
                        nl_saving=100 * (1 - V[nl][0]) if nl else None,
                        best_saving=100 * (1 - best["rel"]) if best else None))
    drops = [r for r in rec if r["drop"]]
    have = [r for r in drops if r["nl_saving"] is not None and r["nl_saving"] > 0]
    L += ["## Idea 7 — size, slack and power together (Pareto front of the runs cafe already makes)", "",
          "Objectives per set: compressed size (min), WNS (max), Vivado power estimate (min); all 11 runs of the set.", "",
          "| measure | main (10 % clock margin) | tight (0 % margin) |", "|---|---|---|"]
    for tag in ("main", "tight"):
        pass
    def m(tag, f):
        rr = [r for r in rec if r["set"]["tag"] == tag]
        return f(rr)
    rows = [
        ("sets", lambda rr: str(len(rr))),
        ("Pareto points per set (median of 11 runs)", lambda rr: "%g" % S.median([r["front"] for r in rr])),
        ("sets where cafe's pick has lower WNS than the baseline", lambda rr: str(sum(r["drop"] for r in rr))),
        ("... of which a run with WNS ≥ baseline and a smaller file exists",
         lambda rr: str(sum(1 for r in rr if r["drop"] and r["nl_saving"] and r["nl_saving"] > 0))),
        ("... its saving (median, %) vs cafe's pick (median, %)",
         lambda rr: (lambda a, b: "%.1f vs %.1f" % (S.median(a), S.median(b)) if a else "-")(
             [r["nl_saving"] for r in rr if r["drop"] and r["nl_saving"] and r["nl_saving"] > 0],
             [r["best_saving"] for r in rr if r["drop"] and r["nl_saving"] and r["nl_saving"] > 0])),
    ]
    for lab, f in rows:
        L.append("| %s | %s | %s |" % (lab, m("main", f), m("tight", f)))
    L.append("")
    return dict(drops=len(drops), alt=len(have))


# ------------------------------------------------------------------ idea 14: sequential testing on replicates
def welch_p(a, b):
    """one-sided: mean(b) < mean(a)"""
    t = stats.ttest_ind(b, a, equal_var=False, alternative="less")
    return t.pvalue


def idea14(L):
    R = list(csv.DictReader(open(S28 / "noise_runs.csv")))
    pairs = {}
    for r in R:
        pairs.setdefault((r["design"], r["device"]), {}).setdefault(r["group"], []).append(float(r["bytes"]))
    looks = [2, 3, 4, 5]
    alpha_full, alpha_look = 0.05, 0.05 / len(looks)        # Bonferroni over the looks (conservative)
    used, agree, decided_full, decided_seq = [], 0, 0, 0
    for k, g in pairs.items():
        a, b = g["base"], g["cafe"]
        full = bool(welch_p(a, b) < alpha_full)
        decided_full += full
        # every order of the measured replicates (5! x 5!, subsampled to 400 pairs of orders)
        rnd = random.Random(hash(k) & 0xFFFF)
        n_runs, dec = [], []
        for _ in range(400):
            pa, pb = a[:], b[:]
            rnd.shuffle(pa)
            rnd.shuffle(pb)
            stop = None
            for n in looks:
                if bool(welch_p(pa[:n], pb[:n]) < alpha_look):
                    stop = n
                    break
            n_runs.append(2 * (stop or 5))
            dec.append(stop is not None)
        used.append(S.mean(n_runs))
        decided_seq += S.mean(dec)
        agree += S.mean([d == full for d in dec])
    n = len(pairs)
    L += ["## Idea 14 — fewer replicate runs with a sequential test", "",
          "Data: 5 fresh baseline and 5 fresh cafe replicates per pair (noise_runs.csv). Sequential rule: "
          "after 2, 3, 4, 5 runs per group, stop as soon as one-sided Welch p < 0.05/4 (Bonferroni over the looks). "
          "Averaged over 400 random orders of the measured replicates per pair.", "",
          "| measure | fixed 5 + 5 | sequential |", "|---|---|---|",
          "| pairs | %d | %d |" % (n, n),
          "| runs per pair (mean) | 10 | %.2f |" % S.mean(used),
          "| total runs for all pairs | %d | %.0f |" % (10 * n, sum(used)),
          "| pairs where cafe is significantly smaller | %d (p < 0.05, no correction) | %.1f (mean over orders) |" % (decided_full, decided_seq),
          "| same decision as fixed 5 + 5 (mean over orders) | | %.1f of %d |" % (agree, n), "",
          "Not measurable from existing data: dropping weak floorplans early (bandit over candidates) needs "
          "replicates of every candidate; S28 has one run per candidate. Measured by `cafe/eval/ideas.py reps` (stage C of cafe/eval/run_ideas.sh).", ""]
    return dict(n=n, runs=sum(used), agree=agree)


# ------------------------------------------------------------------ idea 15: transfer to another device
def idea15(sets, L):
    L += ["## Idea 15 — learn on one device, use on another", "",
          "Model of idea 5 (pre-placement features + baseline run). Train on xc7a100t sets only, test on "
          "xc7a200t and ZU3EG; then add k designs of the target device to training (random designs, 20 draws; "
          "the test design itself never in training).", "",
          "| target | training data | sets | top-1 | mean regret (pp) |", "|---|---|---|---|---|"]
    res = {}
    for tgt in ("a200t", "zu3eg"):
        for k in (0, 3, 6):
            tops, regs, ns = [], [], []
            for draw in range(20 if k else 1):
                rnd = random.Random(draw)
                designs = sorted({s["design"] for s in sets if s["device"] == tgt})

                def extra(d, k=k, rnd=rnd, designs=designs):
                    ch = rnd.sample([x for x in designs if x != d], k) if k else []
                    return [s for s in sets if s["device"] == tgt and s["design"] in ch]
                P = lodo_models(sets, True, train_filter=lambda s: s["device"] == "a100t",
                                test_filter=lambda s, t=tgt: s["device"] == t, extra_train=extra, seed=draw)
                te = [s for s in sets if id(s) in P]
                e = rank_eval(te, lambda s: min(cand_rows(s), key=lambda r: P[id(s)][r["cid"]]))
                tops.append(e["top1"])
                regs.append(e["mean_regret_pp"])
                ns.append(e["n"])
            lab = "a100t only" if k == 0 else "a100t + %d %s designs" % (k, tgt)
            L.append("| %s | %s | %d | %.1f | %.2f |" % (tgt, lab, ns[0], S.mean(tops), S.mean(regs)))
            res[(tgt, k)] = (S.mean(tops), S.mean(regs))
        own = [s for s in sets if s["device"] == tgt]
        P = lodo_models(sets, True, train_filter=lambda s, t=tgt: s["device"] == t, test_filter=lambda s, t=tgt: s["device"] == t)
        e = rank_eval(own, lambda s: min(cand_rows(s), key=lambda r: P[id(s)][r["cid"]]))
        L.append("| %s | same device only (other designs) | %d | %d | %.2f |" % (tgt, e["n"], e["top1"], e["mean_regret_pp"]))
        e = rank_eval(own, lambda s: min(cand_rows(s), key=lambda r: (fnum(r["est_cost"]), r["cid"])))
        L.append("| %s | no learning (cafe est_cost) | %d | %d | %.2f |" % (tgt, e["n"], e["top1"], e["mean_regret_pp"]))
    L.append("")
    return res


def idea_screen(sets, L):
    """New idea 19 (5 + 6 + 14 combined with the S10 mechanism): implement every floorplan
    only up to placement, route only the k with the smallest placed footprint
    (place_colcr). Vivado is deterministic, so the placed footprint of a candidate is the
    one its full run had; the regret and the time are therefore exact for this data."""
    T = lambda r, k: fnum(r.get(k)) or 0.0
    L += ["## Idea 19 (new, combined) — place-only screening", "",
          "All six floorplans are placed; only the k with the smallest placed footprint "
          "(column × clock region after place_design) are routed and written. Time = opt + place for "
          "all six + route + measure + bitstream for the k routed ones, from the measured stage times.", "",
          "| selector | sets | best floorplan found | mean regret (pp) | median | max | Vivado time saved |",
          "|---|---|---|---|---|---|---|"]
    out = {}
    for k in (1, 2, 3):
        hit, reg, sav = 0, [], []
        for s in sets:
            c = [r for r in cand_rows(s) if r["done"] == "True"]
            feas = [r for r in c if r["ok"]]
            if not feas:
                continue
            best = min(feas, key=lambda r: r["rel"])
            order = sorted(c, key=lambda r: (fnum(r["place_colcr"]), r["cid"]))[:k]
            f = [r for r in order if r["ok"]]
            chosen = min(f, key=lambda r: r["rel"]) if f else None
            hit += chosen is best
            reg.append(100 * ((chosen["rel"] if chosen else 1.0) - best["rel"]))
            full = sum(T(r, "t_opt") + T(r, "t_place") + T(r, "t_route") + T(r, "t_measure") + T(r, "t_bitstream") for r in c)
            scr = sum(T(r, "t_opt") + T(r, "t_place") for r in c) + \
                sum(T(r, "t_route") + T(r, "t_measure") + T(r, "t_bitstream") for r in order)
            sav.append(1 - scr / full)
        L.append("| route the %d smallest placed footprint(s) | %d | %d | %.2f | %.2f | %.2f | %.1f%% |" % (
            k, len(reg), hit, S.mean(reg), S.median(reg), max(reg), 100 * S.mean(sav)))
        out[k] = (hit, S.mean(reg), S.mean(sav))
    rho = []
    for s in sets:
        c = [r for r in cand_rows(s) if r["done"] == "True"]
        if len({fnum(r["place_colcr"]) for r in c}) > 2:
            rho.append(stats.spearmanr([fnum(r["place_colcr"]) for r in c], [r["rel"] for r in c]).statistic)
    L += ["", "Within-set Spearman between placed footprint and final compressed size: median %.3f (n = %d); "
          "for comparison, cafe's pre-placement estimate: see idea 5." % (S.median(rho), len(rho)), ""]
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sets = load_sets()
    L = ["# S31 — ideas 5, 7, 8, 14, 15 and 19 measured on existing Vivado runs (no new Vivado runs)", "",
         "> `python3 -I experiments/analysis/ideas_offline.py`. Data: S28 main + tight campaigns, "
         "%d sets, %d implementations; noise_runs.csv. Models: leave-one-design-out." % (
             len(sets), sum(len(s["rows"]) for s in sets)), ""]
    idea5(sets, L)
    idea8(sets, L)
    idea7(sets, L)
    idea14(L)
    idea15(sets, L)
    idea_screen(sets, L)
    L += ["## Limits", "",
          "- 11 designs on 3 devices; leave-one-design-out keeps a design out of its own training, "
          "but the designs share RTL blocks (PicoRV32, SHA, AES, lanes).",
          "- Idea 14 re-uses measured replicates in random order; it measures the decision rule, "
          "not new Vivado noise.",
          "- Power is Vivado's estimate (report_power), not a measurement on a board.", ""]
    (OUT / "report.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
