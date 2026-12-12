"""S12 - every implementation option (opt/power_opt/place/phys_opt/route), one at a time."""
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations,
                      generic_checks, mixed_generics, MEM_RANDOM, DEV7, DEVUS, lanes_for)

META = {
    "id": "S12",
    "title": "Implementation options (opt, power_opt, place, phys_opt, route) one at a time",
    "flow": "build",
    "question": "With fixed RTL and synthesis, which implementation step and which directive change the compressed size? Do Vivado's own machine-learning directives (`Auto_1..3`) have an effect?",
    "hypotheses": [
        "H1: The uncompressed size is constant.",
        "H2: Place directives have the largest effect (S06: up to +16% with AltSpreadLogic_high); route and phys_opt have a smaller effect.",
        "H3: power_opt_design changes the size (BRAM enable gating and clock gating add logic).",
        "H4: Directives that spread logic (SpreadLogic, ExtraNetDelay) increase column×CR and the compressed size.",
    ],
    "independent": "One option per point: opt_design (8 directives + no opt), power_opt before/after place, place_design (all directives + no_timing_driven), phys_opt_design (9 directives), route_design (9 directives + no_timing_driven), phys_opt after route; + Auto_1..3 on UltraScale+.",
    "controls": "Mixed RTL (20% LUT, DSP, BRAM, memory, SRL), default synthesis, device, 8 ns clock.",
    "measured": "LUT/FF, WNS, power, non-zero frames, column×CR, size without/with compression, run time.",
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
    L += ["## 3. Results", ""]
    for d, xs in sorted(by_d.items()):
        base = next((x for x in xs if x["a"].get("option") == "base" and x["cb"]), None)
        for x in xs:
            if base and x["cb"]:
                x["delta"] = x["cb"] / float(base["cb"]) - 1
        L += ["### `%s`" % d, "", ofat_table(xs, ["option"]), ""]
        L += correlations(xs)
        L += ["**Hypothesis checks (%s):**" % d, ""] + generic_checks(xs)
        st = {}
        for x in xs:
            if x.get("delta") is not None:
                st.setdefault(x["a"].get("stage"), []).append(abs(x["delta"]))
        if st:
            L += ["", "Largest |Δ| per step (H2): " + ", ".join(
                "%s = %s" % (k, lib.pct(max(v), 2)) for k, v in sorted(st.items(), key=lambda kv: -max(kv[1])))]
        pw = [x for x in xs if x["a"].get("option", "").startswith("power_opt") and x.get("delta") is not None]
        if pw:
            L.append("- H3 (power_opt): " + ", ".join("%s %s" % (x["a"]["option"], lib.pct(x["delta"], 2)) for x in pw))
        L.append("")
    L += ["## 5. Summary", "",
          "- This table shows the \"budget\" of each implementation step on the compressed size; compare with the S18 noise floor.",
          "- The `Auto_n` directives use Vivado's own machine-learning model to choose the strategy and exist only on UltraScale+ and newer.", ""]
    return "\n".join(L + failures(rows))
