# S24 — Placement noise with and without a floorplan

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S24`). No data from other studies is read.

## 1. Study definition

**Question:** S18 showed that the same configuration with another seed (same-size RTL) gives up to 68% different compressed size. Does an aligned pblock reduce this spread?

**Hypotheses:**

- H1: With free placement, the CV of the compressed size is above 5% (repeat of S18).
- H2: With an aligned pblock, the CV is less than half of the free case.
- H3: The mean with a pblock is lower than the free mean (repeat of S10 with 10 samples), and the difference is significant (Welch t, p < 0.01).

**Independent variable:** Seed (10 values) × placement (free, full-height pblock, aligned one-CR pblock) × design (12% lanes, mixed).

**Fixed (controlled) variables:** Device xc7a100t, 10 ns clock, default directives.

**Measured outputs:** Compressed size, column×CR, WNS; mean, standard deviation, CV, range.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-42-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | b22bf84 |
| Start / end | 2026-10-31T11:57:36 / 2026-10-31T13:02:29 |
| Points run (successful/total) | 60 / 60 |

## 3. Results

| Design | Placement | n | Mean (B) | Std. dev. | CV | Min | Max | Range | Mean column×CR | Lowest WNS |
|---|---|---|---|---|---|---|---|---|---|---|
| l12 | free | 10 | 1,228,080 | 94,595 | 7.70% | 1,066,368 | 1,409,888 | 32.2% | 155.2 | 0.56 |
| l12 | pb_full | 10 | 794,533 | 39,894 | 5.02% | 766,588 | 871,260 | 13.7% | 83.3 | 0.30 |
| l12 | pb_r1 | 10 | 853,761 | 47,840 | 5.60% | 792,344 | 927,200 | 17.0% | 96.1 | 0.70 |
| mix | free | 10 | 965,749 | 123,514 | 12.79% | 801,444 | 1,225,196 | 52.9% | 104.6 | 0.61 |
| mix | pb_full | 10 | 698,216 | 51,779 | 7.42% | 651,704 | 802,644 | 23.2% | 63.1 | 1.49 |
| mix | pb_r1 | 10 | 651,114 | 24,989 | 3.84% | 620,064 | 703,332 | 13.4% | 55.5 | 2.22 |

## 4. Hypothesis checks

- **H1** (l12): free CV = 7.70% → ✅
- **H2** (l12/pb_full): CV 5.02% against 7.70% → ❌
- **H3** (l12/pb_full): mean 794,533 against 1,228,080 B (-35.3%), Welch t = 13.35, p = 1.3e-08 → ✅
- **H2** (l12/pb_r1): CV 5.60% against 7.70% → ❌
- **H3** (l12/pb_r1): mean 853,761 against 1,228,080 B (-30.5%), Welch t = 11.17, p = 3.9e-08 → ✅
- **H1** (mix): free CV = 12.79% → ✅
- **H2** (mix/pb_full): CV 7.42% against 12.79% → ❌
- **H3** (mix/pb_full): mean 698,216 against 965,749 B (-27.7%), Welch t = 6.32, p = 3.8e-05 → ✅
- **H2** (mix/pb_r1): CV 3.84% against 12.79% → ✅
- **H3** (mix/pb_r1): mean 651,114 against 965,749 B (-32.6%), Welch t = 7.90, p = 1.6e-05 → ✅

## Appendix: errors

No errors were recorded.
