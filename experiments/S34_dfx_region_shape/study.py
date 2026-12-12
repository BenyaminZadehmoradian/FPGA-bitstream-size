"""S34 - idea 12: the reconfigurable-region shape that minimises the partial bitstreams
of all its modules (DFX)."""
import os
import lib
from studylib import header, failures, ok_rows, pick

META = {
    "id": "S34",
    "title": "بهترین شکل ناحیه‌ی قابل‌تعویض (ایده‌ی ۱۲)",
    "flow": "dfx",
    "tcl": "dfx.tcl",
    "question": "برای یک ناحیه‌ی DFX با چند ماژول (RM)، کدام شکل (پهنا × ارتفاع، هم‌تراز با ردیف frame) مجموع اندازه‌ی partialها را کمینه می‌کند، به شرط اینکه همه‌ی RMها جا شوند؟",
    "hypotheses": [
        "H1: اندازه‌ی partial (بدون compression) فقط به شکل ناحیه بستگی دارد، نه به RM.",
        "H2: کوچک‌ترین ناحیه‌ی هم‌ترازی که بزرگ‌ترین RM را جا می‌دهد، کمترین مجموع را دارد.",
        "H3: با compression، مجموع به محتوای RMها هم بستگی دارد و شکل بهینه ممکن است عوض شود.",
    ],
    "independent": "پهنای ناحیه (۰٫۳، ۰٫۵، ۰٫۷، ۱٫۰ ستون‌های CR) × ارتفاع (۰٫۵ و ۱ CR، هم‌تراز) × compression.",
    "controls": "دیوایس، طراحی static، RMها (شمارنده، ۴، ۱۲ و ۲۴ lane).",
    "measured": "اندازه‌ی partial هر RM، جا شدن یا نشدن (خطای Vivado)، مجموع روی RMها.",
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
        tab.append([s, "c" if c else "u"] + [lib.fnum(v.get(rm[0])) for rm in RMS] + [lib.fnum(t) if t else "ناقص"])
    L += ["## نتایج (partial، بایت)", "", lib.md_table(["شکل", "comp"] + [rm[0] for rm in RMS] + ["مجموع"], tab), ""]
    for c in (0, 1):
        ok_ = {s: t for (s, cc), t in tot.items() if cc == c and t}
        if ok_:
            b = min(ok_, key=ok_.get)
            L.append("- %s: کمترین مجموع %s بایت با شکل %s" % ("با compression" if c else "بدون compression", lib.fnum(ok_[b]), b))
    L.append("")
    return "\n".join(L + failures(rows))
