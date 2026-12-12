# S30 — Configuration-memory model and re-packing of the compressed file on other 7-series dies (ideas 9 and 10)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

Is the software model of the configuration memory and the re-packing of the compressed file, which was exact on xc7a35t, also exact on other 7-series dies (Spartan-7, larger Artix-7, Zynq-7000, Kintex-7), and does it give the same size reduction?

## Hypotheses

- H1: For each die, replaying the uncompressed file and Vivado's compressed file gives exactly the same memory content.
- H2: The re-packed file (keep_zero) gives the same memory and is smaller than Vivado's compressed file.
- H3: Skipping zero frames (skip_zero) gives a larger reduction that grows with the share of empty frames.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Die (xc7s50, xc7a100t, xc7a200t, xc7z020, xc7k70t; whichever is installed) × 6 S01 designs. |
| Controlled variables | RTL and parameters of S01 (relative to the resources of each device), Vivado version, default directives. |
| Outputs | Size of v_u.bin, v_c.bin and v_dbg.bin; replay and re-packing with tools/cfgmem7.py after the run. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7s50`, `xc7a100t`, `xc7a200t`, `xc7z020`, `xc7k70t` |

## Expectation from the literature

—

## Independence

- Each point is a separate Vivado process in `work/S30/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S30 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
