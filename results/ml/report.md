# Machine-learning analysis of the results of all studies

> Built with `python3 experiments/run.py ml --target c_ratio`. Data: `dataset.csv` (each row = one point with the variants without and with compression).

- Number of points: **906** from studies S01, S02, S03, S04, S06, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S21, S22, S23, S24, S25, S26
- Target: `c_ratio` (compressed size / full size of the device)

## 1. Prediction accuracy

`kfold` = random 5-fold cross-validation (close replicates of one design may be on both sides); `group-design` = 5-fold grouped: all points of one design (same part, top and generics except SEED) in one fold; `leave-study-out` = the model is trained on the other studies and tested on the study left out.

| Features | Model | n | Designs | Number of features | R² kfold | R² group-design | MAE group-design | R² leave-study-out | MAE leave-study-out |
|---|---|---|---|---|---|---|---|---|---|
| A_synthesis | ridge | 821 | 284 | 7 | 0.602 | 0.580 | 0.0606 | 0.320 | 0.0733 |
| A_synthesis | random_forest | 821 | 284 | 7 | 0.792 | 0.677 | 0.0529 | 0.676 | 0.0515 |
| A_synthesis | gradient_boosting | 821 | 284 | 7 | 0.793 | 0.683 | 0.0495 | 0.667 | 0.0527 |
| B_resources | ridge | 906 | 335 | 4 | 0.593 | 0.559 | 0.0701 | 0.511 | 0.0733 |
| B_resources | random_forest | 906 | 335 | 4 | 0.794 | 0.666 | 0.0571 | 0.602 | 0.0598 |
| B_resources | gradient_boosting | 906 | 335 | 4 | 0.801 | 0.677 | 0.0558 | 0.624 | 0.0587 |
| B_resources@C_rows | ridge | 808 | 284 | 4 | 0.539 | 0.479 | 0.0693 | 0.221 | 0.0807 |
| B_resources@C_rows | random_forest | 808 | 284 | 4 | 0.779 | 0.646 | 0.0523 | 0.473 | 0.0603 |
| B_resources@C_rows | gradient_boosting | 808 | 284 | 4 | 0.790 | 0.683 | 0.0491 | 0.474 | 0.0605 |
| C_footprint | ridge | 808 | 284 | 31 | 0.931 | 0.914 | 0.0240 | 0.784 | 0.0317 |
| C_footprint | random_forest | 808 | 284 | 31 | 0.951 | 0.811 | 0.0352 | 0.820 | 0.0280 |
| C_footprint | gradient_boosting | 808 | 284 | 31 | 0.967 | 0.878 | 0.0289 | 0.873 | 0.0257 |
| D_all | ridge | 808 | 284 | 123 | 0.930 | 0.890 | 0.0273 | 0.572 | 0.0388 |
| D_all | random_forest | 808 | 284 | 123 | 0.950 | 0.810 | 0.0354 | 0.819 | 0.0283 |
| D_all | gradient_boosting | 808 | 284 | 123 | 0.966 | 0.881 | 0.0283 | 0.863 | 0.0270 |

Interpretation:

- If **A_synthesis** is good ⇒ the configuration time can be estimated before place & route (for early DSE).
- The gap between **B@C_rows** and **C** (on the same rows) ⇒ the share of the "physical footprint" (placement and routing) that utilization does not see; this is what floorplanning (S10) and AI (S19) use.
- **D** ⇒ whether knowing the tool settings adds anything beyond the footprint.
- The `m_*` features in C and D are measured after place and route of the **same** implementation and directly describe the touched frames. So their R² is an **explanation** of the mechanism, not a prediction before the run. Only A is a real estimate before place and route.

## 2. Factor importance (permutation importance)

Model: the best model of the **D_all** set (`gradient_boosting`, R² = 0.966) — all factors together. Drop of R² when each feature is shuffled in the test data:

| Rank | Feature | R² drop |
|---|---|---|
| 1 | m_place_colcr | 0.5690 |
| 2 | ff_pct | 0.2379 |
| 3 | lut_pct | 0.0844 |
| 4 | m_bbox_w | 0.0748 |
| 5 | m_all_colcr | 0.0260 |
| 6 | m_route_colcr | 0.0240 |
| 7 | m_carry | 0.0220 |
| 8 | bram_pct | 0.0216 |
| 9 | m_bbox_h | 0.0092 |
| 10 | m_nets | 0.0063 |
| 11 | m_place_tiles | 0.0055 |
| 12 | m_lut4 | 0.0045 |
| 13 | m_lut1 | 0.0043 |
| 14 | m_ibuf | 0.0034 |
| 15 | m_lut3 | 0.0033 |
| 16 | m_lut5 | 0.0031 |
| 17 | m_route_tiles | 0.0028 |
| 18 | m_place_cols | 0.0028 |
| 19 | m_lut6 | 0.0028 |
| 20 | m_route_cols | 0.0021 |

## 3. Limitations

- The data come from several devices and several synthetic/real RTLs; only the leave-study-out column shows generalization to another device or family.
- Permutation importance is split between correlated features (for example `m_all_colcr` and `m_route_colcr`).

