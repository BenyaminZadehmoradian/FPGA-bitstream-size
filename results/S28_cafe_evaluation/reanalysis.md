# S28: re-analysis of the published data (response to the review, items M1 to M4 and M7)

This page is built with `python3 -m cafe.eval.reanalyze` from the files in this folder and does not need Vivado.

## M1. Predictive power of the analytic model within each design

Over 33 pairs, between the 6 floorplans of each pair:

| Metric | Median | Mean | Min | Negative pairs |
|---|---|---|---|---|
| Pearson r(est_cost, bytes) | 0.55 | 0.45 | -0.71 | 5 |
| Spearman ρ(est_cost, bytes) | 0.58 | 0.46 | -0.39 | 5 |
| Pearson r((column, CR) after route, bytes) | 0.940 | 0.865 | 0.408 | 0 |

- The cheapest estimate was really the smallest floorplan in only **6 of 33** pairs; its median distance to the best is 2.8%.
- Conclusion: the mechanism (number of (column, CR) touched after route) explains the size within each design very well, but the estimate before the run gives only an approximate ranking. That is why cafe really implements several candidates, and the r ≈ 0.97 reported earlier is the correlation across designs and pblock sizes, not the selection power within one design.

## M2. WNS of cafe's choice against the baseline

- The WNS of cafe's choice is lower than the baseline WNS in **18 of 33** pairs (largest drop: dsp@a200t, -1.257 ns), but WNS ≥ 0 in every pair.
- So the correct claim is "without timing violation", not "timing does not get worse". For the latter there is now `--timing no-worse` (and `--wns-tol`).

## M3. Saving from fresh replicates

Source: raw data of the fresh replicates (`noise_runs.csv`). The selected run is the minimum of 7 runs (6 floorplans and the baseline) and is not in any statistic. Each group has 5 fresh replicates (clock 0.2% looser per step).

| Metric | Value |
|---|---|
| Single-run saving (mean of 33 pairs) | 22.76% |
| **Mean saving of the fresh replicates** | **21.25%** (median 17.64%) |
| Same, estimated from the first campaign's summary (before raw data) | 21.25% |
| cafe's selected run against the mean of its own fresh replicates | 1.96% smaller (up to 12.4%) |
| Same gap for the baseline | -0.17% |
| Lowest fresh saving | aes2@a100t: -0.12% |

## M4. Multiple tests

- Welch on fresh replicates, uncorrected: 31 of 33 significant.
- After Holm: **26 of 33**; after Bonferroni (p < 0.05/33): **21 of 33**.
- Exact permutation test: 32 of 33 uncorrected, 0 of 33 after Holm. With 5 against 5 runs the smallest possible p is 0.0079, so this test cannot be significant per pair after correction.
- Paired Wilcoxon test over 33 pairs (fresh mean of baseline against cafe): **p = 5.9e-07**. This is the main campaign-level test.
- The earlier estimate (6 runs, including the selected run) gave Holm 32 of 33; with the raw data the correct number is the one above.
- The replicates are not independent random samples (regular clock steps); these tests measure placement spread.

## M7. Ablation on the same subset

Each variant is compared with cafe only on the pairs where that variant routed:

| Variant | n | Variant mean (%) | cafe on the same pairs (%) | Variant std. dev. |
|---|---|---|---|---|
| pins only | 33 | -1.2 | 22.8 | 8.6 |
| pblock only | 33 | 21.6 | 22.8 | 11.7 |
| misaligned pblock | 30 | 11.5 | 23.2 | 12.7 |
| pblock + CONTAIN_ROUTING | 8 | 38.0 | 28.7 | 6.9 |

- Each ablation variant has a single run, while the CV of the baseline itself is up to 14%; so small differences (such as "pins only") are within noise.
- The evaluation with fixed, scattered pins (`--pins scatter|far`) is in `cafe/eval/run_all2.sh` and must be run on Vivado.
