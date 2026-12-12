# S28: evaluation of the cafe framework (final campaign)

Tools: [`cafe/eval/evaluate.py`](../../cafe/eval/evaluate.py) and `cafe/eval/run_all.sh`, with Vivado 2025.2.1. All numbers in sections 1 to 4 come from one version of the code (commit `f89fb52`) and from real runs, about 1200 implementations in total. The only exception is the sensitivity to the number of candidates in section 3, which comes from the first run and is marked there. [`reanalysis.md`](reanalysis.md) re-analyses the same data to answer the review (`python3 -m cafe.eval.reanalyze`).

| File | Content |
|---|---|
| `eval.csv`, `report.md`, `runs/` | Main evaluation (clock with 10% margin) |
| `noise.csv`, `noise.md` | Replicates and Welch test |
| `ablate.csv`, `ablate.md` | Ablation (one component at a time) |
| `tight/` | The same evaluation with a tight clock (zero margin) |

## Experiment design

- **Designs and devices:** 11 designs on 3 devices (xc7a100t, xc7a200t, ZU3EG), i.e. 33 pairs.
  - PicoRV32 ×4, SHA-256 ×4, AES ×2, and two combinations.
  - Small and large logic.
  - DSP, BRAM, LUTRAM/SRL and 64 I/O pins.
- **Clock:** for each pair it comes from a calibration run: period = (loose period − WNS) × margin. The margin is 1.10 in the main evaluation and 1.00 in the tight evaluation.
- **Runs per pair:** the default baseline, 4 other placement directives, and 6 floorplans from cafe.
- **"Valid" criterion:** complete routing and WNS ≥ 0. If the baseline itself is negative, WNS must not be worse than the baseline. (The current code also requires WHS ≥ 0; in this data every run had a positive WHS.)
- **Pins:** in this campaign cafe placed the pins next to the rectangle itself with `--io near`. No design had fixed PCB pins; that case is in `cafe/eval/run_all2.sh` and had not been run yet. 6 of the 11 designs are parametric generators.

## 1. Main result

Saving in the compressed bitstream relative to the baseline, in percent:

| Method | xc7a100t | xc7a200t | ZU3EG | All (33) |
|---|---|---|---|---|
| Best of 5 directives | 6.7 | 2.8 | 2.8 | 4.1 |
| Analytic model alone (cheapest floorplan) | 27.6 | 14.5 | 15.8 | 19.3 |
| **cafe** (selected run) | **29.3** | **19.7** | **19.3** | **22.8** (median 21.2; range 7.1 to 43.7) |

- **The reportable number is about 21%:** the selected run is the minimum of 7 runs and is slightly optimistic. The mean of 5 fresh replicates is 21.25% (section 2).
- **cafe's choice:** in 32 of 33 pairs it is the best valid run (oracle).
- **Timing:** all 198 floorplans and all choices have WNS ≥ 0, so timing was not violated. But the WNS of the choice is lower than the baseline in 18 of 33 pairs (largest drop dsp@a200t, from 1.843 to 0.586 ns). So the correct claim is "without a timing violation", not "timing does not get worse".
- **Power:** the mean difference is 0.001 W.
- **Analytic model within each pair:** it gives only an approximate ranking (median Spearman 0.58, median Pearson 0.55, negative in 5 pairs). The cheapest estimate was really the smallest in only 6 of 33 pairs. That is why several candidates have to be run.
- **Mechanism:** over 726 implementations (main and tight), the correlation of the number of touched (column, CR) with the compressed size (median r within each pair = 0.94):

  | Device | r |
  |---|---|
  | xc7a100t | 0.973 |
  | xc7a200t | 0.949 |
  | ZU3EG | 0.961 |

## 2. Replicates: the result is not chance

Each pair has 6 implementations of the baseline and 6 of the selected floorplan. Vivado has no placement seed, so the replicates were made by loosening the clock in steps of 0.2%. This really gives different placements.

The statistics of this section come only from the 5 fresh replicates of each group; the selected run is not included. The raw data are in [`noise_runs.csv`](noise_runs.csv) and the report in [`noise.md`](noise.md). The previous version (6 runs, including the selected run) is kept in `noise_v1.*`.

- **Mean saving of the fresh replicates:** **21.25%** (median 17.6%; single run: 22.8%). cafe's selected run is on average 2% (up to 12%) smaller than its own replicates; for the baseline about zero. On aes2@a100t the saving is practically zero (−0.1%).
- **Significance:** Welch without correction 31 of 33 pairs. After Holm **26 of 33**, and with Bonferroni 21 of 33. The exact permutation test is significant in 32 of 33 without correction, but with 5 against 5 the smallest possible p is 0.0079, and after Holm no pair remains. At campaign level, the paired Wilcoxon over 33 pairs gives **p ≈ 6e-7**.
- **Spread:** the coefficient of variation of the size without a floorplan is 4.2% on average (up to 14%), and 2.3% with a floorplan.
- **Worst against best:** in 31 of 33 pairs the worst cafe replicate is smaller than the best baseline replicate.
- **Timing:** none of the 198 cafe replicates failed.

## 3. Ablation: where the gain comes from

Mean saving relative to the baseline:

| Variant | Saving (%) | n |
|---|---|---|
| Full cafe (aligned pblock + pins next to it) | 22.8 | 33 |
| Only pins next to each other, no pblock | −1.2 | 33 |
| Only pblock, pins chosen by Vivado | 21.6 | 33 |
| Same pblock, shifted by half a CR row (misaligned) | 11.5 | 30 |
| pblock + `CONTAIN_ROUTING` | 38.0 | 8 |

Each variant has a single run, and the comparison must be on the same subset: cafe on the same 30 misaligned pairs is 23.2%, and on the same 8 `CONTAIN_ROUTING` pairs 28.7%. "Pins only" spreads between −19.6 and +18.9% (standard deviation 8.6), i.e. within the baseline noise.

- **pblock:** almost the whole gain comes from the pblock. The pin location alone has no effect, so the comparison with the baseline is fair.
- **Alignment:** alignment with the clock-region rows makes half of the gain.
- **`CONTAIN_ROUTING`:** `route_design` fails in 25 of 33 pairs. In the 8 pairs that routed, the gain reaches 38%. So it cannot be used as a default, but it is worth trying as an extra candidate.

Computed from the data of the **first run** (before the fixes of this campaign, so not the same code version as the rest of this page): with 1, 2, 3 and 6 candidates the mean gain was 16.9, 19.1, 20.7 and 21.1%. The time of each implementation is the same with and without a floorplan.

## 4. Tight clock

With zero margin, the baseline did not meet timing in 5 of 33 pairs, and 14 of 198 floorplans were rejected. Result:

| | xc7a100t | xc7a200t | ZU3EG | All |
|---|---|---|---|---|
| Best of 5 directives | 4.7 | 2.5 | 2.5 | 3.2 |
| **cafe** | **31.1** | **18.5** | **19.2** | **22.9** (min 6.5) |

- **cafe's choice:** the oracle in all 33 pairs.
- **Timing:** WNS was better than the baseline in 24 pairs. WNS ≥ 0 in 32 pairs. In sha4@a100t WNS went from −0.304 to −0.024.
- **Analytic model:** the cheapest floorplan failed timing in 2 pairs. That is why the choice needs Vivado runs.

## 5. Second campaign (after the review)

Data: [`campaign2/`](campaign2/). Run with `cafe/eval/run_all2.sh`, the same 11 designs and 3 devices, code after the review (pblock before `opt_design`, complete delivered XDC, confirmation run, WHS condition).

| Campaign | Pins | n | cafe (%) | Best directive (%) | Analytic model only (%) | cafe = oracle | WNS below baseline | Lowest cafe WNS (ns) |
|---|---|---|---|---|---|---|---|---|
| First | cafe next to the pblock (`--io near`) | 33 | 22.8 | 4.1 | 19.3 | 32 | 18 | ≥ 0 |
| Second, `eval2` | cafe next to the pblock (`--io near`) | 33 | 23.1 | 4.1 | 19.6 | 32 | 15 | 0.185 |
| Second, `pins_scatter` | **fixed, scattered over all banks** (`--io keep`) | 32 | **24.1** | 3.8 | 20.3 | 32 | 13 | 0.056 |

- **The new code gives the same result:** the difference between eval2 and the first campaign on the same 33 pairs is not significant (Wilcoxon p = 0.64).
- **Confirmation run:** in all 33 eval2 pairs, re-implementation with only the delivered `best_pblock.xdc` gave exactly the same number of bytes. So the delivered file is the configuration that was measured.
- **Fixed pins:** with fixed, scattered pins that the baseline and all floorplans share, the saving did not decrease (24.1% relative to the baseline with the same pins). This answers question M7 of the review. The pin map is synthetic and made for the evaluation, not the pinout of a real board.
- **io_wide@zu3eg did not run in pins_scatter:** on UltraScale+ the `IS_CLK_CAPABLE` property of the pins is empty, so no pin was recognized as clock-capable. The 64 data ports took the GC pins and `clk` had no place. This bug was fixed: detection from `PIN_FUNC`, and an explicit error if no clock-capable pin remains. A regression test was added too.
- **Analytic model within each pair:** the median r is 0.51 in eval2 and 0.47 in pins_scatter (10 negative pairs). So with fixed pins, running several candidates in Vivado matters even more.
- **Running:** pins far from the logic, replicates of the second campaign, and the mix points in S10 and S24.

## Limitations

- **Configuration time:** computed from the size with the S08 formula and not measured on a board.
- **Replicates:** made with small clock changes, not with a seed.
- **Tight clock:** "zero margin" comes from one calibration run. In 28 pairs the baseline still had a little positive slack.
- **Designs:** 5 of the 11 designs are real cores and the rest parametric generators.
- **`Explore`:** this directive gave the same result as Default in most pairs, so "5 directives" are in practice about 4 distinct results.
