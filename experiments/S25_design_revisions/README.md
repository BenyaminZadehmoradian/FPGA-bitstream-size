# S25 — Two versions of one design: how many frames change? (cost of difference-based reconfiguration)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

When a design changes a little (one more lane, one multiplier, or another seed), in how many frames does the new bitstream differ from the old one? What effect do free placement, an aligned pblock and incremental implementation (`read_checkpoint -incremental`) have on this number? This number is the size of a difference-based partial.

## Hypotheses

- H1: With free placement and a fresh implementation, even a small change alters a large part of the used frames (the placement of the whole design moves).
- H2: Incremental implementation greatly reduces the number of differing frames.
- H3: An aligned pblock confines the differing frames to the pblock region (fewer than the free case).
- H4: The smallest difference is with pblock + incremental.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Type of change (one added lane, one added multiplier, another seed) × placement (free, pblock) × implementation (fresh, incremental) × design (5% and 12% LUT). |
| Controlled variables | Device xc7a100t, 10 ns clock, default options. |
| Outputs | Frames that differ between the two uncompressed bitstreams, number of runs, estimated size of the difference partial, compressed size of both versions. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

IEEE 4595554 (placement to minimize reconfiguration data); configuration sharing; UG904 (incremental implementation).

## Independence

- Each point is a separate Vivado process in `work/S25/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S25 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
