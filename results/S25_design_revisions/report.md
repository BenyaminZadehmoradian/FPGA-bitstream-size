# S25 — Two versions of one design: how many frames change? (cost of difference-based reconfiguration)

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S25`). No data from other studies is read.

## 1. Study definition

**Question:** When a design changes a little (one more lane, one multiplier, or another seed), in how many frames does the new bitstream differ from the old one? What effect do free placement, an aligned pblock and incremental implementation (`read_checkpoint -incremental`) have on this number? This number is the size of a difference-based partial.

**Hypotheses:**

- H1: With free placement and a fresh implementation, even a small change alters a large part of the used frames (the placement of the whole design moves).
- H2: Incremental implementation greatly reduces the number of differing frames.
- H3: An aligned pblock confines the differing frames to the pblock region (fewer than the free case).
- H4: The smallest difference is with pblock + incremental.

**Independent variable:** Type of change (one added lane, one added multiplier, another seed) × placement (free, pblock) × implementation (fresh, incremental) × design (5% and 12% LUT).

**Fixed (controlled) variables:** Device xc7a100t, 10 ns clock, default options.

**Measured outputs:** Frames that differ between the two uncompressed bitstreams, number of runs, estimated size of the difference partial, compressed size of both versions.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-42-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | b22bf84 |
| Start / end | 2026-10-31T15:09:21 / 2026-10-31T15:52:34 |
| Points run (successful/total) | 24 / 24 |

## 3. Results

| Design | Change | Placement | Implementation | Differing frames | Share of all | Share of the non-zero frames of version 1 | Runs | Difference partial (B, estimate) | Compressed version 1 | Compressed version 2 |
|---|---|---|---|---|---|---|---|---|---|---|
| l05 | add_lane | free | fresh | 1,603 | 16.94% | 114.0% | 92 | 650,676 | 878,368 | 698,036 |
| l05 | add_lane | free | incr | 1,254 | 13.25% | 89.2% | 90 | 509,616 | 878,368 | 890,492 |
| l05 | add_lane | pb | fresh | 870 | 9.19% | 102.0% | 51 | 353,232 | 665,160 | 572,056 |
| l05 | add_lane | pb | incr | 786 | 8.31% | 92.1% | 71 | 319,936 | 665,160 | 694,656 |
| l05 | add_mult | free | fresh | 2,541 | 26.85% | 180.7% | 98 | 1,029,820 | 878,368 | 1,057,460 |
| l05 | add_mult | free | incr | 332 | 3.51% | 23.6% | 102 | 137,512 | 878,368 | 910,360 |
| l05 | add_mult | pb | fresh | 875 | 9.25% | 102.6% | 53 | 355,316 | 665,160 | 573,924 |
| l05 | add_mult | pb | incr | 179 | 1.89% | 21.0% | 34 | 73,524 | 665,160 | 669,556 |
| l05 | new_seed | free | fresh | 2,537 | 26.81% | 180.4% | 109 | 1,028,556 | 878,368 | 1,066,288 |
| l05 | new_seed | free | incr | 2,537 | 26.81% | 180.4% | 109 | 1,028,556 | 878,368 | 1,066,288 |
| l05 | new_seed | pb | fresh | 883 | 9.33% | 103.5% | 54 | 358,580 | 665,160 | 576,516 |
| l05 | new_seed | pb | incr | 883 | 9.33% | 103.5% | 54 | 358,580 | 665,160 | 576,516 |
| l12 | add_lane | free | fresh | 3,016 | 31.87% | 109.4% | 127 | 1,222,648 | 1,409,888 | 1,043,416 |
| l12 | add_lane | free | incr | 2,381 | 25.16% | 86.3% | 229 | 969,372 | 1,409,888 | 1,443,984 |
| l12 | add_lane | pb | fresh | 1,491 | 15.75% | 110.1% | 95 | 605,524 | 852,824 | 863,268 |
| l12 | add_lane | pb | incr | 1,221 | 12.90% | 90.2% | 73 | 495,740 | 852,824 | 870,668 |
| l12 | add_mult | free | fresh | 3,550 | 37.51% | 128.7% | 112 | 1,437,904 | 1,409,888 | 1,316,320 |
| l12 | add_mult | free | incr | 487 | 5.15% | 17.7% | 179 | 202,596 | 1,409,888 | 1,436,696 |
| l12 | add_mult | pb | fresh | 1,490 | 15.74% | 110.0% | 90 | 604,960 | 852,824 | 856,632 |
| l12 | add_mult | pb | incr | 448 | 4.73% | 33.1% | 127 | 185,176 | 852,824 | 857,224 |
| l12 | new_seed | free | fresh | 2,928 | 30.94% | 106.2% | 122 | 1,186,936 | 1,409,888 | 1,066,368 |
| l12 | new_seed | free | incr | 2,928 | 30.94% | 106.2% | 122 | 1,186,936 | 1,409,888 | 1,066,368 |
| l12 | new_seed | pb | fresh | 1,574 | 16.63% | 116.2% | 99 | 639,184 | 852,824 | 893,760 |
| l12 | new_seed | pb | incr | 1,574 | 16.63% | 116.2% | 99 | 639,184 | 852,824 | 893,760 |

## 4. Hypothesis checks

- l05 / add_lane: free-fresh 1,603, free-incremental 1,254, pblock-fresh 870, pblock-incremental 786 frames
- l05 / add_mult: free-fresh 2,541, free-incremental 332, pblock-fresh 875, pblock-incremental 179 frames
- l05 / new_seed: free-fresh 2,537, free-incremental 2,537, pblock-fresh 883, pblock-incremental 883 frames
- l12 / add_lane: free-fresh 3,016, free-incremental 2,381, pblock-fresh 1,491, pblock-incremental 1,221 frames
- l12 / add_mult: free-fresh 3,550, free-incremental 487, pblock-fresh 1,490, pblock-incremental 448 frames
- l12 / new_seed: free-fresh 2,928, free-incremental 2,928, pblock-fresh 1,574, pblock-incremental 1,574 frames

- H2: incremental column against fresh; H3: pblock against free; H4: minimum in pblock-incremental.

## Appendix: errors

No errors were recorded.
