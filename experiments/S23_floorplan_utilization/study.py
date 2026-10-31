"""S23 - does configuration-aware floorplanning still help when the design is large, and on other devices?"""
import math
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations, lanes_for)

META = {
    "id": "S23",
    "title": "floorplan در برابر utilization و دیوایس: پنجره‌ی کارایی جایابی آگاه از پیکربندی",
    "flow": "build",
    "question": "سود pblock هم‌تراز (S10، ۱۲ تا ۴۰٪ در طراحی‌های ۵ تا ۱۲٪) با بزرگ شدن طراحی چه می‌شود؟ آیا روی دیوایس بزرگ‌تر 7-series و UltraScale+ هم برقرار است؟ (S03: اندازه‌ی فشرده‌ی جایابی آزاد از حدود ۴۲٪ LUT اشباع می‌شود.)",
    "hypotheses": [
        "H1: در هر utilization، pblock هم‌تراز کوچک‌تر یا برابر جایابی آزاد است.",
        "H2: سود نسبی با utilization کم می‌شود و نزدیک اشباع (> ۴۵٪ LUT) به صفر می‌رسد، چون جایابی آزاد هم همه‌ی ستون‌ها را لمس می‌کند.",
        "H3: pblock با کمینه‌ی ردیف‌های CR (هم‌تراز) از pblock تمام‌ارتفاع کوچک‌تر یا برابر است.",
        "H4: روی دیوایس بزرگ‌تر (xc7a200t) سود نسبی در همان utilization بیشتر است (ستون‌های بیشتری خالی می‌ماند).",
    ],
    "independent": "utilization (۵ تا ۶۰٪ LUT) × جایابی (آزاد، pblock تمام‌ارتفاع، pblock با کمینه‌ی ردیف CR) × دیوایس (xc7a100t، xc7a200t، xczu3eg).",
    "controls": "RTL (lane ناهمگن)، کلاک ۱۰ ns، directiveهای پیش‌فرض، fill = ۰٫۸۵.",
    "measured": "اندازه‌ی فشرده، frame غیرصفر، ستون×CR، WNS.",
}
SETS = [  # (device candidates, utilisation fractions, clock-region rows)
    (["xc7a100t", "xc7a75t"], [0.05, 0.10, 0.20, 0.30, 0.45, 0.60], {"xc7a100t": 4, "xc7a75t": 4}),
    (["xc7a200t", "xc7k160t"], [0.05, 0.20, 0.40, 0.60], {"xc7a200t": 5, "xc7k160t": 4}),
    (["xczu3eg", "xcau15p", "xcku3p"], [0.05, 0.20, 0.40, 0.60], {"xczu3eg": 4, "xcau15p": 3, "xcku3p": 4}),
]
FILL = 0.85


def points(ctx):
    pts = []
    for devs, fracs, crr in SETS:
        part, dev = pick(ctx, devs)
        if not part:
            continue
        luts, _, _ = resources(ctx, part)
        slices = lib.to_int(ctx.info(part).get("slices")) or luts // 4
        lps = luts / float(slices)
        rows_avail = crr.get(dev, 4)
        for f in fracs:
            n = lanes_for(f, luts)
            gen = {"LANES": n, "HETERO": 1}
            need = n * 63 / lps / FILL
            rows = int(math.ceil(need / (slices / float(rows_avail) * 0.8)))
            modes = [("free", None), ("pb_full", {"mode": "slices", "fill": FILL, "rows_cr": 0})]
            if rows < rows_avail:
                # grow: if the estimate is too optimistic Vivado adds one aligned CR row
                modes.append(("pb_rows%d" % rows, {"mode": "slices", "fill": FILL, "rows_cr": rows, "grow": 1}))
            for mid, pb in modes:
                pts.append(point2("%s_u%02d_%s" % (dev, int(f * 100), mid), part, gen, device=dev, clock_period=10,
                                  pblock=pb, labels={"dev": dev, "util_target": f, "mode": mid.split("_rows")[0] if "rows" in mid else mid,
                                                     "pb_rows": rows if "rows" in mid else ""}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## ۳. نتایج", ""]
    summary = []
    for dev in sorted({x["a"].get("dev") for x in recs}):
        xs = [x for x in recs if x["a"].get("dev") == dev]
        L += ["### `%s`" % dev, "", ofat_table(xs, ["util_target", "mode", "pb_rows"], sort="lut"), ""]
        for u in sorted({lib.to_float(x["a"].get("util_target")) for x in xs}):
            g = {x["a"].get("mode"): x for x in xs if lib.to_float(x["a"].get("util_target")) == u and x["cb"]}
            fr = g.get("free")
            if not fr:
                continue
            best = min((v for k, v in g.items() if k != "free"), key=lambda v: v["cb"], default=None)
            summary.append([dev, "%d%%" % round(u * 100), lib.fnum(fr["lut"]), lib.fnum(fr["cb"]),
                            lib.fnum(g["pb_full"]["cb"]) if "pb_full" in g else "—",
                            lib.fnum(g["pb"]["cb"]) if "pb" in g else "—",
                            lib.pct(best["cb"] / float(fr["cb"]) - 1, 1) if best else "—",
                            lib.fnum(fr["wns"], 2), lib.fnum(best["wns"], 2) if best else "—"])
    L += ["## ۴. سود floorplan بر حسب utilization", "",
          lib.md_table(["دیوایس", "LUT هدف", "LUT", "آزاد (B)", "pblock تمام‌ارتفاع (B)", "pblock کمینه‌ی ردیف (B)",
                        "بهترین نسبت به آزاد", "WNS آزاد", "WNS بهترین"], summary), "",
          "- H1: هر سطر با «بهترین نسبت به آزاد» ≤ ۰ تأیید می‌شود. H2: روند این ستون با utilization. H4: مقایسه‌ی دیوایس‌ها در LUT برابر.", ""]
    return "\n".join(L + failures(rows))
