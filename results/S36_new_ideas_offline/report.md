# S36 — new and combined ideas measured on existing data (no new Vivado run)

> `python3 -I experiments/analysis/new_ideas_offline.py <work> <debug.bin>`. Ideas: docs/literature_review.md. Place-only screening (idea 19) is in S31.

## Idea 20 — layered compression (idea 9 + general-purpose compressors)

Size relative to Vivado's compressed (MFW) file of the same design; 103 files (xc7a35t die).

| file → compressor | n | median | mean |
|---|---|---|---|
| c+lz4hc | 103 | -78.9% | -77.7% |
| c+lzma9 | 103 | -85.0% | -84.5% |
| c+zlib9 | 103 | -81.7% | -80.8% |
| c+zstd19 | 103 | -84.1% | -83.3% |
| skip+lz4hc | 103 | -81.4% | -80.7% |
| skip+lzma9 | 103 | -85.2% | -84.9% |
| skip+zlib9 | 103 | -83.2% | -82.7% |
| skip+zstd19 | 103 | -84.5% | -84.1% |
| skip_zero | 103 | -18.6% | -20.7% |
| u+lz4hc | 49 | -81.2% | -81.6% |
| u+lzma9 | 49 | -86.1% | -86.6% |
| u+zlib9 | 49 | -83.5% | -84.1% |
| u+zstd19 | 49 | -85.4% | -86.0% |

Reading: once a general-purpose decompressor can run before the configuration port (Zynq PS, a microcontroller, a self-decompressing loader), the frame-level re-packing adds only 0.2 (LZMA) to 2.5 (LZ4-HC) percentage points; it matters only where the bitstream must stay in the device's own command language (plain SPI/BPI configuration).

## Idea 21 — two-stage boot + re-packing (S20 DFX design, xc7a35t)

Stage 1 = full bitstream with an empty (blank) reconfigurable partition; stage 2 = the partial bitstream of the module. Replay of every re-packed file equals Vivado's file.

| full bitstream | Vivado MFW (B) | re-packed keep_zero (B) | re-packed skip_zero (B) | non-zero frames | replay equal |
|---|---|---|---|---|---|
| cfg_blank.bin | 258884 | 223848 | 76296 | 136 | yes |
| cfg_cnt.bin | 263276 | 228248 | 80948 | 143 | yes |
| cfg_l4.bin | 322928 | 286688 | 143812 | 298 | yes |
| cfg_l12.bin | 339004 | 304348 | 162732 | 348 | yes |

- Stage 1 re-packed (skip_zero): 76296 B = 22.5 % of Vivado's full file with the module (339004 B).
- Stage 2 (Vivado partial of the module): 156168 B; stage 1 + stage 2 = 232464 B.
- The static part of this S20 design is small (a counter and the DFX interface); a real "mission-critical" stage 1 is larger. A study with real static logic is planned (not built yet; S37 is now the SIM_CONFIGE2 study).

## Idea 25 — CONTAIN_ROUTING first, cafe's floorplan as fallback (S28 ablation)

| measure | value |
|---|---|
| pairs | 33 |
| CONTAIN_ROUTING routed and met timing | 8 |
| on those pairs: cafe / CONTAIN_ROUTING saving (mean) | 28.7 % / 38.0 % |
| all pairs: cafe alone / better of the two (mean) | 22.8 % / 25.0 % |
| extra Vivado runs | 1 per pair |

CONTAIN_ROUTING keeps the routing inside the rectangle (the frame-driven routing idea of Bozzoli and Sterpone 2020, done with a standard Vivado property). It failed to route in 22 and to place in 3 of the 33 pairs, so it can only be an extra candidate, never the default.
