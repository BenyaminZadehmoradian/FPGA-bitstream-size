# S03 — Resource-usage sweep: compression against utilization and content diversity

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S03`). No data from other studies is read.

## 1. Study definition

**Question:** How does the compressed bitstream size change with the percentage of resources used? And does repeating identical (homogeneous) logic compress better than heterogeneous logic (finding of Iša 2017)?

**Hypotheses:**

- H1: The uncompressed size is constant at all points.
- H2: The compressed size (Xilinx's own MFW) grows monotonically with utilization and is strongly correlated with it (r > 0.9).
- H3: The gzip ratio on the FDRI data is also strongly correlated with utilization (Yan 2017: r ≈ 0.98).
- H4: At equal utilization, a homogeneous design (identical lanes) compresses better than a heterogeneous design.
- H5: Xilinx's own compression saturates at high utilization (close to 100% of the original size).

**Independent variable:** Number of lanes (0 to about 80% LUT) × style (homogeneous / heterogeneous).

**Fixed (controlled) variables:** Device (xc7a100t or substitute), Vivado, directives, no BRAM and no DSP.

**Measured outputs:** LUT%, size without/with compression, non-zero/unique frames, gzip, xz.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | f1f8e97 |
| Start / end | 2026-10-27T16:52:16 / 2026-10-27T17:34:31 |
| Points run (successful/total) | 22 / 22 |

## 3. Results

Device: `xc7a100tcsg324-1`

| Point | Lanes | LUT | Uncompressed (B) | Compressed (B) | MFW ratio | Non-zero frames | Unique frames | gzip | xz |
|---|---|---|---|---|---|---|---|---|---|
| hetero_00 | 0 | 0.0% | 3,825,788 | 363,508 | 9.5% | 0.8% | 0.7% | 0.1% | 0.0% |
| hetero_02 | 17 | 1.8% | 3,825,788 | 714,036 | 18.7% | 10.3% | 10.0% | 1.0% | 0.8% |
| hetero_05 | 42 | 4.4% | 3,825,788 | 1,027,456 | 26.9% | 18.9% | 18.6% | 2.1% | 1.7% |
| hetero_10 | 85 | 8.9% | 3,825,788 | 1,101,696 | 28.8% | 21.0% | 20.8% | 3.8% | 3.1% |
| hetero_20 | 169 | 17.9% | 3,825,788 | 1,680,768 | 43.9% | 36.6% | 36.1% | 7.1% | 6.0% |
| hetero_30 | 254 | 26.9% | 3,825,788 | 1,961,244 | 51.3% | 44.6% | 43.7% | 10.3% | 8.7% |
| hetero_40 | 338 | 35.8% | 3,825,788 | 2,549,524 | 66.6% | 60.6% | 59.5% | 13.7% | 11.6% |
| hetero_50 | 423 | 44.7% | 3,825,788 | 2,717,904 | 71.0% | 66.0% | 65.0% | 17.1% | 14.4% |
| hetero_60 | 507 | 53.7% | 3,825,788 | 2,764,372 | 72.3% | 67.3% | 66.4% | 20.1% | 16.8% |
| hetero_70 | 592 | 62.7% | 3,825,788 | 2,779,516 | 72.7% | 67.7% | 67.2% | 23.0% | 19.3% |
| hetero_80 | 676 | 71.7% | 3,825,788 | 2,784,100 | 72.8% | 67.8% | 67.3% | 25.9% | 21.7% |
| homo_00 | 0 | 0.0% | 3,825,788 | 363,508 | 9.5% | 0.8% | 0.7% | 0.1% | 0.0% |
| homo_02 | 17 | 1.7% | 3,825,788 | 642,376 | 16.8% | 8.2% | 8.2% | 0.9% | 0.7% |
| homo_05 | 42 | 4.1% | 3,825,788 | 726,548 | 19.0% | 10.9% | 10.7% | 1.8% | 1.4% |
| homo_10 | 85 | 8.4% | 3,825,788 | 1,073,556 | 28.1% | 20.3% | 19.9% | 3.4% | 2.8% |
| homo_20 | 169 | 16.8% | 3,825,788 | 1,709,296 | 44.7% | 37.4% | 36.8% | 6.8% | 5.4% |
| homo_30 | 254 | 25.2% | 3,825,788 | 1,761,636 | 46.0% | 39.2% | 38.7% | 9.7% | 7.8% |
| homo_40 | 338 | 33.6% | 3,825,788 | 2,311,492 | 60.4% | 54.5% | 53.7% | 12.8% | 10.3% |
| homo_50 | 423 | 42.0% | 3,825,788 | 2,755,892 | 72.0% | 66.7% | 65.9% | 16.0% | 12.8% |
| homo_60 | 507 | 50.4% | 3,825,788 | 2,765,416 | 72.3% | 66.9% | 66.3% | 18.7% | 15.0% |
| homo_70 | 592 | 58.8% | 3,825,788 | 2,782,020 | 72.7% | 67.6% | 67.2% | 21.6% | 17.3% |
| homo_80 | 676 | 67.2% | 3,825,788 | 2,793,656 | 73.0% | 68.1% | 67.7% | 24.3% | 19.5% |

## 4. Hypothesis checks

**H1 – constant uncompressed size:** ✅ confirmed

**Style homogeneous:**

- H2: r(LUT%, MFW ratio) = 0.951 → ✅ confirmed
  - Fit: ratio ≈ 0.191 + 0.0099 × LUT% (R² = 0.905)
- H3: r(LUT%, gzip) = 1.000 → ✅ confirmed
  - Fit: gzip ≈ 0.004 + 0.0036 × LUT% (R² = 0.999). Comparison: Yan 2017 on Zynq: 0.005 + 0.0023 × LUT%.
- H5: at the highest utilization (67.2% LUT) the MFW ratio = 73.0% → not yet saturated

**Style heterogeneous:**

- H2: r(LUT%, MFW ratio) = 0.939 → ✅ confirmed
  - Fit: ratio ≈ 0.221 + 0.0089 × LUT% (R² = 0.881)
- H3: r(LUT%, gzip) = 1.000 → ✅ confirmed
  - Fit: gzip ≈ 0.005 + 0.0036 × LUT% (R² = 0.999). Comparison: Yan 2017 on Zynq: 0.005 + 0.0023 × LUT%.
- H5: at the highest utilization (71.7% LUT) the MFW ratio = 72.8% → not yet saturated

**H4 – homogeneous compresses better than heterogeneous:** with MFW (the bitstream's own compressor) ✅ confirmed; with gzip ✅ confirmed

| LUT% homo. | LUT% hetero. | MFW homo. | MFW hetero. | gzip homo. | gzip hetero. |
|---|---|---|---|---|---|
| 1.7 | 1.8 | 16.8% | 18.7% | 0.9% | 1.0% |
| 4.1 | 4.4 | 19.0% | 26.9% | 1.8% | 2.1% |
| 8.4 | 8.9 | 28.1% | 28.8% | 3.4% | 3.8% |
| 16.8 | 17.9 | 44.7% | 43.9% | 6.8% | 7.1% |
| 25.2 | 26.9 | 46.0% | 51.3% | 9.7% | 10.3% |
| 33.6 | 35.8 | 60.4% | 66.6% | 12.8% | 13.7% |
| 42.0 | 44.7 | 72.0% | 71.0% | 16.0% | 17.1% |

- Mean difference (hetero. − homo.): MFW 2.88%, gzip 0.54%

## 5. Summary

- This study determines how well utilization predicts the compressed size, and separates the effect of "content diversity" from "amount of resources".
- If H4 holds, Iša's explanation (repeated IP → better compression) is also seen on a controlled device.

## Appendix: errors

No errors were recorded.
