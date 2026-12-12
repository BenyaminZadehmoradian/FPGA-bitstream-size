# Summary of all studies

> This file is built with `python3 experiments/run.py summary` from the `results.csv` of each study. Each study was run and reported separately; here only the key numbers are placed side by side.

## Status of the studies

| Study | Title | Successful points | Report |
|---|---|---|---|
| S01 | One fixed FPGA, different RTLs | 8/8 | [report](S01_same_device_different_rtl/report.md) |
| S02 | One fixed RTL on different devices (scaling with resources) | 40/40 | [report](S02_same_rtl_different_devices/report.md) |
| S03 | Resource-usage sweep: compression against utilization and content diversity | 22/22 | [report](S03_utilization_sweep/report.md) |
| S04 | Effect of the initial BRAM content | 8/8 | [report](S04_bram_content/report.md) |
| S05 | Bitstream generation options (non-RTL factors) | 1/1 | [report](S05_bitstream_options/report.md) |
| S06 | Implementation noise: one RTL, different placer directives | 7/7 | [report](S06_implementation_noise/report.md) |
| S07 | Partial reconfiguration (DFX): partial bitstream size | 3/3 | [report](S07_partial_reconfiguration/report.md) |
| S08 | Configuration time: datasheet model and `calc_config_time` | 8/8 | [report](S08_configuration_time/report.md) |
| S09 | Real measurement of the programming time on a board (optional) | not run | — |
| S10 | Configuration-aware placement: pblock area, shape, alignment and location | 35/37 | [report](S10_floorplan_compaction/report.md) |
| S11 | Synthesis options (synth_design) one at a time | 76/76 | [report](S11_synthesis_options/report.md) |
| S12 | Implementation options (opt, power_opt, place, phys_opt, route) one at a time | 56/56 | [report](S12_implementation_options/report.md) |
| S13 | Clock-constraint sweep (timing pressure) | 18/18 | [report](S13_timing_constraint/report.md) |
| S14 | Real designs: PicoRV32, SHA-256, AES — configuration, replication and combination | 26/26 | [report](S14_real_designs/report.md) |
| S15 | Implementation style of one function: memory (BRAM/LUTRAM/FF), multiply (DSP/LUT), shift (SRL/FF) | 12/12 | [report](S15_implementation_style/report.md) |
| S16 | I/O, I/O standard, clock resources and unused pins | 22/22 | [report](S16_io_clocking/report.md) |
| S17 | Speed grade, temperature, low voltage and automotive/defense versions of one die | 54/54 | [report](S17_speed_temperature_grade/report.md) |
| S18 | Random design of experiments over all factors together (+ replicates for noise) — machine-learning data | 170/172 | [report](S18_random_doe/report.md) |
| S19 | Smart search (AI) against random search for minimizing the bitstream | 53/64 | [report](S19_ai_guided_optimization/report.md) |
| S20 | Partial bitstream: pblock height and alignment, compression and RESET_AFTER_RECONFIG | 11/11 | [report](S20_dfx_alignment/report.md) |
| S21 | All bitstream properties and all their allowed values (list from Vivado itself) | 13/13 | [report](S21_all_bitstream_properties/report.md) |
| S22 | Smart search (AI) against random — version 2 with 3 independent replicates | 144/144 | [report](S22_ai_search_replicated/report.md) |
| S23 | Floorplan against utilization and device: the working window of configuration-aware placement | 42/42 | [report](S23_floorplan_utilization/report.md) |
| S24 | Placement noise with and without a floorplan | 60/60 | [report](S24_noise_under_floorplan/report.md) |
| S25 | Two versions of one design: how many frames change? (cost of difference-based reconfiguration) | 24/24 | [report](S25_design_revisions/report.md) |
| S26 | Location of the I/O pins relative to the logic (with and without a floorplan) | 16/16 | [report](S26_io_placement/report.md) |
| S30 | Configuration-memory model and re-packing of the compressed file on other 7-series dies (ideas 9 and 10) | not run | — |
| S33 | A fence for version updates (idea 11): frames that differ between two versions | not run | — |
| S34 | Best shape of the reconfigurable region (idea 12) | not run | — |
| S27 | Compressors from the literature on the generated bitstreams (`run.py compressors`) | 400 bitstreams | [report](S27_compressors/report.md) |
| S28 | Evaluation of the cafe framework (`cafe/eval/evaluate.py`) | 33 pairs | [README](S28_cafe_evaluation/README.md) |

## Question 1: one FPGA, different RTL → do size and time change?

- S01, without compression: 8 designs → 1 distinct sizes (2,192,012 B).
- S01, with compression: 205,668 to 1,381,216 B (6.72×).
- S06 (implementation noise floor, same RTL): CV = 5.93%, range 16.06%.
  → difference caused by the RTL in S01 (571.6%) against noise (16.06%).
- S03 (homo): r(LUT%, compression ratio) = 0.951
- S03 (hetero): r(LUT%, compression ratio) = 0.939

## Question 2: half the resources → half the size?

- S02: 40 parts (39 devices), 19 distinct sizes; shared-die groups: xc7s6, xc7s15; xc7s25, xc7a12t, xc7a25t; xc7s50, xc7a15t, xc7a35t, xc7a50t; xc7s75, xc7s100; xc7a75t, xc7a100t; xc7z007s, xc7z010; xc7z012s, xc7z015; xc7z014s, xc7z020; xcku025, xcku035; xcau10p, xcau15p; xcau20p, xcau25p, xcku3p, xcku5p; xczu2eg, xczu3eg, xczu2cg, xczu3cg; xczu4ev, xczu5ev
- Equal to the documentation: 34 of 37

## Question 3: configuration time

- S08: model time table and `calc_config_time` output in the S08 report.
- S07 (DFX): partial size in each pblock: pblock_025: 266,992; pblock_050: 325,168; pblock_100: 713,816

## Configuration-aware floorplanning (S10, S23, S24, S28)

- S10: 37 points; details in the report of that study.
- S23: 42 points; details in the report of that study.
- S24: 60 points; details in the report of that study.
- S28 (cafe): 33 pairs; saving of the selected run 22.8% (Vivado's own best directive 4.1%).
  Mean of the fresh replicates (without selection effect), multiple tests and the predictive power of the analytic model within each design: [`S28_cafe_evaluation/reanalysis.md`](S28_cafe_evaluation/reanalysis.md).
