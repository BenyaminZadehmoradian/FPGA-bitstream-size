"""S01 - same FPGA, different RTL: does the bitstream size change?"""
import lib
from studylib import (build_point, header, failures, by_point, verdict, pick,
                      resources, lanes_for)

META = {
    "id": "S01",
    "title": "One fixed FPGA, different RTLs",
    "flow": "build",
    "question": "If the device stays fixed and only the RTL changes, how much does the bitstream size (without and with compression) change?",
    "hypotheses": [
        "H1: The full bitstream size **without compression** is byte-for-byte identical for all designs and equal to the UG470 number.",
        "H2: The bitstream content (md5) is different for each design, i.e. a fixed size does not mean fixed content.",
        "H3: The bitstream size **with compression** (`BITSTREAM.GENERAL.COMPRESS`) changes between designs and grows with resource usage.",
    ],
    "independent": "Design (8 circuits: empty, counter, three logic levels, DSP, BRAM, mixed), all from one parametric RTL file `experiments/rtl/top.v`.",
    "controls": "Device (xc7a35t or the first installed substitute), Vivado version, default directives, bitstream options; each design in a separate Vivado process.",
    "measured": "`.bin` size without/with compression, md5, number of zero and unique frames, gzip/xz ratio, LUT/FF/BRAM/DSP usage.",
}

DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7s50", "xc7z020"]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, brams, dsps = resources(ctx, part)
    nb = max(1, int(brams * 0.64))
    designs = [
        ("D0_empty", {}, None),
        ("D1_counter", {"COUNTER": 1}, None),
        ("D2_logic25", {"LANES": lanes_for(0.25, luts), "HETERO": 1}, None),
        ("D3_logic50", {"LANES": lanes_for(0.50, luts), "HETERO": 1}, None),
        ("D4_logic75", {"LANES": lanes_for(0.72, luts), "HETERO": 1}, None),
        ("D5_dsp", {"MULT_LANES": max(1, int(dsps * 0.85))}, None),
        ("D6_bram_random", {"NBRAM": nb}, {"mode": "random", "words": nb * 1024, "seed": 6}),
        ("D7_mixed", {"LANES": lanes_for(0.35, luts), "HETERO": 1, "MULT_LANES": max(1, int(dsps * 0.4)),
                      "NBRAM": max(1, int(brams * 0.48)), "COUNTER": 1},
         {"mode": "random", "words": max(1, int(brams * 0.48)) * 1024, "seed": 7}),
    ]
    pts = []
    for name, gen, mem in designs:
        pts.append(build_point(name, part, gen, labels={"design": name, "generics": str(gen)},
                               mem=mem, device=dev))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u, c = by_point(rows, "u"), by_point(rows, "c")
    names = [p for p in dict.fromkeys(r["point"] for r in rows)]
    tab = []
    for p in names:
        a, b = u.get(p), c.get(p)
        if not a:
            continue
        ub = lib.to_int(a["bin_bytes"]); cb = lib.to_int(b["bin_bytes"]) if b else None
        tab.append([p, lib.fnum(a.get("lut_pct"), 1) + "%", lib.fnum(a.get("ff_used")),
                    lib.fnum(a.get("bram_used"), 1), lib.fnum(a.get("dsp_used")),
                    lib.fnum(ub), a["bin_md5"][:8], lib.fnum(cb),
                    lib.pct(cb / ub) if cb and ub else "—",
                    lib.pct(lib.to_float(a.get("nonzero_frac"))), lib.pct(lib.to_float(a.get("unique_frac"))),
                    lib.pct(lib.to_float(a.get("gzip"))), lib.pct(lib.to_float(a.get("xz")))])
    part = next((r["part"] for r in rows if r.get("part")), "—")
    L += ["## 3. Results", "", "Device: `%s`" % part, "",
          lib.md_table(["Design", "LUT", "FF", "BRAM", "DSP", "Uncompressed (B)", "md5",
                        "Compressed (B)", "Ratio", "Non-zero frames", "Unique frames", "gzip", "xz"], tab), "",
          "- \"Ratio\" = compressed size ÷ uncompressed size of the same design.",
          "- \"Non-zero/unique frames\" and gzip/xz are computed on the FDRI data of the uncompressed bitstream (`tools/bitstream_frames.py`).", ""]

    # ---- hypotheses
    L += ["## 4. Hypothesis checks", ""]
    usizes = {p: lib.to_int(r["bin_bytes"]) for p, r in u.items()}
    doc = next((lib.to_int(r.get("doc_bits")) for r in u.values() if r.get("doc_bits")), None)
    h1 = None
    if len(usizes) >= 2:
        h1 = len(set(usizes.values())) == 1
    L.append("**H1 – constant uncompressed size:** %s" % verdict(h1))
    if usizes:
        vals = sorted(set(usizes.values()))
        L.append("")
        L.append("- Distinct sizes observed: %s bytes" % ", ".join(lib.fnum(v) for v in vals))
        if doc:
            L.append("- Documented number (%s): %s bits = %s bytes → %s" % (
                next((r.get("doc_source") for r in u.values() if r.get("doc_source")), ""), lib.fnum(doc),
                lib.fnum(doc / 8), "match ✅" if all(v * 8 == doc for v in vals) else "**mismatch** ❌"))
    md5s = {r["bin_md5"] for r in u.values()}
    h2 = (len(md5s) == len(u)) if len(u) >= 2 else None
    L += ["", "**H2 – content differs:** %s (%d distinct md5 out of %d designs)" % (verdict(h2), len(md5s), len(u)), ""]
    cs = {p: lib.to_int(r["bin_bytes"]) for p, r in c.items()}
    h3 = None
    if len(cs) >= 3:
        h3 = max(cs.values()) > min(cs.values())
        lo = min(cs, key=cs.get); hi = max(cs, key=cs.get)
        L.append("**H3 – compressed size changes:** %s" % verdict(h3))
        L.append("")
        L.append("- Smallest: `%s` with %s bytes; largest: `%s` with %s bytes; largest to smallest ratio: **%.2f×**" % (
            lo, lib.fnum(cs[lo]), hi, lib.fnum(cs[hi]), cs[hi] / cs[lo]))
        xs = [lib.to_float(u[p].get("lut_pct")) for p in cs if p in u]
        ys = [cs[p] for p in cs if p in u]
        r = lib.pearson(xs, ys)
        L.append("- Correlation of compressed size with LUT percentage: r = %s" % (("%.2f" % r) if r is not None else "—"))
        nz = [lib.to_float(u[p].get("nonzero_frac")) for p in cs if p in u]
        r2 = lib.pearson(nz, ys)
        L.append("- Correlation of compressed size with the share of non-zero frames: r = %s" % (("%.2f" % r2) if r2 is not None else "—"))
    L.append("")

    # ---- what it means for configuration time
    if usizes and cs:
        L += ["## 5. Consequence for configuration time (transfer part only, theory)", "",
              "Transfer time = bits ÷ (width × frequency). The fixed part (`TPL` ≤ 5 ms and `TPOR` up to 50 ms in 7-series, DS181) is not in this table and is the same for all designs.", ""]
        tt = []
        for p in names:
            if p in u and p in c:
                ub, cb = usizes[p], cs[p]
                tt.append([p, lib.fnum(ub * 8 / (4 * 50e6) * 1e3, 1), lib.fnum(cb * 8 / (4 * 50e6) * 1e3, 1),
                           lib.fnum(ub * 8 / (32 * 100e6) * 1e3, 2), lib.fnum(cb * 8 / (32 * 100e6) * 1e3, 2)])
        L += [lib.md_table(["Design", "QSPI x4 @50MHz uncompressed (ms)", "QSPI x4 compressed (ms)",
                            "SelectMAP x32 @100MHz (ms)", "SelectMAP compressed (ms)"], tt), ""]

    L += ["## 6. Summary", ""]
    if h1 is not None:
        L.append("- %s" % ("The full bitstream size without compression on one device is **independent of the RTL**."
                           if h1 else "The uncompressed size **differed** between designs; this contradicts the literature and must be checked (bitstream options? tool version?)."))
    if h3:
        L.append("- With compression, the RTL affects the size and therefore the transfer time (up to %.2f times in this set)." % (max(cs.values()) / min(cs.values())))
    L.append("- To judge whether these differences are larger than \"implementation noise\", see the result of S06 (both are side by side in `results/SUMMARY.md`).")
    L.append("")
    return "\n".join(L + failures(rows))
