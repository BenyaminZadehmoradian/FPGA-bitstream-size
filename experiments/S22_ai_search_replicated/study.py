"""S22 - AI-guided search vs random search, second version, replicated 3 times.

Lessons from S19 (first run):
  * the AI arm fell back to k-nearest neighbours (scikit-learn was not visible
    from the runner's virtualenv) - fixed: random forest via the system python;
  * half of the random pblock configurations were geometrically impossible on
    xc7a35t for a 30 % design ("device too small"), the penalty taught the
    model that "pblock = bad" and it stopped trying floorplans - fixed: a
    smaller design (12 % LUT) and a feasibility pre-check applied to BOTH arms;
  * one run is an anecdote - now 3 independent replications (different seeds)
    of 6 rounds x (4 AI + 4 random), same budget for both arms.
"""
import importlib.util, json, os, random
import lib
from studylib import point2, header, failures, pick, resources, mixed_generics, MEM_RANDOM, DEV7_SMALL, lanes_for

_spec = importlib.util.spec_from_file_location(
    "s19_engine", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               "S19_ai_guided_optimization", "study.py"))
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)

REPS, ROUNDS = 3, 6
META = {
    "id": "S22",
    "title": "Smart search (AI) against random — version 2 with 3 independent replicates",
    "flow": "build",
    "adaptive": {"rounds": REPS * ROUNDS},
    "question": "With a random-forest surrogate model, a smaller design (12% LUT) in which a floorplan is feasible, and a feasibility pre-check for both methods, is AI better than random search with an equal budget? (3 independent replicates)",
    "hypotheses": [
        "H1: In each replicate, the best result of both methods is smaller than the default configuration.",
        "H2: In most replicates (≥ 2 of 3) the best AI result is smaller than or equal to random.",
        "H3: On average, AI reaches a good result (within 1% of the best of that replicate) sooner.",
        "H4: The winning configurations have a compact, aligned pblock (consistent with S10).",
    ],
    "independent": "Method (AI / random) × replicate (3 seeds) × round (6).",
    "controls": "Fixed RTL (mixed, 12% LUT with DSP/BRAM/memory/SRL), xc7a35t, 8 ns clock, the search space of S19.",
    "measured": "Compressed size, WNS, column×CR; best-so-far curve for each method and replicate.",
}
DEVICES = DEV7_SMALL
CR_ROWS = {"xc7a35t": 3, "xc7a50t": 3, "xc7a100t": 4, "xc7z020": 3}
FRAC = 0.12


def est_luts(luts):
    return lanes_for(FRAC, luts) * 63 + 2500     # 63 LUT per lane measured in S03; + mult/mem/SRL


def feasible(c, luts, cr_rows):
    if not c["pb_on"]:
        return True
    rows = c["rows_cr"] or cr_rows
    if c["rows_cr"] and c["y0_cr"] + rows > cr_rows:
        return False
    need = est_luts(luts) / 4.0 / c["fill"]
    cap = (luts / 4.0) * min(1.0, rows / float(cr_rows)) * (1 - c["x0_frac"])
    return need <= 0.75 * cap


def to_point(pid, ctx, c, arm, rep, rnd_no):
    part, dev = pick(ctx, DEVICES)
    luts, _, _ = resources(ctx, part)
    pb = None
    if c["pb_on"]:
        pb = {"mode": "slices", "fill": c["fill"], "rows_cr": c["rows_cr"], "y0_cr": c["y0_cr"], "x0_frac": c["x0_frac"]}
    return point2(pid, part, mixed_generics(luts, FRAC), mem=MEM_RANDOM(8), device=dev, place=c["place"],
                  route=c["route"], clock_period=E.CLOCK,
                  synth_args=["-directive", c["synth"]] if c["synth"] != "Default" else [],
                  opt_directive=c["opt"], power_opt=c["power_opt"], phys_opt=c["phys"], pblock=pb,
                  labels={"arm": arm, "rep": rep, "round": rnd_no, "x": E.key(c)})


def propose(ctx, history, k):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    crr = CR_ROWS.get(dev, 3)
    rep, kk = divmod(k, ROUNDS)
    rnd = random.Random(7000 + 100 * rep + kk)

    def rand_feasible():
        for _ in range(1000):
            c = E.rand_cfg(rnd)
            if feasible(c, luts, crr):
                return c
        return E.DEFAULT

    pid = lambda arm, i: "r%02d_s%d_%s_%d" % (k, rep, arm, i)
    if kk == 0:
        cfgs = [("init", E.DEFAULT)] + [("init", rand_feasible()) for _ in range(2 * E.PER_ARM - 1)]
        return [to_point(pid(a, i), ctx, c, a, rep, kk) for i, (a, c) in enumerate(cfgs)]
    hist = [r for r in history if str(r.get("rep")) == str(rep)]
    obs = [o for o in E.objective(hist) if o.get("x")]
    seen = {o["x"] for o in obs}
    pts = []
    while len(pts) < E.PER_ARM:
        c = rand_feasible()
        if E.key(c) in seen:
            continue
        seen.add(E.key(c))
        pts.append(to_point(pid("rand", len(pts)), ctx, c, "rand", rep, kk))
    train = [o for o in obs if o["arm"] in ("init", "ai")]
    best = sorted(train, key=lambda o: o["obj"])[:5]
    cands = [E.rand_cfg(rnd) for _ in range(4000)]
    for b in best:
        bc = json.loads(b["x"])
        cands += [E.mutate(rnd, bc, rnd.choice([1, 1, 2, 3])) for _ in range(300)]
    uniq = {E.key(c): c for c in cands if feasible(c, luts, crr) and E.key(c) not in seen}
    cands = list(uniq.values())
    mu, sd, model = E.fit_predict(train, cands)
    kappa = 1.0 if kk < 3 else 0.3
    order = sorted(range(len(cands)), key=lambda j: mu[j] - kappa * sd[j])
    chosen = []
    for j in order:
        c = cands[j]
        if any(sum(c[q] != d[q] for q in E.SPACE) < 2 for d in chosen):
            continue
        chosen.append(c)
        if len(chosen) == E.PER_ARM:
            break
    for c in chosen:
        p = to_point(pid("ai", len(pts)), ctx, c, "ai", rep, kk)
        p["labels"]["model"] = model
        pts.append(p)
    return pts


def points(ctx):
    return []


def report(rows, env):
    L = header(META, env, rows)
    L += ["## 3. Results", ""]
    summ = []
    for rep in range(REPS):
        rr = [r for r in rows if str(r.get("rep")) == str(rep)]
        obs = [o for o in E.objective(rr) if o.get("x")]
        if not obs:
            continue
        default = next((o for o in obs if o["arm"] == "init" and o["x"] == E.key(E.DEFAULT)), None)
        curves = {}
        for arm in ("ai", "rand"):
            best = min([o["obj"] for o in obs if o["arm"] == "init"] or [float("inf")])
            cur = []
            for r in range(ROUNDS):
                xs = [o["obj"] for o in obs if o["arm"] == arm and o["round"] == r]
                if xs:
                    best = min(best, min(xs))
                cur.append(best)
            curves[arm] = cur
        tab = [[r, lib.fnum(curves["ai"][r]), lib.fnum(curves["rand"][r])] for r in range(ROUNDS)]
        feas = sorted((o for o in obs if o["feasible"]), key=lambda o: o["cb"])
        models = sorted({r.get("model") for r in rr if r.get("model")})
        L += ["### Replicate %d (model: %s)" % (rep, ", ".join(models) or "—"), "",
              lib.md_table(["Round", "AI", "Random"], tab), ""]
        if feas:
            L.append("- Best: `%s` (%s) = %s B; configuration `%s`" % (feas[0]["pid"], feas[0]["arm"], lib.fnum(feas[0]["cb"]), feas[0]["x"]))
        if default and default["feasible"]:
            L.append("- Default: %s B" % lib.fnum(default["cb"]))
        n_fail = {a: sum(1 for o in obs if o["arm"] == a and not o["feasible"]) for a in ("ai", "rand")}
        L.append("- Failed points or points with WNS<0: AI %d, random %d" % (n_fail["ai"], n_fail["rand"]))
        L.append("")
        a, r = curves["ai"][-1], curves["rand"][-1]
        tgt = min(a, r) * 1.01
        first = {arm: next((i for i, v in enumerate(curves[arm]) if v <= tgt), None) for arm in ("ai", "rand")}
        summ.append({"rep": rep, "ai": a, "rand": r, "default": default["cb"] if default and default["feasible"] else None,
                     "first_ai": first["ai"], "first_rand": first["rand"]})
    L += ["## 4. Hypothesis checks", ""]
    if summ:
        L.append(lib.md_table(["Replicate", "Default", "Best AI", "Best random", "AI/random", "AI round reached", "Random round reached"],
                              [[s["rep"], lib.fnum(s["default"]), lib.fnum(s["ai"]), lib.fnum(s["rand"]),
                                lib.pct(s["ai"] / s["rand"] - 1, 2), s["first_ai"], s["first_rand"]] for s in summ]))
        L.append("")
        h1 = all(s["default"] and min(s["ai"], s["rand"]) < s["default"] for s in summ)
        wins = sum(1 for s in summ if s["ai"] <= s["rand"])
        L.append("- **H1**: %s" % ("✅" if h1 else "❌"))
        L.append("- **H2**: AI better or equal in %d of %d replicates → %s" % (wins, len(summ), "✅" if wins * 3 >= 2 * len(summ) else "❌"))
        fa = [s["first_ai"] for s in summ if s["first_ai"] is not None]
        fr = [s["first_rand"] for s in summ if s["first_rand"] is not None]
        if fa and fr:
            L.append("- **H3**: mean round reached: AI %.1f, random %.1f" % (lib.mean(fa), lib.mean(fr)))
    L.append("")
    return "\n".join(L + failures(rows))
