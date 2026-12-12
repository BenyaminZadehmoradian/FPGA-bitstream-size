# S06 — Implementation noise: one RTL, different placer directives

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

If the RTL and the device are fixed and only the place strategy changes, how much does the bitstream size (without/with compression) change? This "noise floor" is needed to interpret S01 and S03.

## Hypotheses

- H1: The uncompressed size is the same in all runs.
- H2: The bitstream content (md5) differs between runs.
- H3: The compressed size changes only a little (coefficient of variation below 5%); so larger differences in S01 come from the RTL, not from noise.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | `place_design -directive` (7 values). |
| Controlled variables | RTL and parameters (50% heterogeneous LUT), device, default route directive, bitstream options. |
| Outputs | Size without/with compression, md5, unique frames, gzip, run time. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

No source that measured this directly was found; this study sets the noise floor for S01/S03.

## Independence

- Each point is a separate Vivado process in `work/S06/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S06 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
