"""Machine-learning analysis over the results of all studies (read-only).

    python3 experiments/run.py ml [--target c_ratio|nonzero_frac|c_bytes] [--folds 5]

Questions it answers:
  1. How well can the compressed bitstream size (= configuration time) be
     predicted from data that exist BEFORE the bitstream is written?
       A  post-synthesis netlist only (s_* facts)          -> early estimate
       B  post-route utilisation (LUT/FF/BRAM/DSP %)        -> classic view
       C  B + placement/routing footprint (m_* facts)       -> physical view
       D  C + implementation knobs (directives, clock, pblock)
  2. Which factors matter most (permutation importance of the best model)?
  3. Does a model trained on some studies generalise to others
     (leave-one-study-out cross-validation)?
  4. Does it generalise to a design it has not seen (group k-fold by design:
     every replicate, seed and tool setting of one design is in the same
     fold, so near-identical noise replicates of S18/S24 cannot sit on both
     sides of the split - review M6)?

Feature set C uses m_* facts measured AFTER place and route of the very
implementation whose size is predicted. Its R² therefore explains the size
(the mechanism); it is not a prediction before implementation. Only A
(post-synthesis) is a real early estimate.

Uses scikit-learn + numpy when installed (random forest, gradient boosting);
otherwise falls back to a pure-Python ridge regression so it always runs.
Writes experiments/ml/results/{report.md, metrics.csv, importance.csv, dataset.csv}.
"""
import os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
import lib  # noqa: E402

OUT = os.path.join(HERE, "results")
PUB = os.path.join(os.path.dirname(os.path.dirname(HERE)), "results")


def results_csv(study):
    """Local run folder first, otherwise the published copy in results/."""
    local = os.path.join(study.DIR, "results", "results.csv")
    if os.path.isfile(local):
        return local
    return os.path.join(PUB, os.path.basename(study.DIR), "results.csv")


def fix_us_dsp(u):
    """Rows written before the US+ DSP fix counted the DSP48E2 internal
    sub-cells (9 per DSP). Detect it from Vivado's own DSP count and correct."""
    d = lib.to_float(u.get("dsp_used"))
    out = {}
    for k in ("s_dsp", "m_dsp"):
        v = lib.to_float(u.get(k))
        if v is not None and d and abs(v - 9 * d) < 0.5 and lib.frame_words(u.get("part", "")) == 93:
            out[k] = v / 9
    return out


def design_key(rec, u):
    """Identity of the RTL design: part, top and generics except the seed."""
    gens = sorted((k, v) for k, v in u.items() if k.startswith("g_") and k != "g_SEED" and v not in ("", None))
    return "%s|%s|%s" % (rec["part"], u.get("k_top") or u.get("design") or rec["study"], gens)
SKIP_STUDIES = {"S07", "S09", "S20"}            # partial / hardware flows: other targets

RES = ["lut_pct", "ff_pct", "bram_pct", "dsp_pct"]
SYN = ["s_lut", "s_ff", "s_carry", "s_srl", "s_lutram", "s_bram", "s_dsp"]
FOOT = ["m_place_colcr", "m_route_colcr", "m_all_colcr", "m_place_cols", "m_route_cols", "m_place_crs",
        "m_route_tiles", "m_place_tiles", "m_bbox_w", "m_bbox_h", "m_control_sets", "m_nets", "m_bufg",
        "m_mmcm", "m_ports", "m_ibuf", "m_obuf", "m_srl", "m_lutram", "m_carry", "m_muxf",
        "m_lut1", "m_lut2", "m_lut3", "m_lut4", "m_lut5", "m_lut6"]
KNOB_CAT = ["k_place", "k_route", "k_opt_directive", "k_phys_opt", "k_synth_args", "k_post_route_phys_opt", "k_top"]
KNOB_NUM = ["k_clock_period", "k_power_opt", "k_post_place_power_opt", "pb_fill", "pb_rows_cr", "pb_y0_cr",
            "pb_x0_frac", "pb_contain_routing", "g_HETERO", "g_SEED"]


# --------------------------------------------------------------------------- dataset
def load(studies):
    recs = []
    for s in studies:
        sid = s.META["id"]
        if sid in SKIP_STUDIES or s.META.get("flow", "build") != "build":
            continue
        path = results_csv(s)
        rows = lib.read_csv(path) if os.path.isfile(path) else []
        by = {}
        for r in rows:
            if r.get("status") == "OK" and r.get("variant") in ("u", "c") and r.get("kind", "full") == "full":
                by.setdefault(r["point"], {})[r["variant"]] = r
        for p, d in by.items():
            if "u" not in d or "c" not in d:
                continue
            u, c = d["u"], d["c"]
            ub, cb = lib.to_float(u.get("bin_bytes")), lib.to_float(c.get("bin_bytes"))
            if not ub or not cb:
                continue
            rec = {"study": sid, "point": p, "part": u.get("part", ""), "device": u.get("device", ""),
                   "u_bytes": ub, "c_bytes": cb, "c_ratio": cb / ub, "nonzero_frac": lib.to_float(u.get("nonzero_frac"))}
            cap = {"lut": lib.to_float(u.get("part_LUT_ELEMENTS")) or lib.to_float(u.get("lut_avail")),
                   "ff": lib.to_float(u.get("part_FLIPFLOPS")) or lib.to_float(u.get("ff_avail")),
                   "bram": lib.to_float(u.get("part_BLOCK_RAMS")) or lib.to_float(u.get("bram_avail")),
                   "dsp": lib.to_float(u.get("part_DSP")) or lib.to_float(u.get("dsp_avail"))}
            for k in RES:
                rec[k] = lib.to_float(u.get(k))
            norm = {"s_lut": "lut", "s_ff": "ff", "s_carry": "lut", "s_srl": "lut", "s_lutram": "lut",
                    "s_bram": "bram", "s_dsp": "dsp"}
            fixed = fix_us_dsp(u)
            for k in SYN:
                v = fixed.get(k, lib.to_float(u.get(k)))
                rec[k] = 100.0 * v / cap[norm[k]] if v is not None and cap[norm[k]] else None
            for k in FOOT:
                rec[k] = lib.to_float(u.get(k))
            for k in KNOB_NUM:
                rec[k] = lib.to_float(u.get(k))
            for k in KNOB_CAT:
                rec[k] = (u.get(k) or "").strip() or "default"
            rec["family"] = "US+" if lib.frame_words(rec["part"]) == 93 else "7"
            rec["design"] = design_key(rec, u)
            recs.append(rec)
    return recs


# name -> (features, extra columns that must be present so that sets can be compared on the SAME rows)
FEATURE_SETS = {
    "A_synthesis": (SYN, []),
    "B_resources": (RES, []),
    "B_resources@C_rows": (RES, ["m_all_colcr"]),
    "C_footprint": (RES + FOOT, ["m_all_colcr"]),
    "D_all": (RES + FOOT + KNOB_NUM + KNOB_CAT, ["m_all_colcr"]),
}


def matrix(recs, feats):
    """Rows with every numeric feature of the set present (categoricals one-hot)."""
    num = [f for f in feats if f not in KNOB_CAT]
    cat = [f for f in feats if f in KNOB_CAT]
    # numeric features must exist for >= 60% of rows, otherwise they are dropped
    num = [f for f in num if sum(r.get(f) is not None for r in recs) >= 0.6 * len(recs)]
    rows = [r for r in recs if all(r.get(f) is not None for f in num if f not in KNOB_NUM)]
    levels = {c: sorted({r[c] for r in rows}) for c in cat}
    names = list(num) + ["%s=%s" % (c, v) for c in cat for v in levels[c] if len(levels[c]) > 1]
    X = []
    for r in rows:
        v = [r.get(f) if r.get(f) is not None else 0.0 for f in num]
        for c in cat:
            if len(levels[c]) > 1:
                v += [1.0 if r[c] == x else 0.0 for x in levels[c]]
        X.append(v)
    return rows, names, X


# --------------------------------------------------------------------------- models
def ridge_fit(X, y, lam=1e-3):
    n = len(X[0]) + 1
    mu = [lib.mean([r[j] for r in X]) for j in range(n - 1)]
    sd = [lib.stdev([r[j] for r in X]) or 1.0 for j in range(n - 1)]
    Z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(n - 1)] for r in X]
    A = [[sum(z[i] * z[j] for z in Z) + (lam if i == j and i > 0 else 0.0) for j in range(n)] for i in range(n)]
    b = [sum(z[i] * t for z, t in zip(Z, y)) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i]))
        A[i], A[p], b[i], b[p] = A[p], A[i], b[p], b[i]
        if abs(A[i][i]) < 1e-12:
            continue
        for k in range(n):
            if k != i:
                f = A[k][i] / A[i][i]
                A[k] = [a - f * c for a, c in zip(A[k], A[i])]
                b[k] -= f * b[i]
    beta = [b[i] / A[i][i] if abs(A[i][i]) > 1e-12 else 0.0 for i in range(n)]
    return {"mu": mu, "sd": sd, "beta": beta}


def ridge_predict(m, X):
    return [m["beta"][0] + sum(m["beta"][j + 1] * (r[j] - m["mu"][j]) / m["sd"][j] for j in range(len(r))) for r in X]


def models():
    out = {"ridge": None}
    try:
        from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
        out["random_forest"] = lambda: RandomForestRegressor(n_estimators=400, min_samples_leaf=2, random_state=0, n_jobs=-1)
        out["gradient_boosting"] = lambda: GradientBoostingRegressor(n_estimators=400, max_depth=3, learning_rate=0.05,
                                                                     subsample=0.8, random_state=0)
    except Exception:
        pass
    return out


def fit_predict(name, factory, Xtr, ytr, Xte):
    if name == "ridge":
        return ridge_predict(ridge_fit(Xtr, ytr), Xte)
    import numpy as np
    m = factory().fit(np.array(Xtr), np.array(ytr))
    return list(m.predict(np.array(Xte)))


def folds_random(n, k, seed=0):
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    return [idx[i::k] for i in range(k)]


def folds_group(groups):
    gs = sorted(set(groups))
    return [[i for i, g in enumerate(groups) if g == x] for x in gs], gs


def folds_group_k(groups, k, seed=0):
    """Group k-fold: whole groups are assigned to folds (shuffled, balanced by size)."""
    gs = sorted(set(groups))
    random.Random(seed).shuffle(gs)
    size = {g: 0 for g in gs}
    for g in groups:
        size[g] += 1
    bins = [[] for _ in range(min(k, len(gs)))]
    load_ = [0] * len(bins)
    for g in sorted(gs, key=lambda g: -size[g]):
        i = load_.index(min(load_))
        bins[i].append(g)
        load_[i] += size[g]
    return [[i for i, g in enumerate(groups) if g in set(b)] for b in bins]


def score(y, p, ub):
    my = lib.mean(y)
    ss = sum((a - my) ** 2 for a in y) or 1e-12
    r2 = 1 - sum((a - b) ** 2 for a, b in zip(y, p)) / ss
    mae = lib.mean([abs(a - b) for a, b in zip(y, p)])
    return r2, mae


def cv(name, factory, X, y, folds):
    pred = [None] * len(y)
    for te in folds:
        if not te:
            continue
        tr = [i for i in range(len(y)) if i not in set(te)]
        if len(tr) < 5:
            continue
        p = fit_predict(name, factory, [X[i] for i in tr], [y[i] for i in tr], [X[i] for i in te])
        for i, v in zip(te, p):
            pred[i] = v
    idx = [i for i, v in enumerate(pred) if v is not None]
    if len(idx) < 5:
        return None, None, pred
    r2, mae = score([y[i] for i in idx], [pred[i] for i in idx], None)
    return r2, mae, pred


def fit_model(name, factory, Xtr, ytr):
    """-> predict(X) function."""
    if name == "ridge":
        m = ridge_fit(Xtr, ytr)
        return lambda X: ridge_predict(m, X)
    import numpy as np
    m = factory().fit(np.array(Xtr), np.array(ytr))
    return lambda X: list(m.predict(np.array(X)))


def importance(name, factory, X, y, names, repeats=5, k=5):
    """Permutation importance on held-out folds: one fit per fold, then every
    feature column of the TEST part is shuffled and the drop of R2 recorded."""
    rnd = random.Random(1)
    drops = {n: [] for n in names}
    for te in folds_random(len(y), k):
        tr = [i for i in range(len(y)) if i not in set(te)]
        if len(tr) < 5 or len(te) < 3:
            continue
        pred = fit_model(name, factory, [X[i] for i in tr], [y[i] for i in tr])
        Xte, yte = [X[i] for i in te], [y[i] for i in te]
        base, _ = score(yte, pred(Xte), None)
        for j, nm in enumerate(names):
            for _ in range(repeats):
                col = [r[j] for r in Xte]
                rnd.shuffle(col)
                Xp = [r[:j] + [c] + r[j + 1:] for r, c in zip(Xte, col)]
                r2, _ = score(yte, pred(Xp), None)
                drops[nm].append(base - r2)
    return sorted(((n, lib.mean(v) if v else 0.0) for n, v in drops.items()), key=lambda t: -t[1])


# --------------------------------------------------------------------------- main
def main(studies, args):
    os.makedirs(OUT, exist_ok=True)
    target = getattr(args, "target", "c_ratio")
    k = getattr(args, "folds", 5)
    recs = [r for r in load(studies) if r.get(target) is not None]
    lib.write_csv(os.path.join(OUT, "dataset.csv"), recs)
    L = ["# Machine-learning analysis of the results of all studies", "",
         "> Built with `python3 experiments/run.py ml --target %s`. Data: `dataset.csv` (each row = one point with the variants without and with compression)." % target, "",
         "- Number of points: **%d** from studies %s" % (len(recs), ", ".join(sorted({r["study"] for r in recs}))),
         "- Target: `%s` %s" % (target, {"c_ratio": "(compressed size / full size of the device)", "nonzero_frac": "(share of non-zero frames)",
                                         "c_bytes": "(compressed size in bytes)"}.get(target, "")), ""]
    if len(recs) < 20:
        L.append("Not enough data (fewer than 20 points). Run the studies first.")
        open(os.path.join(OUT, "report.md"), "w").write("\n".join(L) + "\n")
        print("[ml] only %d points - not enough" % len(recs))
        return
    M = models()
    if len(M) == 1:
        L.append("> scikit-learn is not installed; only the pure-Python ridge regression was run (`pip install scikit-learn` for random forest and gradient boosting).")
        L.append("")
    metrics = []
    best_by = {}
    for fs, (feats, req) in FEATURE_SETS.items():
        rows, names, X = matrix([r for r in recs if all(r.get(q) is not None for q in req)], feats)
        if len(rows) < 20 or not names:
            metrics.append({"features": fs, "model": "-", "n": len(rows), "note": "too few rows"})
            continue
        y = [r[target] for r in rows]
        groups = [r["study"] for r in rows]
        dgroups = [r["design"] for r in rows]
        for mn, fac in M.items():
            r2, mae, _ = cv(mn, fac, X, y, folds_random(len(y), k))
            gf, gs = folds_group(groups)
            r2g, maeg, _ = cv(mn, fac, X, y, gf) if len(gs) >= 3 else (None, None, None)
            df = folds_group_k(dgroups, k)
            r2d, maed, _ = cv(mn, fac, X, y, df) if len(set(dgroups)) >= k else (None, None, None)
            m = {"features": fs, "model": mn, "n": len(rows), "n_features": len(names), "n_designs": len(set(dgroups)),
                 "r2_kfold": r2, "mae_kfold": mae, "r2_group_design": r2d, "mae_group_design": maed,
                 "r2_leave_study_out": r2g, "mae_leave_study_out": maeg}
            metrics.append(m)
            if r2 is not None:
                bs = best_by.get(fs)
                if bs is None or r2 > bs[0]["r2_kfold"]:
                    best_by[fs] = (m, mn, fac, X, y, names)
    lib.write_csv(os.path.join(OUT, "metrics.csv"), metrics)
    fmt = lambda v, d=3: ("%.*f" % (d, v)) if isinstance(v, float) else "—"
    L += ["## 1. Prediction accuracy", "",
          "`kfold` = random %d-fold cross-validation (close replicates of one design may be on both sides); "
          "`group-design` = %d-fold grouped: all points of one design (same part, top and generics except SEED) in one fold; "
          "`leave-study-out` = the model is trained on the other studies and tested on the study left out." % (k, k), "",
          lib.md_table(["Features", "Model", "n", "Designs", "Number of features", "R² kfold", "R² group-design", "MAE group-design",
                        "R² leave-study-out", "MAE leave-study-out"],
                       [[m["features"], m["model"], m["n"], m.get("n_designs", "—"), m.get("n_features", "—"), fmt(m.get("r2_kfold")),
                         fmt(m.get("r2_group_design")), fmt(m.get("mae_group_design"), 4),
                         fmt(m.get("r2_leave_study_out")), fmt(m.get("mae_leave_study_out"), 4)]
                        for m in metrics]), ""]
    L += ["Interpretation:", "",
          "- If **A_synthesis** is good ⇒ the configuration time can be estimated before place & route (for early DSE).",
          "- The gap between **B@C_rows** and **C** (on the same rows) ⇒ the share of the \"physical footprint\" (placement and routing) that utilization does not see; this is what floorplanning (S10) and AI (S19) use.",
          "- **D** ⇒ whether knowing the tool settings adds anything beyond the footprint.",
          "- The `m_*` features in C and D are measured after place and route of the **same** implementation and directly describe the touched frames. "
          "So their R² is an **explanation** of the mechanism, not a prediction before the run. Only A is a real estimate before place and route.", ""]
    best = best_by.get("D_all") or (max(best_by.values(), key=lambda b: b[0]["r2_kfold"]) if best_by else None)
    if best:
        m, mn, fac, X, y, names = best
        imp = importance(mn, fac, X, y, names, repeats=5, k=k)
        lib.write_csv(os.path.join(OUT, "importance.csv"), [{"feature": n, "r2_drop": v} for n, v in imp])
        L += ["## 2. Factor importance (permutation importance)", "",
              "Model: the best model of the **%s** set (`%s`, R² = %s)%s. Drop of R² when each feature is shuffled in the test data:" % (
                  m["features"], mn, fmt(m["r2_kfold"]), " — all factors together" if m["features"] == "D_all" else
                  " (the D_all set does not have enough data yet; run again after S10 to S19)"), "",
              lib.md_table(["Rank", "Feature", "R² drop"], [[i + 1, n, "%.4f" % v] for i, (n, v) in enumerate(imp[:20])]), ""]
    L += ["## 3. Limitations", "",
          "- The data come from several devices and several synthetic/real RTLs; only the leave-study-out column shows generalization to another device or family.",
          "- Permutation importance is split between correlated features (for example `m_all_colcr` and `m_route_colcr`).", ""]
    open(os.path.join(OUT, "report.md"), "w").write("\n".join(L) + "\n")
    print("[ml] %d points -> %s" % (len(recs), os.path.relpath(os.path.join(OUT, "report.md"), lib.ROOT)))
