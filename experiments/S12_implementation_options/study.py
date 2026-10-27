"""S12 - every implementation option (opt/power_opt/place/phys_opt/route), one at a time."""
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations,
                      generic_checks, mixed_generics, MEM_RANDOM, DEV7, DEVUS, lanes_for)

META = {
    "id": "S12",
    "title": "گزینه‌های پیاده‌سازی (opt، power_opt، place، phys_opt، route) یکی‌یکی",
    "flow": "build",
    "question": "با RTL و سنتز ثابت، کدام مرحله و کدام directive پیاده‌سازی اندازه‌ی فشرده را عوض می‌کند؟ آیا directiveهای مبتنی بر یادگیری ماشینِ خود Vivado (`Auto_1..3`) هم اثری دارند؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده ثابت است.",
        "H2: directiveهای place بیشترین اثر را دارند (S06: تا +۱۶٪ با AltSpreadLogic_high)؛ route و phys_opt اثر کمتری دارند.",
        "H3: power_opt_design اندازه را تغییر می‌دهد (BRAM enable gating و clock gating منطق اضافه می‌کند).",
        "H4: directiveهایی که منطق را پخش می‌کنند (SpreadLogic، ExtraNetDelay) ستون×CR و اندازه‌ی فشرده را بالا می‌برند.",
    ],
    "independent": "یک گزینه در هر نقطه: opt_design (۸ directive + بدون opt)، power_opt قبل/بعد از place، place_design (همه‌ی directiveها + no_timing_driven)، phys_opt_design (۹ directive)، route_design (۹ directive + no_timing_driven)، phys_opt بعد از route؛ + Auto_1..3 روی UltraScale+.",
    "controls": "RTL ترکیبی (۲۰٪ LUT، DSP، BRAM، حافظه، SRL)، سنتز پیش‌فرض، دیوایس، کلاک ۸ ns.",
    "measured": "LUT/FF، WNS، توان، frame غیرصفر، ستون×CR، اندازه‌ی بدون/با compression، زمان اجرا.",
}
DEVICES = DEV7

OPT = ["Explore", "ExploreArea", "ExploreWithRemap", "ExploreSequentialArea", "AddRemap",
       "NoBramPowerOpt", "RuntimeOptimized", "Default"]
PLACE = ["Explore", "WLDrivenBlockPlacement", "EarlyBlockPlacement", "ExtraNetDelay_high", "ExtraNetDelay_low",
         "AltSpreadLogic_high", "AltSpreadLogic_medium", "AltSpreadLogic_low", "ExtraPostPlacementOpt",
         "ExtraTimingOpt", "SpreadLogic_high", "SpreadLogic_low", "RuntimeOptimized", "Quick"]
PHYS = ["Explore", "ExploreWithHoldFix", "ExploreWithAggressiveHoldFix", "AggressiveExplore",
        "AlternateReplication", "AggressiveFanoutOpt", "AddRetime", "AlternateFlowWithRetiming", "Default"]
ROUTE = ["Explore", "AggressiveExplore", "NoTimingRelaxation", "MoreGlobalIterations", "HigherDelayCost",
         "AdvancedSkewModeling", "AlternateCLBRouting", "RuntimeOptimized", "Quick"]
POST_ROUTE_PHYS = ["Explore", "AggressiveExplore"]
AUTO = ["Auto_1", "Auto_2", "Auto_3"]


def options():
    o = [("base", {})]
    o += [("opt_%s" % d, {"opt_directive": d}) for d in OPT]
    o += [("opt_skip", {"opt_skip": 1})]
    o += [("power_opt_pre", {"power_opt": 1}), ("power_opt_post", {"post_place_power_opt": 1})]
    o += [("place_%s" % d, {"place": d}) for d in PLACE]
    o += [("place_no_timing_driven", {"place_args": ["-no_timing_driven"]})]
    o += [("phys_%s" % d, {"phys_opt": d}) for d in PHYS]
    o += [("route_%s" % d, {"route": d}) for d in ROUTE]
    o += [("route_no_timing_driven", {"route_args": ["-no_timing_driven"]})]
    o += [("postroute_phys_%s" % d, {"post_route_phys_opt": d}) for d in POST_ROUTE_PHYS]
    return o


def points(ctx):
    pts = []
    part, dev = pick(ctx, DEVICES)
    if part:
        luts, _, _ = resources(ctx, part)
        gen = mixed_generics(luts, 0.20)
        for oid, kn in options():
            pts.append(point2(oid, part, gen, mem=MEM_RANDOM(8), device=dev, clock_period=8,
                              labels={"design": "syn7", "option": oid, "stage": oid.split("_")[0]}, **kn))
    upart, udev = pick(ctx, DEVUS)
    if upart:
        luts, _, _ = resources(ctx, upart)
        gen = {"LANES": lanes_for(0.20, luts), "HETERO": 1, "MULT_LANES": 16, "SR_N": 16}
        for oid, kn in [("base", {})] + [("place_%s" % d, {"place": d}) for d in AUTO + ["Explore", "AltSpreadLogic_high"]] + \
                       [("route_%s" % d, {"route": d}) for d in ("Explore", "AggressiveExplore")]:
            pts.append(point2("us_" + oid, upart, gen, device=udev, clock_period=4,
                              labels={"design": "synUS", "option": oid, "stage": oid.split("_")[0]}, **kn))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    by_d = {}
    for x in recs:
        by_d.setdefault(x["a"].get("design"), []).append(x)
    L += ["## ۳. نتایج", ""]
    for d, xs in sorted(by_d.items()):
        base = next((x for x in xs if x["a"].get("option") == "base" and x["cb"]), None)
        for x in xs:
            if base and x["cb"]:
                x["delta"] = x["cb"] / float(base["cb"]) - 1
        L += ["### `%s`" % d, "", ofat_table(xs, ["option"]), ""]
        L += correlations(xs)
        L += ["**بررسی فرضیه‌ها (%s):**" % d, ""] + generic_checks(xs)
        st = {}
        for x in xs:
            if x.get("delta") is not None:
                st.setdefault(x["a"].get("stage"), []).append(abs(x["delta"]))
        if st:
            L += ["", "بیشترین |Δ| در هر مرحله (H2): " + "، ".join(
                "%s = %s" % (k, lib.pct(max(v), 2)) for k, v in sorted(st.items(), key=lambda kv: -max(kv[1])))]
        pw = [x for x in xs if x["a"].get("option", "").startswith("power_opt") and x.get("delta") is not None]
        if pw:
            L.append("- H3 (power_opt): " + "، ".join("%s %s" % (x["a"]["option"], lib.pct(x["delta"], 2)) for x in pw))
        L.append("")
    L += ["## ۵. جمع‌بندی", "",
          "- این جدول «بودجه‌ی» هر مرحله‌ی پیاده‌سازی را روی اندازه‌ی فشرده نشان می‌دهد؛ با کف نویز S18 مقایسه کنید.",
          "- directiveهای `Auto_n` از مدل یادگیری ماشینی خود Vivado برای انتخاب استراتژی استفاده می‌کنند و فقط روی UltraScale+ و جدیدتر وجود دارند.", ""]
    return "\n".join(L + failures(rows))
