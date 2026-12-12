# S08 — Configuration time: datasheet model and `calc_config_time`

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S08`). No data from other studies is read.

## 1. Study definition

**Question:** With the real sizes of this design, what is the full configuration time for different interfaces, and how much of it does compression remove when the fixed part (`TPL`) is included?

**Hypotheses:**

- H1: Without compression, the configuration time is the same for all designs of one device (because the size is the same); this follows from S01 and is checked here with `calc_config_time`.
- H2: The time gain of compression is smaller than its size gain because `TPL` is fixed; the faster the interface, the larger this difference.
- H3: `calc_config_time` (if available in this Vivado version) agrees with the model `TPL + bits/(width × f)`.

**Independent variable:** Device × configuration mode (SPIx1, SPIx4, BPI16, SelectMAP32) × compression.

**Fixed (controlled) variables:** RTL (30% heterogeneous LUT + counter), Vivado, directives.

**Measured outputs:** Bitstream size, `calc_config_time` (typical/min/max, with clk_freq and POR ramp) for each CONFIG_MODE, datasheet model time.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 71b4377 |
| Start / end | 2026-10-27T16:14:51 / 2026-10-27T16:52:15 |
| Points run (successful/total) | 8 / 8 |

## 3. Sizes, `calc_config_time` and the model

Model: `T = TPL + bits / (width × f)`; `f` is CONFIGRATE for master modes and 100 MHz for slave SelectMAP. `calc_config_time` also includes the device init time; the "POR ramp 10 ms" column shows the effect of the supply.

| Device | variant | Size (B) | Model (ms) | cct typical (ms) | cct min | cct max | cct POR ramp 10ms | cct ÷ model |
|---|---|---|---|---|---|---|---|---|
| xc7a35t | c_bpi16 | 877,140 | 11.6 | 11.6 | 9.4 | 18.3 | 66.6 | 1.00 |
| xc7a35t | u_bpi16 | 2,192,012 | 21.6 | 21.6 | 16.1 | 38.2 | 76.6 | 1.00 |
| xc7a35t | c_smap32 | 893,524 | 7.2 | 7.2 | — | — | — | 1.00 |
| xc7a35t | u_smap32 | 2,192,012 | 10.5 | 10.5 | — | — | — | 1.00 |
| xc7a35t | c_spi1 | 868,948 | 110.3 | 110.3 | 75.2 | 215.7 | 165.3 | 1.00 |
| xc7a35t | u_spi1 | 2,192,012 | 270.7 | 270.7 | 182.1 | 536.4 | 325.7 | 1.00 |
| xc7a35t | c_spi4 | 868,948 | 31.3 | 31.3 | 22.6 | 57.7 | 86.3 | 1.00 |
| xc7a35t | u_spi4 | 2,192,012 | 71.4 | 71.4 | 49.3 | 137.8 | 126.4 | 1.00 |
| xc7a100t | c_bpi16 | 1,932,572 | 19.6 | 19.6 | 14.8 | 34.3 | 74.6 | 1.00 |
| xc7a100t | u_bpi16 | 3,825,788 | 34.0 | 34.0 | 24.3 | 63.0 | 89.0 | 1.00 |
| xc7a100t | c_smap32 | 1,961,244 | 9.9 | 9.9 | — | — | — | 1.00 |
| xc7a100t | u_smap32 | 3,825,788 | 14.6 | 14.6 | — | — | — | 1.00 |
| xc7a100t | c_spi1 | 1,918,236 | 237.5 | 237.5 | 160.0 | 470.0 | 292.5 | 1.00 |
| xc7a100t | u_spi1 | 3,825,788 | 468.7 | 468.7 | 314.2 | 932.5 | 523.7 | 1.00 |
| xc7a100t | c_spi4 | 1,918,236 | 63.1 | 63.1 | 43.8 | 121.3 | 118.1 | 1.00 |
| xc7a100t | u_spi4 | 3,825,788 | 120.9 | 120.9 | 82.3 | 236.9 | 175.9 | 1.00 |
| xc7a200t | c_bpi16 | 3,614,792 | 32.4 | 32.4 | 23.3 | 59.8 | 87.4 | 1.00 |
| xc7a200t | u_bpi16 | 9,730,652 | 78.7 | 78.7 | 54.1 | 152.4 | 133.7 | 1.00 |
| xc7a200t | c_smap32 | 3,706,952 | 14.3 | 14.3 | — | — | — | 1.00 |
| xc7a200t | u_smap32 | 9,730,652 | 29.3 | 29.3 | — | — | — | 1.00 |
| xc7a200t | c_spi1 | 3,568,712 | 437.6 | 437.6 | 293.4 | 870.1 | 492.6 | 1.00 |
| xc7a200t | u_spi1 | 9,730,652 | 1,184.5 | 1,184.5 | 791.3 | 2,363.9 | 1,239.5 | 1.00 |
| xc7a200t | c_spi4 | 3,568,712 | 113.1 | 113.1 | 77.1 | 221.3 | 168.1 | 1.00 |
| xc7a200t | u_spi4 | 9,730,652 | 299.9 | 299.9 | 201.6 | 594.7 | 354.9 | 1.00 |
| xc7z020 | c_bpi16 | 1,871,888 | 19.2 | — | — | — | — | — |
| xc7z020 | u_bpi16 | 4,045,564 | 35.6 | — | — | — | — | — |
| xc7z020 | c_smap32 | 1,871,888 | 9.7 | — | — | — | — | — |
| xc7z020 | u_smap32 | 4,045,564 | 15.1 | — | — | — | — | — |
| xc7z020 | c_spi1 | 1,871,888 | 231.9 | — | — | — | — | — |
| xc7z020 | u_spi1 | 4,045,564 | 495.4 | — | — | — | — | — |
| xc7z020 | c_spi4 | 1,871,888 | 61.7 | — | — | — | — | — |
| xc7z020 | u_spi4 | 4,045,564 | 127.6 | — | — | — | — | — |
| xc7k160t | c_bpi16 | 3,041,348 | 28.0 | 28.0 | 20.4 | 51.1 | 83.0 | 1.00 |
| xc7k160t | u_bpi16 | 6,692,572 | 55.7 | 55.7 | 38.8 | 106.4 | 110.7 | 1.00 |
| xc7k160t | c_smap32 | 3,108,932 | 12.8 | 12.8 | — | — | — | 1.00 |
| xc7k160t | u_smap32 | 6,692,572 | 21.7 | 21.7 | — | — | — | 1.00 |
| xc7k160t | c_spi1 | 3,007,556 | 369.6 | 369.6 | 248.0 | 734.1 | 424.6 | 1.00 |
| xc7k160t | u_spi1 | 6,692,572 | 816.2 | 816.2 | 545.8 | 1,627.4 | 871.2 | 1.00 |
| xc7k160t | c_spi4 | 3,007,556 | 96.1 | 96.1 | 65.8 | 187.3 | 151.1 | 1.00 |
| xc7k160t | u_spi4 | 6,692,572 | 207.8 | 207.8 | 140.2 | 410.6 | 262.8 | 1.00 |
| xcau25p | c_bpi16 | 7,112,172 | 63.2 | 63.9 | 56.6 | 73.9 | 131.4 | 1.01 |
| xcau25p | u_bpi16 | 15,431,132 | 128.4 | 130.0 | 114.0 | 151.6 | 197.5 | 1.01 |
| xcau25p | c_smap32 | 7,112,172 | 25.3 | 25.3 | — | — | — | 1.00 |
| xcau25p | u_smap32 | 15,431,132 | 46.1 | 46.1 | — | — | — | 1.00 |
| xcau25p | c_spi1 | 7,112,172 | 899.3 | 910.6 | 792.8 | 1,070.0 | 978.1 | 1.01 |
| xcau25p | u_spi1 | 15,431,132 | 1,942.4 | 1,967.0 | 1,711.4 | 2,312.8 | 2,034.5 | 1.01 |
| xcau25p | c_spi4 | 7,112,172 | 230.5 | 233.3 | 203.8 | 273.1 | 300.8 | 1.01 |
| xcau25p | u_spi4 | 15,431,132 | 491.2 | 497.4 | 433.5 | 583.8 | 564.9 | 1.01 |
| xcku3p | c_bpi16 | 6,586,804 | 59.1 | 59.8 | 53.0 | 69.0 | 127.3 | 1.01 |
| xcku3p | u_bpi16 | 15,431,132 | 128.4 | 130.0 | 114.0 | 151.6 | 197.5 | 1.01 |
| xcku3p | c_smap32 | 6,586,804 | 24.0 | 24.0 | — | — | — | 1.00 |
| xcku3p | u_smap32 | 15,431,132 | 46.1 | 46.1 | — | — | — | 1.00 |
| xcku3p | c_spi1 | 6,586,804 | 833.4 | 843.9 | 734.8 | 991.5 | 911.4 | 1.01 |
| xcku3p | u_spi1 | 15,431,132 | 1,942.4 | 1,967.0 | 1,711.4 | 2,312.8 | 2,034.5 | 1.01 |
| xcku3p | c_spi4 | 6,586,804 | 214.0 | 216.6 | 189.3 | 253.5 | 284.1 | 1.01 |
| xcku3p | u_spi4 | 15,431,132 | 491.2 | 497.4 | 433.5 | 583.8 | 564.9 | 1.01 |
| xczu3eg | c_bpi16 | 3,584,940 | 35.6 | — | — | — | — | — |
| xczu3eg | u_bpi16 | 5,568,668 | 51.1 | — | — | — | — | — |
| xczu3eg | c_smap32 | 3,584,940 | 16.5 | — | — | — | — | — |
| xczu3eg | u_smap32 | 5,568,668 | 21.4 | — | — | — | — | — |
| xczu3eg | c_spi1 | 3,584,940 | 457.0 | — | — | — | — | — |
| xczu3eg | u_spi1 | 5,568,668 | 705.8 | — | — | — | — | — |
| xczu3eg | c_spi4 | 3,584,940 | 119.9 | — | — | — | — | — |
| xczu3eg | u_spi4 | 5,568,668 | 182.1 | — | — | — | — | — |

## 4. Time gain of compression (from `calc_config_time`)

| Device | Mode | Size reduction | Time reduction | Time uncompressed (ms) | Time compressed (ms) |
|---|---|---|---|---|---|
| xc7a35t | spi1 | 60.4% | 59.2% | 270.7 | 110.3 |
| xc7a35t | spi4 | 60.4% | 56.1% | 71.4 | 31.3 |
| xc7a35t | bpi16 | 60.0% | 46.1% | 21.6 | 11.6 |
| xc7a35t | smap32 | 59.2% | 31.0% | 10.5 | 7.2 |
| xc7a100t | spi1 | 49.9% | 49.3% | 468.7 | 237.5 |
| xc7a100t | spi4 | 49.9% | 47.8% | 120.9 | 63.1 |
| xc7a100t | bpi16 | 49.5% | 42.2% | 34.0 | 19.6 |
| xc7a100t | smap32 | 48.7% | 32.0% | 14.6 | 9.9 |
| xc7a200t | spi1 | 63.3% | 63.1% | 1,184.5 | 437.6 |
| xc7a200t | spi4 | 63.3% | 62.3% | 299.9 | 113.1 |
| xc7a200t | bpi16 | 62.9% | 58.9% | 78.7 | 32.4 |
| xc7a200t | smap32 | 61.9% | 51.3% | 29.3 | 14.3 |
| xc7k160t | spi1 | 55.1% | 54.7% | 816.2 | 369.6 |
| xc7k160t | spi4 | 55.1% | 53.7% | 207.8 | 96.1 |
| xc7k160t | bpi16 | 54.6% | 49.7% | 55.7 | 28.0 |
| xc7k160t | smap32 | 53.5% | 41.2% | 21.7 | 12.8 |
| xcau25p | spi1 | 53.9% | 53.7% | 1,967.0 | 910.6 |
| xcau25p | spi4 | 53.9% | 53.1% | 497.4 | 233.3 |
| xcau25p | bpi16 | 53.9% | 50.8% | 130.0 | 63.9 |
| xcau25p | smap32 | 53.9% | 45.1% | 46.1 | 25.3 |
| xcku3p | spi1 | 57.3% | 57.1% | 1,967.0 | 843.9 |
| xcku3p | spi4 | 57.3% | 56.5% | 497.4 | 216.6 |
| xcku3p | bpi16 | 57.3% | 54.0% | 130.0 | 59.8 |
| xcku3p | smap32 | 57.3% | 48.0% | 46.1 | 24.0 |

## 5. Hypothesis checks

- **H2** (time gain ≤ size gain): ✅ confirmed
  - spi1: mean of "time reduction ÷ size reduction" = 99.2%
  - spi4: mean of "time reduction ÷ size reduction" = 97.0%
  - bpi16: mean of "time reduction ÷ size reduction" = 89.2%
  - smap32: mean of "time reduction ÷ size reduction" = 74.2%
- **H3** (calc_config_time agrees with the model): r = 1.000, fit cct = -0.9 + 1.011 × model (R² = 1.000)

## 6. Summary

- This study **estimates** the time from the real bitstream size (datasheet model and AMD's official tool); the measurement on a board is S09.

## Appendix: errors

No errors were recorded.
