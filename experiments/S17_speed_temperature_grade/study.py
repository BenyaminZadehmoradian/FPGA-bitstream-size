"""S17 - speed grade, temperature grade, low-voltage and automotive/defence parts of the same die."""
import lib
from studylib import (point2, header, failures, ofat_rows, ofat_table, lanes_for)

META = {
    "id": "S17",
    "title": "درجه‌ی سرعت، دما، ولتاژ پایین و نسخه‌های خودرویی/نظامی یک دای",
    "flow": "build",
    "question": "پارت‌هایی که دای مشترک دارند ولی درجه‌ی سرعت، دما یا ولتاژشان فرق دارد، بیت‌استریم هم‌اندازه دارند؟ اندازه‌ی فشرده‌ی همان RTL روی آن‌ها چقدر فرق می‌کند (فقط از مسیر timing-driven)؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده برای همه‌ی پارت‌های یک دای یکسان است (xc/xa/xq، -1/-2/-3/-2L، i/l).",
        "H2: اندازه‌ی فشرده بین درجه‌های سرعت کمی (< ۲٪) فرق می‌کند، چون جایابی timing-driven با مدل تأخیر دیگری انجام می‌شود.",
    ],
    "independent": "پارت (همه‌ی درجه‌ها و نسخه‌های نصب‌شده‌ی دای 7A100T و 7A35T/50T و در صورت امکان ZU3EG).",
    "controls": "RTL (۳۰٪ LUT ناهمگن)، پکیج تا جای ممکن یکسان، کلاک ۵ ns (تا timing-driven بودن اثر داشته باشد).",
    "measured": "اندازه‌ی بدون/با compression، WNS، frame غیرصفر.",
}
FAMILIES = [("a100t", ["xc7a100t", "xc7a100ti", "xc7a100tl", "xa7a100t", "xq7a100t"], 63400),
            ("a35t", ["xc7a35t", "xc7a35ti", "xc7a35tl", "xa7a35t", "xc7a50t", "xc7a50ti", "xa7a50t", "xq7a50t"], 20800),
            ("zu3eg", ["xczu3eg", "xazu3eg", "xqzu3eg", "xczu3cg"], 70560)]


def points(ctx):
    pts = []
    for fam, devs, luts in FAMILIES:
        gen = {"LANES": lanes_for(0.30, luts), "HETERO": 1}
        pkg = None
        for d in devs:
            parts = sorted({p["part"] for p in ctx.parts if p.get("device", "").lower() == d})
            if not parts:
                continue
            if pkg is None:
                pkg = ctx.info(parts[0]).get("package")
            same = [p for p in parts if ctx.info(p).get("package") == pkg] or parts
            seen = set()
            for p in same:
                sp = ctx.info(p).get("speed", "")
                if sp in seen:
                    continue
                seen.add(sp)
                pid = "%s__%s" % (fam, p)
                pts.append(point2(pid, p, gen, device=d, clock_period=5,
                                  labels={"die": fam, "device_name": d, "speed": sp, "package": ctx.info(p).get("package")}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## ۳. نتایج", ""]
    for die in sorted({x["a"].get("die") for x in recs}):
        xs = [x for x in recs if x["a"].get("die") == die]
        L += ["### دای `%s`" % die, "", ofat_table(xs, ["device_name", "speed", "package"]), ""]
        us = {x["ub"] for x in xs if x["ub"]}
        L.append("- **H1**: %s — اندازه‌های غیرفشرده: %s" % ("✅" if len(us) == 1 else "❌", ", ".join(lib.fnum(u) for u in sorted(us))))
        cs = [x["cb"] for x in xs if x["cb"]]
        if len(cs) > 1:
            sp = (max(cs) - min(cs)) / float(min(cs))
            L.append("- **H2**: بازه‌ی اندازه‌ی فشرده = %s → %s" % (lib.pct(sp, 2), "✅" if sp < 0.02 else "❌"))
        L.append("")
    return "\n".join(L + failures(rows))
