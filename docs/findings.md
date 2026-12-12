# Final results

This page has only the final, valid numbers. Each number links to its source. The history of the work, outdated numbers and details are in [`analysis.md`](analysis.md). The independent review and the response to it are in [`review_response.md`](review_response.md).

## 1. Uncompressed bitstream

| Finding | Evidence |
|---|---|
| On one FPGA the size is exactly constant for every design | UG470 and UG570; S01 (8 RTLs, one size); all of the roughly 1000 implementations |
| Across FPGAs the size scales with the physical die, not with the resources | S02: 40 parts, 19 sizes; parts that share a die have the same size with up to 3 times different resources |
| Exception: Lattice ECP5 | The EBR content changes the size by about 22 to 25% (TN-02039) |

## 2. Compressed bitstream (multi-frame write in Xilinx)

| Finding | Number | Evidence |
|---|---|---|
| Depends on the design | 6.7 times on one device; from 9.5% to about 73% of the full size | S01, S03 |
| Main factor: number of (tile column × clock region) touched | r ≈ 0.97 to 0.998 across designs; median r = 0.94 within each design | S10, S23, S24; [S28 re-analysis](../results/S28_cafe_evaluation/reanalysis.md) |
| Utilization is only a weak proxy | R² of utilization alone 0.78 to 0.80 | [`results/ml`](../results/ml/report.md) |
| Default placement noise with a fixed netlist | Mean CV 4.2%, max 14% | S28 replicates |
| Changing SEED in the RTL (the netlist also changes) | up to 68% (CV 18.6%) | S18 |
| pblock aligned with the CR rows | 12 to 40% smaller, without a timing violation | S10, S23 |

## 3. Configuration time

- `calc_config_time` is exactly `TPL + bits/(width·f)` (S08).
- All times in this repository are computed from the size with this formula. **They were not measured on a board** (S09 was not run).
- According to the literature, the real time reduction is always smaller than the size reduction, because there is a fixed part and a controller bottleneck.

## 4. Machine learning and AI

| Feature set | Random R² | R² grouped by design | R² on an unseen study |
|---|---|---|---|
| A: synthesis netlist only (before place) | 0.79 | 0.68 | 0.68 |
| B: utilization | 0.80 | 0.68 | 0.62 |
| C: B + footprint after place and route | 0.97 | 0.88 to 0.91 | 0.87 |

- C is an **explanation** of the mechanism, not a prediction, because the footprint is measured from the same implementation. Only A is a real estimate before the run. Source: [`results/ml/report.md`](../results/ml/report.md) (906 points).
- Smart search with a budget of 48 runs was not better than random search (S19, S22).

## 5. cafe (S28, 11 designs × 3 devices)

| Question | Answer |
|---|---|
| Saving | **About 21%**: mean of 5 fresh replicates 21.25%. The single selected run is 22.8%, but it is the minimum of 7 runs. |
| Against Vivado's own best directive | 4.1% |
| Significance (raw data of the fresh replicates) | Holm: 26 of 33; Bonferroni: 21 of 33; paired Wilcoxon over the pairs p ≈ 6e-7. On aes2@a100t it is practically zero. |
| Timing | No violation (WNS ≥ 0 everywhere), but WNS is lower than the baseline in 18 of 33 pairs. |
| Where the gain comes from | From the aligned pblock. pblock only 21.6%; pins only −1.2% (within noise). Misaligned on the same 30 pairs 11.5% against 23.2%. |
| Tight clock (zero margin) | 22.9% (single run) |
| Analytic model within one design | Only an approximate ranking: median Spearman 0.58; the cheapest estimate was the smallest in only 6 of 33 pairs. That is why several candidates are implemented. |
| Current code (second campaign) | 23.1% on 33 pairs, same as the first campaign (p = 0.64); the confirmation run on `best_pblock.xdc` gave exactly the same bytes in 33 of 33 pairs |
| Fixed, scattered pins | 24.1% on 32 pairs (best directive 3.8%); WNS ≥ 0 everywhere |
| Cost | Power +0.001 W; the time of each implementation is the same; the only overhead is the number of runs. |

Sources: [`results/S28_cafe_evaluation`](../results/S28_cafe_evaluation/README.md) and [`reanalysis.md`](../results/S28_cafe_evaluation/reanalysis.md).

## 6. Not measured yet

- **Pins far from the logic:** running (`run_all2.sh` stage 3). Fixed scattered pins have been run: 24.1% on 32 pairs (section 5).
- **Replicates of the second campaign:** queued (`run_all2.sh` stage 4).
- **mix points in S10 and S24:** must be run again with the corrected demand (B11).
- **Real configuration time and energy:** on a board (S09).
