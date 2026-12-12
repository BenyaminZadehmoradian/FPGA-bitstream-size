# S20 — Partial bitstream: pblock height and alignment, compression and RESET_AFTER_RECONFIG

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

How does the partial size (and the reconfiguration time) depend on the alignment of the region with the frame rows? And with compression, does the RM content start to matter?

## Hypotheses

- H1: Without compression, all RMs of one pblock have partials of the same size (repeat of S07).
- H2: A pblock with half a CR height, if inside one CR, has the same number of frames and the same partial size as a pblock with the full height (a frame covers the full height of a CR).
- H3: A pblock that crosses a CR boundary about doubles the number of partial frames.
- H4: With compression, the partial size depends on the RM content (larger RM → larger partial); blank is the smallest.
- H5: RESET_AFTER_RECONFIG changes the partial size (GSR/GRESTORE in the partial).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | pblock shape (height 1 or 0.5 CR, offset 0, 0.25, 0.5, 0.75 CR) × compression × RESET_AFTER_RECONFIG. |
| Controlled variables | Device, static design, pblock width (50% of the CR columns), RMs (counter, 4 and 12 lanes, blank). |
| Outputs | Size and frames of partial and full for each RM, md5. |
| flow | `dfx` (`experiments/common/dfx.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

UG909 (a frame spans the full clock-region height; RESET_AFTER_RECONFIG; SNAPPING_MODE); S07.

## Independence

- Each point is a separate Vivado process in `work/S20/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S20 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
