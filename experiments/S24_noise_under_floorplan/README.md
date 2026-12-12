# S24 — Placement noise with and without a floorplan

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

S18 showed that the same configuration with another seed (same-size RTL) gives up to 68% different compressed size. Does an aligned pblock reduce this spread?

## Hypotheses

- H1: With free placement, the CV of the compressed size is above 5% (repeat of S18).
- H2: With an aligned pblock, the CV is less than half of the free case.
- H3: The mean with a pblock is lower than the free mean (repeat of S10 with 10 samples), and the difference is significant (Welch t, p < 0.01).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Seed (10 values) × placement (free, full-height pblock, aligned one-CR pblock) × design (12% lanes, mixed). |
| Controlled variables | Device xc7a100t, 10 ns clock, default directives. |
| Outputs | Compressed size, column×CR, WNS; mean, standard deviation, CV, range. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

S18 (CV 19% with seed); Plunify: WNS varies 43 to 53% between seeds; UG949 (QoR variability).

## Independence

- Each point is a separate Vivado process in `work/S24/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S24 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
