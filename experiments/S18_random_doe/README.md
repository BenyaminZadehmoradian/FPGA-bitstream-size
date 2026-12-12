# S18 — Random design of experiments over all factors together (+ replicates for noise) — machine-learning data

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

When all factors (RTL, synthesis, implementation, clock constraint, floorplan) change together, which have the largest share in the compressed size? How accurately does a machine-learning model predict it from data available before bitstream generation? What is the noise floor (same configuration, same-size RTL with another seed)?

## Hypotheses

- H1: The uncompressed size is constant at all points.
- H2: The noise floor (CV of twelve replicates with different SEED) is below 1%.
- H3: Resources (LUT/FF/BRAM/DSP) explain more than 80% of the variance of the compressed size (R² of a linear model).
- H4: Adding footprint features (column×CR) and implementation settings significantly reduces the prediction error (in `run.py ml`).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Random sample (fixed seed 2026) of: LANES, HETERO, MULT_LANES, NBRAM and its content, MEM_N/MEM_STYLE, SR_N, SEED, synthesis directive, opt, power_opt, place, phys_opt, route, clock period, pblock (fill, height, alignment). |
| Controlled variables | Device (xc7a35t), Vivado, bitstream options. |
| Outputs | All columns: resources, WNS/TNS, power, placement/routing column×CR, non-zero frames, size without/with compression. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

Yan 2017 (r ≈ 0.98 between LUT% and gzip on Zynq partials); this study measures all factors together and with the noise floor.

## Independence

- Each point is a separate Vivado process in `work/S18/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S18 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
