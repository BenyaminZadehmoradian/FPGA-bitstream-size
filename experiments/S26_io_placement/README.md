# S26 — Location of the I/O pins relative to the logic (with and without a floorplan)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

Tan and DeMara (2006) proposed placing external signals on one edge and close to the logic so that routes touch fewer columns. How large is the effect of the pin location (near, far, scattered, free) on the compressed size, and does it change with a pblock?

## Hypotheses

- H1: Pins close to the logic region (same clock region) give the smallest compressed size; scattered the largest.
- H2: The effect of pin location is larger with a pblock (routes from the compact region to far pins touch new columns).
- H3: The effect is explained by the number of routing column×CR.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Pin location (free, near X0Y0, farthest clock region, scattered) × placement (free, aligned one-CR pblock in the X0Y0 corner) × I/O width (16 and 48 pins in each direction). |
| Controlled variables | RTL (12% heterogeneous LUT), device xc7a100t with the largest installed package, LVCMOS33, 10 ns clock. |
| Outputs | Compressed size, placement and routing column×CR, WNS, clock regions of the pins. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a200t` |

## Expectation from the literature

Tan and DeMara 2006: external signals on one edge and close to the logic → smaller partial.

## Independence

- Each point is a separate Vivado process in `work/S26/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S26 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
