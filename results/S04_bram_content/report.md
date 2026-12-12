# S04 — Effect of the initial BRAM content

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S04`). No data from other studies is read.

## 1. Study definition

**Question:** What effect does the BRAM initialization content (zero, constant, counter, sparse, random) have on the bitstream size without and with compression? What share of the bitstream is BRAM?

**Hypotheses:**

- H1: The uncompressed size is independent of the number and content of BRAMs (BRAM content frames are always written).
- H2: With compression, a BRAM with zero content costs almost nothing and a random BRAM costs the most (Duhem 2012; Koch 2007).
- H3: The cost of each random BRAM36 in the compressed bitstream is about the data written into it (1024 × 32 bits = 4,096 bytes; the parity bits stay zero).

**Independent variable:** BRAM content mode (zero / const / counter / sparse / random) and number of BRAMs (0, 32%, 64%).

**Fixed (controlled) variables:** Device (xc7a35t or substitute), fixed logic (10 lanes), Vivado, options.

**Measured outputs:** Size without/with compression, non-zero frames, gzip, number of BRAMs used.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 71b4377 |
| Start / end | 2026-10-27T16:11:24 / 2026-10-27T16:14:51 |
| Points run (successful/total) | 8 / 8 |

## 3. Results

| Point | Content | BRAM (parameter) | BRAM (Vivado) | Uncompressed (B) | Compressed (B) | Ratio | Δ vs no BRAM (B) | Δ per BRAM (B) | Non-zero frames | gzip |
|---|---|---|---|---|---|---|---|---|---|---|
| nobram | none | 0 | 0.0 | 2,192,012 | 327,232 | 14.9% | 0 | — | 6.3% | 0.9% |
| b16_zero | zero | 16 | 16.0 | 2,192,012 | 473,288 | 21.6% | 146,056 | 9,128 | 12.7% | 1.2% |
| b16_random | random | 16 | 16.0 | 2,192,012 | 605,728 | 27.6% | 278,496 | 17,406 | 19.8% | 4.8% |
| b32_zero | zero | 32 | 32.0 | 2,192,012 | 584,752 | 26.7% | 257,520 | 8,048 | 17.2% | 1.4% |
| b32_const | const | 32 | 32.0 | 2,192,012 | 586,736 | 26.8% | 259,504 | 8,110 | 31.3% | 1.5% |
| b32_counter | counter | 32 | 32.0 | 2,192,012 | 593,184 | 27.1% | 265,952 | 8,311 | 23.9% | 1.5% |
| b32_sparse | sparse | 32 | 32.0 | 2,192,012 | 849,604 | 38.8% | 522,372 | 16,324 | 31.3% | 2.2% |
| b32_random | random | 32 | 32.0 | 2,192,012 | 849,604 | 38.8% | 522,372 | 16,324 | 31.3% | 8.5% |

## 4. Hypothesis checks

**H1 – uncompressed independent of BRAM:** ✅ confirmed

**H2 – zero cheap, random expensive:** ❌ rejected (Δ zero = 146,056 B, Δ random = 278,496 B)

**H3 – cost of each random BRAM36 ≈ its capacity:** ❌ rejected (17,406 B per BRAM; data written per bank = 4,096 B)

- Share of random BRAM content in the whole uncompressed bitstream: 278,496 of 2,192,012 B = 12.7% (comparison: Spartan-6 UG380 16 to 22%, Koch 14%).

## 5. Analysis: cost of "use" against cost of "content"

The compressed-size difference has two parts: (1) **use** of BRAM (interconnect frames of the BRAM column and routing to them) = zero BRAM − no BRAM; (2) **content** = random BRAM − zero BRAM with the same count.

| BRAM | Use cost (B) | Per BRAM | Content cost (B) | Per BRAM | Frame equivalent (404 B) |
|---|---|---|---|---|---|
| 16 | 146,056 | 9,128 | 132,440 | 8,278 | 328 |
| 32 | 257,520 | 8,048 | 264,852 | 8,277 | 656 |

- If the content cost per BRAM **drops** when the number of BRAMs doubles, the cost is tied to the **frames of the BRAM column**, not to the BRAM itself: each BRAM content frame is shared by several blocks, and with the first non-zero bit the whole frame (404 bytes) has to be written.
- If the `sparse` and `random` modes have the same compressed size, MFW only sees "the whole frame is zero or repeated" and the entropy inside a frame does not matter to it (gzip shows the difference).

## 6. Summary

- This study separates how much of the change in compressed size comes only from the memory **data**, not from the logic.

## Appendix: errors

No errors were recorded.
