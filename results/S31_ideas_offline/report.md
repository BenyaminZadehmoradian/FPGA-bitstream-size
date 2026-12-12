# S31 — ideas 5, 7, 8, 14, 15 and 19 measured on existing Vivado runs (no new Vivado runs)

> `python3 -I experiments/analysis/ideas_offline.py`. Data: S28 main + tight campaigns, 66 sets, 726 implementations; noise_runs.csv. Models: leave-one-design-out.

## Idea 5 — predicting the floorplan's size before Vivado

Choice of one floorplan per set without building any; regret = saving of the best feasible floorplan minus saving of the chosen one (percentage points of the baseline size); a chosen floorplan that later fails timing counts as losing the whole gain.

| selector | sets | top-1 correct | mean regret (pp) | median | max | within-set Spearman (median) |
|---|---|---|---|---|---|---|
| random (mean of 200 draws) | 66 | 10.8 | 6.83 | | | |
| cafe analytic cost (est_cost, today) | 66 | 17 | 4.01 | 2.08 | 30.26 | 0.578 (n=66) |
| cafe analytic cost, build top-2 of 6 | 66 | 32 | 2.33 | 0.18 | 30.26 | |
| cafe analytic cost, build top-3 of 6 | 66 | 43 | 1.88 | 0.00 | 30.26 | |
| cafe analytic cost, main campaign only | 33 | 6 | 3.45 | 2.32 | 16.99 | |
| cafe analytic cost, tight campaign only | 33 | 11 | 4.57 | 2.04 | 30.26 | |
| learned, pre-placement features only | 66 | 18 | 5.57 | 3.78 | 30.26 | 0.273 (n=66) |
| learned, pre-placement features only, build top-2 of 6 | 66 | 26 | 3.30 | 1.65 | 30.26 | |
| learned, pre-placement features only, build top-3 of 6 | 66 | 38 | 1.94 | 0.00 | 30.26 | |
| learned, + baseline run (cafe runs it anyway) | 66 | 18 | 3.40 | 2.08 | 30.26 | 0.489 (n=66) |
| learned, + baseline run (cafe runs it anyway), build top-2 of 6 | 66 | 30 | 2.23 | 0.23 | 30.26 | |
| learned, + baseline run (cafe runs it anyway), build top-3 of 6 | 66 | 39 | 1.95 | 0.00 | 30.26 | |
| cafe today (build all 6, keep best feasible) | 66 | 66 | 0.00 | | | |

## Idea 8 — predicting timing failure of a floorplan before building it

Leave-one-design-out gradient boosting on the pre-placement features plus the baseline run (WNS, power, column x clock-region count). Label: floorplan rejected by cafe (unrouted or WNS/WHS below the floor).

| measure | value |
|---|---|
| floorplans built | 396 |
| rejected by timing | 14 |
| ROC AUC (leave-one-design-out) | 0.806 |
| floorplans that could be skipped without skipping any set's winner | 1 of 396 (0.3%) |
| of which really rejected by timing | 1 of 14 |

## Idea 7 — size, slack and power together (Pareto front of the runs cafe already makes)

Objectives per set: compressed size (min), WNS (max), Vivado power estimate (min); all 11 runs of the set.

| measure | main (10 % clock margin) | tight (0 % margin) |
|---|---|---|
| sets | 33 | 33 |
| Pareto points per set (median of 11 runs) | 4 | 4 |
| sets where cafe's pick has lower WNS than the baseline | 18 | 9 |
| ... of which a run with WNS ≥ baseline and a smaller file exists | 12 | 8 |
| ... its saving (median, %) vs cafe's pick (median, %) | 8.8 vs 15.5 | 16.1 vs 19.4 |

## Idea 14 — fewer replicate runs with a sequential test

Data: 5 fresh baseline and 5 fresh cafe replicates per pair (noise_runs.csv). Sequential rule: after 2, 3, 4, 5 runs per group, stop as soon as one-sided Welch p < 0.05/4 (Bonferroni over the looks). Averaged over 400 random orders of the measured replicates per pair.

| measure | fixed 5 + 5 | sequential |
|---|---|---|
| pairs | 33 | 33 |
| runs per pair (mean) | 10 | 6.10 |
| total runs for all pairs | 330 | 201 |
| pairs where cafe is significantly smaller | 32 (p < 0.05, no correction) | 30.7 (mean over orders) |
| same decision as fixed 5 + 5 (mean over orders) | | 31.7 of 33 |

Not measurable from existing data: dropping weak floorplans early (bandit over candidates) needs replicates of every candidate; S28 has one run per candidate. Measured by `cafe/eval/ideas.py reps` (stage C of cafe/eval/run_ideas.sh).

## Idea 15 — learn on one device, use on another

Model of idea 5 (pre-placement features + baseline run). Train on xc7a100t sets only, test on xc7a200t and ZU3EG; then add k designs of the target device to training (random designs, 20 draws; the test design itself never in training).

| target | training data | sets | top-1 | mean regret (pp) |
|---|---|---|---|---|
| a200t | a100t only | 22 | 2.0 | 6.17 |
| a200t | a100t + 3 a200t designs | 22 | 2.8 | 5.76 |
| a200t | a100t + 6 a200t designs | 22 | 3.5 | 5.41 |
| a200t | same device only (other designs) | 22 | 4 | 6.72 |
| a200t | no learning (cafe est_cost) | 22 | 1 | 5.88 |
| zu3eg | a100t only | 22 | 3.0 | 4.35 |
| zu3eg | a100t + 3 zu3eg designs | 22 | 3.8 | 3.59 |
| zu3eg | a100t + 6 zu3eg designs | 22 | 3.4 | 3.76 |
| zu3eg | same device only (other designs) | 22 | 1 | 4.57 |
| zu3eg | no learning (cafe est_cost) | 22 | 3 | 3.66 |

## Idea 19 (new, combined) — place-only screening

All six floorplans are placed; only the k with the smallest placed footprint (column × clock region after place_design) are routed and written. Time = opt + place for all six + route + measure + bitstream for the k routed ones, from the measured stage times.

| selector | sets | best floorplan found | mean regret (pp) | median | max | Vivado time saved |
|---|---|---|---|---|---|---|
| route the 1 smallest placed footprint(s) | 66 | 46 | 1.10 | 0.00 | 30.26 | 41.9% |
| route the 2 smallest placed footprint(s) | 66 | 60 | 0.69 | 0.00 | 30.26 | 33.4% |
| route the 3 smallest placed footprint(s) | 66 | 65 | 0.46 | 0.00 | 30.26 | 25.0% |

Within-set Spearman between placed footprint and final compressed size: median 0.943 (n = 66); for comparison, cafe's pre-placement estimate: see idea 5.

## Limits

- 11 designs on 3 devices; leave-one-design-out keeps a design out of its own training, but the designs share RTL blocks (PicoRV32, SHA, AES, lanes).
- Idea 14 re-uses measured replicates in random order; it measures the decision rule, not new Vivado noise.
- Power is Vivado's estimate (report_power), not a measurement on a board.
