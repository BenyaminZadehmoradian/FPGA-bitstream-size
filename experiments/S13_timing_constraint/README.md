# S13 — Clock-constraint sweep (timing pressure)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

When the RTL is fixed and only the clock constraint becomes tighter, how does the compressed size change (register replication, spread logic, longer routes)?

## Hypotheses

- H1: The uncompressed size is constant.
- H2: As the constraint becomes tighter, the compressed size grows (positive Spearman between frequency and size).
- H3: Without a clock constraint, the compressed size is close to the easy constraint (20 ns).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Clock period: no constraint, 20, 10, 8, 6, 5, 4, 3.3, 2.5 ns. |
| Controlled variables | RTL (synthetic mix and real combination), device, default options. |
| Outputs | WNS, TNS, LUT/FF, column×CR, size without/with compression. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

UG903/UG906; assumption: timing pressure replicates and spreads logic.

## Independence

- Each point is a separate Vivado process in `work/S13/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S13 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
