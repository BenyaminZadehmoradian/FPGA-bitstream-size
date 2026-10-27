"""S01 - same FPGA, different RTL: does the bitstream size change?"""
import lib
from studylib import (build_point, header, failures, ok_rows, by_point, verdict, pick,
                      resources, lanes_for, kb)

META = {
    "id": "S01",
    "title": "یک FPGA ثابت، RTLهای متفاوت",
    "flow": "build",
    "question": "اگر دیوایس ثابت بماند و فقط RTL عوض شود، اندازه‌ی بیت‌استریم (بدون و با compression) چقدر تغییر می‌کند؟",
    "hypotheses": [
        "H1: اندازه‌ی بیت‌استریم کامل **بدون compression** برای همه‌ی طراحی‌ها بایت‌به‌بایت یکسان و برابر عدد UG470 است.",
        "H2: محتوای بیت‌استریم (md5) برای هر طراحی متفاوت است، یعنی اندازه‌ی ثابت به معنای محتوای ثابت نیست.",
        "H3: اندازه‌ی بیت‌استریم **با compression** (`BITSTREAM.GENERAL.COMPRESS`) بین طراحی‌ها تغییر می‌کند و با مصرف منابع رشد می‌کند.",
    ],
    "independent": "طراحی (۸ مدار: خالی، شمارنده، سه سطح منطق، DSP، BRAM، ترکیبی) — همه از یک فایل RTL پارامتری `experiments/rtl/top.v`.",
    "controls": "دیوایس (xc7a35t یا اولین جایگزین نصب‌شده)، نسخه‌ی Vivado، directiveهای پیش‌فرض، گزینه‌های bitstream؛ هر طراحی در یک فرایند Vivado جدا.",
    "measured": "اندازه‌ی `.bin` بدون/با compression، md5، تعداد frame صفر و یکتا، نسبت gzip/xz، مصرف LUT/FF/BRAM/DSP.",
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
    L += ["## ۳. نتایج", "", "دیوایس: `%s`" % part, "",
          lib.md_table(["طراحی", "LUT", "FF", "BRAM", "DSP", "بدون compression (B)", "md5",
                        "با compression (B)", "نسبت", "frame غیرصفر", "frame یکتا", "gzip", "xz"], tab), "",
          "- «نسبت» = اندازه‌ی فشرده ÷ اندازه‌ی غیرفشرده‌ی همان طراحی.",
          "- «frame غیرصفر/یکتا» و gzip/xz روی داده‌ی FDRI بیت‌استریم غیرفشرده حساب شده‌اند (`tools/bitstream_frames.py`).", ""]

    # ---- hypotheses
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    usizes = {p: lib.to_int(r["bin_bytes"]) for p, r in u.items()}
    doc = next((lib.to_int(r.get("doc_bits")) for r in u.values() if r.get("doc_bits")), None)
    h1 = None
    if len(usizes) >= 2:
        h1 = len(set(usizes.values())) == 1
    L.append("**H1 – اندازه‌ی غیرفشرده ثابت:** %s" % verdict(h1))
    if usizes:
        vals = sorted(set(usizes.values()))
        L.append("")
        L.append("- اندازه‌های متمایز مشاهده‌شده: %s بایت" % ", ".join(lib.fnum(v) for v in vals))
        if doc:
            L.append("- عدد مستند (%s): %s بیت = %s بایت → %s" % (
                next((r.get("doc_source") for r in u.values() if r.get("doc_source")), ""), lib.fnum(doc),
                lib.fnum(doc / 8), "مطابق ✅" if all(v * 8 == doc for v in vals) else "**نامطابق** ❌"))
    md5s = {r["bin_md5"] for r in u.values()}
    h2 = (len(md5s) == len(u)) if len(u) >= 2 else None
    L += ["", "**H2 – محتوا متفاوت است:** %s (%d md5 متمایز از %d طراحی)" % (verdict(h2), len(md5s), len(u)), ""]
    cs = {p: lib.to_int(r["bin_bytes"]) for p, r in c.items()}
    h3 = None
    if len(cs) >= 3:
        h3 = max(cs.values()) > min(cs.values())
        lo = min(cs, key=cs.get); hi = max(cs, key=cs.get)
        L.append("**H3 – اندازه‌ی فشرده تغییر می‌کند:** %s" % verdict(h3))
        L.append("")
        L.append("- کمترین: `%s` با %s بایت؛ بیشترین: `%s` با %s بایت؛ نسبت بیشترین به کمترین: **%.2f×**" % (
            lo, lib.fnum(cs[lo]), hi, lib.fnum(cs[hi]), cs[hi] / cs[lo]))
        xs = [lib.to_float(u[p].get("lut_pct")) for p in cs if p in u]
        ys = [cs[p] for p in cs if p in u]
        r = lib.pearson(xs, ys)
        L.append("- همبستگی اندازه‌ی فشرده با درصد LUT: r = %s" % (("%.2f" % r) if r is not None else "—"))
        nz = [lib.to_float(u[p].get("nonzero_frac")) for p in cs if p in u]
        r2 = lib.pearson(nz, ys)
        L.append("- همبستگی اندازه‌ی فشرده با سهم frameهای غیرصفر: r = %s" % (("%.2f" % r2) if r2 is not None else "—"))
    L.append("")

    # ---- what it means for configuration time
    if usizes and cs:
        L += ["## ۵. پیامد برای زمان کانفیگ (فقط بخش انتقال، تئوری)", "",
              "زمان انتقال = بیت ÷ (عرض × فرکانس). بخش ثابت (`TPL` ≤ ۵ ms و `TPOR` تا ۵۰ ms در 7-series، DS181) در این جدول نیست و برای همه‌ی طراحی‌ها یکسان است.", ""]
        tt = []
        for p in names:
            if p in u and p in c:
                ub, cb = usizes[p], cs[p]
                tt.append([p, lib.fnum(ub * 8 / (4 * 50e6) * 1e3, 1), lib.fnum(cb * 8 / (4 * 50e6) * 1e3, 1),
                           lib.fnum(ub * 8 / (32 * 100e6) * 1e3, 2), lib.fnum(cb * 8 / (32 * 100e6) * 1e3, 2)])
        L += [lib.md_table(["طراحی", "QSPI x4 @50MHz بدون comp. (ms)", "QSPI x4 با comp. (ms)",
                            "SelectMAP x32 @100MHz (ms)", "SelectMAP با comp. (ms)"], tt), ""]

    L += ["## ۶. جمع‌بندی", ""]
    if h1 is not None:
        L.append("- %s" % ("اندازه‌ی بیت‌استریم کامل بدون compression روی یک دیوایس **مستقل از RTL** است."
                           if h1 else "اندازه‌ی غیرفشرده بین طراحی‌ها **فرق کرد**؛ این خلاف ادبیات است و باید بررسی شود (گزینه‌های bitstream؟ نسخه‌ی ابزار؟)."))
    if h3:
        L.append("- با compression، RTL روی اندازه و در نتیجه روی زمان انتقال اثر دارد (تا %.2f برابر در این مجموعه)." % (max(cs.values()) / min(cs.values())))
    L.append("- برای سنجش این‌که این اختلاف‌ها بزرگ‌تر از «نویز پیاده‌سازی» هستند، نتیجه‌ی S06 را ببینید (در `experiments/SUMMARY.md` کنار هم آمده‌اند).")
    L.append("")
    return "\n".join(L + failures(rows))
