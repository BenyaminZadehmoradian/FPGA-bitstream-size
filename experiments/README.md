# Vivado experiments: bitstream size and configuration time

This folder has 26 **independent** studies (S01 to S26) that test the claims of the analysis (`docs/analysis.md`) on your own Vivado. S27 (`run.py compressors`) runs without Vivado on the generated bitstreams, and S28 is the evaluation of the cafe framework (`cafe/eval/evaluate.py`).

- S01 to S09: the main questions.
- S10 to S21: all implementation factors, plus an AI study (S19).
- S22 to S26: replication of the AI study, floorplan against utilization, noise with a floorplan, design versions and pin location.
- Published results are in [`results/`](../results/), and the summary of all of them is in [`results/SUMMARY.md`](../results/SUMMARY.md).
- Full map of the factors and the role of AI: [`docs/factors_and_ai.md`](../docs/factors_and_ai.md).

## Principles of the experiment design

1. **Each study has one question and explicit hypotheses** (`SNN_*/README.md`) and changes only one independent variable.
2. **Full independence:**
   - Each point of each study is a separate Vivado process, in its own folder `work/SNN/<point>/`. No checkpoint, IP or temporary file is shared between points or studies.
   - The bitstream variants (for example without/with compression) are written from the **same** routed design. Each variant starts from a fresh `open_checkpoint` so that options do not leak into each other. This isolates the effect of compression exactly.
   - Each study writes only to its own `SNN_*/results/`, and its report reads only its own `results.csv`.
3. **After each point** `results.csv` is updated (if the run stops, the results up to that moment are kept). **After each study** the full `report.md` is built.
4. **Resumable:** points that have already finished are not run again, unless `--force` is given.
5. **Comparison with the documentation:** the size of each uncompressed bitstream is automatically compared with the tables in `data/` (UG470, UG570, UG1085).
6. **Board safety:** only S09 touches a board. Its design has no I/O ports, and it asks for confirmation before programming.

## Requirements

- Linux, Python ≥ 3.8 (standard library only), Vivado (the free ML Standard is enough) with device support for Artix-7 and Spartan-7, and if possible Zynq-7000, Kintex-7 and UltraScale+.
- About 4 to 8 GB RAM per parallel job and 20 to 40 GB of disk space in `work/`.
- S07 (DFX) needs the Dynamic Function eXchange license, which is free in Vivado ML.

## Run

```bash
cd FPGA-bitstream-size
source /tools/Xilinx/Vivado/<version>/settings64.sh      # or: export VIVADO=/path/to/vivado
python3 experiments/run.py preflight                     # Vivado version and installed parts
python3 experiments/run.py list                          # points of each study
python3 experiments/run.py run S01                       # one study
python3 experiments/run.py run all -j 2                  # all (except S09)
python3 experiments/run.py summary                       # results/SUMMARY.md
# optional, only if a 7-series board is connected:
python3 experiments/run.py hw --part xc7a35tcpg236-1 --repeats 5
```

Options:

- `-j N`: number of parallel Vivado processes.
- `--force`: run again.
- `--keep-dcp`: keep the checkpoints.
- `--timeout`: seconds, default 4 hours per point; S21 itself takes at least 16 hours.
- `--only`: only the selected points.

## Studies

| Study | Question | Points | Approximate time (j=1) |
|---|---|---|---|
| [S01](S01_same_device_different_rtl/README.md) | One FPGA, 8 RTLs | 8 | 30 to 60 minutes |
| [S02](S02_same_rtl_different_devices/README.md) | One RTL, all installed devices | up to 40 | 1 to 4 hours |
| [S03](S03_utilization_sweep/README.md) | Utilization sweep, homogeneous/heterogeneous | 22 | 2 to 5 hours |
| [S04](S04_bram_content/README.md) | BRAM content | 7 | 30 to 60 minutes |
| [S05](S05_bitstream_options/README.md) | Bitstream options | 1 (12 variants) | 15 minutes |
| [S06](S06_implementation_noise/README.md) | Implementation noise | 7 | 40 to 80 minutes |
| [S07](S07_partial_reconfiguration/README.md) | DFX / partial | 3 | 30 to 60 minutes |
| [S08](S08_configuration_time/README.md) | Configuration time | up to 8 | 1 to 2 hours |
| [S09](S09_hardware_programming_time/README.md) | Real time on a board (optional) | 2 builds + programming | 15 minutes |
| [S10](S10_floorplan_compaction/README.md) | Floorplan: area, shape, alignment with the frame rows, pblock location | 37 | 4 hours |
| [S11](S11_synthesis_options/README.md) | All `synth_design` options (2 designs) | 76 | 9 hours |
| [S12](S12_implementation_options/README.md) | All opt/power_opt/place/phys_opt/route options and `Auto_n` | 56 | 7 hours |
| [S13](S13_timing_constraint/README.md) | Clock-constraint sweep | 18 | 2 hours |
| [S14](S14_real_designs/README.md) | PicoRV32, SHA-256, AES: configuration, replication and combination | 26 | 5 hours |
| [S15](S15_implementation_style/README.md) | BRAM/LUTRAM/FF, DSP/LUT, SRL/FF (factorial) | 12 | 1.5 hours |
| [S16](S16_io_clocking/README.md) | Number and standard of I/O, clocks and MMCM, UNUSEDPIN | 22 | 2.5 hours |
| [S17](S17_speed_temperature_grade/README.md) | Speed/temperature/voltage grade, xa/xq on one die | 54 | 4 hours |
| [S18](S18_random_doe/README.md) | 160 random points over all factors + 12 noise replicates (ML data) | 172 | 9 hours |
| [S19](S19_ai_guided_optimization/README.md) | **AI**: surrogate model against random search (adaptive, 8 rounds) | 64 | 4 hours |
| [S20](S20_dfx_alignment/README.md) | Partial: pblock height and alignment, compression, reset | 11 | 2 hours |
| [S21](S21_all_bitstream_properties/README.md) | All bitstream properties and all allowed values (from Vivado itself) | 2 (several hundred variants) | 3 to 8 hours |
| [S22](S22_ai_search_replicated/README.md) | **AI version 2**: random forest, feasibility pre-check, 3 independent replicates | 144 (18 rounds) | 4 hours with -j 8 |
| [S23](S23_floorplan_utilization/README.md) | Floorplan × utilization (up to 60%) × device (7A100T, 7A200T, US+) | about 40 | 5 hours with -j 6 |
| [S24](S24_noise_under_floorplan/README.md) | Placement noise (10 seeds) with and without a floorplan; Welch test | 60 | 6 hours with -j 6 |
| [S25](S25_design_revisions/README.md) | Two design versions: differing frames (free/pblock × fresh/incremental) | 24 (each 2 implementations) | 3 hours |
| [S26](S26_io_placement/README.md) | Location of the I/O pins relative to the logic | 16 | 1.5 hours |
| S27 (`run.py compressors`) | Literature compressors on the generated bitstreams, no Vivado | up to 400 bitstreams | 20 minutes |

The times of S10 to S21 are estimates for `-j 1` on a desktop (each point on xc7a100t takes about 4 to 8 minutes). With `-j 6` they are divided by about 5.

### New tools (S10 onwards)

- **`rtl/top2.v`:** an extended version of `top.v` with:
  - memory, multiply and shift style;
  - number of I/O, number of clocks and MMCM;
  - `SEED` (for noise replicates).
- **`rtl/real_top.v`:** real cores (`rtl/third_party`) behind three pins.
- **`common/build.tcl`** has new knobs (all optional; the defaults give the same behaviour as S01 to S08):
  - clock constraint and XDC;
  - directives for opt, power_opt, phys_opt and phys_opt after route;
  - **automatic pblock** with the parameters fill, height in clock regions, offset and location;
  - **footprint metrics**: column × clock region touched by placement and routing;
  - WNS, TNS, power, number of control sets and cell mix;
  - **automatic list of all bitstream properties**.
- **`run.py run SNN --only a,b*`:** runs only a few points (for a quick test).
- **`run.py ml`:** machine-learning analysis over the results of all studies. The output is written to `ml/results/report.md`. With scikit-learn it uses random forest and gradient boosting; without it, a pure-Python ridge.
- **Adaptive study (S19):**
  - the runner executes it round by round, and the results of each round are passed to `propose()` of the next round.
  - if the run stops, the finished rounds are reused.

## Output of each study

```
SNN_*/results/results.csv        one row per (point, variant)
SNN_*/results/report.md          full report: definition, environment, tables, hypothesis checks, summary, errors
SNN_*/results/environment.json   Vivado version, OS, CPU, RAM, commit, real time span of the points
work/SNN/<point>/                raw output: vivado.log, util.rpt, v_<variant>.bin, facts.txt, stages.csv
```

`SNN_*/results/` is local and not in git. To publish, `python3 experiments/run.py publish all` copies its files (without bitstreams) to `results/SNN_*/`, and `python3 experiments/run.py summary` builds `results/SUMMARY.md`.

Main columns of `results.csv`: `point`, `variant`, `part`, `status`, `bin_bytes`, `bin_md5`, `doc_bits`, `match_doc`, `frames`, `nonzero_frac`, `unique_frac`, `gzip`, `xz`, `mfwr`, `lut_used/pct`, `ff_used`, `bram_used`, `dsp_used`, `run_seconds` and the labels of each study.

## RTL

All circuits of S01 to S06 and S08 come from **one** parametric file (`rtl/top.v` + `rtl/lane.v`), with only three ports `clk`, `din` and `dout`. So they fit in any package and need no pin constraint. Because the pins are not constrained, the DRCs `NSTD-1` and `UCIO-1` are turned into warnings. **Do not load these bitstreams onto a board.** Only the S09 bitstream is safe for a board.

| Parameter | Effect |
|---|---|
| `LANES` | Number of lanes (each lane: 32-bit LFSR + 32-bit accumulator, about 63 LUTs in Vivado (the number S23 uses) and about 75 LUTs in Yosys, and 64 FFs) |
| `HETERO` | 0: lanes with the same logic (only a different seed); 1: tap, rotation and constant differ per lane |
| `MULT_LANES` | Multiplier (DSP) lanes |
| `NBRAM` | Number of 1024×32 BRAM banks with the content `bram_init.mem` (generated for each point) |
| `COUNTER` | 32-bit counter |

## Validation without Vivado

The whole chain (runner, Tcl, bin analysis, reports) was tested with a simulated Vivado (a stub in tclsh). The RTL was synthesized with Yosys (`synth_xilinx -family xc7`): each lane is about 75 LUTs (about 63 in Vivado), BRAM maps to RAMB36E1 and the multiply to DSP48E1. Real numbers only come from running your Vivado.

## Troubleshooting

- **`vivado not found`**: source `settings64.sh` or `export VIVADO=/path/to/bin/vivado`.
- **A device is not in the list**: the `preflight` output shows the devices that are not installed. Install them with Vivado Installer → Add Design Tools or Devices and run the study again (finished points are not repeated).
- **A FAILED point**: see `work/SNN/<point>/vivado.log` and `FAILED`. The report lists the errors in its appendix.
- **Not enough RAM**: `-j 1`.
- **`calc_config_time`**: if S08 gave no number, the `@@CCT_HELP` section in `work/S08/*/vivado.log` has its help text; send that.
