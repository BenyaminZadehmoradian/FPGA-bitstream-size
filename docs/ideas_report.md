# Review of the 18 follow-up ideas: which innovation works?

> Status: 12 December 2026. Every number in this report comes from a measurement: file bytes, an exact comparison of memory content, or Vivado's official reports (timing, estimated power). Where something has not been run yet, it says "waiting for a run" and no number is guessed.
>
> The ideas are the 18 proposals of slides 247 to 282 (`docs/slides`). Ideas 19 to 31 come from the full literature review: [`literature_review.md`](literature_review.md).

## Summary

| # | Idea | Study | Status | Measured result | Verdict |
|---|---|---|---|---|---|
| 1 | Clean-up after placement | S32 (`ideas.py hooks`) | Waiting for a run (Vivado) | — | ⏳ |
| 2 | Non-rectangular fence | S32 (`ideas.py hooks`) | Waiting for a run (Vivado) | — | ⏳ |
| 3 | Deliberately identical frames | S29 (baseline) | Baseline only | Only 1.98% (median) of today's non-zero frames are repeated | ❔ Cannot be tested with Vivado; RapidWright needed |
| 4 | Packing the BRAMs together | S32 (`ideas.py hooks`) | Waiting for a run (Vivado) | — | ⏳ |
| 5 | Predicting the footprint before Vivado | S31 | **Measured** | A learned model is not better than the current analytic cost (18 against 17 of 66) | ❌ not in the proposed form; better replacement: idea 19 (screening after placement) |
| 6 | Smarter fence search | S32 (`evaluate.py -k 18`) | Waiting for a run (Vivado) | — | ⏳ |
| 7 | Size, speed and power together (Pareto) | S31 | **Measured** | In 12 of the 18 pairs where WNS dropped, there is a run with WNS ≥ baseline and a smaller file (median 8.8% smaller) | ✅ |
| 8 | Predicting timing risk | S31 | **Measured** | AUC = 0.81, but only 1 of 396 fences could be rejected without losing the winner | ❌ |
| 9 | Smaller file with the same commands | S29 (+ S30) | **Measured** on xc7a35t/xc7a50t/xc7s50; other dies waiting | Without assumption: median 3.7% smaller; skipping zero frames: median 18.6% smaller; 103 of 103 files | ✅ in software; ⏳ not tested on a board |
| 10 | Software model of the configuration memory | S29 (+ S30) | **Measured** | CRC 103/103; replay u = c 49/49; re-packed = original 206/206 | ✅ |
| 11 | Fence for updates | S33 | Waiting for a run (Vivado) | — | ⏳ |
| 12 | Best shape of the DFX region | S34 | Waiting for a run (Vivado) | — | ⏳ |
| 13 | Pins and fence together | S32 (`--io-weight`) | Waiting for a run (Vivado) | — | ⏳ |
| 14 | Fewer runs with a sequential test | S31 (+ S32) | **Measured** (replicates); early removal of candidates waiting | 39% fewer runs (6.11 instead of 10), same decision in 31.7 of 33 pairs | ✅ |
| 15 | Learn on one chip, use on another | S31 | **Measured** | Not better than the analytic cost without learning | ❌ with this data |
| 16 | AI assistant | — | Not run | — | ❔ exploratory; prior work: PACT and LATCH (2026); continued in idea 28 |
| 17 | Open benchmark and data | Repository | Done (data) | 929 study points + 726 S28 runs + 330 replicates + ablation ≈ 2,100 published implementations | ✅ data; a formal comparison rule is not written yet |
| 18 | Vivado plug-in | S32 (`ideas.py app`) | Waiting for a run (Vivado) | — | ⏳ |
| — | Other AMD families | S35 (`evaluate.py --devices families`) | Waiting for a run (Vivado) | — | ⏳ |

✅ worked · ❌ did not work · ⏳ the study is ready and waiting for a Vivado run · ❔ cannot be tested with the available tools

### New ideas from the full literature review (19 to 31)

Details and sources are in [`literature_review.md`](literature_review.md). The literature review covered 4,329 records.

| # | Idea | Combines | Status | Measured result | Verdict |
|---|---|---|---|---|---|
| 19 | Screening with placement only: place all fences, route only 2 | 5 + 6 + 14 | **Measured** offline (S31); built into cafe as `--route-top K`; Vivado measurement S38 (`cafe/eval/run_v3.sh`) pending | The same winner was found in 60 of 66 sets; mean loss 0.69 percentage points; **33.4% less Vivado time** | ✅ |
| 20 | Layered compression (re-packing, then zlib, LZMA, Zstd or LZ4) | 9 + S27 | **Measured** (S36) | LZMA makes Vivado's file 85.0% smaller and the re-packed file 85.2% smaller | ➖ when a decompressor exists, re-packing has almost no effect |
| 21 | Two-stage boot with a re-packed first stage | 9 + 12 + Tandem | **Measured** on one DFX design (S36) | First stage 76,296 B, i.e. 22.5% of Vivado's full file | ✅ as a proof of concept; ⏳ real design |
| 22 | Differential update on the memory content | 9 + 10 + 11 | Waiting for the xc7a100t address order from S30; then on the 24 S25 pairs | — | ⏳ |
| 23 | Essential bits and scrubbing with the cafe fence | cafe + reliability | Stage B (`ebd`/`febd`) | — | ⏳ |
| 24 | LUT input permutation and pin locking | 3 | Needs RapidWright | — | ❔ |
| 25 | `CONTAIN_ROUTING` first, then the cafe fence as fallback | 2 + frame-driven routing | **Measured** (S28 ablation, S36); built into cafe as `--contain-top N`; Vivado measurement S38 pending | The mean over 33 pairs goes from 22.8 to 25.0%; only 8 pairs routed | ✅ as an extra candidate |
| 26 | BOHB for the fence shape | 6 + 14 + 19 | Analysis of stage D data | — | ⏳ |
| 27 | Identical modules with relocation (byteman) | 3 + 12 | A new study is needed | — | ❔ |
| 28 | LLM agent inside cafe's deterministic harness | 16 + 7 + 19 | — | — | ❔ |
| 29 | Hooks 1, 2 and 4 in one run | 1 + 2 + 4 | Stage B (`combo`) | — | ⏳ |
| 30 | Coarse-grained HLS floorplan with a frame cost | 5 + AutoBridge | This project has no HLS design | — | ❔ |
| 31 | cafe for Dynamic Circuit Specialization | 4 + 12 | This project has no DCS design | — | ❔ |

**Effect of the literature review on the novelty claim.** P. Stepien and M. Vasilko (FPL 2006) and L. Bozzoli and L. Sterpone (IEEE Access 2020) already steered placement or routing to reduce configuration data. A "first time" claim is not possible. What remains new:
- unmodified commercial Vivado and AMD's own compressor;
- the measured mechanism (column × CR);
- noise and statistics;
- an open evaluation with timing.

This is also in `analysis.md` section 18.1. Idea 16 is no longer without precedent either: PACT and LATCH (2026) ran an LLM agent on Vivado's own DCP.

All Vivado studies are collected in one resumable script: [`cafe/eval/run_ideas.sh`](../cafe/eval/run_ideas.sh) (stages A to K, about 48 hours with 6 parallel runs). The run instructions for the runner are in [`docs/runner_ideas.md`](runner_ideas.md). Ideas 19 and 25 and the function check of cafe (netlist hashes after opt_design and after routing, co-simulation with [`tools/netlist_cosim.py`](../tools/netlist_cosim.py) where they differ) are measured by a separate script, [`cafe/eval/run_v3.sh`](../cafe/eval/run_v3.sh) (S38, about 18 hours), so that a running `run_ideas.sh` is not changed.

---

## Ideas 9 and 10: configuration-memory model and re-packing of the compressed file (S29)

**Tools:** [`tools/cfgmem7.py`](../tools/cfgmem7.py) and [`experiments/analysis/repack_study.py`](../experiments/analysis/repack_study.py). Result: [`results/S29_repack/`](../results/S29_repack/report.md).

**Method.**
- The frame address order was not guessed. It was read from a debug bitstream of Vivado itself: with `BITSTREAM.GENERAL.DEBUGBITSTREAM`, an `LOUT` with the address of the frame is written after every frame (5,408 addresses for the xc7a35t die).
- The model executes the file command by command: `FAR`, `FDRI`, `CMD MFW` and `MFWR`. Its output is the content of all 5,408 frames.
- The CRC is the device's 37-bit CRC32C.
- Re-packing uses only the commands that Vivado uses in its compressed file:
  - unique frames are written back to back with `FDRI`;
  - repeated content is written once and then copied with `MFWR`.
- There are two re-packing modes:
  - **keep_zero:** all frames are written, so no assumption is needed.
  - **skip_zero:** all-zero frames are not written. This mode assumes that the configuration memory was cleared before configuration (power-up or PROG_B, UG470).

**Data.** 103 compressed Vivado files from 9 studies: S01, S02, S04, S06, S17, S18, S19, S21 and S22. The parts are xc7a35t, xc7a50t, xc7a15t and xc7s50. All have the same size (2,192,012 bytes uncompressed) and replayed correctly with the same address order. For 49 files, the uncompressed file of the same design was also available.

**Idea 10, correctness of the model:**

| Test | Pass / total |
|---|---|
| The CRCs written by Vivado equal the CRC computed by the model | 103 / 103 |
| Replay of the uncompressed file = replay of Vivado's compressed file (all 5,408 frames, word by word) | 49 / 49 |
| Replay of the re-packed file = replay of Vivado's file (keep_zero and skip_zero) | 206 / 206 |
| The CRC of the re-packed file is correct | 206 / 206 |
| Negative control: two different designs (D0_empty and D4_logic75) | 3,068 differing frames (the model sees the difference) |
| Unit test: one bit changed in one frame | exactly that one frame was reported (`tests/test_cfgmem7.py`) |

**Idea 9, size** (relative to Vivado's own compressed file; negative means smaller):

| Mode | Min | First quartile | Median | Mean | Third quartile | Max | Smaller files |
|---|---|---|---|---|---|---|---|
| keep_zero (no assumption) | −17.2% | −4.6% | **−3.7%** | −4.3% | −3.0% | −1.5% | 103 / 103 |
| skip_zero (cleared memory) | −90.6% | −22.3% | **−18.6%** | −20.7% | −12.8% | −7.0% | 103 / 103 |

- **Total of 103 files:**
  - Vivado: 81,507,780 bytes
  - keep_zero: 78,442,440 bytes (−3.8%)
  - skip_zero: 67,387,884 bytes (−17.3%)
- **The prediction of slide 267 was correct:**
  - that slide had predicted about 20% from S27, without simulation.
  - exact measurement: median 18.6% and mean 20.7%.
- **Where it comes from:**
  - the gain of skip_zero is related to the share of empty frames (r = 0.85 between the share of non-zero frames and the percentage change).
  - the smaller the design, the larger the gain: D0_empty goes from 205,668 to 19,348 bytes.
- **Verdict:** ✅ both ideas worked in software.
  - Idea 10 is completely exact.
  - Idea 9 is 3.7% smaller without any assumption and 18.6% smaller (median) with the cleared-memory assumption.
- **Limitations:**
  - This project has no board, so acceptance of the re-packed file on a real chip was not measured. Acceptance by AMD's configuration-engine simulation model is tested in S37 (stage K).
  - skip_zero is not valid for loading over another design without a full reset.
  - Larger dies (xc7a100t, xc7a200t, Kintex-7, Zynq-7000) are measured in **S30** (stage A). There Vivado writes a debug bitstream for each die.
  - UltraScale+ has no debug bitstream, so its address order cannot be obtained this way.

## Idea 3: deliberately identical frames (baseline only)

- **Baseline:** in the same 103 files, the share of non-zero frames whose content equals another frame is:
  - median 1.98% and mean 3.26%
  - max 51.2%, in BRAM designs with identical content
  - largest group with the same content: median 4 and max 128 frames
- So frame repetition is rare today, and if it can be created on purpose, there is room for a gain.
- **Why no Vivado test was built:** this idea needs two copies of one module with **exactly the same placement and routing** in two rows.
  - Vivado does not copy routing between regions.
  - This is possible with RapidWright (module relocation), but RapidWright is not installed in this project yet.
- **Verdict:** ❔ cannot be tested with the current tools.
  - Next step: install RapidWright, build 2 and 4 copies, and count identical frames with `tools/cfgmem7.py`.

## Idea 5: predicting the size of a fence before Vivado (S31)

**Tool:** [`experiments/analysis/ideas_offline.py`](../experiments/analysis/ideas_offline.py). Result: [`results/S31_ideas_offline/report.md`](../results/S31_ideas_offline/report.md).

- **Data:** 66 sets, i.e. 33 (design, device) pairs in the two campaigns, main and tight. Each set has 6 built fences, i.e. 396 implementations.
- **Evaluation:** leave-one-design-out. A design is never in both training and test.
- **Regret:** the saving of the best valid fence minus the saving of the chosen fence, in percentage points. A fence that later fails timing loses its whole gain.

| Selection method | Correct (top-1) of 66 | Mean regret | Median | Spearman within set |
|---|---|---|---|---|
| Random (200 draws) | 10.8 | 6.83 | | |
| cafe's current analytic cost (`est_cost`) | 17 | 4.01 | 2.08 | 0.578 |
| Learned, pre-placement features only | 18 | 5.57 | 3.78 | 0.273 |
| Learned, + the baseline run (which cafe does anyway) | 18 | 3.40 | 2.08 | 0.489 |
| `est_cost`, build the 2 cheapest of 6 | 32 | 2.33 | 0.18 | |
| `est_cost`, build the 3 cheapest of 6 | 43 | 1.88 | 0.00 | |
| Learned (+ baseline), build 3 | 39 | 1.95 | 0.00 | |
| cafe today: build all 6 | 66 | 0 | | |

- The number of the main campaign reproduces S28: 6 of 33.
- **Verdict:** ❌ did not work in the proposed form.
  - A model learned on these 11 designs is not better than the current analytic cost.
  - The model with pre-placement features only is even worse.
- **Side finding:** if only the 3 fences with the lowest `est_cost` are built (half the runs), the same winner is found in 43 of 66 sets.
  - The mean loss is 1.88 percentage points and the median is zero.
  - This does not improve the worst case: the maximum loss is 30 percentage points, in a set where the cheap fence failed timing.

## Idea 7: size, slack and power together (S31)

- **Method:** for each set, the Pareto front over the 11 runs that cafe builds anyway:
  - objectives: compressed size (minimize), WNS (maximize) and Vivado's estimated power (minimize).
  - runs: baseline, 4 other directives and 6 fences.

| | Main campaign (10% margin) | Tight campaign (0 margin) |
|---|---|---|
| Sets | 33 | 33 |
| Pareto points per set (median of 11) | 4 | 4 |
| Sets where the WNS of cafe's choice is lower than the baseline | 18 | 9 |
| … and in them a run with WNS ≥ baseline and a smaller file exists | **12** | **8** |
| Saving of that run against cafe's choice (median) | 8.8% against 15.5% | 16.1% against 19.4% |

- **Verdict:** ✅ worked.
  - For 12 of the 18 pairs where S28 reported a WNS drop, cafe can give a second option without an extra run: smaller than the baseline and without any slack loss.
  - The cost of this option is about half of the saving (median 8.8% instead of 15.5%).
  - This is only better reporting, not a new method.
  - Power is Vivado's estimate and was not measured on a board.

## Idea 8: predicting timing failure before building a fence (S31)

| Metric | Value |
|---|---|
| Fences built | 396 |
| Rejected because of timing or routing | 14 |
| ROC AUC (leave-one-design-out) | 0.806 |
| Fences that could have been skipped without losing the winner of any set | **1 of 396 (0.3%)** |

- **Verdict:** ❌ did not work.
  - The model ranks reasonably, but the winners are often the risky fences themselves: the narrowest and fullest fence gives both the smallest file and the highest risk.
  - That is why no threshold removes a significant number of runs.

## Idea 14: fewer runs despite chance (S31; second part in S32)

- **First part, baseline replicates against cafe:**
  - Data: 5 + 5 fresh replicates for each pair (`noise_runs.csv`).
  - Sequential rule: after 2, 3, 4 and 5 runs in each group, one-sided Welch with p < 0.05/4 (Bonferroni over the looks). Stop wherever it is significant.
  - The result is averaged over 400 random orders of the same measured runs.

| | Fixed 5 + 5 | Sequential |
|---|---|---|
| Runs per pair (mean) | 10 | **6.11** |
| Total runs for 33 pairs | 330 | 202 |
| Significant pairs | 32 (uncorrected) | 30.7 |
| Same decision as the fixed test | | **31.7 of 33** |

- **Verdict:** ✅ worked. 39% fewer runs, and the same decision as the fixed test in 96% of the pairs.
- **Limitation:** this experiment tests the decision rule on measured replicates, not on fresh Vivado noise.
- **Second part, early removal of weak candidates (bandit):** ⏳ needs replicates of all 6 fences. S28 has only one run per fence.
  - The study is ready: `ideas.py reps`, stage C, 3 replicates of each fence in 6 pairs.
  - After the run, `ideas.py report` computes the regret of single-run selection and of successive halving exactly.

## Idea 15: learn on one chip, use on another (S31)

- **Method:** the model of idea 5 (pre-placement features + the baseline run) was trained only on xc7a100t and tested on the two other chips.
- Then k designs from the target chip were added to the training (20 draws). The test design was never in the training.

| Target | Training | top-1 of 22 | Mean regret |
|---|---|---|---|
| xc7a200t | a100t only | 2.0 | 6.17 |
| xc7a200t | a100t + 6 a200t designs | 3.5 | 5.41 |
| xc7a200t | no learning (`est_cost`) | 1 | 5.88 |
| ZU3EG | a100t only | 3.0 | 4.35 |
| ZU3EG | a100t + 3 ZU3EG designs | 3.8 | 3.59 |
| ZU3EG | no learning (`est_cost`) | 3 | 3.66 |

- **Verdict:** ❌ did not work with this data.
  - A few designs from the target chip reduce the regret a little.
  - But the model is not significantly better than the analytic cost without learning (22 sets per chip).
  - The precondition of this idea is a good predictor on one chip itself, and idea 5 showed that we do not have one yet.

## Idea 17: open benchmark and data

- **Data published in `results/`:**
  - 929 study points with a successful run
  - 726 S28 implementations (main and tight)
  - 330 replicates
  - ablation on 33 pairs
  - in total about 2,100 Vivado implementations, with all scripts
- **Verdict:** ✅ the data and scripts are open. What remains is a "fixed comparison rule": designs, clocks, validity criterion and reporting format.
  - This is writing work and needs no experiment.

## Idea 16: AI assistant

- Not run. Each suggestion of an assistant could be checked with a Vivado run, which is feasible.
- But the assistant itself is not reproducible: the answer of a language model differs from run to run. So no result that can be measured again is obtained.
- **Verdict:** ❔ exploratory; an exact measurement is not possible under the rules of this project.

## Ideas waiting for a Vivado run

All code is written and tested with a mock (`tests/`, no Vivado). The measurement of each run is cafe's own `cafe_impl.tcl`, so the numbers are directly comparable with S28.

| Idea | What is measured | Stage in `run_ideas.sh` | Output |
|---|---|---|---|
| 1 | After placement, every (column × CR) box with 1 to 2 (or 8) used slices is emptied: PROHIBIT on that box, unplace the cells, and place only those cells again. On the cafe fence and on the baseline, in 33 pairs | B | `results/S32_ideas_vivado/hooks.csv` |
| 2 | Slice columns that are 0% (or ≤ 15%) used inside the fence are removed from the fence and the whole design is placed again (non-rectangular fence) | B | same |
| 4 | Before placement, the BRAMs go into a separate pblock with the fewest BRAM columns near the fence. The used BRAM columns are also counted. BRAM designs only | B | same |
| 14 (second part) | 3 replicates of each of the 6 fences and the baseline in 6 pairs; successive halving against one run per fence | C | `reps.csv` |
| 6 | 18 fences for the same 6 pairs (`-k 18`). Model-based sequential choice of 6 against cafe's fixed 6 and 6 random ones, relative to the best of 18 | D | `k18.csv` |
| 13 | Fixed far pins (`--pins far`) with `--io-weight` 0 and 2, against the default value 0.5 (campaign 2); 11 xc7a100t pairs | E | `pins_far_w0/`, `pins_far_w2/` |
| Other families | cafe on 7 designs × 6 parts of other families, then 5 + 5 replicates and a Welch test | F, G | `results/S35_other_families/` |
| 11 | Frames that differ between two versions: 5 kinds of change × (free, pblock 85%, pblock 50%) × (fresh, incremental) × 2 designs × (xc7a100t, xc7a200t) | H | `results/S33_revision_floorplans/` |
| 12 | Total of the partials of 4 RMs for 8 region shapes (width 0.3 to 1 × height 0.5 and 1 CR), with and without compression | I | `results/S34_dfx_region_shape/` |
| 18 | `cafe::optimize` from inside Vivado on the synthesis checkpoint of 3 pairs; does it give the same choice and the same bytes as the command line? | J | `app.csv` |
| 9, 10 on other dies | u, c and debug bitstreams for 6 designs × 5 parts (xc7s50, xc7a100t, xc7a200t, xc7z020, xc7k70t), then replay and re-packing | A | `results/S30_config_memory_dies/` |
| 9 acceptance | AMD's `SIM_CONFIGE2` configuration-engine model in xsim on the S30 files (u, c, keep, skip, one-bit-flipped control): CCLK cycles to DONE and CRC acceptance | K | `results/S37_config_sim/` |

**Parts of the other families:**
- Spartan-7: xc7s50
- Kintex-7: xc7k70t
- Zynq-7000: xc7z020
- Kintex UltraScale: xcku035
- Artix UltraScale+: xcau15p
- Kintex UltraScale+: xcku3p

All were installed and tested on this system in S02. Until today cafe has only been evaluated on xc7a100t, xc7a200t and ZU3EG. S02 only measured the size of one fixed RTL on 40 parts, not the effect of a fence.

**Known risks of these stages** (if they happen, they are recorded in the result; no number is substituted):
- **Idea 1:** `place_design` on a partly placed design only places the free cells. If Vivado does not accept a cell, that run is recorded as FAILED.
- **Kintex UltraScale family (xcku035):** this family has not been run with cafe so far. Its I/O and BRAM site types may need code changes.

## How to reproduce

```bash
# without Vivado (a few minutes)
python3 -I experiments/analysis/repack_study.py work <work>/S21/auto_7_080/v_ap098.bin results/S29_repack
python3 -I experiments/analysis/ideas_offline.py
python3 -m pytest -q
# with Vivado (about 48 hours, resumable)
VIVADO_SETTINGS=/path/to/settings64.sh bash cafe/eval/run_ideas.sh > ideas.log 2>&1
```
