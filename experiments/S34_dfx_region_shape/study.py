"""S34 - idea 12: the reconfigurable-region shape that minimises the partial bitstreams
of all its modules (DFX)."""
import os
import lib
from studylib import header, failures, ok_rows, pick

META = {
    "id": "S34",
    "title": "Best shape of the reconfigurable region (idea 12)",
    "flow": "dfx",
    "tcl": "dfx.tcl",
    "question": "For one DFX region with several modules (RMs), which shape (width × height, aligned with the frame rows) minimizes the total size of the partials, provided that all RMs fit?",
    "hypotheses": [
        "H1: The partial size (without compression) depends only on the region shape, not on the RM.",
        "H2: The smallest aligned region that fits the largest RM has the lowest total.",
        "H3: With compression, the total also depends on the content of the RMs and the best shape may change.",
    ],
    "independent": "Region width (0.3, 0.5, 0.7, 1.0 of the CR columns) × height (0.5 and 1 CR, aligned) × compression.",
    "controls": "Device, static design, RMs (counter, 4, 12 and 24 lanes).",
    "measured": "Partial size of each RM, whether it fits (Vivado error), total over the RMs.",
}
DEVICES = ["xc7a100t", "xc7a35t", "xc7a50t", "xc7z020"]
RMS = [["cnt", {"LANES": 0}], ["l4", {"LANES": 4, "HETERO": 1}], ["l12", {"LANES": 12, "HETERO": 1}],
       ["l24", {"LANES": 24, "HETERO": 1}]]
WIDTHS = [0.3, 0.5, 0.7, 1.0]
HEIGHTS = [0.5, 1.0]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    pts = []
    base = {"part": part,
            "static_rtl": [os.path.join(lib.RTL, "dfx_static.v")],
            "rm_rtl": [os.path.join(lib.RTL, "dfx_rm.v"), os.path.join(lib.RTL, "lane.v")],
            "rms": RMS, "clock_regions": ["X1Y1", "X0Y1"],
            "drc_downgrade": ["NSTD-1", "UCIO-1"]}
    for w in WIDTHS:
        for h in HEIGHTS:
            for comp in (0, 1):
                cfg = dict(base, col_fraction=w, row_fraction=h, row_offset=0.0,
                           bit_props={"BITSTREAM.GENERAL.COMPRESS": "TRUE" if comp else "FALSE"})
                sid = "w%03d_h%03d" % (int(w * 100), int(h * 100))
                pts.append({"id": "%s_%s" % (sid, "c" if comp else "u"), "device": dev, "cfg": cfg, "variant_props": {},
                            "labels": {"shape": sid, "col_fraction": w, "row_fraction": h, "compress": comp}})
    return pts


def report(rows, env):
    L = header(META, env, rows)
    part = [r for r in ok_rows(rows) if r.get("kind") == "partial"]
    by = {}
    for r in part:
        by.setdefault((r["shape"], int(float(r["compress"]))), {})[r["variant"]] = lib.to_int(r["bin_bytes"])
    tab = []
    tot = {}
    for (s, c), v in sorted(by.items()):
        complete = all(rm[0] in v for rm in RMS)
        t = sum(v.values()) if complete else None
        tot[(s, c)] = t
        tab.append([s, "c" if c else "u"] + [lib.fnum(v.get(rm[0])) for rm in RMS] + [lib.fnum(t) if t else "incomplete"])
    L += ["## Results (partial, bytes)", "", lib.md_table(["Shape", "comp"] + [rm[0] for rm in RMS] + ["Total"], tab), ""]
    for c in (0, 1):
        ok_ = {s: t for (s, cc), t in tot.items() if cc == c and t}
        if ok_:
            b = min(ok_, key=ok_.get)
            L.append("- %s: lowest total %s bytes with shape %s" % ("with compression" if c else "without compression", lib.fnum(ok_[b]), b))
    L.append("")
    return "\n".join(L + failures(rows))
