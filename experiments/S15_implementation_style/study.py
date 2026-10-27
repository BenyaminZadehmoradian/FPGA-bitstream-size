"""S15 - same function, different implementation style (BRAM/LUTRAM/FF, DSP/LUT, SRL/FF)."""
import itertools
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations,
                      generic_checks, DEV7, lanes_for)

META = {
    "id": "S15",
    "title": "سبک پیاده‌سازی یک تابع: حافظه (BRAM/LUTRAM/FF)، ضرب (DSP/LUT)، شیفت (SRL/FF)",
    "flow": "build",
    "question": "اگر تابع ثابت بماند و فقط منبع سخت‌افزاری که آن را پیاده می‌کند عوض شود، اندازه‌ی فشرده چه تغییری می‌کند؟ کدام منبع «ارزان‌ترین» در بیت‌استریم است؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده ثابت است.",
        "H2: حافظه در BRAM کمترین اندازه‌ی فشرده را دارد (frameهای BRAM فقط با محتوای غیرصفر پر می‌شوند)؛ LUTRAM و FF بیشتر.",
        "H3: ضرب در DSP از ضرب در LUT کوچک‌تر است (frameهای DSP کم‌تعداد و تنظیمات ساده).",
        "H4: SRL از زنجیره‌ی FF کوچک‌تر است (یک LUT به‌جای ۳۲ FF).",
        "H5: اثرها تقریباً جمع‌پذیرند (برهم‌کنش کوچک در طرح فاکتوریل).",
    ],
    "independent": "طرح فاکتوریل کامل: MEM_STYLE (block/distributed/registers) × MULT_STYLE (DSP/LUT) × SR_STYLE (SRL/FF) = ۱۲ نقطه.",
    "controls": "تابع (۸ حافظه‌ی ۲۵۶×۳۲، ۱۶ ضرب‌کننده، ۶۴ زنجیره‌ی ۶۴ بیتی، ۵٪ lane)، دیوایس، کلاک ۱۰ ns.",
    "measured": "LUT/FF/LUTRAM/SRL/BRAM/DSP، WNS، توان، ستون×CR، اندازه‌ی بدون/با compression.",
}
DEVICES = DEV7
MEM = {0: "block", 1: "dist", 2: "regs"}
MUL = {0: "dsp", 1: "lut"}
SR = {0: "srl", 1: "ff"}


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for m, u, s in itertools.product(MEM, MUL, SR):
        gen = {"LANES": lanes_for(0.05, luts), "HETERO": 1, "MEM_N": 8, "MEM_DEPTH": 256, "MEM_STYLE": m,
               "MULT_LANES": 16, "MULT_STYLE": u, "SR_N": 64, "SR_LEN": 64, "SR_STYLE": s}
        pid = "mem_%s__mul_%s__sr_%s" % (MEM[m], MUL[u], SR[s])
        pts.append(point2(pid, part, gen, device=dev, clock_period=10,
                          labels={"mem_style": MEM[m], "mult_style": MUL[u], "sr_style": SR[s]}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    base = next((x for x in recs if x["point"] == "mem_block__mul_dsp__sr_srl" and x["cb"]), None)
    for x in recs:
        if base and x["cb"]:
            x["delta"] = x["cb"] / float(base["cb"]) - 1
    L += ["## ۳. نتایج", "", ofat_table(recs, ["mem_style", "mult_style", "sr_style", "m_lutram", "m_srl"]), ""]
    L += correlations(recs) + ["## ۴. بررسی فرضیه‌ها", ""] + generic_checks(recs)
    ok = [x for x in recs if x["cb"]]

    def main_effect(key, a, b):
        A = [x["cb"] for x in ok if x["a"].get(key) == a]
        B = [x["cb"] for x in ok if x["a"].get(key) == b]
        if A and B:
            return lib.mean(B) / lib.mean(A) - 1
        return None
    for h, key, a, others in (("H2", "mem_style", "block", ("dist", "regs")), ("H3", "mult_style", "dsp", ("lut",)),
                              ("H4", "sr_style", "srl", ("ff",))):
        effs = [(b, main_effect(key, a, b)) for b in others]
        txt = "، ".join("%s نسبت به %s: %s" % (b, a, lib.pct(e, 2)) for b, e in effs if e is not None)
        okh = all(e is not None and e > 0 for _, e in effs) if effs else None
        L.append("- **%s**: %s — %s" % (h, "✅" if okh else ("⚪" if okh is None else "❌"), txt or "—"))
    # additivity: predict every point from main effects
    if base and len(ok) >= 8:
        eff = {}
        for key, ref in (("mem_style", "block"), ("mult_style", "dsp"), ("sr_style", "srl")):
            for v in {x["a"].get(key) for x in ok}:
                e = main_effect(key, ref, v)
                eff[(key, v)] = e or 0.0
        errs = []
        for x in ok:
            pred = base["cb"] * (1 + sum(eff[(k, x["a"].get(k))] for k in ("mem_style", "mult_style", "sr_style")))
            errs.append(abs(x["cb"] / pred - 1))
        L.append("- **H5** (جمع‌پذیری): میانگین خطای مدل اثرهای اصلی = %s، بیشینه = %s" % (
            lib.pct(lib.mean(errs), 2), lib.pct(max(errs), 2)))
    L.append("")
    return "\n".join(L + failures(rows))
