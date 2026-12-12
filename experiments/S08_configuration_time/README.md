# S08 — Configuration time: datasheet model and `calc_config_time`

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

With the real sizes of this design, what is the full configuration time for different interfaces, and how much of it does compression remove when the fixed part (`TPL`) is included?

## Hypotheses

- H1: Without compression, the configuration time is the same for all designs of one device (because the size is the same); this follows from S01 and is checked here with `calc_config_time`.
- H2: The time gain of compression is smaller than its size gain because `TPL` is fixed; the faster the interface, the larger this difference.
- H3: `calc_config_time` (if available in this Vivado version) agrees with the model `TPL + bits/(width × f)`.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Device × configuration mode (SPIx1, SPIx4, BPI16, SelectMAP32) × compression. |
| Controlled variables | RTL (30% heterogeneous LUT + counter), Vivado, directives. |
| Outputs | Bitstream size, `calc_config_time` (typical/min/max, with clk_freq and POR ramp) for each CONFIG_MODE, datasheet model time. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a100t`, `xc7a200t`, `xc7z020`, `xc7k160t`, `xcau25p`, `xcku3p`, `xczu3eg` |

## Expectation from the literature

UG470/UG570 (calc_config_time); DS181–183, DS922/923/925 (TPL/TPOR); Meyer 2011.

## Independence

- Each point is a separate Vivado process in `work/S08/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S08 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
