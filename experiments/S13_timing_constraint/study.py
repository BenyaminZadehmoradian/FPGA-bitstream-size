"""S13 - clock constraint sweep: does timing pressure change the bitstream?"""
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations,
                      generic_checks, mixed_generics, MEM_RANDOM, REAL_MIX, DEV7)

META = {
    "id": "S13",
    "title": "جاروب قید کلاک (فشار timing)",
    "flow": "build",
    "question": "وقتی RTL ثابت است و فقط قید کلاک سخت‌تر می‌شود، اندازه‌ی فشرده چگونه تغییر می‌کند (تکثیر رجیستر، پخش منطق، مسیرهای بلندتر)؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده ثابت است.",
        "H2: با سخت‌تر شدن قید، اندازه‌ی فشرده رشد می‌کند (Spearman مثبت بین فرکانس و اندازه).",
        "H3: بدون قید کلاک، اندازه‌ی فشرده نزدیک به قید آسان (۲۰ ns) است.",
    ],
    "independent": "دوره‌ی کلاک: بدون قید، ۲۰، ۱۰، ۸، ۶، ۵، ۴، ۳٫۳، ۲٫۵ ns.",
    "controls": "RTL (ترکیبی مصنوعی و ترکیب واقعی)، دیوایس، گزینه‌های پیش‌فرض.",
    "measured": "WNS، TNS، LUT/FF، ستون×CR، اندازه‌ی بدون/با compression.",
}
DEVICES = DEV7
PERIODS = [0, 20, 10, 8, 6, 5, 4, 3.3, 2.5]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for dname, top, gen, mem in (("syn", "top2", mixed_generics(luts, 0.20), MEM_RANDOM(8)),
                                 ("real", "real_top", REAL_MIX, None)):
        for p in PERIODS:
            pid = "%s_%s" % (dname, "none" if not p else ("%gns" % p).replace(".", "p"))
            pts.append(point2(pid, part, gen, mem=mem, top=top, device=dev, clock_period=p,
                              labels={"design": dname, "period_ns": p, "mhz": round(1000.0 / p, 1) if p else 0}))
    return pts


def spearman(xs, ys):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0] * len(v)
        for k, i in enumerate(o):
            r[i] = k
        return r
    return lib.pearson(rank(xs), rank(ys))


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    by_d = {}
    for x in recs:
        by_d.setdefault(x["a"].get("design"), []).append(x)
    L += ["## ۳. نتایج", ""]
    for d, xs in sorted(by_d.items()):
        base = next((x for x in xs if lib.to_float(x["a"].get("period_ns")) == 20 and x["cb"]), None)
        for x in xs:
            if base and x["cb"]:
                x["delta"] = x["cb"] / float(base["cb"]) - 1
        xs.sort(key=lambda x: lib.to_float(x["a"].get("mhz")) or 0)
        L += ["### `%s`" % d, "", ofat_table(xs, ["period_ns", "mhz", "m_tns"], sort="t"), ""]
        L += correlations(xs) + generic_checks(xs)
        c = [x for x in xs if x["cb"] and lib.to_float(x["a"].get("mhz"))]
        if len(c) >= 4:
            r = spearman([lib.to_float(x["a"]["mhz"]) for x in c], [x["cb"] for x in c])
            L.append("- **H2** Spearman(فرکانس، اندازه‌ی فشرده) = %s → %s" % (
                "%.3f" % r if r is not None else "—", "✅" if r and r > 0.5 else "❌/⚪"))
        n = next((x for x in xs if not lib.to_float(x["a"].get("period_ns")) and x["cb"]), None)
        if n and base:
            L.append("- **H3** بدون قید در برابر ۲۰ ns: %s" % lib.pct(n["cb"] / float(base["cb"]) - 1, 2))
        L.append("")
    return "\n".join(L + failures(rows))
