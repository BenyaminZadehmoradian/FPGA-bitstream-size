"""S24 - placement noise: does a floorplan make the bitstream size predictable?"""
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, lanes_for, MEM_RANDOM, DEV7)

META = {
    "id": "S24",
    "title": "Placement noise with and without a floorplan",
    "flow": "build",
    "question": "S18 showed that the same configuration with another seed (same-size RTL) gives up to 68% different compressed size. Does an aligned pblock reduce this spread?",
    "hypotheses": [
        "H1: With free placement, the CV of the compressed size is above 5% (repeat of S18).",
        "H2: With an aligned pblock, the CV is less than half of the free case.",
        "H3: The mean with a pblock is lower than the free mean (repeat of S10 with 10 samples), and the difference is significant (Welch t, p < 0.01).",
    ],
    "independent": "Seed (10 values) × placement (free, full-height pblock, aligned one-CR pblock) × design (12% lanes, mixed).",
    "controls": "Device xc7a100t, 10 ns clock, default directives.",
    "measured": "Compressed size, column×CR, WNS; mean, standard deviation, CV, range.",
}
DEVICES = DEV7
SEEDS = list(range(1, 11))


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    designs = [("l12", {"LANES": lanes_for(0.12, luts), "HETERO": 1}, None),
               ("mix", {"LANES": lanes_for(0.05, luts), "HETERO": 1, "MULT_LANES": 8, "NBRAM": 4,
                        "MEM_N": 2, "MEM_DEPTH": 512}, MEM_RANDOM(4))]
    modes = [("free", None), ("pb_full", {"mode": "slices", "fill": 0.7, "rows_cr": 0}),
             ("pb_r1", {"mode": "slices", "fill": 0.7, "rows_cr": 1})]
    pts = []
    for dn, gen, mem in designs:
        for mid, pb in modes:
            for s in SEEDS:
                pts.append(point2("%s_%s_s%02d" % (dn, mid, s), part, dict(gen, SEED=s), mem=mem, device=dev,
                                  clock_period=10, pblock=pb, labels={"design": dn, "mode": mid, "seed": s}))
    return pts


def welch(a, b):
    import math
    ma, mb, va, vb = lib.mean(a), lib.mean(b), lib.stdev(a) ** 2, lib.stdev(b) ** 2
    t = (ma - mb) / math.sqrt(va / len(a) + vb / len(b))
    df = (va / len(a) + vb / len(b)) ** 2 / ((va / len(a)) ** 2 / (len(a) - 1) + (vb / len(b)) ** 2 / (len(b) - 1))
    try:
        from scipy.stats import t as tdist
        p = 2 * tdist.sf(abs(t), df)
    except Exception:
        p = math.erfc(abs(t) / math.sqrt(2))      # normal approximation
    return t, df, p


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## 3. Results", ""]
    tab, stats = [], {}
    for d in sorted({x["a"].get("design") for x in recs}):
        for m in ("free", "pb_full", "pb_r1"):
            cs = [x["cb"] for x in recs if x["a"].get("design") == d and x["a"].get("mode") == m and x["cb"]]
            cc = [x["colcr"] for x in recs if x["a"].get("design") == d and x["a"].get("mode") == m and x["colcr"]]
            ws = [x["wns"] for x in recs if x["a"].get("design") == d and x["a"].get("mode") == m and x["wns"] is not None]
            if len(cs) < 2:
                continue
            stats[(d, m)] = cs
            tab.append([d, m, len(cs), lib.fnum(lib.mean(cs)), lib.fnum(lib.stdev(cs)), lib.pct(lib.stdev(cs) / lib.mean(cs), 2),
                        lib.fnum(min(cs)), lib.fnum(max(cs)), lib.pct((max(cs) - min(cs)) / float(min(cs)), 1),
                        lib.fnum(lib.mean(cc), 1) if cc else "—", lib.fnum(min(ws), 2) if ws else "—"])
    L += [lib.md_table(["Design", "Placement", "n", "Mean (B)", "Std. dev.", "CV", "Min", "Max", "Range",
                        "Mean column×CR", "Lowest WNS"], tab), "", "## 4. Hypothesis checks", ""]
    for d in sorted({k[0] for k in stats}):
        fr = stats.get((d, "free"))
        if not fr:
            continue
        cvf = lib.stdev(fr) / lib.mean(fr)
        L.append("- **H1** (%s): free CV = %s → %s" % (d, lib.pct(cvf, 2), "✅" if cvf > 0.05 else "❌"))
        for m in ("pb_full", "pb_r1"):
            pb = stats.get((d, m))
            if not pb:
                continue
            cvp = lib.stdev(pb) / lib.mean(pb)
            t, df, p = welch(fr, pb)
            L.append("- **H2** (%s/%s): CV %s against %s → %s" % (d, m, lib.pct(cvp, 2), lib.pct(cvf, 2), "✅" if cvp < cvf / 2 else "❌"))
            L.append("- **H3** (%s/%s): mean %s against %s B (%s), Welch t = %.2f, p = %.2g → %s" % (
                d, m, lib.fnum(lib.mean(pb)), lib.fnum(lib.mean(fr)), lib.pct(lib.mean(pb) / lib.mean(fr) - 1, 1), t, p,
                "✅" if lib.mean(pb) < lib.mean(fr) and p < 0.01 else "❌"))
    L.append("")
    return "\n".join(L + failures(rows))
