# S03 — Resource-usage sweep: compression against utilization and content diversity

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

How does the compressed bitstream size change with the percentage of resources used? And does repeating identical (homogeneous) logic compress better than heterogeneous logic (finding of Iša 2017)?

## Hypotheses

- H1: The uncompressed size is constant at all points.
- H2: The compressed size (Xilinx's own MFW) grows monotonically with utilization and is strongly correlated with it (r > 0.9).
- H3: The gzip ratio on the FDRI data is also strongly correlated with utilization (Yan 2017: r ≈ 0.98).
- H4: At equal utilization, a homogeneous design (identical lanes) compresses better than a heterogeneous design.
- H5: Xilinx's own compression saturates at high utilization (close to 100% of the original size).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Number of lanes (0 to about 80% LUT) × style (homogeneous / heterogeneous). |
| Controlled variables | Device (xc7a100t or substitute), Vivado, directives, no BRAM and no DSP. |
| Outputs | LUT%, size without/with compression, non-zero/unique frames, gzip, xz. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

Yan 2017 (Zynq partial): gzip% ≈ 0.5 + 0.23 × LUT% with r ≈ 0.98; Iša 2017: repeated design (FIR) down to 0.03.

## Independence

- Each point is a separate Vivado process in `work/S03/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S03 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
