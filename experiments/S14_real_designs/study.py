"""S14 - real open-source cores: configuration, replication and mixing."""
import lib
from studylib import (point2, header, failures, pick, ofat_rows, ofat_table, correlations, DEV7)

META = {
    "id": "S14",
    "title": "طراحی‌های واقعی: PicoRV32، SHA-256، AES — پیکربندی، تکثیر و ترکیب",
    "flow": "build",
    "question": "روی IPهای واقعی (نه مدار مصنوعی) اندازه‌ی فشرده با منابع چگونه رشد می‌کند؟ آیا تکثیر یک IP (همگن) فشرده‌تر از ترکیب IPهای مختلف (ناهمگن) است (یافته‌ی Iša 2017)؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده برای همه‌ی طراحی‌ها ثابت است.",
        "H2: با تکثیر N نسخه از یک IP، اندازه‌ی فشرده تقریباً خطی با N رشد می‌کند (هر نسخه frameهای جدید لمس می‌کند)؛ هزینه‌ی هر نسخه را می‌توان اندازه گرفت.",
        "H3: در LUT برابر، طراحی همگن (N نسخه از یک IP) و ناهمگن (ترکیب) تفاوت کوچکی دارند، چون MFW فقط frameهای کاملاً یکسان را ادغام می‌کند.",
        "H4: گزینه‌های پیکربندی PicoRV32 (MUL، DIV، BARREL_SHIFTER، COMPRESSED_ISA) منابع و اندازه‌ی فشرده را به نسبت LUT اضافه‌شده تغییر می‌دهند.",
    ],
    "independent": "IP (PicoRV32/SHA-256/AES/ترکیب) × تعداد نسخه (۱، ۲، ۴، ۸، ۱۶) × پیکربندی PicoRV32.",
    "controls": "دیوایس، Vivado، کلاک ۱۰ ns، گزینه‌های پیش‌فرض.",
    "measured": "LUT/FF/BRAM/DSP، WNS، frame غیرصفر، ستون×CR، اندازه‌ی بدون/با compression.",
}
DEVICES = DEV7

PICO_CFGS = [
    ("pico_min", {"P_REGS16": 0, "P_COUNTERS": 0}),
    ("pico_base", {}),
    ("pico_mul", {"P_MUL": 1}),
    ("pico_fastmul", {"P_FAST_MUL": 1}),
    ("pico_div", {"P_DIV": 1}),
    ("pico_barrel", {"P_BARREL": 1}),
    ("pico_rvc", {"P_COMPRESSED": 1}),
    ("pico_full", {"P_FAST_MUL": 1, "P_DIV": 1, "P_BARREL": 1, "P_COMPRESSED": 1}),
]
REPL = [1, 2, 4, 8, 16]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    pts = []
    add = lambda pid, gen, **lab: pts.append(point2(pid, part, gen, top="real_top", device=dev, clock_period=10,
                                                    labels=dict(lab)))
    for cid, g in PICO_CFGS:
        add(cid, dict(g, CORE=0, N=1), core="pico", n=1, cfg=cid)
    for core, cname in ((0, "pico"), (1, "sha"), (2, "aes")):
        for n in REPL:
            add("%s_x%02d" % (cname, n), {"CORE": core, "N": n, "P_MUL": 1}, core=cname, n=n, cfg="repl")
    for n in (1, 2, 4):
        add("mix_x%02d" % n, {"CORE": 3, "N": n, "P_MUL": 1}, core="mix", n=n, cfg="mix")
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## ۳. نتایج", "", ofat_table(recs, ["core", "n", "cfg"], sort="cb"), ""] + correlations(recs)
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    us = {x["ub"] for x in recs if x["ub"]}
    L.append("- **H1**: %s" % ("✅ ثابت (%s B)" % lib.fnum(list(us)[0]) if len(us) == 1 else "❌ %s" % us))
    for core in ("pico", "sha", "aes"):
        xs = sorted((x for x in recs if x["a"].get("core") == core and x["a"].get("cfg") == "repl" and x["cb"]),
                    key=lambda x: lib.to_int(x["a"].get("n")))
        if len(xs) >= 3:
            fit = lib.linfit([lib.to_float(x["a"]["n"]) for x in xs], [x["cb"] for x in xs])
            if fit:
                L.append("- **H2** %s: اندازه‌ی فشرده ≈ %s + %s × N بایت (R² = %.3f) → هر نسخه %s KB؛ LUT هر نسخه ≈ %s" % (
                    core, lib.fnum(fit[0]), lib.fnum(fit[1]), fit[2], lib.fnum(fit[1] / 1024.0, 1),
                    lib.fnum((xs[-1]["lut"] - xs[0]["lut"]) / max(1.0, lib.to_float(xs[-1]["a"]["n"]) - lib.to_float(xs[0]["a"]["n"])))))
    mix = [x for x in recs if x["a"].get("core") == "mix" and x["cb"]]
    homo = [x for x in recs if x["a"].get("cfg") == "repl" and x["cb"] and x["lut"]]
    if mix and len(homo) >= 4:
        fit = lib.linfit([x["lut"] for x in homo], [x["cb"] for x in homo])
        if fit:
            L.append("- **H3** خط همگن: اندازه ≈ %s + %.2f × LUT (R² = %.3f). باقی‌مانده‌ی طراحی‌های ترکیبی: %s" % (
                lib.fnum(fit[0]), fit[1], fit[2], "، ".join("%s: %s" % (x["point"], lib.pct(x["cb"] / (fit[0] + fit[1] * x["lut"]) - 1, 1)) for x in mix)))
    pico = [x for x in recs if x["a"].get("core") == "pico" and x["a"].get("cfg", "").startswith("pico") and x["cb"]]
    if pico:
        L.append("- **H4** PicoRV32: " + "، ".join("%s: %s LUT → %s B" % (x["point"], lib.fnum(x["lut"]), lib.fnum(x["cb"]))
                                              for x in sorted(pico, key=lambda x: x["cb"])))
    L.append("")
    return "\n".join(L + failures(rows))
