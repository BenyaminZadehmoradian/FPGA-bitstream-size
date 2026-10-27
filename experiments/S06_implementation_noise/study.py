"""S06 - implementation noise: same RTL, different placer directives."""
import lib
from studylib import build_point, header, failures, by_point, verdict, pick, resources, lanes_for

META = {
    "id": "S06",
    "title": "نویز پیاده‌سازی: یک RTL، directiveهای مختلف placer",
    "flow": "build",
    "question": "اگر RTL و دیوایس ثابت باشند و فقط استراتژی place عوض شود، اندازه‌ی بیت‌استریم (بدون/با compression) چقدر تغییر می‌کند؟ این «کف نویز» برای تفسیر S01 و S03 لازم است.",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده در همه‌ی اجراها یکسان است.",
        "H2: محتوای بیت‌استریم (md5) بین اجراها متفاوت است.",
        "H3: اندازه‌ی فشرده فقط کمی (ضریب تغییرات زیر ۵٪) تغییر می‌کند؛ پس اختلاف‌های بزرگ‌تر در S01 از RTL است، نه از نویز.",
    ],
    "independent": "`place_design -directive` (۷ مقدار).",
    "controls": "RTL و پارامترها (۵۰٪ LUT ناهمگن)، دیوایس، route directive پیش‌فرض، گزینه‌های bitstream.",
    "measured": "اندازه‌ی بدون/با compression، md5، frame یکتا، gzip، زمان اجرا.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
DIRECTIVES = ["Default", "Explore", "ExtraNetDelay_high", "SpreadLogic_high", "AltSpreadLogic_high",
              "ExtraPostPlacementOpt", "WLDrivenBlockPlacement"]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    gen = {"LANES": lanes_for(0.5, luts), "HETERO": 1, "COUNTER": 1}
    return [build_point("place_" + d, part, gen, labels={"place_directive": d}, place=d, device=dev)
            for d in DIRECTIVES]


def report(rows, env):
    L = header(META, env, rows)
    u, c = by_point(rows, "u"), by_point(rows, "c")
    tab = []
    for p, a in u.items():
        b = c.get(p)
        tab.append([a.get("place_directive"), lib.fnum(a.get("lut_pct"), 1) + "%", lib.fnum(a["bin_bytes"]),
                    a["bin_md5"][:8], lib.fnum(b["bin_bytes"]) if b else "—",
                    lib.pct(lib.to_int(b["bin_bytes"]) / lib.to_int(a["bin_bytes"])) if b else "—",
                    lib.pct(lib.to_float(a.get("unique_frac"))), lib.pct(lib.to_float(a.get("gzip"))),
                    lib.fnum(a.get("run_seconds"))])
    L += ["## ۳. نتایج", "", lib.md_table(["directive", "LUT", "بدون comp. (B)", "md5", "با comp. (B)", "نسبت",
                                        "frame یکتا", "gzip", "زمان اجرا (s)"], tab), ""]
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    us = [lib.to_int(a["bin_bytes"]) for a in u.values()]
    h1 = len(set(us)) == 1 if len(us) > 1 else None
    L.append("- **H1** (غیرفشرده یکسان): %s" % verdict(h1))
    md = {a["bin_md5"] for a in u.values()}
    L.append("- **H2** (محتوا متفاوت): %s (%d md5 متمایز از %d اجرا)" % (verdict(len(md) > 1 if len(u) > 1 else None), len(md), len(u)))
    cs = [lib.to_int(b["bin_bytes"]) for b in c.values()]
    if len(cs) > 1:
        cv = lib.stdev(cs) / lib.mean(cs)
        L.append("- **H3** (نویز کوچک): %s — میانگین %s B، انحراف معیار %s B، **CV = %s**، بازه %s تا %s B (%s)" % (
            verdict(cv < 0.05), lib.fnum(lib.mean(cs)), lib.fnum(lib.stdev(cs)), lib.pct(cv, 2),
            lib.fnum(min(cs)), lib.fnum(max(cs)), lib.pct((max(cs) - min(cs)) / min(cs), 2)))
        gz = [lib.to_float(a.get("gzip")) for a in u.values()]
        L.append("- نویز gzip: CV = %s" % lib.pct(lib.stdev(gz) / lib.mean(gz), 2))
    groups = {}
    for a in u.values():
        groups.setdefault(a["bin_md5"], []).append(a.get("place_directive"))
    if groups:
        L += ["", "**گروه‌های بیت‌استریم یکسان (md5):**", ""]
        for m, ds in groups.items():
            cb = next((lib.to_int(c[p]["bin_bytes"]) for p, a in u.items() if a["bin_md5"] == m and p in c), None)
            L.append("- `%s`: %s → فشرده %s B" % (m[:8], "، ".join(ds), lib.fnum(cb)))
        if len(groups) < len(u):
            L.append("")
            L.append("> Vivado **قطعی (deterministic)** است: directiveهایی که روی این طراحیِ بدون قید زمانی تصمیم متفاوتی نگرفتند، بیت‌استریم بایت‌به‌بایت یکسان تولید کردند. "
                     "پس «نویز تصادفی» صفر است و هر تغییری از یک **تصمیم چیدمان** (مثل پخش کردن منطق) می‌آید.")
    L += ["", "## ۵. جمع‌بندی", "",
          "- عدد CV این مطالعه «کف نویز» است: هر اختلاف اندازه‌ی فشرده در S01/S03 که خیلی بزرگ‌تر از این باشد، به RTL نسبت داده می‌شود.", ""]
    return "\n".join(L + failures(rows))
