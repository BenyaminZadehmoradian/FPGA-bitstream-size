# S10 — Configuration-aware placement: pblock area, shape, alignment and location

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S10`). No data from other studies is read.

## 1. Study definition

**Question:** If the same design is gathered with a pblock into a compact region aligned with the frame rows, how much smaller does the compressed bitstream (and the configuration time) become, and what does it cost in timing?

**Hypotheses:**

- H1: The uncompressed size is constant at all points.
- H2: A compact, aligned pblock (height = one clock region) reduces the compressed size compared with free placement.
- H3: At equal area, a pblock that crosses a clock-region boundary (not aligned) is larger than an aligned pblock.
- H4: A shorter and wider pblock (0.25 or 0.5 of a CR height) touches more columns and is larger than an aligned pblock with the full height of one CR.
- H5: The compressed size is strongly correlated with the number of (column × clock region) touched by logic and routing (r > 0.9).
- H6: The pblock location (left/middle, CR row) has a small effect at equal area and shape (< 2%).
- H7: Compaction has a timing cost (WNS gets worse) that grows with the fill.

**Independent variable:** pblock: fill (0.5/0.7/0.9), height in CRs (0.25/0.5/1/2/all), vertical offset (0 or 0.5 CR), horizontal location and CR row, CONTAIN_ROUTING; × 3 designs (5% and 12% LUT, and mixed with DSP/BRAM); + a subset on UltraScale+.

**Fixed (controlled) variables:** RTL of each design, device, default directives, 10 ns clock, bitstream options.

**Measured outputs:** Size without/with compression, non-zero frames, touched column×CR (placement and routing), WNS, power, pblock range.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 467ce18 |
| Start / end | 2026-10-28T08:43:15 / 2026-10-28T09:14:27 |
| Points run (successful/total) | 35 / 37 |

## 3. Results

### Design `l05` on `xc7a100tcsg324-1`

| Point | shape | pb_range | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| l05_fill70_full | fill70_full | SLICE_X0Y0:SLICE_X7Y199 | 2,460 | 2,722 | 0.0 | 0 | 1.646 | 0.210 | 6.5% | 47 | 574,652 | -24.13% | 223 |
| l05_fill70_r1 | fill70_r1 | SLICE_X0Y0:SLICE_X25Y49 DSP4 | 2,460 | 2,722 | 0.0 | 0 | 4.136 | 0.207 | 6.9% | 50 | 584,264 | -22.86% | 140 |
| l05_fill90_r1 | fill90_r1 | SLICE_X0Y0:SLICE_X19Y49 DSP4 | 2,460 | 2,722 | 0.0 | 0 | 3.701 | 0.208 | 7.2% | 54 | 601,396 | -20.59% | 222 |
| l05_fill70_r1_mid | fill70_r1_mid | SLICE_X44Y0:SLICE_X69Y49 RAM | 2,461 | 2,722 | 0.0 | 0 | 2.963 | 0.207 | 7.4% | 62 | 606,604 | -19.91% | 218 |
| l05_fill70_r2 | fill70_r2 | SLICE_X0Y0:SLICE_X13Y99 DSP4 | 2,460 | 2,722 | 0.0 | 0 | 3.389 | 0.208 | 7.5% | 55 | 611,880 | -19.21% | 221 |
| l05_fill70_r1_row1 | fill70_r1_row1 | SLICE_X0Y50:SLICE_X37Y99 DSP | 2,459 | 2,722 | 0.0 | 0 | 3.146 | 0.207 | 8.6% | 59 | 648,564 | -14.37% | 219 |
| l05_fill50_r1 | fill50_r1 | SLICE_X0Y0:SLICE_X35Y49 DSP4 | 2,460 | 2,722 | 0.0 | 0 | 4.087 | 0.207 | 8.7% | 58 | 650,904 | -14.06% | 217 |
| l05_fill70_r05 | fill70_r05 | SLICE_X0Y0:SLICE_X49Y24 DSP4 | 2,460 | 2,722 | 0.0 | 0 | 3.845 | 0.206 | 8.9% | 61 | 659,820 | -12.88% | 213 |
| l05_free | free |  | 2,460 | 2,722 | 0.0 | 0 | 3.687 | 0.208 | 11.5% | 77 | 757,376 | 0.00% | 140 |
| l05_fill70_r1_mis | fill70_r1_mis | SLICE_X0Y25:SLICE_X31Y74 DSP | 2,460 | 2,722 | 0.0 | 0 | 2.921 | 0.208 | 12.6% | 82 | 798,396 | 5.42% | 140 |
| l05_fill70_r05_mis | fill70_r05_mis | SLICE_X0Y38:SLICE_X55Y62 DSP | 2,460 | 2,722 | 0.0 | 0 | 3.765 | 0.209 | 19.0% | 119 | 1,031,980 | 36.26% | 221 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | -0.069 | 11 |
| Non-zero frames | 1.000 | 11 |
| Placement column×CR | 0.995 | 11 |
| Routing column×CR | 0.990 | 11 |
| Total column×CR | 0.990 | 11 |
| WNS | 0.205 | 11 |
| Power | 0.284 | 11 |

### Design `l12` on `xc7a100tcsg324-1`

| Point | shape | pb_range | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| l12_fill90_r1 | fill90_r1 | SLICE_X0Y0:SLICE_X47Y49 DSP4 | 5,953 | 6,498 | 0.0 | 0 | 0.668 | 0.366 | 11.4% | 75 | 748,972 | -36.82% | 269 |
| l12_fill70_full | fill70_full | SLICE_X0Y0:SLICE_X15Y199 DSP | 5,952 | 6,498 | 0.0 | 0 | 1.160 | 0.371 | 11.9% | 75 | 766,524 | -35.34% | 406 |
| l12_fill70_r1_contain | fill70_r1_contain | SLICE_X0Y0:SLICE_X61Y49 DSP4 | 5,953 | 6,498 | 0.0 | 0 | 1.990 | 0.367 | 12.7% | 78 | 789,528 | -33.40% | 402 |
| l12_fill70_r1 | fill70_r1 | SLICE_X0Y0:SLICE_X61Y49 DSP4 | 5,954 | 6,498 | 0.0 | 0 | 2.223 | 0.366 | 13.1% | 82 | 805,296 | -32.07% | 268 |
| l12_fill70_r2 | fill70_r2 | SLICE_X0Y0:SLICE_X37Y99 DSP4 | 5,952 | 6,498 | 0.0 | 0 | 2.069 | 0.369 | 15.3% | 98 | 887,336 | -25.15% | 377 |
| l12_fill70_r1_row1 | fill70_r1_row1 | SLICE_X0Y50:SLICE_X73Y99 DSP | 5,951 | 6,498 | 0.0 | 0 | 2.769 | 0.369 | 18.2% | 134 | 1,011,576 | -14.67% | 395 |
| l12_free | free |  | 5,952 | 6,498 | 0.0 | 0 | 3.181 | 0.368 | 23.3% | 147 | 1,185,424 | 0.00% | 263 |
| l12_fill70_r1_mis | fill70_r1_mis | SLICE_X0Y25:SLICE_X67Y74 DSP | 5,952 | 6,498 | 0.0 | 0 | 2.580 | 0.368 | 24.9% | 152 | 1,239,036 | 4.52% | 411 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | -0.522 | 8 |
| Non-zero frames | 0.999 | 8 |
| Placement column×CR | 0.997 | 8 |
| Routing column×CR | 0.982 | 8 |
| Total column×CR | 0.982 | 8 |
| WNS | 0.793 | 8 |
| Power | 0.131 | 8 |

### Design `mix` on `xc7a100tcsg324-1`

| Point | shape | pb_range | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mix_fill90_r1 | fill90_r1 | SLICE_X0Y0:SLICE_X21Y49 DSP4 | 2,614 | 3,017 | 5.0 | 8 | 2.938 | 0.240 | 7.4% | 46 | 598,012 | -39.48% | 304 |
| mix_fill70_r1_row1 | fill70_r1_row1 | SLICE_X0Y50:SLICE_X37Y99 DSP | 2,614 | 3,017 | 5.0 | 8 | 3.134 | 0.242 | 8.4% | 55 | 637,404 | -35.49% | 309 |
| mix_fill70_full | fill70_full | SLICE_X0Y0:SLICE_X13Y199 DSP | 2,613 | 3,017 | 5.0 | 8 | 2.279 | 0.242 | 8.9% | 52 | 652,160 | -34.00% | 310 |
| mix_fill70_r1 | fill70_r1 | SLICE_X0Y0:SLICE_X25Y49 DSP4 | 2,613 | 3,017 | 5.0 | 8 | 3.277 | 0.240 | 8.9% | 58 | 653,860 | -33.83% | 310 |
| mix_fill70_r1_mid | fill70_r1_mid | SLICE_X44Y0:SLICE_X69Y49 RAM | 2,613 | 3,017 | 5.0 | 8 | 2.357 | 0.240 | 9.2% | 64 | 662,724 | -32.93% | 304 |
| mix_fill70_r2 | fill70_r2 | SLICE_X0Y0:SLICE_X13Y99 DSP4 | 2,612 | 3,017 | 5.0 | 8 | 2.674 | 0.242 | 9.3% | 58 | 667,776 | -32.42% | 307 |
| mix_fill50_r1 | fill50_r1 | SLICE_X0Y0:SLICE_X37Y49 DSP4 | 2,613 | 3,017 | 5.0 | 8 | 2.984 | 0.241 | 10.6% | 69 | 714,224 | -27.72% | 302 |
| mix_fill70_r05 | fill70_r05 | SLICE_X0Y0:SLICE_X51Y24 DSP4 | 2,614 | 3,017 | 5.0 | 8 | 3.104 | 0.239 | 11.6% | 69 | 748,804 | -24.22% | 308 |
| mix_fill70_r1_mis | fill70_r1_mis | SLICE_X0Y25:SLICE_X31Y74 DSP | 2,614 | 3,017 | 5.0 | 8 | 2.127 | 0.242 | 15.7% | 88 | 898,888 | -9.03% | 284 |
| mix_free | free |  | 2,615 | 3,017 | 5.0 | 8 | 3.359 | 0.242 | 18.0% | 109 | 988,084 | 0.00% | 332 |
| mix_fill70_r05_mis | fill70_r05_mis | SLICE_X0Y38:SLICE_X59Y62 DSP | 2,615 | 3,017 | 5.0 | 8 | 1.965 | 0.242 | 23.5% | 137 | 1,179,096 | 19.33% | 301 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.715 | 11 |
| Non-zero frames | 1.000 | 11 |
| Placement column×CR | 0.998 | 11 |
| Routing column×CR | 0.993 | 11 |
| Total column×CR | 0.993 | 11 |
| WNS | -0.369 | 11 |
| Power | 0.410 | 11 |

### Design `us_l05` on `xczu3eg-sbva484-1-e`

| Point | shape | pb_range | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| us_l05_fill70_full | fill70_full | SLICE_X0Y0:SLICE_X3Y179 RAMB | 2,784 | 3,042 | 0.0 | 0 | 5.607 | 0.313 | 10.6% | 46 | 1,783,568 | -11.56% | 341 |
| us_l05_fill70_r1 | fill70_r1 | SLICE_X0Y0:SLICE_X11Y59 DSP4 | 2,784 | 3,042 | 0.0 | 0 | 7.498 | 0.310 | 10.9% | 50 | 1,800,040 | -10.74% | 345 |
| us_l05_fill70_r05 | fill70_r05 | SLICE_X0Y0:SLICE_X23Y29 DSP4 | 2,784 | 3,042 | 0.0 | 0 | 7.192 | 0.310 | 12.2% | 48 | 1,846,924 | -8.42% | 346 |
| us_l05_fill70_r1_mis | fill70_r1_mis | SLICE_X0Y30:SLICE_X11Y89 DSP | 2,784 | 3,042 | 0.0 | 0 | 7.442 | 0.310 | 13.3% | 57 | 1,909,744 | -5.30% | 348 |
| us_l05_free | free |  | 2,784 | 3,042 | 0.0 | 0 | 7.178 | 0.313 | 15.4% | 65 | 2,016,644 | 0.00% | 380 |

| Predictor | r with compressed size | n |
|---|---|---|
| Non-zero frames | 0.997 | 5 |
| Placement column×CR | 0.988 | 5 |
| Routing column×CR | 0.964 | 5 |
| Total column×CR | 0.964 | 5 |
| WNS | 0.421 | 5 |
| Power | 0.276 | 5 |

## 4. Hypothesis checks

- **H1** (uncompressed constant, 7-series): ✅ confirmed (3,825,788)
- **H2** (aligned pblock smaller than free): ✅ confirmed — l05: -22.86%; l12: -32.07%; mix: -33.83%; us_l05: -10.74%
- **H3** (misaligned larger than aligned): ✅ confirmed — l05: 36.65%; l12: 53.86%; mix: 37.47%; us_l05: 6.09%
- **H4** (short and wide larger than one full CR): ✅ confirmed — l05/fill70_r05: 12.93%; mix/fill70_r05: 14.52%; us_l05/fill70_r05: 2.60%
- **H6** (location has a small effect (< 2%)): ❌ rejected — l05/fill70_r1_mid: 3.82%; l05/fill70_r1_row1: 11.01%; l12/fill70_r1_row1: 25.62%; mix/fill70_r1_mid: 1.36%; mix/fill70_r1_row1: -2.52%
- **H5** (correlation with column×CR > 0.9): ✅ confirmed — l05: r = 0.990; l12: r = 0.982; mix: r = 0.993; us_l05: r = 0.964
- **H7** (l05): WNS by fill: free → 3.687 ns, 0.5 → 4.087 ns, 0.7 → 4.136 ns, 0.9 → 3.701 ns
- **H7** (l12): WNS by fill: free → 3.181 ns, 0.7 → 2.223 ns, 0.9 → 0.668 ns
- **H7** (mix): WNS by fill: free → 3.359 ns, 0.5 → 2.984 ns, 0.7 → 3.277 ns, 0.9 → 2.938 ns

## 5. Summary

- If H2 to H5 hold, "configuration-aware placement" is a real lever: the same RTL, with one placement constraint, has a smaller compressed bitstream and a shorter configuration time. This is the main pillar of the paper.
- The table above also shows the cost (WNS and power); every claim must report both sides.
- The comparison with UltraScale+ shows whether the effect depends on the frame height (one CR).

## Appendix: errors and failed runs

These points are not included in the analysis above. Full log: `work/<study>/<point>/vivado.log`.

| Point | variant | Status | Message |
|---|---|---|---|
| l05_fill70_r1_contain |  | FAILED | ERROR: [Common 17-39] 'route_design' failed due to earlier errors. |
| mix_fill70_r1_contain |  | FAILED | ERROR: [Common 17-39] 'route_design' failed due to earlier errors. |
