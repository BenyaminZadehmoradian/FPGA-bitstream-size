# S27 — Compressors from the literature on the real bitstreams of this project (no Vivado)

> `python3 experiments/run.py compressors`. Input: `v_u.bin` (full uncompressed bitstream) of 400 runs from studies S01, S02, S03, S04, S06, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S21, S22, S23, S24, S25, S26. Ratio = size ÷ raw frame data (FDRI).

## 1. Compression ratio

| Method | n | Min | Median | Mean | Max |
|---|---|---|---|---|---|
| zero_frame_removal | 400 | 0.6% | 28.4% | 28.7% | 68.9% |
| frame_dedup | 400 | 0.5% | 28.0% | 28.8% | 70.0% |
| word_rle | 400 | 0.1% | 21.2% | 23.8% | 95.8% |
| zlib9 | 400 | 0.1% | 6.2% | 6.8% | 25.9% |
| lzma9 | 400 | 0.0% | 5.3% | 5.8% | 21.7% |
| bz2_9 | 400 | 0.0% | 5.6% | 6.3% | 23.8% |
| zfr_then_zlib | 400 | 0.0% | 6.1% | 6.7% | 25.9% |
| mfw_actual | 400 | 9.3% | 35.4% | 36.6% | 73.4% |

## 2. Each method relative to Xilinx's own compression (MFW)

| Method | Size relative to MFW (mean) | Share of runs where it is smaller than MFW |
|---|---|---|
| zero_frame_removal | -25.1% | 100% |
| frame_dedup | -24.9% | 100% |
| word_rle | -39.2% | 97% |
| zlib9 | -82.3% | 100% |
| lzma9 | -85.0% | 100% |
| bz2_9 | -83.7% | 100% |
| zfr_then_zlib | -82.6% | 100% |

## 3. Correlation with the physical footprint (column×CR)

| Method | r with column×CR |
|---|---|
| zero_frame_removal | 0.895 |
| frame_dedup | 0.903 |
| word_rle | 0.867 |
| zlib9 | 0.898 |
| lzma9 | 0.902 |
| bz2_9 | 0.895 |
| zfr_then_zlib | 0.896 |
| mfw_actual | 0.797 |

If all methods correlate strongly with the footprint, configuration-aware floorplanning is useful independently of the compressor.

## 4. Interpretation

- MFW only removes frames that are completely zero or completely repeated; LZ/BWT also see the entropy inside a frame, but need a hardware decompressor (on ICAP/PCAP) (Koch 2009, Qin 2011, Iša 2017).
- The gap between `zero_frame_removal` and `mfw_actual` shows the share of repeated frames (dedup).
