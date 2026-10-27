"""S07 - partial reconfiguration (DFX): partial bitstream size vs RM content and pblock size."""
import os
import lib
from studylib import header, failures, ok_rows, verdict, pick

META = {
    "id": "S07",
    "title": "بازپیکربندی جزئی (DFX): اندازه‌ی بیت‌استریم partial",
    "flow": "dfx",
    "tcl": "dfx.tcl",
    "question": "اندازه‌ی بیت‌استریم partial به چه بستگی دارد: به محتوای RM یا به اندازه‌ی ناحیه (pblock)؟",
    "hypotheses": [
        "H1: در یک pblock ثابت، همه‌ی RMها (شمارنده، ۴ lane، ۸ lane و blank) بیت‌استریم partial **هم‌اندازه** دارند (VERSATILE 2025، Duhem 2012).",
        "H2: اندازه‌ی partial با اندازه‌ی pblock (تعداد frame) رشد می‌کند.",
        "H3: بیت‌استریم کامل همه‌ی پیکربندی‌ها هم‌اندازه است.",
    ],
    "independent": "پهنای pblock (۲۵٪، ۵۰٪، ۱۰۰٪ ستون‌های SLICE یک clock region) × RM.",
    "controls": "دیوایس، طراحی static (قفل‌شده در هر اجرا)، Vivado، گزینه‌های bitstream پیش‌فرض.",
    "measured": "اندازه‌ی partial و full، تعداد frame partial، md5.",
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
    L += ["## ۳. نتایج", "", "دیوایس: `%s`" % part, "",
          lib.md_table(["pblock", "محدوده", "RM", "نوع", "اندازه (B)", "frame", "md5"], tab), ""]
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    parts = [r for r in ok if r.get("kind") == "partial"]
    by_pb = {}
    for r in parts:
        by_pb.setdefault(r["point"], []).append(r)
    h1 = None
    if by_pb:
        h1 = all(len({x["bin_bytes"] for x in v}) == 1 for v in by_pb.values())
        L.append("- **H1** (partial هم‌اندازه در یک pblock): %s" % verdict(h1))
        for pb, v in sorted(by_pb.items()):
            L.append("  - %s: %s" % (pb, ", ".join("%s=%s B" % (x["variant"], lib.fnum(x["bin_bytes"])) for x in v)))
    sizes = sorted(((lib.to_float(v[0].get("col_fraction")) or 0, lib.to_int(v[0]["bin_bytes"]), lib.to_int(v[0].get("frames")))
                    for v in by_pb.values()))
    if len(sizes) >= 2:
        h2 = all(sizes[i][1] < sizes[i + 1][1] for i in range(len(sizes) - 1))
        L.append("- **H2** (partial با pblock رشد می‌کند): %s — %s" % (
            verdict(h2), "، ".join("%d%% → %s B (%s frame)" % (f * 100, lib.fnum(b), lib.fnum(fr)) for f, b, fr in sizes)))
    full = [r for r in ok if r.get("kind") == "full"]
    if full:
        h3 = len({r["bin_bytes"] for r in full}) == 1
        L.append("- **H3** (full هم‌اندازه): %s (%s)" % (verdict(h3), ", ".join(sorted({lib.fnum(r["bin_bytes"]) for r in full}))))
    L += ["", "## ۵. جمع‌بندی", "",
          "- اگر H1 و H2 تأیید شوند: در DFX، RTL روی اندازه‌ی partial (و در نتیجه زمان reconfiguration) اثری ندارد؛ فقط **شکل و محل ناحیه** مهم است.",
          "- اجرای DFX به لایسنس Partial Reconfiguration نیاز دارد (در Vivado ML رایگان است). اگر شکست خورد، پیوست خطاها را ببینید.", ""]
    return "\n".join(L + failures(rows))
