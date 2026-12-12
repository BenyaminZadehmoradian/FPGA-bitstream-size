"""Write experiments/SNN_*/README.md (study definition) from each study's META."""
import os

EXPECT = {
    "S01": "UG470 Table 1-1: xc7a35t = 17,536,096 bits for every design; Martina 2006, Koch, VERSATILE and ZyCAP show the same for other devices.",
    "S02": "UG470/UG570/UG1085; documented shared-die groups: 7A15T/35T/50T, 7A75T/100T, 7S6/7S15, 7Z010/7Z007S, KU3P/KU5P.",
    "S03": "Yan 2017 (Zynq partial): gzip% ≈ 0.5 + 0.23 × LUT% with r ≈ 0.98; Iša 2017: repeated design (FIR) down to 0.03.",
    "S04": "Koch 2007: preloaded RAM about 14% of the bitstream; UG380 (Spartan-6): BRAM 16 to 22%; Duhem 2012: zero BRAM compresses the most.",
    "S05": "UG908 Appendix C; Yan 2017: per-frame CRC +4.3%.",
    "S06": "No source that measured this directly was found; this study sets the noise floor for S01/S03.",
    "S07": "UG909; VERSATILE 2025 (5 RMs, all 1,238,308 B); Duhem 2012 (AES enc/dec/blackbox of the same size).",
    "S08": "UG470/UG570 (calc_config_time); DS181–183, DS922/923/925 (TPL/TPOR); Meyer 2011.",
    "S09": "Meyer 2011 (Spartan-6, fixed time 20 to 30 ms); PG213 (time = bits/BW without TPOR).",
    "S10": "\"A New Placement Approach to Minimizing FPGA Reconfiguration Data\" (IEEE 4595554) proposed placement to reduce reconfiguration data for partials; Fritzsch 2022 compresses at bitstream level (iCE40, up to 79%). No controlled measurement on Xilinx's own compression (MFW) with a pblock aligned to the frame rows was found.",
    "S11": "UG901 (synth_design options); the effect on bitstream size has not been measured in the literature.",
    "S12": "UG904 (opt/place/phys_opt/route directives and the ML-based Auto_n); S06: up to +16% with AltSpreadLogic_high.",
    "S13": "UG903/UG906; assumption: timing pressure replicates and spreads logic.",
    "S14": "Iša 2017 (repeated FIR compresses very well); VERSATILE 2025; Koch (real IP).",
    "S15": "UG901 (ram_style, use_dsp, srl_style); UG473/UG474 (frame structure for BRAM/CLB).",
    "S16": "UG470 (UNUSEDPIN, IOB/clock frames); UG472 (clock resources).",
    "S17": "UG470 Table 1-1 (the size depends only on the die); DS181/DS925 (grades).",
    "S18": "Yan 2017 (r ≈ 0.98 between LUT% and gzip on Zynq partials); this study measures all factors together and with the noise floor.",
    "S19": "Surrogate-model optimization (Bayesian optimisation / SMAC) has been used in the literature to tune FPGA tools for timing/area; no example for bitstream size/configuration time was found.",
    "S20": "UG909 (a frame spans the full clock-region height; RESET_AFTER_RECONFIG; SNAPPING_MODE); S07.",
    "S22": "S19 (version 1, AI worse than random); surrogate-model optimization (SMAC/BO).",
    "S23": "S03 (compressed size saturates from about 42% LUT); S10; Tan and DeMara 2006 only small designs.",
    "S24": "S18 (CV 19% with seed); Plunify: WNS varies 43 to 53% between seeds; UG949 (QoR variability).",
    "S25": "IEEE 4595554 (placement to minimize reconfiguration data); configuration sharing; UG904 (incremental implementation).",
    "S26": "Tan and DeMara 2006: external signals on one edge and close to the logic → smaller partial.",
    "S21": "UG908 Appendix C (list of bitstream properties); S05 (manual subset).",
}


def main(studies):
    for s in studies:
        m = s.META
        devs = getattr(s, "DEVICES", None)
        L = ["# %s — %s" % (m["id"], m["title"]), "",
             "> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.", "",
             "## Question", "", m["question"], "", "## Hypotheses", ""]
        L += ["- " + h for h in m["hypotheses"]]
        L += ["", "## Experiment design", "",
              "| Item | Value |", "|---|---|",
              "| Independent variable | %s |" % m["independent"],
              "| Controlled variables | %s |" % m["controls"],
              "| Outputs | %s |" % m["measured"],
              "| flow | `%s` (`experiments/common/%s`) |" % (m.get("flow", "build"), m.get("tcl", "build.tcl")),
              ]
        if devs:
            L.append("| Candidate devices (in order of preference) | %s |" % ", ".join("`%s`" % d for d in devs))
        L += ["", "## Expectation from the literature", "", EXPECT.get(m["id"], "—"), "",
              "## Independence", "",
              "- Each point is a separate Vivado process in `work/%s/<point>/`; no checkpoint or file is shared between points." % m["id"],
              "- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.",
              "- The report reads only `results/results.csv` of this study.", "",
              "## Run", "", "```bash"]
        if m.get("manual"):
            L.append("python3 experiments/run.py hw --part <part-of-your-board>   # e.g. xc7a35tcpg236-1")
        elif m.get("adaptive"):
            L.append("python3 experiments/run.py run %s -j 8     # %d rounds; each round is proposed from the previous results" % (m["id"], m["adaptive"]["rounds"]))
        else:
            L.append("python3 experiments/run.py run %s -j 2" % m["id"])
        L += ["```", "", "## Output", "",
              "- `results/results.csv` — one row per (point, variant)",
              "- `results/report.md` — full report with hypothesis checks",
              "- `results/environment.json` — Vivado version, OS, CPU/RAM, commit", ""]
        with open(os.path.join(s.DIR, "README.md"), "w") as f:
            f.write("\n".join(L))
        print("[readme]", os.path.join(os.path.basename(s.DIR), "README.md"))
