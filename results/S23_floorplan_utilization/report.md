# S23 — Floorplan against utilization and device: the working window of configuration-aware placement

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S23`). No data from other studies is read.

## 1. Study definition

**Question:** What happens to the gain of an aligned pblock (S10, 12 to 40% in designs of 5 to 12%) as the design grows? Does it hold on a larger 7-series device and on UltraScale+? (S03: the compressed size of free placement saturates from about 42% LUT.)

**Hypotheses:**

- H1: At every utilization, an aligned pblock is smaller than or equal to free placement.
- H2: The relative gain decreases with utilization and reaches zero near saturation (> 45% LUT), because free placement also touches all columns.
- H3: A pblock with the minimum number of CR rows (aligned) is smaller than or equal to a full-height pblock.
- H4: On a larger device (xc7a200t) the relative gain at the same utilization is larger (more columns remain empty).

**Independent variable:** Utilization (5 to 60% LUT) × placement (free, full-height pblock, pblock with minimum CR rows) × device (xc7a100t, xc7a200t, xczu3eg).

**Fixed (controlled) variables:** RTL (heterogeneous lanes), 10 ns clock, default directives, fill = 0.85.

**Measured outputs:** Compressed size, non-zero frames, column×CR, WNS.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-42-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 3913dd5 |
| Start / end | 2026-11-02T10:21:50 / 2026-11-02T10:43:29 |
| Points run (successful/total) | 42 / 42 |

## 3. Results

### `xc7a100t`

| Point | util_target | mode | pb_rows | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a100t_u05_free | 0.05 | free |  | 2,460 | 2,722 | 0.0 | 0 | 3.687 | 0.208 | 11.5% | 77 | 757,376 | — | 332 |
| xc7a100t_u05_pb_full | 0.05 | pb_full |  | 2,460 | 2,722 | 0.0 | 0 | 1.130 | 0.211 | 6.2% | 46 | 564,440 | — | 352 |
| xc7a100t_u05_pb_rows1 | 0.05 | pb | 1 | 2,460 | 2,722 | 0.0 | 0 | 3.918 | 0.207 | 6.4% | 50 | 571,044 | — | 336 |
| xc7a100t_u10_free | 0.1 | free |  | 5,011 | 5,474 | 0.0 | 0 | 3.084 | 0.325 | 20.1% | 132 | 1,074,352 | — | 393 |
| xc7a100t_u10_pb_full | 0.1 | pb_full |  | 5,011 | 5,474 | 0.0 | 0 | 0.938 | 0.327 | 9.7% | 67 | 692,396 | — | 395 |
| xc7a100t_u10_pb_rows1 | 0.1 | pb | 1 | 5,012 | 5,474 | 0.0 | 0 | 2.255 | 0.324 | 12.0% | 83 | 770,052 | — | 376 |
| xc7a100t_u20_pb_rows1 | 0.2 | pb | 1 | 10,042 | 10,850 | 0.0 | 0 | 1.062 | 0.558 | 19.3% | 119 | 1,032,012 | — | 670 |
| xc7a100t_u20_pb_full | 0.2 | pb_full |  | 10,044 | 10,850 | 0.0 | 0 | 1.063 | 0.565 | 20.3% | 129 | 1,080,096 | — | 596 |
| xc7a100t_u20_free | 0.2 | free |  | 10,048 | 10,850 | 0.0 | 0 | 0.573 | 0.558 | 34.9% | 210 | 1,610,732 | — | 568 |
| xc7a100t_u30_free | 0.3 | free |  | 15,051 | 16,290 | 0.0 | 0 | 1.442 | 0.789 | 31.9% | 198 | 1,483,428 | — | 966 |
| xc7a100t_u30_pb_full | 0.3 | pb_full |  | 15,051 | 16,290 | 0.0 | 0 | 1.249 | 0.801 | 30.9% | 186 | 1,455,388 | — | 1,026 |
| xc7a100t_u30_pb_rows2 | 0.3 | pb | 2 | 15,054 | 16,290 | 0.0 | 0 | 0.881 | 0.789 | 28.9% | 180 | 1,384,244 | — | 966 |
| xc7a100t_u45_free | 0.45 | free |  | 22,508 | 24,354 | 0.0 | 0 | 0.190 | 1.137 | 50.7% | 308 | 2,165,908 | — | 1,050 |
| xc7a100t_u45_pb_rows3 | 0.45 | pb | 3 | 22,509 | 24,354 | 0.0 | 0 | 0.388 | 1.134 | 40.1% | 249 | 1,787,160 | — | 1,082 |
| xc7a100t_u45_pb_full | 0.45 | pb_full |  | 22,512 | 24,354 | 0.0 | 0 | 0.315 | 1.150 | 42.0% | 253 | 1,858,852 | — | 1,120 |
| xc7a100t_u60_pb_full | 0.6 | pb_full |  | 30,033 | 32,482 | 0.0 | 0 | 0.186 | 1.508 | 41.8% | 264 | 1,854,780 | — | 1,381 |
| xc7a100t_u60_pb_rows3 | 0.6 | pb | 3 | 30,033 | 32,482 | 0.0 | 0 | 0.186 | 1.508 | 41.8% | 264 | 1,854,780 | — | 1,266 |
| xc7a100t_u60_free | 0.6 | free |  | 30,036 | 32,482 | 0.0 | 0 | 0.170 | 1.505 | 51.0% | 304 | 2,173,316 | — | 1,402 |

### `xc7a200t`

| Point | util_target | mode | pb_rows | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xc7a200t_u05_free | 0.05 | free |  | 5,299 | 5,794 | 0.0 | 0 | 0.495 | 0.380 | 9.5% | 150 | 1,745,904 | — | 460 |
| xc7a200t_u05_pb_full | 0.05 | pb_full |  | 5,301 | 5,794 | 0.0 | 0 | 0.449 | 0.391 | 4.6% | 81 | 1,298,740 | — | 507 |
| xc7a200t_u05_pb_rows1 | 0.05 | pb | 1 | 5,301 | 5,794 | 0.0 | 0 | 2.829 | 0.379 | 5.2% | 90 | 1,358,312 | — | 470 |
| xc7a200t_u20_free | 0.2 | free |  | 21,267 | 23,010 | 0.0 | 0 | 1.148 | 1.124 | 27.4% | 433 | 3,405,368 | — | 1,164 |
| xc7a200t_u20_pb_full | 0.2 | pb_full |  | 21,267 | 23,010 | 0.0 | 0 | 0.745 | 1.144 | 13.3% | 207 | 2,102,104 | — | 1,180 |
| xc7a200t_u20_pb_rows2 | 0.2 | pb | 2 | 21,272 | 23,010 | 0.0 | 0 | 0.233 | 1.130 | 20.0% | 324 | 2,705,764 | — | 1,188 |
| xc7a200t_u40_free | 0.4 | free |  | 42,601 | 45,986 | 0.0 | 0 | 0.181 | 2.144 | 32.6% | 500 | 3,870,600 | — | 1,895 |
| xc7a200t_u40_pb_rows3 | 0.4 | pb | 3 | 42,607 | 45,986 | 0.0 | 0 | 0.471 | 2.144 | 32.6% | 523 | 3,879,592 | — | 1,954 |
| xc7a200t_u40_pb_full | 0.4 | pb_full |  | 42,611 | 45,986 | 0.0 | 0 | 0.193 | 2.154 | 29.6% | 456 | 3,598,732 | — | 1,874 |
| xc7a200t_u60_pb_rows4 | 0.6 | pb | 4 | 63,917 | 68,962 | 0.0 | 0 | 0.288 | 3.169 | 44.0% | 671 | 4,909,212 | — | 2,698 |
| xc7a200t_u60_pb_full | 0.6 | pb_full |  | 63,931 | 68,962 | 0.0 | 0 | 0.129 | 3.187 | 41.8% | 627 | 4,704,880 | — | 2,580 |
| xc7a200t_u60_free | 0.6 | free |  | 63,943 | 68,962 | 0.0 | 0 | 0.061 | 3.180 | 46.7% | 709 | 5,156,380 | — | 2,527 |

### `xczu3eg`

| Point | util_target | mode | pb_rows | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xczu3eg_u05_free | 0.05 | free |  | 2,784 | 3,042 | 0.0 | 0 | 7.178 | 0.313 | 15.4% | 65 | 2,016,644 | — | 480 |
| xczu3eg_u05_pb_full | 0.05 | pb_full |  | 2,784 | 3,042 | 0.0 | 0 | 5.607 | 0.313 | 10.6% | 46 | 1,783,568 | — | 423 |
| xczu3eg_u05_pb_rows1 | 0.05 | pb | 1 | 2,784 | 3,042 | 0.0 | 0 | 7.023 | 0.309 | 11.4% | 54 | 1,834,872 | — | 429 |
| xczu3eg_u20_free | 0.2 | free |  | 11,157 | 12,066 | 0.0 | 0 | 5.794 | 0.575 | 30.8% | 134 | 2,747,536 | — | 788 |
| xczu3eg_u20_pb_rows1 | 0.2 | pb | 1 | 11,157 | 12,066 | 0.0 | 0 | 6.027 | 0.575 | 26.0% | 129 | 2,523,172 | — | 817 |
| xczu3eg_u20_pb_full | 0.2 | pb_full |  | 11,158 | 12,066 | 0.0 | 0 | 6.172 | 0.576 | 21.7% | 92 | 2,303,636 | — | 818 |
| xczu3eg_u40_free | 0.4 | free |  | 22,227 | 24,098 | 0.0 | 0 | 4.938 | 0.927 | 51.4% | 226 | 3,728,064 | — | 1,277 |
| xczu3eg_u40_pb_full | 0.4 | pb_full |  | 22,227 | 24,098 | 0.0 | 0 | 5.377 | 0.923 | 36.5% | 157 | 2,998,704 | — | 1,300 |
| xczu3eg_u40_pb_rows2 | 0.4 | pb | 2 | 22,227 | 24,098 | 0.0 | 0 | 5.142 | 0.925 | 44.3% | 203 | 3,409,000 | — | 1,221 |
| xczu3eg_u60_pb_full | 0.6 | pb_full |  | 33,403 | 36,130 | 0.0 | 0 | 5.022 | 1.297 | 53.0% | 228 | 3,764,804 | — | 1,347 |
| xczu3eg_u60_pb_rows3 | 0.6 | pb | 3 | 33,403 | 36,130 | 0.0 | 0 | 5.022 | 1.297 | 53.0% | 228 | 3,764,804 | — | 1,135 |
| xczu3eg_u60_free | 0.6 | free |  | 33,410 | 36,130 | 0.0 | 0 | 4.758 | 1.300 | 60.9% | 258 | 4,126,412 | — | 1,382 |

## 4. Floorplan gain by utilization

| Device | Target LUT | LUT | Free (B) | Full-height pblock (B) | Minimum-row pblock (B) | Best vs free | WNS free | WNS best |
|---|---|---|---|---|---|---|---|---|
| xc7a100t | 5% | 2,460 | 757,376 | 564,440 | 571,044 | -25.5% | 3.69 | 1.13 |
| xc7a100t | 10% | 5,011 | 1,074,352 | 692,396 | 770,052 | -35.6% | 3.08 | 0.94 |
| xc7a100t | 20% | 10,048 | 1,610,732 | 1,080,096 | 1,032,012 | -35.9% | 0.57 | 1.06 |
| xc7a100t | 30% | 15,051 | 1,483,428 | 1,455,388 | 1,384,244 | -6.7% | 1.44 | 0.88 |
| xc7a100t | 45% | 22,508 | 2,165,908 | 1,858,852 | 1,787,160 | -17.5% | 0.19 | 0.39 |
| xc7a100t | 60% | 30,036 | 2,173,316 | 1,854,780 | 1,854,780 | -14.7% | 0.17 | 0.19 |
| xc7a200t | 5% | 5,299 | 1,745,904 | 1,298,740 | 1,358,312 | -25.6% | 0.49 | 0.45 |
| xc7a200t | 20% | 21,267 | 3,405,368 | 2,102,104 | 2,705,764 | -38.3% | 1.15 | 0.74 |
| xc7a200t | 40% | 42,601 | 3,870,600 | 3,598,732 | 3,879,592 | -7.0% | 0.18 | 0.19 |
| xc7a200t | 60% | 63,943 | 5,156,380 | 4,704,880 | 4,909,212 | -8.8% | 0.06 | 0.13 |
| xczu3eg | 5% | 2,784 | 2,016,644 | 1,783,568 | 1,834,872 | -11.6% | 7.18 | 5.61 |
| xczu3eg | 20% | 11,157 | 2,747,536 | 2,303,636 | 2,523,172 | -16.2% | 5.79 | 6.17 |
| xczu3eg | 40% | 22,227 | 3,728,064 | 2,998,704 | 3,409,000 | -19.6% | 4.94 | 5.38 |
| xczu3eg | 60% | 33,410 | 4,126,412 | 3,764,804 | 3,764,804 | -8.8% | 4.76 | 5.02 |

- H1: holds for every row with "Best vs free" ≤ 0. H2: the trend of this column with utilization. H4: comparison of the devices at equal LUT.

## Appendix: errors

No errors were recorded.
