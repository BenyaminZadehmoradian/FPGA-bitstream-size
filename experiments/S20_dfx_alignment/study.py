"""S20 - partial bitstreams: pblock height/alignment, compression, RESET_AFTER_RECONFIG."""
import os
import lib
from studylib import header, failures, ok_rows, verdict, pick

META = {
    "id": "S20",
    "title": "Partial bitstream: pblock height and alignment, compression and RESET_AFTER_RECONFIG",
    "flow": "dfx",
    "tcl": "dfx.tcl",
    "question": "How does the partial size (and the reconfiguration time) depend on the alignment of the region with the frame rows? And with compression, does the RM content start to matter?",
    "hypotheses": [
        "H1: Without compression, all RMs of one pblock have partials of the same size (repeat of S07).",
        "H2: A pblock with half a CR height, if inside one CR, has the same number of frames and the same partial size as a pblock with the full height (a frame covers the full height of a CR).",
        "H3: A pblock that crosses a CR boundary about doubles the number of partial frames.",
        "H4: With compression, the partial size depends on the RM content (larger RM → larger partial); blank is the smallest.",
        "H5: RESET_AFTER_RECONFIG changes the partial size (GSR/GRESTORE in the partial).",
    ],
    "independent": "pblock shape (height 1 or 0.5 CR, offset 0, 0.25, 0.5, 0.75 CR) × compression × RESET_AFTER_RECONFIG.",
    "controls": "Device, static design, pblock width (50% of the CR columns), RMs (counter, 4 and 12 lanes, blank).",
    "measured": "Size and frames of partial and full for each RM, md5.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
RMS = [["cnt", {"LANES": 0}], ["l4", {"LANES": 4, "HETERO": 1}], ["l12", {"LANES": 12, "HETERO": 1}]]
SHAPES = [("r100_o00", 1.0, 0.0), ("r050_o00", 0.5, 0.0), ("r050_o25", 0.5, 0.25),
          ("r100_o50", 1.0, 0.5), ("r050_o75", 0.5, 0.75)]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    pts = []
    base = {"part": part,
            "static_rtl": [os.path.join(lib.RTL, "dfx_static.v")],
            "rm_rtl": [os.path.join(lib.RTL, "dfx_rm.v"), os.path.join(lib.RTL, "lane.v")],
            "rms": RMS, "clock_regions": ["X1Y1", "X0Y1"], "col_fraction": 0.5,
            "drc_downgrade": ["NSTD-1", "UCIO-1"]}
    for sid, rf, ro in SHAPES:
        for comp in (0, 1):
            cfg = dict(base, row_fraction=rf, row_offset=ro,
                       bit_props={"BITSTREAM.GENERAL.COMPRESS": "TRUE" if comp else "FALSE"})
            pts.append({"id": "%s_%s" % (sid, "c" if comp else "u"), "device": dev, "cfg": cfg, "variant_props": {},
                        "labels": {"shape": sid, "row_fraction": rf, "row_offset": ro, "compress": comp, "reset": 0}})
    cfg = dict(base, row_fraction=1.0, row_offset=0.0, reset_after_reconfig=1,
               bit_props={"BITSTREAM.GENERAL.COMPRESS": "FALSE"})
    pts.append({"id": "r100_o00_u_reset", "device": dev, "cfg": cfg, "variant_props": {},
                "labels": {"shape": "r100_o00", "row_fraction": 1.0, "row_offset": 0.0, "compress": 0, "reset": 1}})
    return pts


def report(rows, env):
    L = header(META, env, rows)
    ok = ok_rows(rows)
    part = [r for r in ok if r.get("kind") == "partial"]
    tab = [[r["point"], r.get("pblock_range", "")[:34], r["variant"], lib.fnum(r["bin_bytes"]), lib.fnum(r.get("frames")),
            r.get("bin_md5", "")[:8]] for r in sorted(part, key=lambda r: (r["point"], r["variant"]))]
    L += ["## 3. Results (partial)", "", lib.md_table(["Point", "pblock range", "RM", "Size (B)", "Frames", "md5"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    by = {}
    for r in part:
        by.setdefault(r["point"], {})[r["variant"]] = lib.to_int(r["bin_bytes"])
    unc = {p: v for p, v in by.items() if p.endswith("_u")}
    if unc:
        h1 = all(len(set(v.values())) == 1 for v in unc.values())
        L.append("- **H1**: %s" % verdict(h1))
    size = lambda p: min(by.get(p, {}).values()) if by.get(p) else None
    a, h, m = size("r100_o00_u"), size("r050_o00_u"), size("r050_o25_u")
    if a and h:
        L.append("- **H2**: full height %s B, half (bottom) %s B, half (middle) %s B → %s" % (
            lib.fnum(a), lib.fnum(h), lib.fnum(m), verdict(a == h and (m is None or m == a))))
    x1, x2 = size("r100_o50_u"), size("r050_o75_u")
    if a and x1:
        L.append("- **H3**: crossing a CR boundary: full height %s (%s×), half %s (%s×)" % (
            lib.fnum(x1), "%.2f" % (x1 / float(a)), lib.fnum(x2), "%.2f" % (x2 / float(a)) if x2 else "—"))
    comp = {p: v for p, v in by.items() if p.endswith("_c")}
    for p, v in sorted(comp.items()):
        L.append("- **H4** %s: %s" % (p, ", ".join("%s=%s" % (k, lib.fnum(x)) for k, x in sorted(v.items(), key=lambda kv: kv[1]))))
    rs = size("r100_o00_u_reset")
    if a and rs:
        L.append("- **H5**: RESET_AFTER_RECONFIG %s B against %s B (%s)" % (lib.fnum(rs), lib.fnum(a), lib.pct(rs / float(a) - 1, 2)))
    L += ["", "## 5. Summary", "",
          "- If H2 and H3 hold, the design rule is simple: align the reconfigurable region with the clock-region rows; a height of less than one CR saves nothing, and crossing a boundary doubles the cost.", ""]
    return "\n".join(L + failures(rows))
