# Full literature review, new ideas and combined ideas

> Status: 12 December 2026.
>
> This document does three things:
> 1. It collects and classifies all related work in FPGA, AI and neighbouring fields (compilers, remote updates, reliability).
> 2. For each of the 18 earlier ideas, it shows the closest prior work.
> 3. It defines new ideas (19 to 31). Several of them combine several ideas.
>
> Wherever a number appears, it is either from the text of the paper (with a reference) or from our own measurement on the existing files and runs (S31, S36).
>
> Status list of the 18 earlier ideas: [`ideas_report.md`](ideas_report.md). Earlier references (P1 to P44): [`references.md`](references.md).

## 0. Search method

**Snowballing on the citation graph.** This was done with scripts in [`literature_analysis/review/`](../literature_analysis/review/) and is reproducible.
- **Seeds (66 papers):** all of P1 to P44 plus 22 key AI and tool papers. Some examples:
  - RL for placement (Mirhoseini)
  - InTime, DATuner, Hyperband
  - RapidWright, BitMan, byteman, GoAhead
  - MicroBitstreams, FPGA-Diff
- **Matching and citation graph:**
  - Each seed was matched to an exact identifier with Semantic Scholar.
  - Then all papers citing it (up to 800 papers) and all papers it cites were taken from OpenAlex.
  - 5 seeds could not be matched: P15, P37 and three generic titles.
- **46 keyword searches,** each with 100 results. Examples: compression, floorplan, relocation, differential update, scrubbing, Tandem, ML for placement and routing, LLM for EDA, Bayesian optimization, compilers and code size, over-the-air (OTA) firmware updates.
- **Web search for 2024 to 2026 work** that is not in the graphs yet. Examples: FPGA-Diff (DSD 2026), PACT and LATCH (arXiv 2026), TopoGeoNet.

**Screening result:**
- 4,329 unique records.
- 1,135 records with relevance score ≥ 8: keywords bitstream, configuration, frame, floorplan and so on, plus the number of links to the seeds. This list is in [`literature_analysis/review/corpus.csv`](../literature_analysis/review/corpus.csv).
- 360 core records (score ≥ 12): all titles were read.
- About 90 papers: the abstract was read.

**Limitations:**
- The full text of most IEEE and ACM papers is closed.
- Papers of which only the abstract was read are marked with 🟡 in the tables.
- Google Scholar was not available.
- The reference lists of IEEE papers are hidden in Semantic Scholar, but OpenAlex had them.

---

## 1. Map of the literature (12 areas)

### 1-1. The closest work to the main claim of the project: placement and routing to reduce configuration data

| Work | What it did | Reported result | How we differ |
|---|---|---|---|
| **P. Stepien, M. Vasilko, *On Feasibility of FPGA Bitstream Compression During Placement and Routing*, FPL 2006** ([doi](https://doi.org/10.1109/fpl.2006.311306)) 🟡 | Optimizes P&R so that configuration data is not spread and compression improves | Compression ratio up to 5 times, without harming timing, "for some designs" | **The earliest work with the same goal as cafe; it was not in our references.** We work with unmodified commercial Vivado and only with a pblock. We measured the size with AMD's own compressor (MFW) on 7-series and US+, and we also took placement noise and statistics into account |
| A. Montone et al., *A Reconfiguration-Aware Floorplacer for FPGAs*, ReConFig 2008 ([doi](https://doi.org/10.1109/reconfig.2008.36)) 🟡 | Partitioning and floorplanning that consider the configuration granularity | — | The goal is PR, not the size of a compressed full bitstream |
| L. Bozzoli, L. Sterpone, *An Optimized Frame-Driven Routing Algorithm for Reconfigurable SRAM-Based FPGAs*, IEEE Access 2020 ([doi](https://doi.org/10.1109/access.2020.2978632)) 🟡 | Routing that reduces the number of used frames | Reconfiguration time up to 40% shorter | The routing-level counterpart of cafe. We measured the same thing with `CONTAIN_ROUTING` in Vivado (idea 25) |
| A. Kulkarni, T. Davidson, K. Heyse, D. Stroobandt (Ghent University), *Improving reconfiguration speed for dynamic circuit specialization using placement constraints*, ReConFig 2014 ([doi](https://doi.org/10.1109/reconfig.2014.7032534)) 🟡 | Placement constraints on the parameter-dependent logic | Reconfiguration 14 times faster, with about 6% loss of performance | The same mechanism (fewer frames with a location constraint), but for DCS (Dynamic Circuit Specialization), not the full bitstream |
| *Configuration Sharing Optimized Placement and Routing*, ReConFig 2010 ([doi](https://doi.org/10.1109/ReConFig.2010.58)); B. Al Farisi et al., *Enabling FPGA routing configuration sharing in DPR*, DAES 2014 ([doi](https://doi.org/10.1007/s10617-014-9143-8)) | P&R that maximizes the bits shared between modes | — | Basis of ideas 3 and 24 |
| P32 (Tan and DeMara 2006), P33 (Chen 2008), P40 to P44, U. Malik and O. Diessel (FPT 2004) | Already in `references.md` | | |

**Consequence for the novelty claim.** We are not the first to steer placement to shrink configuration data. Stepien and Vasilko (2006) and Bozzoli and Sterpone (2020) had the same goal. The correct claims are:
1. Today's commercial tool without modification; only pblock and pins.
2. The full size with AMD's own built-in compressor, on 7-series and US+.
3. A measured mechanism: (column × CR) with r ≈ 0.95 to 0.99.
4. Placement noise and statistical tests; none of these works reported them.
5. An open tool with a timing test.

Table 18.1 in `analysis.md` must include these two works too. This was done.

### 1-2. Bitstream compression algorithms and hardware decompressors

- **Earlier work in our references:** P2, P6 to P10, P12 to P14, P18 to P21, P23 and P25.
- **New work found:**
  - U. Malik and O. Diessel, *The Entropy of FPGA Reconfiguration*, FPL 2006 ([doi](https://doi.org/10.1109/fpl.2006.311223)): a theoretical compression bound (entropy). Simple compressors are 1 to 10% away from this bound.
  - U. Malik, thesis *Configuration encoding techniques for fast FPGA reconfiguration*, UNSW 2006 ([doi](https://doi.org/10.26190/unsworks/16104)): a circuit changes only a few bits of the "null configuration". With suitable encoding, the distance to the theoretical limit is 5%.
  - S. A. Razavi and M. Saheb Zamani, *Improving bitstream compression by modifying FPGA architecture*, FPGA 2013 ([doi](https://doi.org/10.1145/2435264.2435294)): ordering the mux inputs in the switch box improves compression by 46%. Requires an architecture change.
  - A. Abdelhadi and G. Lemieux, *Configuration Bitstream Reduction … by Enumerating LUT Input Permutations*, ReConFig 2011 ([doi](https://doi.org/10.1109/reconfig.2011.20)): ⌊log2(k!)⌋ bits are removed from each LUT; 14% for LUT6.
  - F. Hussain et al., *Exploring FPGA Logic Block Architecture for Reduced Configuration Memory*, AECE 2022 ([doi](https://doi.org/10.4316/aece.2022.03002)): sharing LUT tables with NPN classification; 30% less LUT memory.
  - Adaptive LZW for partials: H. Gu and C. Shurong, CISP 2008 ([doi](https://doi.org/10.1109/cisp.2008.253)).
  - *An Improved LZO Compression Algorithm for FPGA Configuration Bitstream Files*, CMC 2025 ([doi](https://doi.org/10.32604/cmc.2025.058688)): for space use.
  - L. Ren et al., *Low complexity decompression method for FPGA bitstreams*, IJIS 2025 ([doi](https://doi.org/10.1007/s10207-025-00982-9)).
  - S. Ma and P. Ampadu, *Self-decompressing FPGA Bitstreams*, MWSCAS 2019 ([doi](https://doi.org/10.1109/mwscas.2019.8885346)): like a self-extracting archive; the FPGA itself decompresses through PR.
  - *ZipStream*, IDT 2013 ([doi](https://doi.org/10.1109/idt.2013.6727128)).
  - Several less reliable works in non-indexed journals: improved RLE, Golomb and bit-mask (2013 and 2023).
- **Relation to us:**
  - S27 had shown that general-purpose compressors give 6 to 7 times smaller files than MFW.
  - S36 (idea 20) shows that when a decompressor is available, frame-level re-packing adds only 0.2 to 2.5 percentage points.

### 1-3. Frame removal, two-stage boot and a small start-up bitstream

- **Frame removal:** P11 (Sellers et al. 2009).
- **Two-stage boot:**
  - P3: J. Meyer et al., Fast Start-up for Spartan-6, DATE 2011.
  - J. Meyer et al., *Embedded Systems Start-Up under Timing Constraints on Modern FPGAs*, FPL 2011 ([doi](https://doi.org/10.1109/fpl.2011.28)): two-stage start-up in automotive.
  - M. Hübner et al., *Fast Sequential FPGA Startup Based on PR*, ISVLSI 2010 ([doi](https://doi.org/10.1109/isvlsi.2010.19)).
  - P. Ostler, *FPGA Bootstrapping Using Partial Reconfiguration*, BYU 2011.
  - P. Ostler and M. Wirthlin, *Reducing Rad-Hard Memories for FPGA Configuration Storage on Space-bound Payloads*, 2011: a compressed bootstrap design below 2% of the largest FPGA.
  - C. Sozio et al., *MicroBitstreams: Reducing Configuration Time of Encrypted Bitstreams*, PAINE 2023 ([doi](https://doi.org/10.1109/paine58317.2023.10317966)): a small "critical" bitstream + PR. Configuration time 88.7% shorter than encrypted and 57.6% shorter than encrypted+compressed.
  - **AMD Tandem Configuration** ([UG909](https://docs.amd.com/r/en-US/ug909-vivado-partial-reconfiguration/Tandem-Configuration-and-PCIe)): the first stage brings up PCIe in under 120 ms.
- **Relation to us:**
  - These works proved that a small first stage is worth it.
  - None of them made the first stage smaller with a floorplan and frame re-packing. That is idea 21.

### 1-4. Differential and remote updates

- **Earlier work:** P33 (Chen 2008), P40 and P44.
- **New work:**
  - I. Kennedy, *Fast reconfiguration through difference compression*, FCCM 2003 ([doi](https://doi.org/10.1109/FPGA.2003.1227263)).
  - S. Gören et al., *Enabling difference-based DPSR for large differences*, IDT 2013 ([doi](https://doi.org/10.1109/idt.2013.6727108)).
  - J. Vliegen et al., *A single-chip solution for the secure remote configuration of FPGAs using bitstream compression*, ReConFig 2013 ([doi](https://doi.org/10.1109/reconfig.2013.6732330)).
  - **S. Mehra, T. Stefanov, N. Mentens, *FPGA-Diff: Differential Bitstream Mechanisms for Efficient Secure Remote Updates of FPGAs*, DSD 2026 ([doi](https://doi.org/10.23919/dsdcps00089.2026.00046))**: the difference of two full bitstreams is written to flash. Update time up to 97% and energy up to 70% lower for a small change; at least 15% and 10% for a complex change.
  - G. Kornaros et al., *Flexible Updating of IoT Computing Functions through Optimizing DPR*, TECS 2024 ([doi](https://doi.org/10.1145/3643825)).
  - Focus on incremental compilation:
    - Y. Xiao et al., *HiPR*, FPL 2022 ([doi](https://doi.org/10.1109/fpl57034.2022.00022)) and *ExHiPR*, TRETS 2024 ([doi](https://doi.org/10.1145/3617837)).
    - L. Guo et al., *RapidStream 2.0*, TRETS 2023 ([doi](https://doi.org/10.1145/3593025)).
  - Neighbouring field: K. Arakadakis et al., *Firmware Over-the-air Programming Techniques for IoT Networks – A Survey*, ACM CSUR 2021 ([doi](https://doi.org/10.1145/3472292)). In software, delta and compression are used together.
- **Relation to us:**
  - FPGA-Diff takes the difference on the bytes of the file.
  - We can take the difference on the real content of the configuration memory (`cfgmem7`), write it with the device's own commands, and make the difference itself small with idea 11 (pblock + incremental). That is idea 22.

### 1-5. Floorplanning for reconfigurable regions (DFX/PR)

- **Earlier work:** P34 (Vipin and Fahmy 2012).
- **New work:**
  - M. Rabozzi et al., MILP floorplanning, FCCM 2014 ([doi](https://doi.org/10.1109/fccm.2014.61)) and relocation-aware floorplanning, IPDPSW 2015 ([doi](https://doi.org/10.1109/ipdpsw.2015.52)).
  - A. Morales-Villanueva and A. Gordon-Ross, *Partial Region and Bitstream Cost Models*, IPDPSW 2015 ([doi](https://doi.org/10.1109/ipdpsw.2015.148)).
  - PRFloor, FPGA 2016 ([doi](https://doi.org/10.1145/2847263.2847270)).
  - FLORA, TECS 2019 ([doi](https://doi.org/10.1145/3358202)).
  - DUPRFloor, TCAD 2020 ([doi](https://doi.org/10.1109/tcad.2020.3022345)).
  - HETRIS, FPT 2015 ([doi](https://doi.org/10.1109/fpt.2015.7393136)).
  - M. Nguyen and J. Hoe, *Amorphous DPR*, 2017 ([arXiv](https://doi.org/10.48550/arxiv.1710.08270)): region boundaries are flexible.
- **Relation to us:**
  - Idea 12 (a shape that minimizes the total of the partials) is not the main goal of these works. They minimize area, wirelength and the number of wasted frames.
  - Idea 12 is new, but its tools are ready.

### 1-6. Relocation and bitstream manipulation (tools)

- **Earlier work:** P22 (Beckhoff et al. 2014).
- **New tools and work:**
  - BitMan, DATE 2017 ([dl.acm](https://dl.acm.org/doi/pdf/10.5555/3130379.3130592)).
  - K. Manev et al., **byteman**, FPT 2022 ([doi](https://doi.org/10.1109/icfpt56656.2022.9974549); [GitHub](https://github.com/FPGA-Research-Manchester/byteman)): 7-series and US+, including multi-die.
  - GoAhead (2012).
  - AutoReloc 2016, RePaBit 2016, REPLICA 2005 and 2006.
  - L. Bozzoli and L. Sterpone, *COMET*, 2018: a configuration-memory analysis tool.
  - C. De Sio et al., *PyXEL*, SMACD 2023 ([doi](https://doi.org/10.1109/smacd58065.2023.10192116)).
  - F. Cao et al., *Direct modification of FPGA bitstream under physical resource-configuration frame mapping*, Integration 2026 ([doi](https://doi.org/10.1016/j.vlsi.2026.102916)).
  - E. Puschner et al., *Patching FPGAs*, ASHES 2024 ([doi](https://doi.org/10.1145/3689939.3695779)).
  - Project X-Ray, the bit-level database of the 7 series ([prjxray-db](https://github.com/f4pga/prjxray-db)).
- **Relation to us:**
  - `cfgmem7` belongs to the same family as these tools, but its goal is size.
  - Our test: the prjxray database for xc7a50t has 4,974 of 5,408 frame addresses (92%). Undocumented columns (434 frames) are missing. So the complete address order can only be obtained from a debug bitstream of Vivado itself (S30).
  - byteman is the basis of idea 27.

### 1-7. Configuration time, power and energy

- **Earlier work:** P1, P5, P15 to P17, P24, P26 to P31.
- **New work:**
  - J. A. Clemente et al., *Configuration Mapping Algorithms to Reduce Energy and Time Reconfiguration Overheads*, TVLSI 2013 ([doi](https://doi.org/10.1109/tvlsi.2013.2271917)).
  - A. Nafkha and Y. Louët, *Accurate measurement of power consumption overhead during FPGA DPR*, ISWCS 2016 ([doi](https://doi.org/10.1109/iswcs.2016.7600972)): a measurement method on a board, useful for S09.
  - Z. Li and S. Hauck, *Configuration prefetching*, FPGA 2002 ([doi](https://doi.org/10.1145/503048.503076)).
  - FaRM (2011), UPaRC (2012).
- **Relation to us:** the basis of the claim "a smaller file means less time and energy". In this project, without a board, only the time can be computed, from the formula. Details: [`config_time_energy_simulation.md`](config_time_energy_simulation.md).

### 1-8. Reliability: essential bits and scrubbing

- B. Schmidt, D. Ziener, J. Teich et al., *Optimizing Scrubbing by Netlist Analysis for FPGA Configuration Bit Classification and Floorplanning*, Integration 2017 ([doi](https://doi.org/10.1016/j.vlsi.2017.06.012); [arXiv](https://arxiv.org/abs/1707.08134)): floorplanning as a tool to reduce MTTR.
- M. Mousavi et al., *MTTR reduction of FPGA scrubbing*, MICPRO 2023 ([doi](https://doi.org/10.1016/j.micpro.2023.104841)): MTTR 25% lower on average and 68% in the best case.
- C. Fibich et al., *Automated Bitstream-Level Cost-Reliability DSE*, TCAD 2025 ([doi](https://doi.org/10.1109/tcad.2025.3573225)): Pareto for partial TMR on 7-series.
- L. Sterpone, reliability-aware placement algorithms (2010).
- BAFFI, DATE 2023 ([doi](https://doi.org/10.23919/date56975.2023.10137300)).
- **Relation to us:** cafe reduces the number of touched frames. So it probably also reduces the essential frames and the scrubbing time. This is the hypothesis of idea 23, measured with Vivado's own `.ebd` file.

### 1-9. ML for placement, routing and timing on FPGAs

- **Predicting routability and congestion:**
  - A. Al-Hyari et al., FPL 2019 ([doi](https://doi.org/10.1109/fpl.2019.00060)): CNN.
  - H. Szentimrey et al., TODAES 2020 ([doi](https://doi.org/10.1145/3373269)).
  - C.-W. Pui et al., ICCAD 2017 ([doi](https://doi.org/10.1109/iccad.2017.8203880)).
  - Q. Yang et al., cGAN + GNN, TODAES 2025 ([doi](https://doi.org/10.1145/3773770)).
  - TopoGeoNet, TODAES 2026 ([dl.acm](https://dl.acm.org/doi/10.1145/3808232)).
- **RL for placement:**
  - M. Elgammal, K. Murray, V. Betz, *RLPlace*, TCAD 2021 ([doi](https://doi.org/10.1109/tcad.2021.3109863)).
  - A. Mirhoseini et al., *Chip placement with deep RL*, 2020 and 2021 ([arXiv](https://doi.org/10.48550/arxiv.2004.10746)).
- **Predicting timing and resources in HLS:** Pyramid, FPL 2019 ([doi](https://doi.org/10.1109/fpl.2019.00069)).
- **Relation to us:**
  - None of them predicts the bitstream size or the footprint (column × CR).
  - Our idea 5 showed that simple features are not enough (S31).
  - But the footprint after placement ranks the final size with Spearman 0.943. This is the basis of idea 19.

### 1-10. Automatic tool tuning and search (autotuning, BO, bandit)

- **Automatic tuning of FPGA tools:**
  - N. Kapre et al., *InTime*, FPGA 2015 ([doi](https://doi.org/10.1145/2684746.2689081)) and *Driving Timing Convergence … ML and Cloud*, FCCM 2015 ([doi](https://doi.org/10.1109/fccm.2015.36)).
  - G. Liu et al., *DATuner*, FPGA 2018 ([doi](https://doi.org/10.1145/3174243.3174978)): a bandit over several search methods.
  - D. Paletti et al., *Dovado*, 2021 ([doi](https://doi.org/10.1109/ipdpsw52791.2021.00027)).
  - AutoDSE, TODAES 2022 ([doi](https://doi.org/10.1145/3494534)).
- **General search methods:**
  - L. Li et al., *Hyperband*, JMLR ([arXiv](https://doi.org/10.48550/arxiv.1603.06560)).
  - S. Falkner et al., *BOHB*, ICML 2018 ([arXiv](https://doi.org/10.48550/arxiv.1807.01774)).
  - S. Belakaria et al., *MESMO*, NeurIPS 2019: multi-objective BO.
  - MF-BO survey, 2023 ([arXiv](https://arxiv.org/html/2311.13050v2)).
- **Relation to us:**
  - These works target timing. None of them tuned the bitstream size or the pblock shape.
  - Idea 14 belongs to the same family as Hyperband and BOHB.
  - Idea 26 (BOHB with placement as low fidelity) is a new combination.

### 1-11. LLMs and intelligent agents for EDA and FPGA

- H. Wu et al., *ChatEDA*, TCAD 2024 ([doi](https://doi.org/10.1109/tcad.2024.3383347)).
- M. Liu et al., *ChipNeMo*, 2023.
- J. Pan et al., *A Survey of Research in LLMs for EDA*, TODAES 2025 ([doi](https://doi.org/10.1145/3715324)).
- **PACT: Post-route Agentic Checkpoint Tuning for FPGA Timing Closure**, 2026 ([arXiv](https://arxiv.org/html/2608.23602v2)): on Vivado's own DCP.
- **LATCH**, 2026 ([arXiv](https://arxiv.org/abs/2610.16625)): on 16 designs and 7 LLMs.
  - The acceptance rate of expert-written instructions is 98.2%, of direct EDA operations 71.4%, and of procedures the LLM builds itself 17.9%.
  - The Fmax improvement in successful runs is about 3.2 to 3.4%.
- VTR-LLM, TRETS 2026 ([dl.acm](https://dl.acm.org/doi/10.1145/3829373)).
- TimelyHLS (2025) and FPGAgent (2026).
- **Relation to us:**
  - Idea 16 is no longer "exploratory and without precedent". PACT and LATCH showed that the agent must work inside a "deterministic harness" with fixed instructions.
  - None of them targeted the bitstream size. That is idea 28.

### 1-12. Neighbouring fields: compilers, open data and floorplanning in HLS

- **Compilers:** M. Trofin et al., *MLGO*, 2021 ([arXiv](https://doi.org/10.48550/arxiv.2101.04808)): ML for inlining with code size as the goal; up to 7% smaller, in real LLVM.
  - The software counterpart of our work: "output size" as the goal of a commercial tool.
  - Its lesson: the model must be inside the tool itself, with a policy learned on local decisions, not an external predictor. This agrees with the negative result of idea 5.
- **Coarse-grained floorplanning in HLS:**
  - L. Guo et al., *AutoBridge*, FPGA 2021 ([doi](https://doi.org/10.1145/3431920.3439289)).
  - TAPA (2023), RapidStream IR (2024).
  - They assign modules to clock-region slots; their goal is frequency. Idea 30 adds the frame cost to this.
- **Benchmarks:** Koios, FPL 2021 ([doi](https://doi.org/10.1109/fpl53798.2021.00068)) and VTR 9, TRETS 2025 ([doi](https://doi.org/10.1145/3734798)). The model for idea 17.

---

## 2. Closest prior work for each of the 18 ideas

| # | Idea | Closest prior work | What remains new |
|---|---|---|---|
| 1 | Clean-up after placement | Stepien and Vasilko 2006; Configuration Sharing P&R 2010 | With commercial Vivado and a hook on the DCP, on the 33 S28 pairs |
| 2 | Non-rectangular fence | Amorphous DPR 2017; Rabozzi 2014 | Goal: compressed full bitstream, not PR |
| 3 | Deliberately identical frames | Beckhoff 2014 (relocation); Al Farisi 2014 (routing sharing) | Combination with MFW; idea 27 |
| 4 | Packing the BRAMs together | No direct work found | New |
| 5 | Footprint prediction | Pyramid 2019; Al-Hyari 2019 (routability) | Negative; idea 19 replaces it |
| 6 | Smart fence search | InTime, DATuner, Dovado | Goal is size and pblock shape, not tool options |
| 7 | Pareto | MESMO 2019; Fibich 2025 | From the runs cafe builds anyway; no extra run |
| 8 | Timing risk | Kapre 2015; routability models | Negative |
| 9 | File re-packing | Sellers 2009; Malik 2006; MicroBitstreams 2023 | With Vivado's own commands, with correctness proven on 206 files |
| 10 | Configuration-memory model | prjxray, COMET, byteman, PyXEL | Exact check of two files (replay) |
| 11 | Fence for updates | P33 (Chen 2008); FPGA-Diff 2026; HiPR | Measured on today's Vivado with pblock + incremental |
| 12 | Shape of the DFX region | Vipin 2012; PRFloor; FLORA; Morales-Villanueva 2015 | Goal "total of the partials" |
| 13 | Pins and fence together | Tan and DeMara 2006 (pins on one edge) | Automatic search of the I/O weight |
| 14 | Fewer runs | Hyperband, BOHB, DATuner | On Vivado's placement noise, measured |
| 15 | Transfer between chips | Mirhoseini 2021 (transfer between blocks) | Negative |
| 16 | LLM assistant | ChatEDA, PACT, LATCH (2026) | No longer without precedent; idea 28 |
| 17 | Open benchmark | Koios, VTR 9 | No benchmark has a bitstream-size metric |
| 18 | Vivado plug-in | InTime and Plunify (commercial) | Open and reproducible |

---

## 3. New ideas (19 to 31)

✅ measured and worked · ➖ measured with a small gain · ⏳ the study is ready and waiting for a Vivado run · ❔ cannot be tested with the current tools

| # | Idea | Combines | Basis in the literature | Status | Result |
|---|---|---|---|---|---|
| **19** | **Screening with placement only:** all 6 fences are built only up to placement, and only the k with the lowest post-placement footprint are routed | 5 + 6 + 14 + S10 mechanism | Hyperband and BOHB (multi-fidelity) | ✅ S31 | Routing 2 of 6: the same winner was found in 60 of 66 sets. Mean loss 0.69 percentage points (median 0) and **33.4% less Vivado time**. Routing 1: 46 of 66, and 42% less time |
| **20** | **Layered compression:** frame re-packing followed by a general-purpose compressor | 9 + S27 | Malik 2006; Self-decompressing 2019 | ➖ S36 | LZMA on Vivado's file: 85.0% smaller. On the re-packed file: 85.2%. The gain of re-packing when a decompressor exists is 0.2 to 2.5 percentage points. Re-packing matters only where there is no decompressor |
| **21** | **Smaller two-stage boot:** the first stage (empty region) with frame re-packing | 9 + 12 + Tandem/MicroBitstreams | Meyer 2011; Ostler 2011; Sozio 2023 | ✅ on one design (S36); ⏳ a real design needs a new study | First stage: Vivado 258,884 B; re-packed 76,296 B. That is **22.5%** of the full file with the module (339,004 B). Second stage (partial) 156,168 B |
| **22** | **Exact differential update:** the difference of two versions on the memory content, written with the device's own commands | 9 + 10 + 11 | Kennedy 2003; FPGA-Diff 2026 | ⏳ after S30 (xc7a100t address order) on the same 24 S25 pairs, without new runs | — |
| **23** | **Essential bits:** does the cafe fence also reduce the number of essential frames (faster scrubbing)? | cafe + reliability | Schmidt 2017; Mousavi 2023; Fibich 2025 | ⏳ stage B (`ebd`/`febd`) | — |
| **24** | **LUT input permutation and pin locking:** for more identical or more zero frames | 3 + architecture literature | Abdelhadi and Lemieux 2011; Razavi 2013; Hussain 2022 | ❔ needs RapidWright or prjxray | — |
| **25** | **`CONTAIN_ROUTING` first, then the cafe fence as fallback** | 2 + frame-driven routing | Bozzoli and Sterpone 2020 | ✅ from the S28 ablation | Routed in only 8 of 33 pairs. In those 8 pairs 38.0% against 28.7% saving. Over all 33 pairs: mean **22.8 → 25.0%**, with one extra run per pair |
| **26** | **BOHB for the fence shape:** placement as low fidelity, route only for the best | 6 + 14 + 19 | Falkner 2018; MF-BO | ⏳ analysis on the k18 data (stage D), no extra run | — |
| **27** | **Identical modules with relocation:** implement once and copy the bitstream to aligned regions, so that the frames are inherently identical and MFW writes the repetition once | 3 + 12 + byteman | Beckhoff 2014; byteman 2022 | ❔ needs byteman to be installed and a new study | — |
| **28** | **LLM agent inside cafe's deterministic harness:** only fixed instructions (hooks 1, 2, 4, 25); each suggestion is checked with a Vivado run; Pareto output | 16 + 7 + 19 | PACT 2026; LATCH 2026 | ❔ not reproducible; reportable only with a fixed model and prompt and several replicates | — |
| **29** | **Hooks together:** BRAM packing + cutting empty columns + clean-up, in one run | 1 + 2 + 4 | — | ⏳ stage B (`combo`) | — |
| **30** | **Coarse-grained HLS floorplan with a frame cost** | 5 + AutoBridge | AutoBridge 2021; TAPA 2023 | ❔ this project has no HLS design | — |
| **31** | **cafe for Dynamic Circuit Specialization:** parameter-dependent logic in the fewest frames | 4 + 12 | Kulkarni et al. 2014 (Ghent) | ❔ no DCS design; the cheapest path is cooperation with the Stroobandt group | — |

### Details of the ideas that were measured

**Idea 19: screening with placement only** ([`results/S31_ideas_offline/report.md`](../results/S31_ideas_offline/report.md), section Idea 19)

| Method | Sets | Same winner | Mean loss (percentage points) | Less Vivado time |
|---|---|---|---|---|
| Route 1 | 66 | 46 | 1.10 | 41.9% |
| Route 2 | 66 | 60 | 0.69 | 33.4% |
| Route 3 | 66 | 65 | 0.46 | 25.0% |
| Comparison: build the 2 with the lowest `est_cost` (idea 5) | 66 | 32 | 2.33 | — |

- Vivado is deterministic: the placement of each fence is the same as in the full run. So these numbers are exact for this data.
- The times come from the measured times of each step: opt, place, route, measure and bitstream.
- The maximum loss (30.3 percentage points) comes from one set where the small fences failed timing. The same case repeats in all methods.
- **Verdict:** ✅ one third of cafe's time is saved and the same result is obtained in 91% of the sets. This should become a cafe default (`--route-top 2`). The cafe code has not been changed yet.

**Idea 20: layered compression** ([`results/S36_new_ideas_offline/report.md`](../results/S36_new_ideas_offline/report.md))

| File → compressor (103 files, median relative to Vivado's own MFW file) | zlib-9 | LZMA-9 | Zstd-19 | LZ4-HC |
|---|---|---|---|---|
| Vivado file (MFW) | −81.7% | −85.0% | −84.1% | −78.9% |
| Re-packed (skip_zero) | −83.2% | −85.2% | −84.5% | −81.4% |
| Uncompressed (48 files) | −83.5% | −86.1% | −85.4% | −81.1% |

- **Verdict:** ➖ if something can be decompressed before the configuration port (PS in Zynq, a microcontroller, or a self-decompressing bitstream), a general-purpose compressor gives 80 to 85% smaller files and frame re-packing has almost no effect.
- Idea 9 is only worth it for direct configuration from SPI or BPI.

**Idea 21: two-stage boot** (S36; the DFX design of study S20 on xc7a35t)

| Full file | Vivado MFW (B) | keep_zero (B) | skip_zero (B) | Non-zero frames |
|---|---|---|---|---|
| Empty region (first stage) | 258,884 | 223,848 | **76,296** | 136 |
| With the 12-lane module | 339,004 | 304,348 | 162,732 | 348 |

- The replay of all 8 re-packed files equalled Vivado's file.
- The static logic of this design is small (a counter and the DFX interface). So this is only a proof of concept.
- A new study must measure it with real "critical" logic. This study has not been built yet.

**Idea 25: `CONTAIN_ROUTING` first, then the cafe fence**

- **Data:** S28, the CONTAIN_ROUTING column of the ablation table.
- **Over all 33 pairs:** the mean saving goes from 22.8 to 25.0%, taking the better of the two.
- **In the 8 pairs that routed:** 38.0% against 28.7%, and all WNS stayed positive.
- **Failures:** route failed in 22 pairs and place in 3 pairs.
- **Verdict:** ✅ as an extra candidate, not as a default.

---

## 4. What to do first (in order of gain to cost)

1. **Idea 19 in cafe itself:** the option `--route-top k` (code, no new experiment). One third less time.
2. **Idea 25 in cafe:** a `CONTAIN_ROUTING` candidate next to the 6 fences. +2.2 percentage points on average.
3. **Idea 7:** Pareto report (code).
4. **After the runner campaign:** ideas 22 (needs S30), 23, 26, 29, and 1, 2, 4.
5. **New studies with Vivado:** idea 21 with a real design, and idea 27 (byteman).
6. **Research and high risk:** ideas 24, 28, 30 and 31.

## 5. Reproduction

```bash
# literature search (internet; about 40 minutes because of API rate limits)
cd literature_analysis/review && python3 run2.py && python3 merge.py
# measurements without Vivado
python3 -I experiments/analysis/ideas_offline.py                       # idea 19 and ideas 5 to 15
python3 -I experiments/analysis/new_ideas_offline.py <work> <debug.bin> # ideas 20, 21 and 25
```
