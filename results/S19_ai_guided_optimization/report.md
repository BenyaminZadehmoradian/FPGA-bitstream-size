# S19 — Smart search (AI) against random search for minimizing the bitstream

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S19`). No data from other studies is read.

## 1. Study definition

**Question:** With the same budget of Vivado runs, does a surrogate-model optimizer (random forest) find a configuration that gives a smaller compressed bitstream (with timing met) than random search and the default settings?

**Hypotheses:**

- H1: The best result of both methods is smaller than the default configuration.
- H2: With an equal budget, the best AI result is smaller than the best random result.
- H3: AI reaches 99% of the best result sooner (in fewer rounds).
- H4: The winning AI configurations are interpretable (for example a compact, aligned pblock) and agree with the findings of S10 to S12.

**Independent variable:** Implementation configuration: synthesis directive, opt, power_opt, place, phys_opt, route, pblock (fill, height, alignment, location). 8 rounds × (4 AI + 4 random), round 0 = default + 7 random.

**Fixed (controlled) variables:** Fixed RTL (mixed design, 30% LUT with DSP/BRAM/memory/SRL), device, 8 ns clock, bitstream options.

**Measured outputs:** Compressed size, WNS, resources, column×CR; best-so-far curve for each method.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 953a4eb |
| Start / end | 2026-10-28T09:14:27 / 2026-10-28T11:02:27 |
| Points run (successful/total) | 53 / 64 |

## 3. Results

**Best compressed size so far by round (B; failed points or points with WNS<0 are penalized):**

| Round | AI | Random |
|---|---|---|
| 0 | 703,492 | 703,492 |
| 1 | 702,708 | 703,492 |
| 2 | 702,708 | 703,492 |
| 3 | 702,708 | 612,964 |
| 4 | 702,708 | 612,964 |
| 5 | 702,708 | 612,964 |
| 6 | 702,708 | 612,964 |
| 7 | 702,708 | 612,964 |

**Top 10 configurations (timing met):**

| Point | Method | Round | Size (B) | WNS | Configuration |
|---|---|---|---|---|---|
| r03_rand_0 | rand | 3 | 612,964 | 0.867 | {"fill": 0.9, "opt": "RuntimeOptimized", "pb_on": 1, "phys": "AggressiveExplore", "place": "EarlyBlockPlacement", "power_opt": 1, "route": "NoTimingRe |
| r01_ai_4 | ai | 1 | 702,708 | 0.886 | {"fill": 0.7, "opt": "RuntimeOptimized", "pb_on": 0, "phys": "AggressiveExplore", "place": "Default", "power_opt": 1, "route": "AggressiveExplore", "r |
| r03_ai_7 | ai | 3 | 703,012 | 0.376 | {"fill": 0.7, "opt": "RuntimeOptimized", "pb_on": 0, "phys": "", "place": "EarlyBlockPlacement", "power_opt": 0, "route": "Default", "rows_cr": 1, "sy |
| r00_init_1 | init | 0 | 703,492 | 0.797 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "", "place": "ExtraPostPlacementOpt", "power_opt": 1, "route": "NoTimingRelaxation", "rows_cr": 1, "synth |
| r01_ai_6 | ai | 1 | 703,944 | 0.353 | {"fill": 0.7, "opt": "RuntimeOptimized", "pb_on": 0, "phys": "Explore", "place": "EarlyBlockPlacement", "power_opt": 0, "route": "NoTimingRelaxation", |
| r03_ai_5 | ai | 3 | 715,316 | 1.159 | {"fill": 0.7, "opt": "ExploreArea", "pb_on": 0, "phys": "AggressiveExplore", "place": "EarlyBlockPlacement", "power_opt": 0, "route": "Explore", "rows |
| r02_rand_2 | rand | 2 | 716,568 | 0.730 | {"fill": 0.7, "opt": "ExploreArea", "pb_on": 0, "phys": "AggressiveExplore", "place": "SpreadLogic_low", "power_opt": 0, "route": "AggressiveExplore", |
| r00_init_0 | init | 0 | 717,532 | 0.901 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "", "place": "Default", "power_opt": 0, "route": "Default", "rows_cr": 1, "synth": "Default", "x0_frac":  |
| r00_init_7 | init | 0 | 717,908 | 0.619 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "AggressiveExplore", "place": "SpreadLogic_low", "power_opt": 0, "route": "Default", "rows_cr": 1, "synth |
| r01_rand_3 | rand | 1 | 717,908 | 0.619 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "AggressiveExplore", "place": "Explore", "power_opt": 0, "route": "Explore", "rows_cr": 1, "synth": "Perf |

## 4. Hypothesis checks

- **H1** (ai): best 702,708 B against default 717,532 B → -2.07%
- **H1** (rand): best 612,964 B against default 717,532 B → -14.57%
- **H2**: AI 702,708 B, random 612,964 B → ❌ (14.64%)
- **H3**: first round that came within 1% of the best: AI = None, random = 3
- **H4**: winning configuration: `{"fill": 0.9, "opt": "RuntimeOptimized", "pb_on": 1, "phys": "AggressiveExplore", "place": "EarlyBlockPlacement", "power_opt": 1, "route": "NoTimingRelaxation", "rows_cr": 0, "synth": "PerformanceOptimized", "x0_frac": 0, "y0_cr": 0.5}`

## 5. Summary

- This study is an empirical answer to "does AI help?": with an equal budget of Vivado runs, it compares a surrogate model + smart selection with random search.
- For statistical validity, this study can be repeated with other seeds (change `1000 + k` in `propose`).

## Appendix: errors and failed runs

These points are not included in the analysis above. Full log: `work/<study>/<point>/vivado.log`.

| Point | variant | Status | Message |
|---|---|---|---|
| r00_init_5 |  | FAILED | pblock: device too small for fill=0.6 rows_cr=1 x0_frac=0.5 |
| r01_rand_2 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=2 x0_frac=0 |
| r02_rand_0 |  | FAILED | pblock: device too small for fill=0.8 rows_cr=1 x0_frac=0.5 |
| r02_rand_1 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=1 x0_frac=0.25 |
| r04_rand_2 |  | FAILED | pblock: device too small for fill=0.9 rows_cr=0.5 x0_frac=0 |
| r05_rand_0 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=2 x0_frac=0 |
| r05_rand_1 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=2 x0_frac=0 |
| r05_rand_2 |  | FAILED | pblock: device too small for fill=0.9 rows_cr=0.5 x0_frac=0.5 |
| r05_rand_3 |  | FAILED | pblock: device too small for fill=0.8 rows_cr=2 x0_frac=0.5 |
| r06_rand_0 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=1 x0_frac=0.5 |
| r06_rand_3 |  | FAILED | pblock: device too small for fill=0.9 rows_cr=1 x0_frac=0.25 |
