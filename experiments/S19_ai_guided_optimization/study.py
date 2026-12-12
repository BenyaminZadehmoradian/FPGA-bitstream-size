"""S19 - AI-guided implementation search (surrogate model + acquisition) vs random search.

Adaptive study: the runner calls propose(ctx, history, round) once per round,
runs the proposed points, and passes their result rows back in the next round.
Objective: minimise the compressed bitstream size (= configuration time) of a
FIXED RTL subject to timing closure (WNS >= 0 at 8 ns)."""
import json, math, random
import lib
from studylib import (point2, header, failures, pick, resources, mixed_generics, MEM_RANDOM, DEV7_SMALL)

META = {
    "id": "S19",
    "title": "Smart search (AI) against random search for minimizing the bitstream",
    "flow": "build",
    "adaptive": {"rounds": 8},
    "question": "With the same budget of Vivado runs, does a surrogate-model optimizer (random forest) find a configuration that gives a smaller compressed bitstream (with timing met) than random search and the default settings?",
    "hypotheses": [
        "H1: The best result of both methods is smaller than the default configuration.",
        "H2: With an equal budget, the best AI result is smaller than the best random result.",
        "H3: AI reaches 99% of the best result sooner (in fewer rounds).",
        "H4: The winning AI configurations are interpretable (for example a compact, aligned pblock) and agree with the findings of S10 to S12.",
    ],
    "independent": "Implementation configuration: synthesis directive, opt, power_opt, place, phys_opt, route, pblock (fill, height, alignment, location). 8 rounds × (4 AI + 4 random), round 0 = default + 7 random.",
    "controls": "Fixed RTL (mixed design, 30% LUT with DSP/BRAM/memory/SRL), device, 8 ns clock, bitstream options.",
    "measured": "Compressed size, WNS, resources, column×CR; best-so-far curve for each method.",
}
DEVICES = DEV7_SMALL
PER_ARM = 4
SPACE = {
    "synth": ["Default", "AreaOptimized_high", "AreaOptimized_medium", "PerformanceOptimized",
              "AlternateRoutability", "RuntimeOptimized"],
    "opt": ["", "Explore", "ExploreArea", "ExploreSequentialArea", "RuntimeOptimized"],
    "power_opt": [0, 1],
    "place": ["Default", "Explore", "WLDrivenBlockPlacement", "EarlyBlockPlacement", "ExtraNetDelay_low",
              "ExtraPostPlacementOpt", "ExtraTimingOpt", "SpreadLogic_low"],
    "phys": ["", "Explore", "AggressiveExplore"],
    "route": ["Default", "Explore", "AggressiveExplore", "NoTimingRelaxation"],
    "pb_on": [0, 1],
    "fill": [0.5, 0.6, 0.7, 0.8, 0.9],
    "rows_cr": [0.5, 1, 2, 0],
    "y0_cr": [0, 0.5],
    "x0_frac": [0, 0.25, 0.5],
}
DEFAULT = {"synth": "Default", "opt": "", "power_opt": 0, "place": "Default", "phys": "", "route": "Default",
           "pb_on": 0, "fill": 0.7, "rows_cr": 1, "y0_cr": 0, "x0_frac": 0}
CLOCK = 8.0
PENALTY = 1.25        # infeasible (timing fail / build fail) = 1.25 x worst feasible


def key(c):
    c = dict(c)
    if not c["pb_on"]:
        for k in ("fill", "rows_cr", "y0_cr", "x0_frac"):
            c[k] = DEFAULT[k]
    return json.dumps(c, sort_keys=True)


def rand_cfg(rnd):
    return {k: rnd.choice(v) for k, v in SPACE.items()}


def mutate(rnd, c, n=1):
    c = dict(c)
    for k in rnd.sample(sorted(SPACE), n):
        c[k] = rnd.choice(SPACE[k])
    return c


def encode(c):
    v = []
    for k in sorted(SPACE):
        vals = SPACE[k]
        if all(isinstance(x, (int, float)) for x in vals):
            v.append(float(c[k]) if (k == "pb_on" or c["pb_on"]) else -1.0)
        else:
            v += [1.0 if c[k] == x else 0.0 for x in vals]
    return v


def to_point(pid, ctx, c, arm, rnd_no):
    part, dev = pick(ctx, DEVICES)
    luts, _, _ = resources(ctx, part)
    pb = None
    if c["pb_on"]:
        pb = {"mode": "slices", "fill": c["fill"], "rows_cr": c["rows_cr"], "y0_cr": c["y0_cr"], "x0_frac": c["x0_frac"]}
    return point2(pid, part, mixed_generics(luts, 0.30), mem=MEM_RANDOM(8), device=dev, place=c["place"],
                  route=c["route"], clock_period=CLOCK,
                  synth_args=["-directive", c["synth"]] if c["synth"] != "Default" else [],
                  opt_directive=c["opt"], power_opt=c["power_opt"], phys_opt=c["phys"], pblock=pb,
                  labels={"arm": arm, "round": rnd_no, "x": key(c)})


def objective(rows):
    """{config key: (objective, arm, round, compressed bytes, wns)} from history rows."""
    by = {}
    for r in rows:
        by.setdefault(r.get("point"), []).append(r)
    out = []
    for pid, rs in by.items():
        c = next((r for r in rs if r.get("variant") == "c" and r.get("status") == "OK"), None)
        any_r = rs[0]
        wns = lib.to_float((c or any_r).get("m_wns"))
        cb = lib.to_float(c.get("bin_bytes")) if c else None
        feas = cb is not None and (wns is None or wns >= 0)
        out.append({"pid": pid, "x": any_r.get("x"), "arm": any_r.get("arm"), "round": lib.to_int(any_r.get("round")),
                    "cb": cb, "wns": wns, "feasible": feas})
    worst = max([o["cb"] for o in out if o["feasible"]] or [1.0])
    for o in out:
        o["obj"] = o["cb"] if o["feasible"] else worst * PENALTY
    return out


def fit_predict(train, cands):
    """Surrogate: random forest (scikit-learn) if available, else k-nearest neighbours.
    Returns (mean, std) of the predicted objective for every candidate."""
    X = [encode(json.loads(o["x"])) for o in train]
    y = [math.log(o["obj"]) for o in train]
    Xc = [encode(c) for c in cands]
    try:
        from sklearn.ensemble import RandomForestRegressor
        import numpy as np
        m = RandomForestRegressor(n_estimators=300, min_samples_leaf=1, random_state=0).fit(np.array(X), np.array(y))
        per = np.stack([t.predict(np.array(Xc)) for t in m.estimators_])
        return list(per.mean(0)), list(per.std(0)), "random_forest"
    except ImportError:
        # the runner may live in a virtualenv without scikit-learn while the
        # system python has it (apt install python3-sklearn): use that one
        r = _rf_subprocess(X, y, Xc)
        if r:
            return r[0], r[1], "random_forest (system python)"
    except Exception:
        pass
    if True:
        out_m, out_s = [], []
        for v in Xc:
            d = sorted((sum((a - b) ** 2 for a, b in zip(v, xv)) ** 0.5, yy) for xv, yy in zip(X, y))[:3]
            w = [1.0 / (1e-6 + dd) for dd, _ in d]
            mu = sum(wi * yy for wi, (_, yy) in zip(w, d)) / sum(w)
            out_m.append(mu)
            out_s.append(0.05 * d[0][0] + 0.01)
        return out_m, out_s, "knn"


_RF_SCRIPT = r"""
import json, sys
import numpy as np
from sklearn.ensemble import RandomForestRegressor
d = json.load(sys.stdin)
m = RandomForestRegressor(n_estimators=300, min_samples_leaf=1, random_state=0).fit(np.array(d["X"]), np.array(d["y"]))
per = np.stack([t.predict(np.array(d["Xc"])) for t in m.estimators_])
json.dump([list(per.mean(0)), list(per.std(0))], sys.stdout)
"""


def _rf_subprocess(X, y, Xc):
    import shutil, subprocess
    # NOTE: a virtualenv's python is often a symlink to /usr/bin/python3, so the
    # same binary must still be tried: outside the venv it sees the system packages.
    for py in ("/usr/bin/python3", shutil.which("python3")):
        if not py:
            continue
        try:
            p = subprocess.run([py, "-c", _RF_SCRIPT], input=json.dumps({"X": X, "y": y, "Xc": Xc}),
                               capture_output=True, text=True, timeout=1800)
            if p.returncode == 0:
                mu, sd = json.loads(p.stdout)
                return [float(v) for v in mu], [float(v) for v in sd]
        except Exception:
            continue
    return None


def propose(ctx, history, k):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    rnd = random.Random(1000 + k)
    if k == 0:
        cfgs = [("init", DEFAULT)] + [("init", rand_cfg(rnd)) for _ in range(2 * PER_ARM - 1)]
        return [to_point("r00_%s_%d" % (a, i), ctx, c, a, 0) for i, (a, c) in enumerate(cfgs)]
    obs = [o for o in objective(history) if o.get("x")]
    seen = {o["x"] for o in obs}
    pts = []
    # random arm
    i = 0
    while len([p for p in pts if p["labels"]["arm"] == "rand"]) < PER_ARM and i < 1000:
        c = rand_cfg(rnd)
        i += 1
        if key(c) in seen:
            continue
        seen.add(key(c))
        pts.append(to_point("r%02d_rand_%d" % (k, len(pts)), ctx, c, "rand", k))
    # AI arm: trains on init + its own history only (fair comparison with random)
    train = [o for o in obs if o["arm"] in ("init", "ai")]
    best = sorted(train, key=lambda o: o["obj"])[:5]
    cands = [rand_cfg(rnd) for _ in range(3000)]
    for b in best:
        bc = json.loads(b["x"])
        cands += [mutate(rnd, bc, rnd.choice([1, 1, 2, 3])) for _ in range(200)]
    uniq = {}
    for c in cands:
        if key(c) not in seen:
            uniq[key(c)] = c
    cands = list(uniq.values())
    mu, sd, model = fit_predict(train, cands)
    kappa = 1.0 if k < 4 else 0.3                   # explore early, exploit late
    order = sorted(range(len(cands)), key=lambda j: mu[j] - kappa * sd[j])
    chosen = []
    for j in order:
        c = cands[j]
        if any(sum(c[q] != d[q] for q in SPACE) < 2 for d in chosen):   # keep the batch diverse
            continue
        chosen.append(c)
        if len(chosen) == PER_ARM:
            break
    for c in chosen:
        seen.add(key(c))
        p = to_point("r%02d_ai_%d" % (k, len(pts)), ctx, c, "ai", k)
        p["labels"]["model"] = model
        pts.append(p)
    return pts


def points(ctx):
    return []          # adaptive: the points are created round by round (see run.py)


def report(rows, env):
    L = header(META, env, rows)
    obs = [o for o in objective(rows) if o.get("x")]
    default = next((o for o in obs if o["pid"] == "r00_init_0"), None)
    L += ["## 3. Results", ""]
    if not obs:
        return "\n".join(L + ["No results yet."] + failures(rows))
    rounds = sorted({o["round"] for o in obs if o["round"] is not None})
    tab = []
    curves = {}
    for arm in ("ai", "rand"):
        best = min([o["obj"] for o in obs if o["arm"] == "init"] or [float("inf")])
        cur = []
        for r in rounds:
            xs = [o["obj"] for o in obs if o["arm"] == arm and o["round"] == r]
            if xs:
                best = min(best, min(xs))
            cur.append(best)
        curves[arm] = cur
    for i, r in enumerate(rounds):
        tab.append([r, lib.fnum(curves["ai"][i]), lib.fnum(curves["rand"][i])])
    L += ["**Best compressed size so far by round (B; failed points or points with WNS<0 are penalized):**", "",
          lib.md_table(["Round", "AI", "Random"], tab), ""]
    feas = sorted((o for o in obs if o["feasible"]), key=lambda o: o["cb"])
    L += ["**Top 10 configurations (timing met):**", "",
          lib.md_table(["Point", "Method", "Round", "Size (B)", "WNS", "Configuration"],
                       [[o["pid"], o["arm"], o["round"], lib.fnum(o["cb"]), lib.fnum(o["wns"], 3), o["x"][:150]] for o in feas[:10]]), ""]
    L += ["## 4. Hypothesis checks", ""]
    if default and default["feasible"]:
        for arm in ("ai", "rand"):
            b = min([o["cb"] for o in feas if o["arm"] in (arm, "init")] or [None]) if feas else None
            if b:
                L.append("- **H1** (%s): best %s B against default %s B → %s" % (
                    arm, lib.fnum(b), lib.fnum(default["cb"]), lib.pct(b / default["cb"] - 1, 2)))
    if curves.get("ai") and curves.get("rand"):
        a, r = curves["ai"][-1], curves["rand"][-1]
        L.append("- **H2**: AI %s B, random %s B → %s (%s)" % (lib.fnum(a), lib.fnum(r), "✅" if a < r else "❌", lib.pct(a / r - 1, 2)))
        target = min(a, r) * 1.01
        first = {arm: next((rounds[i] for i, v in enumerate(curves[arm]) if v <= target), None) for arm in ("ai", "rand")}
        L.append("- **H3**: first round that came within 1%% of the best: AI = %s, random = %s" % (first["ai"], first["rand"]))
    if feas:
        L.append("- **H4**: winning configuration: `%s`" % feas[0]["x"])
    L += ["", "## 5. Summary", "",
          "- This study is an empirical answer to \"does AI help?\": with an equal budget of Vivado runs, it compares a surrogate model + smart selection with random search.",
          "- For statistical validity, this study can be repeated with other seeds (change `1000 + k` in `propose`).", ""]
    return "\n".join(L + failures(rows))
