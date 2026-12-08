"""S03 - compression vs. utilisation and vs. content diversity."""
import lib
from studylib import build_point, header, failures, by_point, verdict, pick, resources, lanes_for

META = {
    "id": "S03",
    "title": "جاروب مصرف منابع: compression در برابر utilization و تنوع محتوا",
    "flow": "build",
    "question": "اندازه‌ی بیت‌استریم فشرده چگونه با درصد استفاده از منابع تغییر می‌کند؟ و آیا تکرار منطقِ یکسان (همگن) نسبت به منطق ناهمگن فشرده‌تر می‌شود (یافته‌ی Iša 2017)؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده در همه‌ی نقاط ثابت است.",
        "H2: اندازه‌ی فشرده (MFW خود Xilinx) با utilization به‌طور یکنوا رشد می‌کند و همبستگی قوی دارد (r > 0.9).",
        "H3: نسبت gzip روی داده‌ی FDRI هم با utilization همبستگی قوی دارد (Yan 2017: r ≈ 0.98).",
        "H4: در utilization برابر، طراحی همگن (lane‌های یکسان) فشرده‌تر از طراحی ناهمگن است.",
        "H5: compression خود Xilinx در utilization بالا اشباع می‌شود (نزدیک ۱۰۰٪ اندازه‌ی اصلی).",
    ],
    "independent": "تعداد lane (۰ تا حدود ۸۰٪ LUT) × سبک (همگن / ناهمگن).",
    "controls": "دیوایس (xc7a100t یا جایگزین)، Vivado، directiveها، نبودِ BRAM و DSP.",
    "measured": "LUT٪، اندازه‌ی بدون/با compression، frame غیرصفر/یکتا، gzip، xz.",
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
    L += ["## ۳. نتایج", "", "دیوایس: `%s`" % part, "",
          lib.md_table(["نقطه", "lane", "LUT", "بدون comp. (B)", "با comp. (B)", "نسبت MFW",
                        "frame غیرصفر", "frame یکتا", "gzip", "xz"], tab), ""]
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    h1 = len({x["ub"] for x in recs}) == 1 if len(recs) > 1 else None
    L.append("**H1 – اندازه‌ی غیرفشرده ثابت:** %s" % verdict(h1))
    L.append("")
    for style in ("homo", "hetero"):
        s = [x for x in recs if x["style"] == style and x["cb"]]
        if len(s) < 3:
            continue
        r_mfw = lib.pearson([x["lut"] for x in s], [x["cb"] / x["ub"] for x in s])
        r_gz = lib.pearson([x["lut"] for x in s], [x["gz"] for x in s])
        f_gz = lib.linfit([x["lut"] for x in s], [x["gz"] for x in s])
        f_mfw = lib.linfit([x["lut"] for x in s], [x["cb"] / x["ub"] for x in s])
        L.append("**سبک %s:**" % ("همگن" if style == "homo" else "ناهمگن"))
        L.append("")
        L.append("- H2: r(LUT٪، نسبت MFW) = %s → %s" % ("%.3f" % r_mfw if r_mfw is not None else "—",
                                                    verdict(r_mfw is not None and r_mfw > 0.9) if r_mfw is not None else verdict(None)))
        if f_mfw:
            L.append("  - برازش: نسبت ≈ %.3f + %.4f × LUT٪ (R² = %.3f)" % f_mfw)
        L.append("- H3: r(LUT٪، gzip) = %s → %s" % ("%.3f" % r_gz if r_gz is not None else "—",
                                                verdict(r_gz is not None and r_gz > 0.9) if r_gz is not None else verdict(None)))
        if f_gz:
            L.append("  - برازش: gzip ≈ %.3f + %.4f × LUT٪ (R² = %.3f). مقایسه: Yan 2017 روی Zynq: ۰.۰۰۵ + ۰.۰۰۲۳ × LUT٪." % f_gz)
        top = max(s, key=lambda x: x["lut"] or 0)
        L.append("- H5: در بیشترین utilization (%.1f%% LUT) نسبت MFW = %s → %s" % (
            top["lut"] or 0, lib.pct(top["cb"] / top["ub"]), "اشباع" if top["cb"] / top["ub"] > 0.9 else "هنوز اشباع نشده"))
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
        L.append("**H4 – همگن فشرده‌تر از ناهمگن:** با MFW (فشرده‌ساز خود بیت‌استریم) %s؛ با gzip %s" % (verdict(h4), verdict(h4g)))
        L += ["", lib.md_table(["LUT٪ همگن", "LUT٪ ناهمگن", "MFW همگن", "MFW ناهمگن", "gzip همگن", "gzip ناهمگن"],
                               [[lib.fnum(o["lut"], 1), lib.fnum(h["lut"], 1), lib.pct(o["cb"] / o["ub"]),
                                 lib.pct(h["cb"] / h["ub"]), lib.pct(o["gz"]), lib.pct(h["gz"])] for o, h in pairs]),
              "", "- میانگین اختلاف (ناهمگن − همگن): MFW %s، gzip %s" % (lib.pct(lib.mean(diff), 2), lib.pct(lib.mean(gdiff), 2)), ""]
    L += ["## ۵. جمع‌بندی", "",
          "- این مطالعه تعیین می‌کند utilization تا چه حد پیش‌بین اندازه‌ی فشرده است، و اثر «تنوع محتوا» را جدا از «مقدار منابع» نشان می‌دهد.",
          "- اگر H4 تأیید شود، توضیح Iša (تکرار IP → فشرده‌سازی بهتر) روی یک دیوایس کنترل‌شده هم دیده می‌شود.", ""]
    return "\n".join(L + failures(rows))
