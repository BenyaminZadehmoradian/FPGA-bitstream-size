# S22 — Smart search (AI) against random — version 2 with 3 independent replicates

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

With a random-forest surrogate model, a smaller design (12% LUT) in which a floorplan is feasible, and a feasibility pre-check for both methods, is AI better than random search with an equal budget? (3 independent replicates)

## Hypotheses

- H1: In each replicate, the best result of both methods is smaller than the default configuration.
- H2: In most replicates (≥ 2 of 3) the best AI result is smaller than or equal to random.
- H3: On average, AI reaches a good result (within 1% of the best of that replicate) sooner.
- H4: The winning configurations have a compact, aligned pblock (consistent with S10).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Method (AI / random) × replicate (3 seeds) × round (6). |
| Controlled variables | Fixed RTL (mixed, 12% LUT with DSP/BRAM/memory/SRL), xc7a35t, 8 ns clock, the search space of S19. |
| Outputs | Compressed size, WNS, column×CR; best-so-far curve for each method and replicate. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

S19 (version 1, AI worse than random); surrogate-model optimization (SMAC/BO).

## Independence

- Each point is a separate Vivado process in `work/S22/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S22 -j 8     # 18 rounds; each round is proposed from the previous results
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
