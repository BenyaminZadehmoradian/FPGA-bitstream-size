# S02 — One fixed RTL on different devices (scaling with resources)

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S02`). No data from other studies is read.

## 1. Study definition

**Question:** If one fixed design is implemented on different FPGAs, how does the bitstream size relate to the device resources? Does half the resources mean half the size?

**Hypotheses:**

- H1: The uncompressed size of each device is exactly the documented number (UG470 / UG570 / UG1085) and does not depend on the design.
- H2: Parts that share a die (such as 7A15T/35T/50T) have the **same** size despite different resources.
- H3: The size is **not proportional** to the resources (LUT): the size ratio of two devices is not equal to their LUT ratio.
- H4: The package does not change the size.
- H5: The **compressed** size of this small design grows with the device (unlike empty-frame removal), because the MFW overhead grows with the number of frames of the die (Sellers + UG071).

**Independent variable:** Device (all installed parts from the list below; two packages for xc7a35t).

**Fixed (controlled) variables:** RTL and parameters (20 heterogeneous lanes + counter; fits even the smallest device), Vivado version, directives, bitstream options.

**Measured outputs:** `.bin` size without/with compression, number of frames, device resources from Vivado (`LUT_ELEMENTS`, `BLOCK_RAMS`, `DSP`).

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | f1f8e97 |
| Start / end | 2026-10-27T17:34:32 / 2026-10-27T17:34:49 |
| Points run (successful/total) | 40 / 40 |

## 3. Results

| Device | Package | LUT | BRAM36 | DSP | Uncompressed (B) | Frames | Matches doc | Compressed (B) | Ratio | Bits per LUT |
|---|---|---|---|---|---|---|---|---|---|---|
| xc7s6 | cpga196 | 3,750 | 5.0 | 10 | 538,844 | 1,328 | ✅ | 306,004 | 56.8% | 1,150 |
| xc7s15 | cpga196 | 8,000 | 10.0 | 20 | 538,844 | 1,328 | ✅ | 306,004 | 56.8% | 539 |
| xc7a12t | cpg238 | 8,000 | 20.0 | 40 | 1,241,804 | 3,068 | ✅ | 387,288 | 31.2% | 1,242 |
| xc7s25 | csga225 | 14,600 | 45.0 | 80 | 1,241,804 | 3,068 | ✅ | 387,288 | 31.2% | 680 |
| xc7a25t | cpg238 | 14,600 | 45.0 | 80 | 1,241,804 | 3,068 | ✅ | 387,288 | 31.2% | 680 |
| xc7z007s | clg225 | 14,400 | 50.0 | 66 | 2,083,740 | 5,152 | ✅ | 392,576 | 18.8% | 1,158 |
| xc7z010 | clg225 | 17,600 | 60.0 | 80 | 2,083,740 | 5,152 | ✅ | 392,576 | 18.8% | 947 |
| xc7a15t | cpg236 | 10,400 | 25.0 | 45 | 2,192,012 | 5,420 | ✅ | 330,056 | 15.1% | 1,686 |
| xc7a35t | cpg236 | 20,800 | 50.0 | 90 | 2,192,012 | 5,420 | ✅ | 330,056 | 15.1% | 843 |
| xc7a35t_pkg2 | csg324 | 20,800 | 50.0 | 90 | 2,192,012 | 5,420 | ✅ | 330,056 | 15.1% | 843 |
| xc7s50 | csga324 | 32,600 | 75.0 | 120 | 2,192,012 | 5,420 | ✅ | 330,056 | 15.1% | 538 |
| xc7a50t | cpg236 | 32,600 | 75.0 | 120 | 2,192,012 | 5,420 | ✅ | 330,056 | 15.1% | 538 |
| xczu1eg | sbva484 | 37,440 | 108.0 | 216 | 2,970,620 | 7,980 | ❌ 2,968,560 | 1,335,444 | 45.0% | 635 |
| xc7k70t | fbg484 | 41,000 | 135.0 | 240 | 3,011,324 | 7,448 | ✅ | 446,748 | 14.8% | 588 |
| xc7z012s | clg485 | 34,400 | 72.0 | 120 | 3,510,668 | 8,684 | — | 497,904 | 14.2% | 816 |
| xc7z015 | clg485 | 46,200 | 95.0 | 160 | 3,510,668 | 8,684 | — | 497,904 | 14.2% | 608 |
| xc7s75 | fgga484 | 48,000 | 90.0 | 140 | 3,686,812 | 9,120 | ✅ | 613,580 | 16.6% | 614 |
| xc7s100 | fgga484 | 64,000 | 120.0 | 160 | 3,686,812 | 9,120 | ✅ | 613,580 | 16.6% | 461 |
| xc7a75t | csg324 | 47,200 | 105.0 | 180 | 3,825,788 | 9,464 | ✅ | 790,008 | 20.6% | 648 |
| xc7a100t | csg324 | 63,400 | 135.0 | 240 | 3,825,788 | 9,464 | ✅ | 790,008 | 20.6% | 483 |
| xc7z014s | clg400 | 40,600 | 107.0 | 170 | 4,045,564 | 10,008 | — | 561,184 | 13.9% | 797 |
| xc7z020 | clg400 | 53,200 | 140.0 | 220 | 4,045,564 | 10,008 | ✅ | 561,184 | 13.9% | 608 |
| xcau10p | ffvb676 | 44,000 | 100.0 | 400 | 5,349,932 | 14,376 | ✅ | 1,716,560 | 32.1% | 973 |
| xcau15p | ffvb676 | 77,760 | 144.0 | 576 | 5,349,932 | 14,376 | ✅ | 1,716,560 | 32.1% | 550 |
| xczu2eg | sbva484 | 47,232 | 150.0 | 240 | 5,568,668 | 14,964 | ✅ | 1,716,676 | 30.8% | 943 |
| xczu2cg | sbva484 | 47,232 | 150.0 | 240 | 5,568,668 | 14,964 | ✅ | 1,716,676 | 30.8% | 943 |
| xczu3eg | sbva484 | 70,560 | 216.0 | 360 | 5,568,668 | 14,964 | ✅ | 1,716,676 | 30.8% | 631 |
| xczu3cg | sbva484 | 70,560 | 216.0 | 360 | 5,568,668 | 14,964 | ✅ | 1,716,676 | 30.8% | 631 |
| xc7z030 | fbg484 | 78,600 | 265.0 | 400 | 5,979,916 | 14,796 | ✅ | 747,756 | 12.5% | 609 |
| xc7k160t | fbg484 | 101,400 | 325.0 | 600 | 6,692,572 | 16,560 | ✅ | 809,028 | 12.1% | 528 |
| xczu4ev | fbvb900 | 87,840 | 128.0 | 728 | 7,797,692 | 20,956 | ❌ 7,658,736 | 2,241,908 | 28.8% | 710 |
| xczu5ev | fbvb900 | 117,120 | 144.0 | 1,248 | 7,797,692 | 20,956 | ❌ 7,658,736 | 2,241,908 | 28.8% | 533 |
| xc7a200t | fbg484 | 134,600 | 365.0 | 740 | 9,730,652 | 24,080 | ✅ | 1,193,376 | 12.3% | 578 |
| xc7k325t | fbg676 | 203,800 | 445.0 | 840 | 11,443,612 | 28,320 | ✅ | 1,185,980 | 10.4% | 449 |
| xcau20p | ffvb676 | 109,000 | 200.0 | 900 | 15,431,132 | 41,476 | ✅ | 4,102,840 | 26.6% | 1,133 |
| xcau25p | ffvb676 | 141,000 | 300.0 | 1,200 | 15,431,132 | 41,476 | ✅ | 4,102,548 | 26.6% | 876 |
| xcku3p | ffva676 | 162,720 | 360.0 | 1,368 | 15,431,132 | 41,476 | ✅ | 4,118,188 | 26.7% | 759 |
| xcku5p | ffva676 | 216,960 | 480.0 | 1,824 | 15,431,132 | 41,476 | ✅ | 4,118,188 | 26.7% | 569 |
| xcku025 | ffva1156 | 145,440 | 360.0 | 1,152 | 16,006,908 | 32,530 | ✅ | 2,874,060 | 18.0% | 880 |
| xcku035 | fbva676 | 203,128 | 540.0 | 1,700 | 16,006,908 | 32,530 | ✅ | 2,735,148 | 17.1% | 630 |

### Shared dies (same uncompressed size)

| Size (B) | Devices |
|---|---|
| 538,844 | xc7s6, xc7s15 |
| 1,241,804 | xc7a12t, xc7s25, xc7a25t |
| 2,083,740 | xc7z007s, xc7z010 |
| 2,192,012 | xc7a15t, xc7a35t, xc7a35t(csg324), xc7s50, xc7a50t |
| 3,510,668 | xc7z012s, xc7z015 |
| 3,686,812 | xc7s75, xc7s100 |
| 3,825,788 | xc7a75t, xc7a100t |
| 4,045,564 | xc7z014s, xc7z020 |
| 5,349,932 | xcau10p, xcau15p |
| 5,568,668 | xczu2eg, xczu2cg, xczu3eg, xczu3cg |
| 7,797,692 | xczu4ev, xczu5ev |
| 15,431,132 | xcau20p, xcau25p, xcku3p, xcku5p |
| 16,006,908 | xcku025, xcku035 |

## 4. Hypothesis checks

**H1 – equal to the documentation:** ❌ rejected (34 of 37 devices with a documented number)
- `xczu1eg`: the document's "bitstream length" column (2,968,560 B) does not match Vivado's output (2,970,620 B), but **the frame columns of the same document** (`frames × words + overhead`) give exactly 2,970,620 B. So the error is in the document's bitstream-length column, not in Vivado (this inconsistency was already flagged in `data/amd_zynq_usplus_bitstream.csv`).
- `xczu4ev`: the document's "bitstream length" column (7,658,736 B) does not match Vivado's output (7,797,692 B), but **the frame columns of the same document** (`frames × words + overhead`) give exactly 7,797,692 B. So the error is in the document's bitstream-length column, not in Vivado (this inconsistency was already flagged in `data/amd_zynq_usplus_bitstream.csv`).
- `xczu5ev`: the document's "bitstream length" column (7,658,736 B) does not match Vivado's output (7,797,692 B), but **the frame columns of the same document** (`frames × words + overhead`) give exactly 7,797,692 B. So the error is in the document's bitstream-length column, not in Vivado (this inconsistency was already flagged in `data/amd_zynq_usplus_bitstream.csv`).

**H2 – shared die → same size:** ✅ confirmed (13 groups)

**H3 – half the resources ≠ half the size:** ✅ confirmed

Device pairs whose LUT count is about half (0.4 to 0.6):

| Small | Large | LUT ratio | Size ratio | Size ÷ LUT |
|---|---|---|---|---|
| xc7s6 | xc7s15 | 0.47 | 1.00 | 2.13 |
| xc7s6 | xc7a12t | 0.47 | 0.43 | 0.93 |
| xc7s15 | xc7s25 | 0.55 | 0.43 | 0.79 |
| xc7s15 | xc7a25t | 0.55 | 0.43 | 0.79 |
| xc7s15 | xc7z007s | 0.56 | 0.26 | 0.47 |
| xc7s15 | xc7z010 | 0.45 | 0.26 | 0.57 |
| xc7a12t | xc7s25 | 0.55 | 1.00 | 1.83 |
| xc7a12t | xc7a25t | 0.55 | 1.00 | 1.83 |
| xc7a12t | xc7z007s | 0.56 | 0.60 | 1.07 |
| xc7a12t | xc7z010 | 0.45 | 0.60 | 1.31 |
| xc7s25 | xc7s50 | 0.45 | 0.57 | 1.26 |
| xc7s25 | xc7a50t | 0.45 | 0.57 | 1.26 |
| xc7s25 | xc7z012s | 0.42 | 0.35 | 0.83 |
| xc7a25t | xc7s50 | 0.45 | 0.57 | 1.26 |
| xc7a25t | xc7a50t | 0.45 | 0.57 | 1.26 |
| xc7a25t | xc7z012s | 0.42 | 0.35 | 0.83 |
| xc7z007s | xc7s50 | 0.44 | 0.95 | 2.15 |
| xc7z007s | xc7a50t | 0.44 | 0.95 | 2.15 |
| xc7z007s | xc7z012s | 0.42 | 0.59 | 1.42 |
| xc7a15t | xc7z010 | 0.59 | 1.05 | 1.78 |
| xc7z010 | xc7s50 | 0.54 | 0.95 | 1.76 |
| xc7z010 | xc7a50t | 0.54 | 0.95 | 1.76 |
| xc7z010 | xczu1eg | 0.47 | 0.70 | 1.49 |
| xc7z010 | xc7k70t | 0.43 | 0.69 | 1.61 |
| xc7z010 | xc7z012s | 0.51 | 0.59 | 1.16 |

- Linear fit `bytes = a + b·LUT`: a = 551,455 B, b = 76.9 B/LUT, R² = 0.847. A non-zero intercept means the relation is **not proportional**.

**H4 – the package has no effect:** ✅ confirmed (xc7a35t: 2,192,012 against 2,192,012 bytes)

**H5 – compressed size grows with the die:** ✅ confirmed

- Compressed on the smallest die (xc7s6): 306,004 B; on the largest (xcku025): 2,874,060 B (9.4×).
- Fit `compressed = a + b·uncompressed`: b = 0.224 (approximate floor of the die share), R² = 0.819.

## 5. Summary

- The bitstream size is a function of the **physical die**; parts that share a die have the same size despite different resources.
- "Half the resources = half the size" can only happen by chance; the "Size ÷ LUT" column of the pair table shows this.
- Devices that were not installed in Vivado are not in this study; to complete it, install their device support and run `run S02` again (finished points are not repeated).

## Appendix: errors

No errors were recorded.
