# S20 — Partial bitstream: pblock height and alignment, compression and RESET_AFTER_RECONFIG

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S20`). No data from other studies is read.

## 1. Study definition

**Question:** How does the partial size (and the reconfiguration time) depend on the alignment of the region with the frame rows? And with compression, does the RM content start to matter?

**Hypotheses:**

- H1: Without compression, all RMs of one pblock have partials of the same size (repeat of S07).
- H2: A pblock with half a CR height, if inside one CR, has the same number of frames and the same partial size as a pblock with the full height (a frame covers the full height of a CR).
- H3: A pblock that crosses a CR boundary about doubles the number of partial frames.
- H4: With compression, the partial size depends on the RM content (larger RM → larger partial); blank is the smallest.
- H5: RESET_AFTER_RECONFIG changes the partial size (GSR/GRESTORE in the partial).

**Independent variable:** pblock shape (height 1 or 0.5 CR, offset 0, 0.25, 0.5, 0.75 CR) × compression × RESET_AFTER_RECONFIG.

**Fixed (controlled) variables:** Device, static design, pblock width (50% of the CR columns), RMs (counter, 4 and 12 lanes, blank).

**Measured outputs:** Size and frames of partial and full for each RM, md5.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-29T01:24:48 / 2026-10-29T01:38:24 |
| Points run (successful/total) | 11 / 11 |

## 3. Results (partial)

| Point | pblock range | RM | Size (B) | Frames | md5 |
|---|---|---|---|---|---|
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | blank | 49,080 | 43 | 5268e688 |
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | cnt | 53,040 | 54 | 8e6aff59 |
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | l12 | 159,056 | 336 | 02262609 |
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | l4 | 148,512 | 306 | febf8981 |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | blank | 325,168 | 804 | 612a5def |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | cnt | 325,168 | 804 | fdea96ed |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | l12 | 325,168 | 804 | c9be7470 |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | l4 | 325,168 | 804 | e3944147 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | blank | 53,568 | 55 | ae764e76 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | cnt | 56,272 | 62 | 031f3303 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | l12 | 162,060 | 344 | 6d6ed852 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | l4 | 156,236 | 325 | 8b62ea49 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | blank | 325,168 | 804 | d0bb3a21 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | cnt | 325,168 | 804 | 7b0d61b1 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | l12 | 325,168 | 804 | 87d64285 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | l4 | 325,168 | 804 | ecf143eb |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | blank | 62,184 | 57 | 4237f06b |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | cnt | 65,264 | 65 | 6050f8d3 |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | l12 | 233,092 | 510 | e9a9fbb0 |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | l4 | 190,240 | 394 | bc39ff1b |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | blank | 435,928 | 1,078 | 529f68c9 |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | cnt | 435,928 | 1,078 | 80c73f39 |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | l12 | 435,928 | 1,078 | 06eb03c1 |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | l4 | 435,928 | 1,078 | 44614699 |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | blank | 49,080 | 43 | 8455f73e |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | cnt | 53,040 | 54 | a3276ddd |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | l12 | 156,168 | 328 | 1fb013d6 |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | l4 | 135,724 | 273 | 0ba235ea |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | blank | 325,168 | 804 | 14d698c2 |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | cnt | 325,168 | 804 | fb17e5fb |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | l12 | 325,168 | 804 | 6c5a50bb |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | l4 | 325,168 | 804 | e89cd59f |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | blank | 378,596 | 936 | f9398642 |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | cnt | 378,596 | 936 | 5b660d92 |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | l12 | 378,596 | 936 | 4316f89f |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | l4 | 378,596 | 936 | e79b1ed6 |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | blank | 61,608 | 55 | 43e75261 |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | cnt | 65,824 | 67 | 2b0ce66d |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | l12 | 229,576 | 501 | 7057a653 |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | l4 | 148,792 | 288 | cc5cffb4 |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | blank | 435,928 | 1,078 | 57f6fbdc |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | cnt | 435,928 | 1,078 | 6cd7e280 |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | l12 | 435,928 | 1,078 | cd06267c |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | l4 | 435,928 | 1,078 | 31235ca2 |

## 4. Hypothesis checks

- **H1**: ✅ confirmed
- **H2**: full height 325,168 B, half (bottom) 325,168 B, half (middle) 325,168 B → ✅ confirmed
- **H3**: crossing a CR boundary: full height 435,928 (1.34×), half 435,928 (1.34×)
- **H4** r050_o00_c: blank=49,080, cnt=53,040, l4=148,512, l12=159,056
- **H4** r050_o25_c: blank=53,568, cnt=56,272, l4=156,236, l12=162,060
- **H4** r050_o75_c: blank=62,184, cnt=65,264, l4=190,240, l12=233,092
- **H4** r100_o00_c: blank=49,080, cnt=53,040, l4=135,724, l12=156,168
- **H4** r100_o50_c: blank=61,608, cnt=65,824, l4=148,792, l12=229,576
- **H5**: RESET_AFTER_RECONFIG 378,596 B against 325,168 B (16.43%)

## 5. Summary

- If H2 and H3 hold, the design rule is simple: align the reconfigurable region with the clock-region rows; a height of less than one CR saves nothing, and crossing a boundary doubles the cost.

## Appendix: errors

No errors were recorded.
