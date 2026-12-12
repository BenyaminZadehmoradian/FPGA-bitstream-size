# S01 — One fixed FPGA, different RTLs

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S01`). No data from other studies is read.

## 1. Study definition

**Question:** If the device stays fixed and only the RTL changes, how much does the bitstream size (without and with compression) change?

**Hypotheses:**

- H1: The full bitstream size **without compression** is byte-for-byte identical for all designs and equal to the UG470 number.
- H2: The bitstream content (md5) is different for each design, i.e. a fixed size does not mean fixed content.
- H3: The bitstream size **with compression** (`BITSTREAM.GENERAL.COMPRESS`) changes between designs and grows with resource usage.

**Independent variable:** Design (8 circuits: empty, counter, three logic levels, DSP, BRAM, mixed), all from one parametric RTL file `experiments/rtl/top.v`.

**Fixed (controlled) variables:** Device (xc7a35t or the first installed substitute), Vivado version, default directives, bitstream options; each design in a separate Vivado process.

**Measured outputs:** `.bin` size without/with compression, md5, number of zero and unique frames, gzip/xz ratio, LUT/FF/BRAM/DSP usage.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 1979756 |
| Start / end | 2026-10-27T13:50:55 / 2026-10-27T14:31:19 |
| Points run (successful/total) | 8 / 8 |

## 3. Results

Device: `xc7a35tcpg236-1`

| Design | LUT | FF | BRAM | DSP | Uncompressed (B) | md5 | Compressed (B) | Ratio | Non-zero frames | Unique frames | gzip | xz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D0_empty | 0.0% | 2 | 0.0 | 0 | 2,192,012 | c2609cff | 205,668 | 9.4% | 0.6% | 0.5% | 0.1% | 0.0% |
| D1_counter | 0.0% | 34 | 0.0 | 0 | 2,192,012 | f676d1ea | 212,116 | 9.7% | 0.8% | 0.8% | 0.1% | 0.0% |
| D2_logic25 | 22.1% | 4,418 | 0.0 | 0 | 2,192,012 | 31dee7e7 | 556,000 | 25.4% | 17.5% | 17.3% | 5.0% | 4.2% |
| D3_logic50 | 44.5% | 8,898 | 0.0 | 0 | 2,192,012 | edbd5ac6 | 1,200,060 | 54.7% | 48.2% | 47.3% | 10.2% | 8.6% |
| D4_logic75 | 64.6% | 12,802 | 0.0 | 0 | 2,192,012 | de77ee51 | 1,381,216 | 63.0% | 56.8% | 55.8% | 14.1% | 11.9% |
| D5_dsp | 8.0% | 2,434 | 0.0 | 76 | 2,192,012 | 84cc8247 | 592,748 | 27.0% | 18.3% | 17.2% | 3.1% | 2.5% |
| D6_bram_random | 0.2% | 112 | 32.0 | 0 | 2,192,012 | 384d6ba1 | 669,064 | 30.5% | 22.6% | 21.8% | 7.7% | 6.9% |
| D7_mixed | 35.0% | 7,472 | 32.0 | 36 | 2,192,012 | 2882ec09 | 1,030,268 | 47.0% | 41.3% | 40.4% | 13.8% | 12.0% |

- "Ratio" = compressed size ÷ uncompressed size of the same design.
- "Non-zero/unique frames" and gzip/xz are computed on the FDRI data of the uncompressed bitstream (`tools/bitstream_frames.py`).

## 4. Hypothesis checks

**H1 – constant uncompressed size:** ✅ confirmed

- Distinct sizes observed: 2,192,012 bytes
- Documented number (amd_7series_bitstream.csv): 17,536,096 bits = 2,192,012 bytes → match ✅

**H2 – content differs:** ✅ confirmed (8 distinct md5 out of 8 designs)

**H3 – compressed size changes:** ✅ confirmed

- Smallest: `D0_empty` with 205,668 bytes; largest: `D4_logic75` with 1,381,216 bytes; largest to smallest ratio: **6.72×**
- Correlation of compressed size with LUT percentage: r = 0.92
- Correlation of compressed size with the share of non-zero frames: r = 1.00

## 5. Consequence for configuration time (transfer part only, theory)

Transfer time = bits ÷ (width × frequency). The fixed part (`TPL` ≤ 5 ms and `TPOR` up to 50 ms in 7-series, DS181) is not in this table and is the same for all designs.

| Design | QSPI x4 @50MHz uncompressed (ms) | QSPI x4 compressed (ms) | SelectMAP x32 @100MHz (ms) | SelectMAP compressed (ms) |
|---|---|---|---|---|
| D0_empty | 87.7 | 8.2 | 5.48 | 0.51 |
| D1_counter | 87.7 | 8.5 | 5.48 | 0.53 |
| D2_logic25 | 87.7 | 22.2 | 5.48 | 1.39 |
| D3_logic50 | 87.7 | 48.0 | 5.48 | 3.00 |
| D4_logic75 | 87.7 | 55.2 | 5.48 | 3.45 |
| D5_dsp | 87.7 | 23.7 | 5.48 | 1.48 |
| D6_bram_random | 87.7 | 26.8 | 5.48 | 1.67 |
| D7_mixed | 87.7 | 41.2 | 5.48 | 2.58 |

## 6. Summary

- The full bitstream size without compression on one device is **independent of the RTL**.
- With compression, the RTL affects the size and therefore the transfer time (up to 6.72 times in this set).
- To judge whether these differences are larger than "implementation noise", see the result of S06 (both are side by side in `results/SUMMARY.md`).

## Appendix: errors

No errors were recorded.
