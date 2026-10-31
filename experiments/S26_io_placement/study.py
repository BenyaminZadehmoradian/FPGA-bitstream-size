"""S26 - pin placement relative to the logic (Tan & DeMara 2006: put the signals on one edge, near the logic)."""
import lib
from studylib import (point2, header, failures, ofat_rows, ofat_table, correlations, resources, lanes_for)

META = {
    "id": "S26",
    "title": "محل پایه‌های I/O نسبت به منطق (با و بدون floorplan)",
    "flow": "build",
    "question": "Tan و DeMara (2006) پیشنهاد کردند سیگنال‌های خارجی روی یک لبه و نزدیک منطق قرار گیرند تا مسیرها ستون‌های کمتری را لمس کنند. اثر محل پایه‌ها (نزدیک، دور، پراکنده، آزاد) روی اندازه‌ی فشرده چقدر است و آیا با pblock تغییر می‌کند؟",
    "hypotheses": [
        "H1: پایه‌های نزدیک به ناحیه‌ی منطق (همان clock region) کوچک‌ترین اندازه‌ی فشرده را می‌دهند؛ پراکنده بزرگ‌ترین.",
        "H2: اثر محل پایه‌ها با pblock بیشتر است (مسیرها از ناحیه‌ی فشرده تا پایه‌های دور ستون‌های تازه لمس می‌کنند).",
        "H3: اثر با تعداد ستون×CR مسیریابی توضیح داده می‌شود.",
    ],
    "independent": "محل پایه‌ها (آزاد، نزدیک X0Y0، دورترین clock region، پراکنده) × جایابی (آزاد، pblock یک CR هم‌تراز در گوشه‌ی X0Y0) × پهنای I/O (۱۶ و ۴۸ پایه در هر جهت).",
    "controls": "RTL (۱۲٪ LUT ناهمگن)، دیوایس xc7a100t با بزرگ‌ترین پکیج نصب‌شده، LVCMOS33، کلاک ۱۰ ns.",
    "measured": "اندازه‌ی فشرده، ستون×CR جایابی و مسیریابی، WNS، clock regionهای پایه‌ها.",
}
DEVICES = ["xc7a100t", "xc7a75t", "xc7a200t"]
PKG = ["fgg676", "fgg484", "csg324"]


def points(ctx):
    part = dev = None
    for d in DEVICES:
        for pk in PKG:
            p = ctx.part(d, package=pk)
            if p:
                part, dev = p, d
                break
        if part:
            break
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for w in (16, 48):
        gen = {"LANES": lanes_for(0.12, luts), "HETERO": 1, "IO_W": w}
        for io in ("free", "near", "far", "scatter"):
            for pm, pb in (("free", None), ("pb", {"mode": "slices", "fill": 0.7, "rows_cr": 1, "x0_frac": 0.0})):
                pts.append(point2("w%02d_io_%s__%s" % (w, io, pm), part, gen, device=dev, clock_period=10, pblock=pb,
                                  io_place={"mode": io, "cr": "X0Y0"} if io != "free" else None,
                                  xdc_lines=["set_property IOSTANDARD LVCMOS33 [get_ports {din[*] dout[*]}]"],
                                  labels={"io_w": w, "io": io, "placement": pm}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## ۳. نتایج", ""]
    for w in sorted({x["a"].get("io_w") for x in recs}):
        for pm in ("free", "pb"):
            xs = [x for x in recs if x["a"].get("io_w") == w and x["a"].get("placement") == pm]
            base = next((x for x in xs if x["a"].get("io") == "free" and x["cb"]), None)
            for x in xs:
                if base and x["cb"]:
                    x["delta"] = x["cb"] / float(base["cb"]) - 1
            L += ["### %s پایه، جایابی %s" % (w, pm), "", ofat_table(xs, ["io", "io_regions", "m_route_colcr"]), ""]
    L += correlations([x for x in recs if x["cb"]])
    return "\n".join(L + failures(rows))
