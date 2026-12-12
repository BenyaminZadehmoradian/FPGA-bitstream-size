# S13 — Clock-constraint sweep (timing pressure)

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S13`). No data from other studies is read.

## 1. Study definition

**Question:** When the RTL is fixed and only the clock constraint becomes tighter, how does the compressed size change (register replication, spread logic, longer routes)?

**Hypotheses:**

- H1: The uncompressed size is constant.
- H2: As the constraint becomes tighter, the compressed size grows (positive Spearman between frequency and size).
- H3: Without a clock constraint, the compressed size is close to the easy constraint (20 ns).

**Independent variable:** Clock period: no constraint, 20, 10, 8, 6, 5, 4, 3.3, 2.5 ns.

**Fixed (controlled) variables:** RTL (synthetic mix and real combination), device, default options.

**Measured outputs:** WNS, TNS, LUT/FF, column×CR, size without/with compression.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-28T22:48:05 / 2026-10-28T23:21:15 |
| Points run (successful/total) | 18 / 18 |

## 3. Results

### `real`

| Point | period_ns | mhz | m_tns | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real_none | 0 | 0 |  | 12,504 | 10,021 | 0.0 | 0 | — | 132.944 | 36.8% | 226 | 1,663,240 | -4.93% | 403 |
| real_20ns | 20 | 50.0 | 0.000 | 12,329 | 10,021 | 0.0 | 0 | 5.287 | 0.175 | 39.2% | 236 | 1,749,424 | 0.00% | 522 |
| real_2p5ns | 2.5 | 400.0 | -70228.320 | 13,603 | 10,021 | 0.0 | 0 | -10.296 | 0.793 | 33.8% | 210 | 1,558,444 | -10.92% | 548 |
| real_3p3ns | 3.3 | 303.0 | -55700.586 | 13,513 | 10,021 | 0.0 | 0 | -9.504 | 0.618 | 26.1% | 162 | 1,278,608 | -26.91% | 576 |
| real_6ns | 6 | 166.7 | -24944.354 | 13,236 | 10,021 | 0.0 | 0 | -6.638 | 0.385 | 42.3% | 254 | 1,862,932 | 6.49% | 598 |
| real_4ns | 4 | 250.0 | -47910.902 | 13,448 | 10,021 | 0.0 | 0 | -8.879 | 0.533 | 43.8% | 258 | 1,912,824 | 9.34% | 624 |
| real_5ns | 5 | 200.0 | -32026.695 | 13,294 | 10,021 | 0.0 | 0 | -6.818 | 0.444 | 43.3% | 261 | 1,903,616 | 8.81% | 627 |
| real_10ns | 10 | 100.0 | -131.227 | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | -2.17% | 717 |
| real_8ns | 8 | 125.0 | -7781.222 | 12,861 | 10,021 | 0.0 | 0 | -4.214 | 0.314 | 39.6% | 243 | 1,767,232 | 1.02% | 810 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | -0.177 | 9 |
| Non-zero frames | 1.000 | 9 |
| Placement column×CR | 0.998 | 9 |
| Routing column×CR | 0.997 | 9 |
| Total column×CR | 0.997 | 9 |
| WNS | 0.241 | 8 |
| Power | -0.094 | 9 |

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 49.60% (1,278,608 to 1,912,824 B)
  - Smallest: `real_3p3ns`; largest: `real_4ns`.
  - Smallest with timing met (WNS ≥ 0): `real_20ns` = 1,749,424 B.
- **H2** Spearman(frequency, compressed size) = -0.167 → ❌/⚪
- **H3** no constraint against 20 ns: -4.93%

### `syn`

| Point | period_ns | mhz | m_tns | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| syn_none | 0 | 0 |  | 11,648 | 11,438 | 10.0 | 16 | — | 455.591 | 38.0% | 219 | 1,708,624 | 4.04% | 311 |
| syn_10ns | 10 | 100.0 | 0.000 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | -0.41% | 456 |
| syn_20ns | 20 | 50.0 | 0.000 | 10,328 | 11,438 | 10.0 | 16 | 9.134 | 0.359 | 36.4% | 213 | 1,642,344 | 0.00% | 470 |
| syn_8ns | 8 | 125.0 | 0.000 | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | -6.40% | 502 |
| syn_4ns | 4 | 250.0 | -682.970 | 10,382 | 11,442 | 10.0 | 16 | -3.390 | 1.465 | 26.4% | 153 | 1,277,772 | -22.20% | 676 |
| syn_5ns | 5 | 200.0 | -18.510 | 10,383 | 11,441 | 10.0 | 16 | -2.148 | 1.183 | 34.2% | 192 | 1,550,640 | -5.58% | 677 |
| syn_6ns | 6 | 166.7 | -1.079 | 10,384 | 11,438 | 10.0 | 16 | -1.079 | 1.009 | 37.2% | 219 | 1,665,536 | 1.41% | 691 |
| syn_2p5ns | 2.5 | 400.0 | -7213.727 | 11,886 | 11,473 | 10.0 | 16 | -4.796 | 2.321 | 31.4% | 178 | 1,457,868 | -11.23% | 752 |
| syn_3p3ns | 3.3 | 303.0 | -3015.635 | 10,931 | 11,441 | 10.0 | 16 | -3.688 | 1.769 | 30.9% | 179 | 1,437,172 | -12.49% | 798 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.007 | 9 |
| FF | -0.359 | 9 |
| Non-zero frames | 0.999 | 9 |
| Placement column×CR | 0.995 | 9 |
| Routing column×CR | 0.989 | 9 |
| Total column×CR | 0.989 | 9 |
| WNS | 0.610 | 8 |
| Power | 0.444 | 9 |

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 33.72% (1,277,772 to 1,708,624 B)
  - Smallest: `syn_4ns`; largest: `syn_none`.
  - Smallest with timing met (WNS ≥ 0): `syn_8ns` = 1,537,164 B.
- **H2** Spearman(frequency, compressed size) = -0.714 → ❌/⚪
- **H3** no constraint against 20 ns: 4.04%

## Appendix: errors

No errors were recorded.
