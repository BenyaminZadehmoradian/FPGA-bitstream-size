"""S18 - random design of experiments over ALL factors jointly (+ noise replicas): the ML dataset."""
import json, random
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, correlations, lanes_for, DEV7_SMALL)

META = {
    "id": "S18",
    "title": "Random design of experiments over all factors together (+ replicates for noise) — machine-learning data",
    "flow": "build",
    "question": "When all factors (RTL, synthesis, implementation, clock constraint, floorplan) change together, which have the largest share in the compressed size? How accurately does a machine-learning model predict it from data available before bitstream generation? What is the noise floor (same configuration, same-size RTL with another seed)?",
    "hypotheses": [
        "H1: The uncompressed size is constant at all points.",
        "H2: The noise floor (CV of twelve replicates with different SEED) is below 1%.",
        "H3: Resources (LUT/FF/BRAM/DSP) explain more than 80% of the variance of the compressed size (R² of a linear model).",
        "H4: Adding footprint features (column×CR) and implementation settings significantly reduces the prediction error (in `run.py ml`).",
    ],
    "independent": "Random sample (fixed seed 2026) of: LANES, HETERO, MULT_LANES, NBRAM and its content, MEM_N/MEM_STYLE, SR_N, SEED, synthesis directive, opt, power_opt, place, phys_opt, route, clock period, pblock (fill, height, alignment).",
    "controls": "Device (xc7a35t), Vivado, bitstream options.",
    "measured": "All columns: resources, WNS/TNS, power, placement/routing column×CR, non-zero frames, size without/with compression.",
}
DEVICES = DEV7_SMALL
N_POINTS = 160
N_NOISE = 12
SYNTH = ["Default", "AreaOptimized_high", "PerformanceOptimized", "AlternateRoutability", "RuntimeOptimized"]
OPT = ["", "Explore", "ExploreArea", "RuntimeOptimized"]
PLACE = ["Default", "Explore", "ExtraNetDelay_high", "AltSpreadLogic_high", "SpreadLogic_low",
         "WLDrivenBlockPlacement", "ExtraTimingOpt"]
PHYS = ["", "Explore", "AggressiveExplore"]
ROUTE = ["Default", "Explore", "AggressiveExplore", "NoTimingRelaxation"]
CLOCK = [0, 20, 10, 6, 4]
CR_ROWS = {"xc7a35t": 3, "xc7a50t": 3, "xc7a100t": 4, "xc7z020": 3}


def sample(rnd, luts, cr_rows):
    c = {
        "lanes_frac": round(rnd.uniform(0.02, 0.5), 3), "hetero": rnd.choice([0, 1]),
        "mult": rnd.choice([0, 4, 16, 32]), "nbram": rnd.choice([0, 0, 2, 8, 16]),
        "mem_mode": rnd.choice(["zero", "random", "sparse"]), "mem_n": rnd.choice([0, 2, 4]),
        "mem_style": rnd.choice([0, 1]), "sr_n": rnd.choice([0, 16, 64]), "seed": rnd.randint(0, 9999),
        "synth": rnd.choice(SYNTH), "opt": rnd.choice(OPT), "power_opt": rnd.choice([0, 0, 1]),
        "place": rnd.choice(PLACE), "phys": rnd.choice(PHYS), "route": rnd.choice(ROUTE),
        "clock": rnd.choice(CLOCK), "pb": None,
    }
    if rnd.random() < 0.5:
        pb = {"fill": rnd.choice([0.5, 0.7, 0.9]), "rows_cr": rnd.choice([0.5, 1, 2, 0]),
              "y0_cr": rnd.choice([0, 0, 0.5])}
        if c["nbram"] + c["mem_n"] > 6 or c["mult"] > 16:
            pb["rows_cr"] = max(pb["rows_cr"], 1) if pb["rows_cr"] else 0
        need = (c["lanes_frac"] * luts + 2000) / 4.0 / pb["fill"]
        rows = pb["rows_cr"] or cr_rows
        if pb["y0_cr"] + rows <= cr_rows and need < 0.8 * (luts / 4.0) * rows / cr_rows:
            c["pb"] = pb
    return c


def to_point(pid, part, dev, luts, c, labels):
    gen = {"LANES": lanes_for(c["lanes_frac"], luts), "HETERO": c["hetero"], "SEED": c["seed"],
           "MULT_LANES": c["mult"], "NBRAM": c["nbram"], "MEM_N": c["mem_n"], "MEM_DEPTH": 512,
           "MEM_STYLE": c["mem_style"], "SR_N": c["sr_n"], "SR_LEN": 64}
    mem = {"mode": c["mem_mode"], "words": max(1, c["nbram"]) * 1024, "seed": c["seed"]} if c["nbram"] else None
    lab = dict(labels, x=json.dumps(c, sort_keys=True), mem_mode=c["mem_mode"] if c["nbram"] else "")
    return point2(pid, part, gen, mem=mem, device=dev, place=c["place"], route=c["route"],
                  clock_period=c["clock"], synth_args=["-directive", c["synth"]] if c["synth"] != "Default" else [],
                  opt_directive=c["opt"], power_opt=c["power_opt"], phys_opt=c["phys"],
                  pblock=dict(c["pb"], mode="slices") if c["pb"] else None, labels=lab)


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    rnd = random.Random(2026)
    pts = [to_point("doe_%03d" % i, part, dev, luts, sample(rnd, luts, CR_ROWS.get(dev, 3)), {"block": "doe"})
           for i in range(N_POINTS)]
    ref = {"lanes_frac": 0.3, "hetero": 1, "mult": 16, "nbram": 8, "mem_mode": "random", "mem_n": 2, "mem_style": 0,
           "sr_n": 16, "seed": 0, "synth": "Default", "opt": "", "power_opt": 0, "place": "Default", "phys": "",
           "route": "Default", "clock": 10, "pb": None}
    for s in range(N_NOISE):
        pts.append(to_point("noise_%02d" % s, part, dev, luts, dict(ref, seed=s + 1), {"block": "noise"}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    doe = [x for x in recs if x["a"].get("block") == "doe" and x["cb"]]
    noise = [x for x in recs if x["a"].get("block") == "noise" and x["cb"]]
    L += ["## 3. Results", "", "- Successful DoE points: %d of %d; noise replicates: %d" % (
        len(doe), N_POINTS, len(noise)), ""]
    if doe:
        cs = [x["cb"] for x in doe]
        L.append("- Compressed size: min %s, max %s, mean %s B" % (lib.fnum(min(cs)), lib.fnum(max(cs)), lib.fnum(lib.mean(cs))))
        L.append("")
        L += correlations(doe)
    L += ["## 4. Hypothesis checks", ""]
    us = {x["ub"] for x in recs if x["ub"]}
    L.append("- **H1**: %s (%s)" % ("✅" if len(us) == 1 else "❌", ", ".join(lib.fnum(u) for u in sorted(us))))
    if len(noise) >= 3:
        cs = [x["cb"] for x in noise]
        cv = lib.stdev(cs) / lib.mean(cs)
        L.append("- **H2** noise floor: CV = %s, range = %s (n = %d) → %s" % (
            lib.pct(cv, 2), lib.pct((max(cs) - min(cs)) / float(min(cs)), 2), len(cs), "✅" if cv < 0.01 else "❌"))
    if len(doe) >= 10:
        # tiny least-squares on resources (pure python, normal equations)
        X = [[1.0, x["lut"] or 0, x["ff"] or 0, x["bram"] or 0, x["dsp"] or 0] for x in doe]
        y = [float(x["cb"]) for x in doe]
        beta = lstsq(X, y)
        if beta:
            pred = [sum(b * v for b, v in zip(beta, row)) for row in X]
            my = lib.mean(y)
            r2 = 1 - sum((a - b) ** 2 for a, b in zip(y, pred)) / sum((a - my) ** 2 for a in y)
            L.append("- **H3** R² of the linear model (LUT, FF, BRAM, DSP) = %.3f → %s; coefficients (B per unit): LUT %s, FF %s, BRAM %s, DSP %s" % (
                r2, "✅" if r2 > 0.8 else "❌", lib.fnum(beta[1], 1), lib.fnum(beta[2], 1), lib.fnum(beta[3]), lib.fnum(beta[4])))
    L += ["- **H4**: checked with `python3 experiments/run.py ml` (`experiments/ml/results/report.md`).", ""]
    return "\n".join(L + failures(rows))


def lstsq(X, y, ridge=1e-6):
    n = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) + (ridge if i == j else 0) for j in range(n)] for i in range(n)]
    b = [sum(r[i] * t for r, t in zip(X, y)) for i in range(n)]
    for i in range(n):           # Gauss-Jordan
        p = max(range(i, n), key=lambda k: abs(A[k][i]))
        if abs(A[p][i]) < 1e-12:
            return None
        A[i], A[p], b[i], b[p] = A[p], A[i], b[p], b[i]
        for k in range(n):
            if k != i:
                fct = A[k][i] / A[i][i]
                A[k] = [a - fct * c for a, c in zip(A[k], A[i])]
                b[k] -= fct * b[i]
    return [b[i] / A[i][i] for i in range(n)]
