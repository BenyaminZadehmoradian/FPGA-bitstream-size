# S23 — Floorplan against utilization and device: the working window of configuration-aware placement

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

What happens to the gain of an aligned pblock (S10, 12 to 40% in designs of 5 to 12%) as the design grows? Does it hold on a larger 7-series device and on UltraScale+? (S03: the compressed size of free placement saturates from about 42% LUT.)

## Hypotheses

- H1: At every utilization, an aligned pblock is smaller than or equal to free placement.
- H2: The relative gain decreases with utilization and reaches zero near saturation (> 45% LUT), because free placement also touches all columns.
- H3: A pblock with the minimum number of CR rows (aligned) is smaller than or equal to a full-height pblock.
- H4: On a larger device (xc7a200t) the relative gain at the same utilization is larger (more columns remain empty).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Utilization (5 to 60% LUT) × placement (free, full-height pblock, pblock with minimum CR rows) × device (xc7a100t, xc7a200t, xczu3eg). |
| Controlled variables | RTL (heterogeneous lanes), 10 ns clock, default directives, fill = 0.85. |
| Outputs | Compressed size, non-zero frames, column×CR, WNS. |
| flow | `build` (`experiments/common/build.tcl`) |

## Expectation from the literature

S03 (compressed size saturates from about 42% LUT); S10; Tan and DeMara 2006 only small designs.

## Independence

- Each point is a separate Vivado process in `work/S23/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S23 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
