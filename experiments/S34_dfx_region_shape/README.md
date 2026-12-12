# S34 — Best shape of the reconfigurable region (idea 12)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

For one DFX region with several modules (RMs), which shape (width × height, aligned with the frame rows) minimizes the total size of the partials, provided that all RMs fit?

## Hypotheses

- H1: The partial size (without compression) depends only on the region shape, not on the RM.
- H2: The smallest aligned region that fits the largest RM has the lowest total.
- H3: With compression, the total also depends on the content of the RMs and the best shape may change.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Region width (0.3, 0.5, 0.7, 1.0 of the CR columns) × height (0.5 and 1 CR, aligned) × compression. |
| Controlled variables | Device, static design, RMs (counter, 4, 12 and 24 lanes). |
| Outputs | Partial size of each RM, whether it fits (Vivado error), total over the RMs. |
| flow | `dfx` (`experiments/common/dfx.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a35t`, `xc7a50t`, `xc7z020` |

## Expectation from the literature

—

## Independence

- Each point is a separate Vivado process in `work/S34/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S34 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
