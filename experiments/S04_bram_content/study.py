"""S04 - effect of block-RAM initial content."""
import lib
from studylib import build_point, header, failures, by_point, verdict, pick, resources

META = {
    "id": "S04",
    "title": "Effect of the initial BRAM content",
    "flow": "build",
    "question": "What effect does the BRAM initialization content (zero, constant, counter, sparse, random) have on the bitstream size without and with compression? What share of the bitstream is BRAM?",
    "hypotheses": [
        "H1: The uncompressed size is independent of the number and content of BRAMs (BRAM content frames are always written).",
        "H2: With compression, a BRAM with zero content costs almost nothing and a random BRAM costs the most (Duhem 2012; Koch 2007).",
        "H3: The cost of each random BRAM36 in the compressed bitstream is about the data written into it (1024 × 32 bits = 4,096 bytes; the parity bits stay zero).",
    ],
    "independent": "BRAM content mode (zero / const / counter / sparse / random) and number of BRAMs (0, 32%, 64%).",
    "controls": "Device (xc7a35t or substitute), fixed logic (10 lanes), Vivado, options.",
    "measured": "Size without/with compression, non-zero frames, gzip, number of BRAMs used.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
MODES = ["zero", "const", "counter", "sparse", "random"]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, brams, _ = resources(ctx, part)
    nb = max(1, int(brams * 0.64))
    # Note: a 0.96*BRAM point (48 banks on xc7a35t) does not fit: Vivado maps a
    # non-power-of-two depth (48K x 32) onto 64 RAMB36. A half-size point is used
    # instead to check whether the content cost scales with the number of BRAMs.
    nb_lo = max(1, nb // 2)
    base = {"LANES": 10, "HETERO": 1, "COUNTER": 1}
    pts = [build_point("nobram", part, dict(base, NBRAM=0), labels={"mode": "none", "nbram": 0}, device=dev)]
    for m in MODES:
        pts.append(build_point("b%d_%s" % (nb, m), part, dict(base, NBRAM=nb),
                               labels={"mode": m, "nbram": nb},
                               mem={"mode": m, "words": nb * 1024, "seed": 40}, device=dev))
    for m in ("zero", "random"):
        pts.append(build_point("b%d_%s" % (nb_lo, m), part, dict(base, NBRAM=nb_lo),
                               labels={"mode": m, "nbram": nb_lo},
                               mem={"mode": m, "words": nb_lo * 1024, "seed": 41}, device=dev))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u, c = by_point(rows, "u"), by_point(rows, "c")
    recs = []
    for p, a in u.items():
        recs.append({"p": p, "mode": a.get("mode"), "nb": lib.to_int(a.get("nbram")),
                     "bram_used": lib.to_float(a.get("bram_used")), "ub": lib.to_int(a["bin_bytes"]),
                     "cb": lib.to_int(c[p]["bin_bytes"]) if p in c else None,
                     "nz": lib.to_float(a.get("nonzero_frac")), "gz": lib.to_float(a.get("gzip"))})
    recs.sort(key=lambda x: (x["nb"] or 0, x["cb"] or 0))
    base = next((x for x in recs if x["mode"] == "none"), None)
    tab = []
    for x in recs:
        d = (x["cb"] - base["cb"]) if (base and x["cb"] and base["cb"]) else None
        tab.append([x["p"], x["mode"], x["nb"], lib.fnum(x["bram_used"], 1), lib.fnum(x["ub"]), lib.fnum(x["cb"]),
                    lib.pct(x["cb"] / x["ub"]) if x["cb"] else "—", lib.fnum(d),
                    lib.fnum(d / x["nb"]) if d is not None and x["nb"] else "—", lib.pct(x["nz"]), lib.pct(x["gz"])])
    L += ["## 3. Results", "",
          lib.md_table(["Point", "Content", "BRAM (parameter)", "BRAM (Vivado)", "Uncompressed (B)", "Compressed (B)",
                        "Ratio", "Δ vs no BRAM (B)", "Δ per BRAM (B)", "Non-zero frames", "gzip"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    h1 = len({x["ub"] for x in recs}) == 1 if len(recs) > 1 else None
    L += ["**H1 – uncompressed independent of BRAM:** %s" % verdict(h1), ""]
    z = next((x for x in recs if x["mode"] == "zero"), None)
    rnd = [x for x in recs if x["mode"] == "random"]
    if z and rnd and base and z["cb"] and base["cb"]:
        r0 = min(rnd, key=lambda x: x["nb"])
        h2 = (z["cb"] - base["cb"]) < 0.2 * (r0["cb"] - base["cb"])
        L.append("**H2 – zero cheap, random expensive:** %s (Δ zero = %s B, Δ random = %s B)" % (
            verdict(h2), lib.fnum(z["cb"] - base["cb"]), lib.fnum(r0["cb"] - base["cb"])))
        per = (r0["cb"] - base["cb"]) / r0["nb"]
        h3 = 0.6 * 4096 <= per <= 1.6 * 4096
        L += ["", "**H3 – cost of each random BRAM36 ≈ its capacity:** %s (%s B per BRAM; data written per bank = 4,096 B)" % (
            verdict(h3), lib.fnum(per)), ""]
        if r0["ub"]:
            L.append("- Share of random BRAM content in the whole uncompressed bitstream: %s of %s B = %s (comparison: Spartan-6 UG380 16 to 22%%, Koch 14%%)." % (
                lib.fnum(r0["cb"] - base["cb"]), lib.fnum(r0["ub"]), lib.pct((r0["cb"] - base["cb"]) / r0["ub"])))
            L.append("")
    # ---- usage cost vs content cost
    L += ["## 5. Analysis: cost of \"use\" against cost of \"content\"", "",
          "The compressed-size difference has two parts: (1) **use** of BRAM (interconnect frames of the BRAM column and routing to them) = zero BRAM − no BRAM; "
          "(2) **content** = random BRAM − zero BRAM with the same count.", ""]
    ut = []
    for nbv in sorted({x["nb"] for x in recs if x["nb"]}):
        zz = next((x for x in recs if x["nb"] == nbv and x["mode"] == "zero"), None)
        rr = next((x for x in recs if x["nb"] == nbv and x["mode"] == "random"), None)
        if zz and rr and base and zz["cb"] and rr["cb"]:
            use = zz["cb"] - base["cb"]; cont = rr["cb"] - zz["cb"]
            ut.append([nbv, lib.fnum(use), lib.fnum(use / nbv), lib.fnum(cont), lib.fnum(cont / nbv),
                       lib.fnum(cont / 404, 0)])
    if ut:
        L += [lib.md_table(["BRAM", "Use cost (B)", "Per BRAM", "Content cost (B)", "Per BRAM",
                            "Frame equivalent (404 B)"], ut), "",
              "- If the content cost per BRAM **drops** when the number of BRAMs doubles, the cost is tied to the **frames of the BRAM column**, not to the BRAM itself: "
              "each BRAM content frame is shared by several blocks, and with the first non-zero bit the whole frame (404 bytes) has to be written.",
              "- If the `sparse` and `random` modes have the same compressed size, MFW only sees \"the whole frame is zero or repeated\" and the entropy inside a frame does not matter to it (gzip shows the difference).", ""]
    L += ["## 6. Summary", "",
          "- This study separates how much of the change in compressed size comes only from the memory **data**, not from the logic.", ""]
    return "\n".join(L + failures(rows))
