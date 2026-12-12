"""S06 - implementation noise: same RTL, different placer directives."""
import lib
from studylib import build_point, header, failures, by_point, verdict, pick, resources, lanes_for

META = {
    "id": "S06",
    "title": "Implementation noise: one RTL, different placer directives",
    "flow": "build",
    "question": "If the RTL and the device are fixed and only the place strategy changes, how much does the bitstream size (without/with compression) change? This \"noise floor\" is needed to interpret S01 and S03.",
    "hypotheses": [
        "H1: The uncompressed size is the same in all runs.",
        "H2: The bitstream content (md5) differs between runs.",
        "H3: The compressed size changes only a little (coefficient of variation below 5%); so larger differences in S01 come from the RTL, not from noise.",
    ],
    "independent": "`place_design -directive` (7 values).",
    "controls": "RTL and parameters (50% heterogeneous LUT), device, default route directive, bitstream options.",
    "measured": "Size without/with compression, md5, unique frames, gzip, run time.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
DIRECTIVES = ["Default", "Explore", "ExtraNetDelay_high", "SpreadLogic_high", "AltSpreadLogic_high",
              "ExtraPostPlacementOpt", "WLDrivenBlockPlacement"]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    gen = {"LANES": lanes_for(0.5, luts), "HETERO": 1, "COUNTER": 1}
    return [build_point("place_" + d, part, gen, labels={"place_directive": d}, place=d, device=dev)
            for d in DIRECTIVES]


def report(rows, env):
    L = header(META, env, rows)
    u, c = by_point(rows, "u"), by_point(rows, "c")
    tab = []
    for p, a in u.items():
        b = c.get(p)
        tab.append([a.get("place_directive"), lib.fnum(a.get("lut_pct"), 1) + "%", lib.fnum(a["bin_bytes"]),
                    a["bin_md5"][:8], lib.fnum(b["bin_bytes"]) if b else "—",
                    lib.pct(lib.to_int(b["bin_bytes"]) / lib.to_int(a["bin_bytes"])) if b else "—",
                    lib.pct(lib.to_float(a.get("unique_frac"))), lib.pct(lib.to_float(a.get("gzip"))),
                    lib.fnum(a.get("run_seconds"))])
    L += ["## 3. Results", "", lib.md_table(["directive", "LUT", "Uncompressed (B)", "md5", "Compressed (B)", "Ratio",
                                        "Unique frames", "gzip", "Run time (s)"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    us = [lib.to_int(a["bin_bytes"]) for a in u.values()]
    h1 = len(set(us)) == 1 if len(us) > 1 else None
    L.append("- **H1** (uncompressed identical): %s" % verdict(h1))
    md = {a["bin_md5"] for a in u.values()}
    L.append("- **H2** (content differs): %s (%d distinct md5 out of %d runs)" % (verdict(len(md) > 1 if len(u) > 1 else None), len(md), len(u)))
    cs = [lib.to_int(b["bin_bytes"]) for b in c.values()]
    if len(cs) > 1:
        cv = lib.stdev(cs) / lib.mean(cs)
        L.append("- **H3** (small noise): %s — mean %s B, std. dev. %s B, **CV = %s**, range %s to %s B (%s)" % (
            verdict(cv < 0.05), lib.fnum(lib.mean(cs)), lib.fnum(lib.stdev(cs)), lib.pct(cv, 2),
            lib.fnum(min(cs)), lib.fnum(max(cs)), lib.pct((max(cs) - min(cs)) / min(cs), 2)))
        gz = [lib.to_float(a.get("gzip")) for a in u.values()]
        L.append("- gzip noise: CV = %s" % lib.pct(lib.stdev(gz) / lib.mean(gz), 2))
    groups = {}
    for a in u.values():
        groups.setdefault(a["bin_md5"], []).append(a.get("place_directive"))
    if groups:
        L += ["", "**Groups of identical bitstreams (md5):**", ""]
        for m, ds in groups.items():
            cb = next((lib.to_int(c[p]["bin_bytes"]) for p, a in u.items() if a["bin_md5"] == m and p in c), None)
            L.append("- `%s`: %s → compressed %s B" % (m[:8], ", ".join(ds), lib.fnum(cb)))
        if len(groups) < len(u):
            L.append("")
            L.append("> Vivado is **deterministic**: directives that did not make a different decision on this design without a timing constraint produced byte-for-byte identical bitstreams. "
                     "So \"random noise\" is zero, and every change comes from a **placement decision** (such as spreading the logic).")
    L += ["", "## 5. Summary", "",
          "- The CV of this study is the \"noise floor\": any compressed-size difference in S01/S03 that is much larger than this is attributed to the RTL.", ""]
    return "\n".join(L + failures(rows))
