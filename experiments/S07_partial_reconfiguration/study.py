"""S07 - partial reconfiguration (DFX): partial bitstream size vs RM content and pblock size."""
import os
import lib
from studylib import header, failures, ok_rows, verdict, pick

META = {
    "id": "S07",
    "title": "Partial reconfiguration (DFX): partial bitstream size",
    "flow": "dfx",
    "tcl": "dfx.tcl",
    "question": "What does the partial bitstream size depend on: the RM content or the region (pblock) size?",
    "hypotheses": [
        "H1: In a fixed pblock, all RMs (counter, 4 lanes, 8 lanes and blank) have partial bitstreams of the **same size** (VERSATILE 2025, Duhem 2012).",
        "H2: The partial size grows with the pblock size (number of frames).",
        "H3: The full bitstream of all configurations has the same size.",
    ],
    "independent": "pblock width (25%, 50%, 100% of the SLICE columns of one clock region) × RM.",
    "controls": "Device, static design (locked in each run), Vivado, default bitstream options.",
    "measured": "Partial and full size, number of partial frames, md5.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
RMS = [["cnt", {"LANES": 0}], ["l4", {"LANES": 4, "HETERO": 1}], ["l8", {"LANES": 8, "HETERO": 1}]]
FRACS = [0.25, 0.5, 1.0]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    pts = []
    for f in FRACS:
        cfg = {"part": part,
               "static_rtl": [os.path.join(lib.RTL, "dfx_static.v")],
               "rm_rtl": [os.path.join(lib.RTL, "dfx_rm.v"), os.path.join(lib.RTL, "lane.v")],
               "rms": RMS, "clock_regions": ["X1Y1", "X0Y1", "X1Y2", "X0Y2", "X1Y0", "X0Y0"],
               "col_fraction": f, "drc_downgrade": ["NSTD-1", "UCIO-1"]}
        pts.append({"id": "pblock_%03d" % int(f * 100), "device": dev, "cfg": cfg,
                    "labels": {"col_fraction": f}, "variant_props": {}})
    return pts


def report(rows, env):
    L = header(META, env, rows)
    ok = ok_rows(rows)
    part = next((r["part"] for r in rows if r.get("part")), "—")
    tab = []
    for r in sorted(ok, key=lambda r: (lib.to_float(r.get("col_fraction")) or 0, r.get("kind"), r.get("variant"))):
        tab.append([r["point"], r.get("pblock_range", "")[:40], r["variant"], r.get("kind"), lib.fnum(r["bin_bytes"]),
                    lib.fnum(r.get("frames")), r["bin_md5"][:8]])
    L += ["## 3. Results", "", "Device: `%s`" % part, "",
          lib.md_table(["pblock", "Range", "RM", "Type", "Size (B)", "Frames", "md5"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    parts = [r for r in ok if r.get("kind") == "partial"]
    by_pb = {}
    for r in parts:
        by_pb.setdefault(r["point"], []).append(r)
    h1 = None
    if by_pb:
        h1 = all(len({x["bin_bytes"] for x in v}) == 1 for v in by_pb.values())
        L.append("- **H1** (partial same size in one pblock): %s" % verdict(h1))
        for pb, v in sorted(by_pb.items()):
            L.append("  - %s: %s" % (pb, ", ".join("%s=%s B" % (x["variant"], lib.fnum(x["bin_bytes"])) for x in v)))
    sizes = sorted(((lib.to_float(v[0].get("col_fraction")) or 0, lib.to_int(v[0]["bin_bytes"]), lib.to_int(v[0].get("frames")))
                    for v in by_pb.values()))
    if len(sizes) >= 2:
        h2 = all(sizes[i][1] < sizes[i + 1][1] for i in range(len(sizes) - 1))
        L.append("- **H2** (partial grows with the pblock): %s — %s" % (
            verdict(h2), ", ".join("%d%% → %s B (%s frames)" % (f * 100, lib.fnum(b), lib.fnum(fr)) for f, b, fr in sizes)))
    full = [r for r in ok if r.get("kind") == "full"]
    if full:
        h3 = len({r["bin_bytes"] for r in full}) == 1
        L.append("- **H3** (full same size): %s (%s)" % (verdict(h3), ", ".join(sorted({lib.fnum(r["bin_bytes"]) for r in full}))))
    L += ["", "## 5. Summary", "",
          "- If H1 and H2 hold: in DFX, the RTL has no effect on the partial size (and therefore on the reconfiguration time); only the **shape and location of the region** matter.",
          "- The DFX run needs a Partial Reconfiguration license (free in Vivado ML). If it failed, see the error appendix.", ""]
    return "\n".join(L + failures(rows))
