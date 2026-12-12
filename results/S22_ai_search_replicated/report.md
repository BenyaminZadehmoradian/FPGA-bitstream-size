# S22 — Smart search (AI) against random — version 2 with 3 independent replicates

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S22`). No data from other studies is read.

## 1. Study definition

**Question:** With a random-forest surrogate model, a smaller design (12% LUT) in which a floorplan is feasible, and a feasibility pre-check for both methods, is AI better than random search with an equal budget? (3 independent replicates)

**Hypotheses:**

- H1: In each replicate, the best result of both methods is smaller than the default configuration.
- H2: In most replicates (≥ 2 of 3) the best AI result is smaller than or equal to random.
- H3: On average, AI reaches a good result (within 1% of the best of that replicate) sooner.
- H4: The winning configurations have a compact, aligned pblock (consistent with S10).

**Independent variable:** Method (AI / random) × replicate (3 seeds) × round (6).

**Fixed (controlled) variables:** Fixed RTL (mixed, 12% LUT with DSP/BRAM/memory/SRL), xc7a35t, 8 ns clock, the search space of S19.

**Measured outputs:** Compressed size, WNS, column×CR; best-so-far curve for each method and replicate.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-29T01:38:26 / 2026-10-29T04:40:25 |
| Points run (successful/total) | 144 / 144 |

## 3. Results

### Replicate 0 (model: random_forest)

| Round | AI | Random |
|---|---|---|
| 0 | 673,680 | 673,680 |
| 1 | 673,680 | 520,192 |
| 2 | 513,156 | 429,992 |
| 3 | 513,156 | 429,992 |
| 4 | 513,156 | 429,992 |
| 5 | 513,156 | 429,992 |

- Best: `r02_s0_rand_3` (rand) = 429,992 B; configuration `{"fill": 0.9, "opt": "RuntimeOptimized", "pb_on": 1, "phys": "Explore", "place": "Default", "power_opt": 0, "route": "Default", "rows_cr": 0, "synth": "AreaOptimized_medium", "x0_frac": 0, "y0_cr": 0.5}`
- Default: 704,964 B
- Failed points or points with WNS<0: AI 0, random 3

### Replicate 1 (model: random_forest)

| Round | AI | Random |
|---|---|---|
| 0 | 513,904 | 513,904 |
| 1 | 513,904 | 513,904 |
| 2 | 500,888 | 513,904 |
| 3 | 500,888 | 513,904 |
| 4 | 500,888 | 509,544 |
| 5 | 495,648 | 509,544 |

- Best: `r11_s1_ai_5` (ai) = 495,648 B; configuration `{"fill": 0.9, "opt": "ExploreSequentialArea", "pb_on": 1, "phys": "AggressiveExplore", "place": "Explore", "power_opt": 1, "route": "Default", "rows_cr": 2, "synth": "AlternateRoutability", "x0_frac": 0, "y0_cr": 0}`
- Default: 704,964 B
- Failed points or points with WNS<0: AI 1, random 1

### Replicate 2 (model: random_forest)

| Round | AI | Random |
|---|---|---|
| 0 | 646,816 | 646,816 |
| 1 | 646,816 | 646,816 |
| 2 | 646,816 | 562,228 |
| 3 | 646,516 | 562,228 |
| 4 | 644,268 | 562,228 |
| 5 | 644,268 | 562,228 |

- Best: `r14_s2_rand_1` (rand) = 562,228 B; configuration `{"fill": 0.6, "opt": "", "pb_on": 1, "phys": "AggressiveExplore", "place": "ExtraPostPlacementOpt", "power_opt": 0, "route": "AggressiveExplore", "rows_cr": 0, "synth": "AreaOptimized_medium", "x0_frac": 0, "y0_cr": 0}`
- Default: 704,964 B
- Failed points or points with WNS<0: AI 0, random 6

## 4. Hypothesis checks

| Replicate | Default | Best AI | Best random | AI/random | AI round reached | Random round reached |
|---|---|---|---|---|---|---|
| 0 | 704,964 | 513,156 | 429,992 | 19.34% | — | 2 |
| 1 | 704,964 | 495,648 | 509,544 | -2.73% | 5 | — |
| 2 | 704,964 | 644,268 | 562,228 | 14.59% | — | 2 |

- **H1**: ✅
- **H2**: AI better or equal in 1 of 3 replicates → ❌
- **H3**: mean round reached: AI 5.0, random 2.0

## Appendix: errors

No errors were recorded.
