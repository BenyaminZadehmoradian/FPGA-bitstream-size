"""S10 - configuration-aware floorplanning: pblock area, shape, alignment and location."""
import lib
from studylib import (point2, header, failures, verdict, pick, resources, lanes_for, ofat_rows, ofat_table,
                      correlations, MEM_RANDOM, DEV7, DEVUS, LUT_PER_LANE)

META = {
    "id": "S10",
    "title": "Configuration-aware placement: pblock area, shape, alignment and location",
    "flow": "build",
    "question": "If the same design is gathered with a pblock into a compact region aligned with the frame rows, how much smaller does the compressed bitstream (and the configuration time) become, and what does it cost in timing?",
    "hypotheses": [
        "H1: The uncompressed size is constant at all points.",
        "H2: A compact, aligned pblock (height = one clock region) reduces the compressed size compared with free placement.",
        "H3: At equal area, a pblock that crosses a clock-region boundary (not aligned) is larger than an aligned pblock.",
        "H4: A shorter and wider pblock (0.25 or 0.5 of a CR height) touches more columns and is larger than an aligned pblock with the full height of one CR.",
        "H5: The compressed size is strongly correlated with the number of (column × clock region) touched by logic and routing (r > 0.9).",
        "H6: The pblock location (left/middle, CR row) has a small effect at equal area and shape (< 2%).",
        "H7: Compaction has a timing cost (WNS gets worse) that grows with the fill.",
    ],
    "independent": "pblock: fill (0.5/0.7/0.9), height in CRs (0.25/0.5/1/2/all), vertical offset (0 or 0.5 CR), horizontal location and CR row, CONTAIN_ROUTING; × 3 designs (5% and 12% LUT, and mixed with DSP/BRAM); + a subset on UltraScale+.",
    "controls": "RTL of each design, device, default directives, 10 ns clock, bitstream options.",
    "measured": "Size without/with compression, non-zero frames, touched column×CR (placement and routing), WNS, power, pblock range.",
}
DEVICES = DEV7
CR_ROWS = {"xc7a100t": 4, "xc7a75t": 4, "xc7a50t": 3, "xc7a35t": 3, "xc7z020": 3}

SHAPES = [  # id, pblock spec (None = free placement)
    ("free", None),
    ("fill50_r1", {"fill": 0.5, "rows_cr": 1}),
    ("fill70_r1", {"fill": 0.7, "rows_cr": 1}),
    ("fill90_r1", {"fill": 0.9, "rows_cr": 1}),
    ("fill70_r025", {"fill": 0.7, "rows_cr": 0.25}),
    ("fill70_r05", {"fill": 0.7, "rows_cr": 0.5}),
    ("fill70_r2", {"fill": 0.7, "rows_cr": 2}),
    ("fill70_full", {"fill": 0.7, "rows_cr": 0}),
    ("fill70_r1_mis", {"fill": 0.7, "rows_cr": 1, "y0_cr": 0.5}),
    ("fill70_r05_mis", {"fill": 0.7, "rows_cr": 0.5, "y0_cr": 0.75}),
    ("fill70_r1_mid", {"fill": 0.7, "rows_cr": 1, "x0_frac": 0.5}),
    ("fill70_r1_row1", {"fill": 0.7, "rows_cr": 1, "cr_row": 1}),
    ("fill70_r1_contain", {"fill": 0.7, "rows_cr": 1, "contain_routing": 1}),
]
US_SHAPES = ["free", "fill70_r1", "fill70_r05", "fill70_r1_mis", "fill70_full"]


def designs(luts):
    return [
        ("l05", {"LANES": lanes_for(0.05, luts), "HETERO": 1}, None),
        ("l12", {"LANES": lanes_for(0.12, luts), "HETERO": 1}, None),
        ("mix", {"LANES": lanes_for(0.05, luts), "HETERO": 1, "MULT_LANES": 8, "NBRAM": 4,
                 "MEM_N": 2, "MEM_DEPTH": 512}, MEM_RANDOM(4)),
    ]


def feasible(gen, spec, slices, cr_rows):
    if not spec:
        return True
    need = (gen.get("LANES", 0) * LUT_PER_LANE + 400) / 4.0 / spec["fill"]
    rows = spec["rows_cr"] or cr_rows
    cap = slices * min(1.0, rows / float(cr_rows)) * (1 - spec.get("x0_frac", 0))
    if spec.get("cr_row", 0) + spec.get("y0_cr", 0) + rows > cr_rows + 1e-9:
        return False
    return need <= 0.85 * cap


def points(ctx):
    pts = []
    part, dev = pick(ctx, DEVICES)
    if part:
        luts, _, _ = resources(ctx, part)
        slices = lib.to_int(ctx.info(part).get("slices")) or luts // 4
        for dname, gen, mem in designs(luts):
            for sid, spec in SHAPES:
                if not feasible(gen, spec, slices, CR_ROWS.get(dev, 4)):
                    continue
                pts.append(point2("%s_%s" % (dname, sid), part, gen, mem=mem, device=dev, clock_period=10,
                                  labels={"design": dname, "shape": sid, "family": "7"},
                                  pblock=dict(spec, mode="slices") if spec else None))
    upart, udev = pick(ctx, DEVUS)
    if upart:
        luts, _, _ = resources(ctx, upart)
        gen = {"LANES": lanes_for(0.05, luts), "HETERO": 1}
        for sid, spec in SHAPES:
            if sid in US_SHAPES:
                pts.append(point2("us_l05_%s" % sid, upart, gen, device=udev, clock_period=10,
                                  labels={"design": "us_l05", "shape": sid, "family": "US+"},
                                  pblock=dict(spec, mode="slices") if spec else None))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## 3. Results", ""]
    by_d = {}
    for x in recs:
        by_d.setdefault(x["a"].get("design"), []).append(x)
    checks = {"H2": [], "H3": [], "H4": [], "H6": [], "H7": []}
    for d, xs in sorted(by_d.items()):
        free = next((x for x in xs if x["a"].get("shape") == "free"), None)
        if free and free["cb"]:
            for x in xs:
                if x["cb"]:
                    x["delta"] = x["cb"] / float(free["cb"]) - 1
        part = xs[0]["a"].get("part", "")
        L += ["### Design `%s` on `%s`" % (d, part), "",
              ofat_table(xs, ["shape", "pb_range"], sort="cb"), ""]
        L += correlations(xs)
        S = {x["a"].get("shape"): x for x in xs if x["cb"]}
        g = lambda k: S.get(k, {}).get("cb")
        if g("free") and g("fill70_r1"):
            checks["H2"].append((d, g("fill70_r1") < g("free"), g("fill70_r1") / float(g("free")) - 1))
        if g("fill70_r1") and g("fill70_r1_mis"):
            checks["H3"].append((d, g("fill70_r1_mis") > g("fill70_r1"), g("fill70_r1_mis") / float(g("fill70_r1")) - 1))
        for k in ("fill70_r05", "fill70_r025"):
            if g("fill70_r1") and g(k):
                checks["H4"].append(("%s/%s" % (d, k), g(k) > g("fill70_r1"), g(k) / float(g("fill70_r1")) - 1))
        for k in ("fill70_r1_mid", "fill70_r1_row1"):
            if g("fill70_r1") and g(k):
                dd = g(k) / float(g("fill70_r1")) - 1
                checks["H6"].append(("%s/%s" % (d, k), abs(dd) < 0.02, dd))
        w = [(S[k]["a"].get("pb_fill"), S[k]["wns"]) for k in ("free", "fill50_r1", "fill70_r1", "fill90_r1")
             if k in S and S[k]["wns"] is not None]
        if len(w) >= 3:
            checks["H7"].append((d, None, w))
    L += ["## 4. Hypothesis checks", ""]
    us = {x["ub"] for x in recs if x["ub"] and x["a"].get("family") == "7"}
    L.append("- **H1** (uncompressed constant, 7-series): %s (%s)" % (verdict(len(us) == 1) if us else verdict(None),
                                                         ", ".join(lib.fnum(u) for u in sorted(us))))
    for h, title in (("H2", "aligned pblock smaller than free"), ("H3", "misaligned larger than aligned"),
                     ("H4", "short and wide larger than one full CR"), ("H6", "location has a small effect (< 2%)")):
        c = checks[h]
        if not c:
            L.append("- **%s** (%s): %s" % (h, title, verdict(None)))
            continue
        ok = all(v for _, v, _ in c)
        L.append("- **%s** (%s): %s — %s" % (h, title, verdict(ok),
                                            "; ".join("%s: %s" % (d, lib.pct(dd, 2)) for d, _, dd in c)))
    pooled = [x for x in recs if x["cb"] and x["colcr"] and x["a"].get("family") == "7"]
    if len(pooled) >= 5:
        per = []
        for d, xs in by_d.items():
            xs = [x for x in xs if x["cb"] and x["colcr"]]
            if len(xs) >= 4:
                per.append((d, lib.pearson([x["colcr"] for x in xs], [x["cb"] for x in xs])))
        ok = all(r is not None and r > 0.9 for _, r in per) if per else None
        L.append("- **H5** (correlation with column×CR > 0.9): %s — %s" % (
            verdict(ok), "; ".join("%s: r = %s" % (d, "%.3f" % r if r is not None else "—") for d, r in per)))
    for d, _, w in checks["H7"]:
        L.append("- **H7** (%s): WNS by fill: %s" % (d, ", ".join("%s → %s ns" % (
            "free" if f in (None, "") else f, lib.fnum(v, 3)) for f, v in w)))
    L += ["", "## 5. Summary", "",
          "- If H2 to H5 hold, \"configuration-aware placement\" is a real lever: the same RTL, with one placement constraint, has a smaller compressed bitstream and a shorter configuration time. This is the main pillar of the paper.",
          "- The table above also shows the cost (WNS and power); every claim must report both sides.",
          "- The comparison with UltraScale+ shows whether the effect depends on the frame height (one CR).", ""]
    return "\n".join(L + failures(rows))
