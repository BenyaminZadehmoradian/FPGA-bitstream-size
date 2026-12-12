# S16 — I/O, I/O standard, clock resources and unused pins

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S16`). No data from other studies is read.

## 1. Study definition

**Question:** How much do the number and settings of I/O pins, the number of global clocks and MMCMs, and the setting of unused pins affect the compressed size?

**Hypotheses:**

- H1: The uncompressed size is constant.
- H2: Each used I/O pin makes frames of the IOB column non-zero; the compressed size grows with the number of pins.
- H3: The I/O standard and DRIVE/SLEW have a small effect (the same frames with another value).
- H4: Each global clock (BUFG) and MMCM touches frames of the clock and HCLK columns and increases the size.
- H5: UNUSEDPIN (Pulldown/Pullup/Pullnone) changes the compressed size because the setting of all unused pins is written into the IOB frames.

**Independent variable:** IO_W (1 to 96 input pins + the same number of outputs), IOSTANDARD, DRIVE, SLEW, PULLTYPE, IOB packing, NCLK (1 to 16 domains), MMCM, UNUSEDPIN.

**Fixed (controlled) variables:** Logic (10% heterogeneous LUT), device with a large package, 10 ns clock.

**Measured outputs:** Number of ports/IBUF/OBUF/BUFG/MMCM, column×CR, size without/with compression.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-28T22:24:16 / 2026-10-28T22:48:05 |
| Points run (successful/total) | 22 / 22 |

## 3. Results

### io_count

| Point | io_w | m_ports | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| io_w08 | 8 | 17 | 5,361 | 5,488 | 0.0 | 0 | 5.049 | 0.363 | 14.1% | 86 | 843,900 | 0.00% | 343 |
| io_w01 | 1 | 3 | 5,012 | 5,474 | 0.0 | 0 | 3.114 | 0.334 | 21.0% | 134 | 1,103,412 | 30.75% | 351 |
| io_w32 | 32 | 65 | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.432 | 20.9% | 137 | 1,110,408 | 31.58% | 446 |
| io_w64 | 64 | 129 | 5,379 | 5,600 | 0.0 | 0 | 3.071 | 0.528 | 23.7% | 156 | 1,208,648 | 43.22% | 318 |
| io_w96 | 96 | 193 | 5,376 | 5,664 | 0.0 | 0 | 2.419 | 0.602 | 23.3% | 172 | 1,223,280 | 44.96% | 357 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.020 | 5 |
| FF | 0.723 | 5 |
| Non-zero frames | 0.997 | 5 |
| Placement column×CR | 0.968 | 5 |
| Routing column×CR | 0.985 | 5 |
| Total column×CR | 0.985 | 5 |
| WNS | -0.681 | 5 |
| Power | 0.715 | 5 |

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 44.96% (843,900 to 1,223,280 B)
  - Smallest: `io_w08`; largest: `io_w96`.

### iostandard

| Point | iostd | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| iostd_LVCMOS33_iob | LVCMOS33_iob | 5,358 | 5,472 | 0.0 | 0 | 2.264 | 0.375 | 16.9% | 107 | 949,836 | 0.00% | 298 |
| iostd_LVCMOS18 | LVCMOS18 | 5,354 | 5,536 | 0.0 | 0 | 2.765 | 0.363 | 21.2% | 131 | 1,106,732 | 16.52% | 325 |
| iostd_LVCMOS33 | LVCMOS33 | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.432 | 20.9% | 137 | 1,110,408 | 16.91% | 363 |
| iostd_LVCMOS25 | LVCMOS25 | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.390 | 20.9% | 137 | 1,110,408 | 16.91% | 294 |
| iostd_LVCMOS15 | LVCMOS15 | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.354 | 20.9% | 137 | 1,110,408 | 16.91% | 324 |
| iostd_LVCMOS12 | LVCMOS12 | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.325 | 20.9% | 137 | 1,110,408 | 16.91% | 310 |
| iostd_LVCMOS33_d4 | LVCMOS33_d4 | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.428 | 20.9% | 137 | 1,110,408 | 16.91% | 315 |
| iostd_LVCMOS33_d16 | LVCMOS33_d16 | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.431 | 20.9% | 137 | 1,110,408 | 16.91% | 295 |
| iostd_LVCMOS33_fast | LVCMOS33_fast | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.432 | 20.9% | 137 | 1,110,408 | 16.91% | 288 |
| iostd_LVCMOS33_pullup | LVCMOS33_pullup | 5,363 | 5,536 | 0.0 | 0 | 5.440 | 0.432 | 20.9% | 137 | 1,110,408 | 16.91% | 312 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.429 | 10 |
| FF | 1.000 | 10 |
| Non-zero frames | 0.995 | 10 |
| Placement column×CR | 1.000 | 10 |
| Routing column×CR | 0.984 | 10 |
| Total column×CR | 0.984 | 10 |
| WNS | 0.750 | 10 |
| Power | 0.193 | 10 |

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 16.91% (949,836 to 1,110,408 B)
  - Smallest: `iostd_LVCMOS33_iob`; largest: `iostd_LVCMOS33`.

### clocks

| Point | nclk | mmcm | m_bufg | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nclk_01 | 1 | 0 | 1 | 5,012 | 5,474 | 0.0 | 0 | 1.074 | 0.325 | 20.9% | 132 | 1,098,636 | 0.00% | 302 |
| nclk_08 | 8 | 0 | 8 | 5,371 | 5,498 | 0.0 | 0 | 2.869 | 0.317 | 21.2% | 138 | 1,106,136 | 0.68% | 255 |
| mmcm_nclk05 | 5 | 1 | 6 | 5,400 | 5,474 | 0.0 | 0 | -3.326 | 0.418 | 23.0% | 142 | 1,168,756 | 6.38% | 409 |
| nclk_04 | 4 | 0 | 4 | 5,363 | 5,485 | 0.0 | 0 | 1.271 | 0.320 | 23.0% | 146 | 1,172,120 | 6.69% | 281 |
| nclk_02 | 2 | 0 | 2 | 5,356 | 5,478 | 0.0 | 0 | 2.588 | 0.326 | 23.5% | 147 | 1,189,508 | 8.27% | 310 |
| mmcm_nclk02 | 2 | 1 | 3 | 5,349 | 5,474 | 0.0 | 0 | 1.144 | 0.450 | 26.5% | 175 | 1,308,480 | 19.10% | 260 |
| nclk_16 | 16 | 0 | 15 | 5,383 | 5,523 | 0.0 | 0 | 2.269 | 0.323 | 31.7% | 198 | 1,485,596 | 35.22% | 259 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.390 | 7 |
| FF | 0.652 | 7 |
| Non-zero frames | 0.999 | 7 |
| Placement column×CR | 0.993 | 7 |
| Routing column×CR | 0.991 | 7 |
| Total column×CR | 0.991 | 7 |
| WNS | 0.169 | 7 |
| Power | 0.159 | 7 |

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 35.22% (1,098,636 to 1,485,596 B)
  - Smallest: `nclk_01`; largest: `nclk_16`.
  - Smallest with timing met (WNS ≥ 0): `nclk_01` = 1,098,636 B.

- **H2**: compressed size ≈ 986,680 + 1,384 × (number of pins) bytes (R² = 0.522)
- **H4**: compressed size ≈ 1,074,467 + 21,925 × (number of clocks) bytes (R² = 0.708)

**H5 – UNUSEDPIN (same routed design):**

| variant | Properties | Size (B) | md5 |
|---|---|---|---|
| u | {"BITSTREAM.GENERAL.COMPRESS": "FALSE"} | 3,825,788 | 2c37d2fe |
| c | {"BITSTREAM.GENERAL.COMPRESS": "TRUE"} | 1,110,408 | 7c4c4793 |
| c_unused_pullup | {"BITSTREAM.GENERAL.COMPRESS": "TRUE", "BITSTREAM.CONFIG.UNUSEDPIN": " | 1,113,960 | 742ddf7f |
| c_unused_pullnone | {"BITSTREAM.GENERAL.COMPRESS": "TRUE", "BITSTREAM.CONFIG.UNUSEDPIN": " | 1,113,960 | e2228e4b |
| u_unused_pullnone | {"BITSTREAM.GENERAL.COMPRESS": "FALSE", "BITSTREAM.CONFIG.UNUSEDPIN":  | 3,825,788 | dcc311d2 |

## Appendix: errors

No errors were recorded.
