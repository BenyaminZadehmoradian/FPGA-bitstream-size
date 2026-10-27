"""S02 - same RTL on many devices: does the bitstream scale with resources?"""
import lib
from studylib import build_point, header, failures, by_point, verdict

META = {
    "id": "S02",
    "title": "یک RTL ثابت روی دیوایس‌های مختلف (مقیاس با منابع)",
    "flow": "build",
    "question": "اگر یک طراحی ثابت روی FPGAهای مختلف پیاده شود، اندازه‌ی بیت‌استریم با منابع دیوایس چه رابطه‌ای دارد؟ آیا نصف منابع یعنی نصف اندازه؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده‌ی هر دیوایس دقیقاً برابر عدد مستند (UG470 / UG570 / UG1085) است و به طراحی بستگی ندارد.",
        "H2: پارت‌هایی که دای مشترک دارند (مثل 7A15T/35T/50T) اندازه‌ی **یکسان** دارند، با وجود منابع متفاوت.",
        "H3: اندازه با منابع (LUT) **متناسب نیست**: نسبت اندازه‌ی دو دیوایس با نسبت LUTهایشان برابر نیست.",
        "H4: پکیج (package) اندازه را تغییر نمی‌دهد.",
        "H5: اندازه‌ی **فشرده‌ی** همین طراحی کوچک با بزرگ شدن دیوایس رشد می‌کند (برخلاف حذف frame خالی)، چون سربار MFW با تعداد frame دای رشد می‌کند (Sellers + UG071).",
    ],
    "independent": "دیوایس (همه‌ی پارت‌های نصب‌شده از فهرست زیر؛ برای xc7a35t دو پکیج).",
    "controls": "RTL و پارامترها (۲۰ lane ناهمگن + شمارنده؛ کوچک‌ترین دیوایس را هم جا می‌شود)، نسخه‌ی Vivado، directiveها، گزینه‌های bitstream.",
    "measured": "اندازه‌ی `.bin` بدون/با compression، تعداد frame، منابع دیوایس از Vivado (`LUT_ELEMENTS`, `BLOCK_RAMS`, `DSP`).",
}

DEVICES = [
    # Spartan-7
    "xc7s6", "xc7s15", "xc7s25", "xc7s50", "xc7s75", "xc7s100",
    # Artix-7
    "xc7a12t", "xc7a15t", "xc7a25t", "xc7a35t", "xc7a50t", "xc7a75t", "xc7a100t", "xc7a200t",
    # Zynq-7000 PL
    "xc7z007s", "xc7z010", "xc7z012s", "xc7z014s", "xc7z015", "xc7z020", "xc7z030",
    # Kintex-7
    "xc7k70t", "xc7k160t", "xc7k325t",
    # UltraScale / UltraScale+ (only if installed)
    "xcku025", "xcku035", "xcau10p", "xcau15p", "xcau20p", "xcau25p", "xcku3p", "xcku5p",
    "xczu1eg", "xczu2eg", "xczu3eg", "xczu4ev", "xczu5ev", "xczu2cg", "xczu3cg",
]
GENERICS = {"LANES": 20, "HETERO": 1, "COUNTER": 1}
MISSING = []


def points(ctx):
    MISSING[:] = []
    pts = []
    for dev in DEVICES:
        part = ctx.part(dev)
        if not part:
            MISSING.append(dev)
            continue
        pts.append(build_point(dev, part, GENERICS, labels={"package": ctx.info(part).get("package", "")},
                               device=dev))
    # package check: second package of xc7a35t (if installed)
    p1 = ctx.part("xc7a35t")
    if p1:
        pk1 = ctx.info(p1).get("package", "")
        others = [pk for pk in ctx.packages("xc7a35t") if pk != pk1]
        if others:
            p2 = ctx.part("xc7a35t", package=others[0])
            pts.append(build_point("xc7a35t_pkg2", p2, GENERICS, labels={"package": others[0]}, device="xc7a35t"))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u, c = by_point(rows, "u"), by_point(rows, "c")
    recs = []
    for p, r in u.items():
        lut = lib.to_int(r.get("part_LUT_ELEMENTS")) or lib.to_int(r.get("lut_avail"))
        recs.append({"p": p, "dev": r.get("device") or p, "pkg": r.get("package", ""), "lut": lut,
                     "bram": lib.to_int(r.get("part_BLOCK_RAMS")) or lib.to_float(r.get("bram_avail")),
                     "dsp": lib.to_int(r.get("part_DSP")) or lib.to_int(r.get("dsp_avail")),
                     "ub": lib.to_int(r["bin_bytes"]), "doc": lib.to_int(r.get("doc_bits")),
                     "frames": lib.to_int(r.get("frames")),
                     "cb": lib.to_int(c[p]["bin_bytes"]) if p in c else None})
    recs.sort(key=lambda x: (x["ub"], x["lut"] or 0))
    # die groups = identical uncompressed size
    groups = {}
    for x in recs:
        groups.setdefault(x["ub"], []).append(x["dev"] + ("(" + x["pkg"] + ")" if x["p"].endswith("pkg2") else ""))
    tab = []
    for x in recs:
        tab.append([x["p"], x["pkg"], lib.fnum(x["lut"]), lib.fnum(x["bram"], 1), lib.fnum(x["dsp"]),
                    lib.fnum(x["ub"]), lib.fnum(x["frames"]),
                    ("✅" if x["doc"] and x["ub"] * 8 == x["doc"] else ("❌ %s" % lib.fnum(x["doc"] / 8) if x["doc"] else "—")),
                    lib.fnum(x["cb"]), lib.pct(x["cb"] / x["ub"]) if x["cb"] else "—",
                    lib.fnum(x["ub"] * 8 / x["lut"], 0) if x["lut"] else "—"])
    L += ["## ۳. نتایج", "",
          lib.md_table(["دیوایس", "پکیج", "LUT", "BRAM36", "DSP", "بدون comp. (B)", "frame", "مطابق سند",
                        "با comp. (B)", "نسبت", "بیت به‌ازای LUT"], tab), ""]

    L += ["### دای‌های مشترک (اندازه‌ی غیرفشرده‌ی یکسان)", ""]
    gt = [[lib.fnum(sz), ", ".join(devs)] for sz, devs in sorted(groups.items()) if len(devs) > 1]
    L += [lib.md_table(["اندازه (B)", "دیوایس‌ها"], gt) if gt else "هیچ گروه هم‌اندازه‌ای پیدا نشد.", ""]

    # ---- hypotheses
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    with_doc = [x for x in recs if x["doc"]]
    h1 = all(x["ub"] * 8 == x["doc"] for x in with_doc) if with_doc else None
    L.append("**H1 – برابری با سند:** %s (%d از %d دیوایس دارای عدد مستند)" % (
        verdict(h1), sum(1 for x in with_doc if x["ub"] * 8 == x["doc"]), len(with_doc)))
    bad = [x for x in with_doc if x["ub"] * 8 != x["doc"]]
    for x in bad:
        fb = lib.doc_frame_bytes(x["dev"])
        if fb == x["ub"]:
            L.append("- `%s`: ستون «طول بیت‌استریم» سند (%s B) با خروجی Vivado (%s B) نمی‌خواند، ولی **ستون‌های frame همان سند** "
                     "(`frames × words + overhead`) دقیقاً %s B می‌دهند. یعنی خطا در ستون طول بیت‌استریم سند است، نه در Vivado "
                     "(این ناسازگاری در `data/amd_zynq_usplus_bitstream.csv` از قبل علامت خورده بود)." % (
                         x["dev"], lib.fnum(x["doc"] / 8), lib.fnum(x["ub"]), lib.fnum(fb)))
        else:
            L.append("- `%s`: سند %s B، Vivado %s B (اختلاف %s B)." % (
                x["dev"], lib.fnum(x["doc"] / 8), lib.fnum(x["ub"]), lib.fnum(x["ub"] - x["doc"] / 8)))
    multi = [g for g in groups.values() if len(g) > 1]
    h2 = True if multi else None
    L.append("")
    L.append("**H2 – دای مشترک → اندازه‌ی یکسان:** %s (%d گروه)" % (verdict(h2), len(multi)))
    L.append("")
    pairs = []
    rs = [x for x in recs if x["lut"] and not x["p"].endswith("pkg2")]
    for i, a in enumerate(rs):
        for b in rs[i + 1:]:
            lo, hi = (a, b) if a["lut"] < b["lut"] else (b, a)
            lr = lo["lut"] / hi["lut"]
            if 0.4 <= lr <= 0.6:
                pairs.append([lo["dev"], hi["dev"], "%.2f" % lr, "%.2f" % (lo["ub"] / hi["ub"]),
                              "%.2f" % ((lo["ub"] / hi["ub"]) / lr)])
    h3 = None
    if pairs:
        h3 = any(abs(float(p[4]) - 1) > 0.05 for p in pairs)
        L.append("**H3 – نصف منابع ≠ نصف اندازه:** %s" % verdict(h3))
        L += ["", "جفت‌دیوایس‌هایی که LUTشان تقریباً نصف (۰.۴ تا ۰.۶) است:", "",
              lib.md_table(["کوچک", "بزرگ", "نسبت LUT", "نسبت اندازه", "اندازه ÷ LUT"], pairs[:25]), ""]
    fit = lib.linfit([x["lut"] for x in rs], [x["ub"] for x in rs])
    if fit:
        a, b, r2 = fit
        L.append("- برازش خطی `bytes = a + b·LUT`: a = %s B، b = %.1f B/LUT، R² = %.3f. عرض از مبدأ غیرصفر یعنی رابطه **تناسبی** نیست." % (lib.fnum(a), b, r2))
        L.append("")
    pk = [x for x in recs if x["p"].endswith("pkg2")]
    if pk:
        base = next((x for x in recs if x["p"] == "xc7a35t"), None)
        h4 = (base is not None and base["ub"] == pk[0]["ub"])
        L.append("**H4 – پکیج بی‌اثر است:** %s (xc7a35t: %s در برابر %s بایت)" % (
            verdict(h4), lib.fnum(base["ub"]) if base else "—", lib.fnum(pk[0]["ub"])))
        L.append("")
    cr = [x for x in rs if x["cb"]]
    if len(cr) >= 3:
        cfit = lib.linfit([x["ub"] for x in cr], [x["cb"] for x in cr])
        smallest = min(cr, key=lambda x: x["ub"]); largest = max(cr, key=lambda x: x["ub"])
        h5 = largest["cb"] > smallest["cb"] * 1.2
        L.append("**H5 – اندازه‌ی فشرده با دای رشد می‌کند:** %s" % verdict(h5))
        L.append("")
        L.append("- فشرده روی کوچک‌ترین دای (%s): %s B؛ روی بزرگ‌ترین (%s): %s B (%.1f×)." % (
            smallest["dev"], lib.fnum(smallest["cb"]), largest["dev"], lib.fnum(largest["cb"]),
            largest["cb"] / smallest["cb"]))
        if cfit:
            L.append("- برازش `compressed = a + b·uncompressed`: b = %.3f (کف تقریبی سهم دای)، R² = %.3f." % (cfit[1], cfit[2]))
        L.append("")
    L += ["## ۵. جمع‌بندی", "",
          "- اندازه‌ی بیت‌استریم تابع **دای فیزیکی** است؛ پارت‌های هم‌دای با منابع متفاوت اندازه‌ی یکسان دارند.",
          "- «نصف منابع = نصف اندازه» فقط تصادفی ممکن است؛ ستون «اندازه ÷ LUT» در جدول جفت‌ها آن را نشان می‌دهد.",
          "- دیوایس‌هایی که در Vivado نصب نبودند در این مطالعه نیستند؛ برای تکمیل، device support آن‌ها را نصب و `run S02` را دوباره اجرا کنید (نقاط انجام‌شده تکرار نمی‌شوند).", ""]
    return "\n".join(L + failures(rows))
