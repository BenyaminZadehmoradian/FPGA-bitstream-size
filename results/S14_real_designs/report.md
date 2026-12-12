# S14 — Real designs: PicoRV32, SHA-256, AES — configuration, replication and combination

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S14`). No data from other studies is read.

## 1. Study definition

**Question:** On real IPs (not a synthetic circuit), how does the compressed size grow with resources? Does replicating one IP (homogeneous) compress better than combining different IPs (heterogeneous) (finding of Iša 2017)?

**Hypotheses:**

- H1: The uncompressed size is constant for all designs.
- H2: With N copies of one IP, the compressed size grows about linearly with N (each copy touches new frames); the cost of each copy can be measured.
- H3: At equal LUT, a homogeneous design (N copies of one IP) and a heterogeneous one (a combination) differ only a little, because MFW only merges completely identical frames.
- H4: The PicoRV32 configuration options (MUL, DIV, BARREL_SHIFTER, COMPRESSED_ISA) change resources and compressed size in proportion to the added LUTs.

**Independent variable:** IP (PicoRV32/SHA-256/AES/combination) × number of copies (1, 2, 4, 8, 16) × PicoRV32 configuration.

**Fixed (controlled) variables:** Device, Vivado, 10 ns clock, default options.

**Measured outputs:** LUT/FF/BRAM/DSP, WNS, non-zero frames, column×CR, size without/with compression.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-28T21:18:10 / 2026-10-28T22:03:29 |
| Points run (successful/total) | 26 / 26 |

## 3. Results

| Point | core | n | cfg | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pico_base | pico | 1 | pico_base | 864 | 610 | 0.0 | 0 | 3.519 | 0.105 | 3.8% | 27 | 469,328 | — | 226 |
| pico_div | pico | 1 | pico_div | 1,282 | 830 | 0.0 | 0 | 2.769 | 0.108 | 6.5% | 47 | 567,848 | — | 225 |
| sha_x01 | sha | 1 | repl | 1,480 | 1,125 | 0.0 | 0 | -2.119 | 0.113 | 7.3% | 51 | 598,596 | — | 365 |
| pico_min | pico | 1 | pico_min | 835 | 470 | 0.0 | 0 | 2.949 | 0.103 | 7.3% | 57 | 604,284 | — | 223 |
| pico_barrel | pico | 1 | pico_barrel | 1,009 | 603 | 0.0 | 0 | 3.579 | 0.104 | 7.7% | 56 | 610,804 | — | 226 |
| pico_fastmul | pico | 1 | pico_fastmul | 1,040 | 667 | 0.0 | 4 | 2.896 | 0.111 | 9.0% | 66 | 662,040 | — | 204 |
| pico_mul | pico | 1 | pico_mul | 1,173 | 885 | 0.0 | 0 | 3.339 | 0.107 | 9.6% | 71 | 676,624 | — | 217 |
| pico_x01 | pico | 1 | repl | 1,173 | 885 | 0.0 | 0 | 3.339 | 0.107 | 9.6% | 71 | 676,624 | — | 221 |
| aes_x01 | aes | 1 | repl | 2,975 | 2,608 | 0.0 | 0 | 0.485 | 0.117 | 9.5% | 72 | 681,080 | — | 331 |
| pico_rvc | pico | 1 | pico_rvc | 1,144 | 645 | 0.0 | 0 | 1.163 | 0.106 | 9.7% | 70 | 685,652 | — | 225 |
| pico_full | pico | 1 | pico_full | 1,802 | 895 | 0.0 | 4 | 0.813 | 0.115 | 10.4% | 71 | 706,148 | — | 262 |
| pico_x02 | pico | 2 | repl | 2,372 | 1,768 | 0.0 | 0 | 2.541 | 0.122 | 12.9% | 85 | 803,684 | — | 252 |
| sha_x02 | sha | 2 | repl | 3,177 | 2,534 | 0.0 | 0 | -1.795 | 0.178 | 14.6% | 105 | 862,096 | — | 346 |
| aes_x02 | aes | 2 | repl | 6,350 | 5,324 | 0.0 | 0 | 0.306 | 0.153 | 17.6% | 120 | 974,588 | — | 451 |
| pico_x04 | pico | 4 | repl | 4,755 | 3,534 | 0.0 | 0 | 2.916 | 0.150 | 19.3% | 119 | 1,034,108 | — | 280 |
| sha_x04 | sha | 4 | repl | 6,598 | 5,274 | 0.0 | 0 | -2.069 | 0.277 | 19.8% | 130 | 1,039,864 | — | 395 |
| pico_x08 | pico | 8 | repl | 9,544 | 7,066 | 0.0 | 0 | 2.319 | 0.183 | 24.4% | 149 | 1,215,140 | — | 329 |
| mix_x01 | mix | 1 | mix | 5,860 | 4,609 | 0.0 | 0 | -1.792 | 0.167 | 25.0% | 163 | 1,245,152 | — | 463 |
| mix_x02 | mix | 2 | mix | 11,855 | 9,621 | 0.0 | 0 | -1.922 | 0.256 | 34.8% | 223 | 1,589,584 | — | 557 |
| aes_x04 | aes | 4 | repl | 12,456 | 10,706 | 0.0 | 0 | -0.050 | 0.217 | 39.5% | 254 | 1,768,996 | — | 661 |
| pico_x16 | pico | 16 | repl | 19,091 | 14,130 | 0.0 | 0 | 2.092 | 0.273 | 47.5% | 277 | 2,060,264 | — | 430 |
| sha_x08 | sha | 8 | repl | 13,873 | 10,752 | 0.0 | 0 | -2.683 | 0.503 | 50.7% | 300 | 2,167,052 | — | 664 |
| mix_x04 | mix | 4 | mix | 23,883 | 19,510 | 0.0 | 0 | -2.405 | 0.460 | 51.0% | 318 | 2,190,772 | — | 783 |
| aes_x08 | aes | 8 | repl | 24,989 | 21,490 | 0.0 | 0 | -0.827 | 0.341 | 53.2% | 312 | 2,252,180 | — | 1,122 |
| sha_x16 | sha | 16 | repl | 27,755 | 21,672 | 0.0 | 0 | -2.714 | 0.927 | 59.3% | 345 | 2,478,120 | — | 1,017 |
| aes_x16 | aes | 16 | repl | 49,548 | 43,002 | 0.0 | 0 | -0.288 | 0.588 | 69.0% | 414 | 2,810,164 | — | 1,520 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.933 | 26 |
| FF | 0.918 | 26 |
| DSP | -0.219 | 26 |
| Non-zero frames | 1.000 | 26 |
| Placement column×CR | 0.999 | 26 |
| Routing column×CR | 0.998 | 26 |
| Total column×CR | 0.998 | 26 |
| WNS | -0.569 | 26 |
| Power | 0.858 | 26 |

## 4. Hypothesis checks

- **H1**: ✅ constant (3,825,788 B)
- **H2** pico: compressed size ≈ 607,594 + 88,769 × N bytes (R² = 0.985) → each copy 86.7 KB; LUT per copy ≈ 1,195
- **H2** sha: compressed size ≈ 630,601 + 128,797 × N bytes (R² = 0.879) → each copy 125.8 KB; LUT per copy ≈ 1,752
- **H2** aes: compressed size ≈ 861,283 + 134,858 × N bytes (R² = 0.871) → each copy 131.7 KB; LUT per copy ≈ 3,105
- **H3** homogeneous line: size ≈ 788,083 + 51.58 × LUT (R² = 0.842). Residual of the combined designs: mix_x01: 14.2%, mix_x02: 13.6%, mix_x04: 8.5%
- **H4** PicoRV32: pico_base: 864 LUT → 469,328 B, pico_div: 1,282 LUT → 567,848 B, pico_min: 835 LUT → 604,284 B, pico_barrel: 1,009 LUT → 610,804 B, pico_fastmul: 1,040 LUT → 662,040 B, pico_mul: 1,173 LUT → 676,624 B, pico_rvc: 1,144 LUT → 685,652 B, pico_full: 1,802 LUT → 706,148 B

## Appendix: errors

No errors were recorded.
