# S19 — Smart search (AI) against random search for minimizing the bitstream

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

With the same budget of Vivado runs, does a surrogate-model optimizer (random forest) find a configuration that gives a smaller compressed bitstream (with timing met) than random search and the default settings?

## Hypotheses

- H1: The best result of both methods is smaller than the default configuration.
- H2: With an equal budget, the best AI result is smaller than the best random result.
- H3: AI reaches 99% of the best result sooner (in fewer rounds).
- H4: The winning AI configurations are interpretable (for example a compact, aligned pblock) and agree with the findings of S10 to S12.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Implementation configuration: synthesis directive, opt, power_opt, place, phys_opt, route, pblock (fill, height, alignment, location). 8 rounds × (4 AI + 4 random), round 0 = default + 7 random. |
| Controlled variables | Fixed RTL (mixed design, 30% LUT with DSP/BRAM/memory/SRL), device, 8 ns clock, bitstream options. |
| Outputs | Compressed size, WNS, resources, column×CR; best-so-far curve for each method. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

Surrogate-model optimization (Bayesian optimisation / SMAC) has been used in the literature to tune FPGA tools for timing/area; no example for bitstream size/configuration time was found.

## Independence

- Each point is a separate Vivado process in `work/S19/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S19 -j 8     # 8 rounds; each round is proposed from the previous results
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
