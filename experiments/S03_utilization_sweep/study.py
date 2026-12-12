"""S03 - compression vs. utilisation and vs. content diversity."""
import lib
from studylib import build_point, header, failures, by_point, verdict, pick, resources, lanes_for

META = {
    "id": "S03",
    "title": "Resource-usage sweep: compression against utilization and content diversity",
    "flow": "build",
    "question": "How does the compressed bitstream size change with the percentage of resources used? And does repeating identical (homogeneous) logic compress better than heterogeneous logic (finding of Iša 2017)?",
    "hypotheses": [
        "H1: The uncompressed size is constant at all points.",
        "H2: The compressed size (Xilinx's own MFW) grows monotonically with utilization and is strongly correlated with it (r > 0.9).",
        "H3: The gzip ratio on the FDRI data is also strongly correlated with utilization (Yan 2017: r ≈ 0.98).",
        "H4: At equal utilization, a homogeneous design (identical lanes) compresses better than a heterogeneous design.",
        "H5: Xilinx's own compression saturates at high utilization (close to 100% of the original size).",
    ],
    "independent": "Number of lanes (0 to about 80% LUT) × style (homogeneous / heterogeneous).",
    "controls": "Device (xc7a100t or substitute), Vivado, directives, no BRAM and no DSP.",
    "measured": "LUT%, size without/with compression, non-zero/unique frames, gzip, xz.",
}

DEVICES = ["xc7a100t", "xc7a75t", "xc7a50t", "xc7a35t", "xc7z020"]
FRACS = [0.0, 0.02, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for style, het in (("homo", 0), ("hetero", 1)):
        for f in FRACS:
            n = lanes_for(f, luts)
            gen = {"LANES": n, "HETERO": het, "COUNTER": 1}
            pid = "%s_%02d" % (style, int(round(f * 100)))
            pts.append(build_point(pid, part, gen, labels={"style": style, "target_frac": f, "lanes": n},
                                   device=dev))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u, c = by_point(rows, "u"), by_point(rows, "c")
    recs = []
    for p, a in u.items():
        b = c.get(p)
        ub = lib.to_int(a["bin_bytes"])
        recs.append({"p": p, "style": a.get("style"), "lanes": lib.to_int(a.get("lanes")),
                     "lut": lib.to_float(a.get("lut_pct")), "ub": ub,
                     "cb": lib.to_int(b["bin_bytes"]) if b else None,
                     "nz": lib.to_float(a.get("nonzero_frac")), "uq": lib.to_float(a.get("unique_frac")),
                     "gz": lib.to_float(a.get("gzip")), "xz": lib.to_float(a.get("xz"))})
    recs.sort(key=lambda x: (x["style"] or "", x["lanes"] or 0))
    tab = [[x["p"], x["lanes"], lib.fnum(x["lut"], 1) + "%", lib.fnum(x["ub"]), lib.fnum(x["cb"]),
            lib.pct(x["cb"] / x["ub"]) if x["cb"] else "—", lib.pct(x["nz"]), lib.pct(x["uq"]),
            lib.pct(x["gz"]), lib.pct(x["xz"])] for x in recs]
    part = next((r["part"] for r in rows if r.get("part")), "—")
    L += ["## 3. Results", "", "Device: `%s`" % part, "",
          lib.md_table(["Point", "Lanes", "LUT", "Uncompressed (B)", "Compressed (B)", "MFW ratio",
                        "Non-zero frames", "Unique frames", "gzip", "xz"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    h1 = len({x["ub"] for x in recs}) == 1 if len(recs) > 1 else None
    L.append("**H1 – constant uncompressed size:** %s" % verdict(h1))
    L.append("")
    for style in ("homo", "hetero"):
        s = [x for x in recs if x["style"] == style and x["cb"]]
        if len(s) < 3:
            continue
        r_mfw = lib.pearson([x["lut"] for x in s], [x["cb"] / x["ub"] for x in s])
        r_gz = lib.pearson([x["lut"] for x in s], [x["gz"] for x in s])
        f_gz = lib.linfit([x["lut"] for x in s], [x["gz"] for x in s])
        f_mfw = lib.linfit([x["lut"] for x in s], [x["cb"] / x["ub"] for x in s])
        L.append("**Style %s:**" % ("homogeneous" if style == "homo" else "heterogeneous"))
        L.append("")
        L.append("- H2: r(LUT%%, MFW ratio) = %s → %s" % ("%.3f" % r_mfw if r_mfw is not None else "—",
                                                    verdict(r_mfw is not None and r_mfw > 0.9) if r_mfw is not None else verdict(None)))
        if f_mfw:
            L.append("  - Fit: ratio ≈ %.3f + %.4f × LUT%% (R² = %.3f)" % f_mfw)
        L.append("- H3: r(LUT%%, gzip) = %s → %s" % ("%.3f" % r_gz if r_gz is not None else "—",
                                                verdict(r_gz is not None and r_gz > 0.9) if r_gz is not None else verdict(None)))
        if f_gz:
            L.append("  - Fit: gzip ≈ %.3f + %.4f × LUT%% (R² = %.3f). Comparison: Yan 2017 on Zynq: 0.005 + 0.0023 × LUT%%." % f_gz)
        top = max(s, key=lambda x: x["lut"] or 0)
        L.append("- H5: at the highest utilization (%.1f%% LUT) the MFW ratio = %s → %s" % (
            top["lut"] or 0, lib.pct(top["cb"] / top["ub"]), "saturated" if top["cb"] / top["ub"] > 0.9 else "not yet saturated"))
        L.append("")
    # H4 - matched points
    het = {round(x["lut"] or 0): x for x in recs if x["style"] == "hetero" and x["cb"]}
    pairs = []
    for x in [r for r in recs if r["style"] == "homo" and r["cb"] and (r["lut"] or 0) > 1]:
        best = min((h for h in het.values()), key=lambda h: abs((h["lut"] or 0) - (x["lut"] or 0)), default=None)
        if best and abs((best["lut"] or 0) - (x["lut"] or 0)) <= 3:
            pairs.append((x, best))
    if pairs:
        diff = [(h["cb"] / h["ub"]) - (o["cb"] / o["ub"]) for o, h in pairs]
        gdiff = [h["gz"] - o["gz"] for o, h in pairs]
        # verdict on the bitstream's own compressor (MFW); gzip shown as a second view (review Q9)
        h4 = sum(1 for d in diff if d > 0) > len(diff) / 2
        h4g = sum(1 for d in gdiff if d > 0) > len(gdiff) / 2
        L.append("**H4 – homogeneous compresses better than heterogeneous:** with MFW (the bitstream's own compressor) %s; with gzip %s" % (verdict(h4), verdict(h4g)))
        L += ["", lib.md_table(["LUT% homo.", "LUT% hetero.", "MFW homo.", "MFW hetero.", "gzip homo.", "gzip hetero."],
                               [[lib.fnum(o["lut"], 1), lib.fnum(h["lut"], 1), lib.pct(o["cb"] / o["ub"]),
                                 lib.pct(h["cb"] / h["ub"]), lib.pct(o["gz"]), lib.pct(h["gz"])] for o, h in pairs]),
              "", "- Mean difference (hetero. − homo.): MFW %s, gzip %s" % (lib.pct(lib.mean(diff), 2), lib.pct(lib.mean(gdiff), 2)), ""]
    L += ["## 5. Summary", "",
          "- This study determines how well utilization predicts the compressed size, and separates the effect of \"content diversity\" from \"amount of resources\".",
          "- If H4 holds, Iša's explanation (repeated IP → better compression) is also seen on a controlled device.", ""]
    return "\n".join(L + failures(rows))
