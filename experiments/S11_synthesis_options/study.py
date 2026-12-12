"""S11 - every synth_design option, one at a time, on a synthetic and a real design."""
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations,
                      generic_checks, mixed_generics, MEM_RANDOM, REAL_MIX, DEV7)

META = {
    "id": "S11",
    "title": "Synthesis options (synth_design) one at a time",
    "flow": "build",
    "question": "Which synthesis options change the compressed bitstream size (and therefore the configuration time), by how much, and at what cost in resources and timing?",
    "hypotheses": [
        "H1: The uncompressed size is constant for all options.",
        "H2: At least one option changes the compressed size by more than 1%.",
        "H3: Options that reduce resources (AreaOptimized_*, resource_sharing) reduce the compressed size; options that move logic into LUTs (max_dsp 0, max_bram 0, no_srlextract) increase it.",
        "H4: The effect of each option is explained by the number of touched column×CR (high r).",
    ],
    "independent": "One synth_design option per point (directive, flatten_hierarchy, fsm_extraction, resource_sharing, shreg_min_size, max_bram/dsp, no_lc, control_set_opt_threshold, keep_equivalent_registers, retiming, cascade_dsp, bufg, fanout_limit, no_srlextract).",
    "controls": "RTL (two designs: a synthetic mix and a real combination PicoRV32+SHA-256+AES), device, 10 ns clock, default implementation directives.",
    "measured": "LUT/FF/BRAM/DSP, WNS, power, non-zero frames, column×CR, size without/with compression.",
}
DEVICES = DEV7

OPTIONS = [
    ("base", []),
    ("dir_RuntimeOptimized", ["-directive", "RuntimeOptimized"]),
    ("dir_AreaOptimized_high", ["-directive", "AreaOptimized_high"]),
    ("dir_AreaOptimized_medium", ["-directive", "AreaOptimized_medium"]),
    ("dir_AlternateRoutability", ["-directive", "AlternateRoutability"]),
    ("dir_AreaMapLargeShiftRegToBRAM", ["-directive", "AreaMapLargeShiftRegToBRAM"]),
    ("dir_AreaMultThresholdDSP", ["-directive", "AreaMultThresholdDSP"]),
    ("dir_FewerCarryChains", ["-directive", "FewerCarryChains"]),
    ("dir_PerformanceOptimized", ["-directive", "PerformanceOptimized"]),
    ("dir_LogicCompaction", ["-directive", "LogicCompaction"]),
    ("dir_PowerOptimized_high", ["-directive", "PowerOptimized_high"]),
    ("dir_PowerOptimized_medium", ["-directive", "PowerOptimized_medium"]),
    ("flat_full", ["-flatten_hierarchy", "full"]),
    ("flat_none", ["-flatten_hierarchy", "none"]),
    ("fsm_one_hot", ["-fsm_extraction", "one_hot"]),
    ("fsm_sequential", ["-fsm_extraction", "sequential"]),
    ("fsm_johnson", ["-fsm_extraction", "johnson"]),
    ("fsm_gray", ["-fsm_extraction", "gray"]),
    ("fsm_off", ["-fsm_extraction", "off"]),
    ("share_on", ["-resource_sharing", "on"]),
    ("share_off", ["-resource_sharing", "off"]),
    ("shreg_min_5", ["-shreg_min_size", "5"]),
    ("shreg_min_33", ["-shreg_min_size", "33"]),
    ("no_srlextract", ["-no_srlextract"]),
    ("max_bram_0", ["-max_bram", "0"]),
    ("max_dsp_0", ["-max_dsp", "0"]),
    ("no_lc", ["-no_lc"]),
    ("cso_0", ["-control_set_opt_threshold", "0"]),
    ("cso_1", ["-control_set_opt_threshold", "1"]),
    ("cso_16", ["-control_set_opt_threshold", "16"]),
    ("keep_equiv", ["-keep_equivalent_registers"]),
    ("retiming", ["-retiming"]),
    ("global_retiming_on", ["-global_retiming", "on"]),
    ("cascade_dsp_tree", ["-cascade_dsp", "tree"]),
    ("cascade_dsp_force", ["-cascade_dsp", "force"]),
    ("bufg_0", ["-bufg", "0"]),
    ("fanout_64", ["-fanout_limit", "64"]),
    ("no_timing_driven", ["-no_timing_driven"]),
]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for dname, top, gen, mem in (("syn", "top2", mixed_generics(luts, 0.20), MEM_RANDOM(8)),
                                 ("real", "real_top", REAL_MIX, None)):
        for oid, args in OPTIONS:
            pts.append(point2("%s_%s" % (dname, oid), part, gen, mem=mem, top=top, device=dev, clock_period=10,
                              synth_args=args, labels={"design": dname, "option": oid}))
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
        L += ["### Design `%s`" % d, "", ofat_table(xs, ["option"]), ""]
        L += correlations(xs)
        L += ["**Hypothesis checks (%s):**" % d, ""] + generic_checks(xs) + [""]
        big = sorted((x for x in xs if x.get("delta") is not None), key=lambda x: -abs(x["delta"]))[:8]
        if big:
            L.append("Largest effects: " + ", ".join("`%s` %s" % (x["a"].get("option"), lib.pct(x["delta"], 2)) for x in big))
            L.append("")
    L += ["## 5. Summary", "",
          "- Each option affects the compressed size only through the resources it uses; the correlation table shows which mediating variable (LUT, column×CR, …) carries the effect.",
          "- Options that failed (for example, not supported in this version/family) are listed in the appendix.", ""]
    return "\n".join(L + failures(rows))
