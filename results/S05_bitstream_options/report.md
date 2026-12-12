# S05 — Bitstream generation options (non-RTL factors)

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S05`). No data from other studies is read.

## 1. Study definition

**Question:** On **one** fixed routed design, which `write_bitstream` options change the size, and by how much?

**Hypotheses:**

- H1: `USERID` and `CONFIGRATE` change only the content, not the size.
- H2: `PERFRAMECRC` makes the size about 4% larger (Yan 2017: +4.3%).
- H3: `DEBUGBITSTREAM` makes the size much larger (frame-by-frame writing).
- H4: `SPI_BUSWIDTH`, `SPI_32BIT_ADDR` and `CRC=Disable` only add or remove a few command words.
- H5: Encryption (AES) keeps the size nearly constant.

**Independent variable:** Bitstream option (each variant one option relative to the base).

**Fixed (controlled) variables:** One fixed design (50% LUT + 16 random BRAMs) routed **once**; each variant is written from a fresh open_checkpoint so that options do not leak into each other.

**Measured outputs:** `.bin` size, difference from the base (bytes and percent), md5.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | e1d57d8 |
| Start / end | 2026-10-27T14:42:15 / 2026-10-27T14:54:07 |
| Points run (successful/total) | 1 / 1 |

## 3. Results

Device: `xc7a35tcpg236-1`

| variant | Size (B) | Δ bytes | Δ % | md5 vs base | Note |
|---|---|---|---|---|---|
| base | 2,192,012 | 0 | 0.00% | same |  |
| userid | 2,192,012 | 0 | 0.00% | different | only the value of the USERID register |
| configrate33 | 2,192,012 | 0 | 0.00% | different | only the value of the COR register |
| compress | 1,072,212 | -1,119,800 | -51.09% | different | Multiple Frame Write |
| perframecrc | 2,298,000 | 105,988 | 4.84% | different | CRC after every frame |
| crc_disable | 2,192,012 | 0 | 0.00% | different | CRC commands removed |
| spi_x4 | 2,192,012 | 0 | 0.00% | different | bus-width command |
| spi_32bit | 2,192,012 | 0 | 0.00% | different | 32-bit address command |
| spi_x4_compress | 1,072,212 | -1,119,800 | -51.09% | different | combination |
| debug | 2,256,908 | 64,896 | 2.96% | different | LOUT/FAR for every frame |
| encrypt | 2,192,012 | 0 | 0.00% | different | AES-256 + HMAC |
| encrypt_compress | 1,072,212 | -1,119,800 | -51.09% | different | combination |

## 4. Hypothesis checks

- **H1** (USERID/CONFIGRATE do not affect size): ✅ confirmed
- **H2** (PERFRAMECRC ≈ +4%): ✅ confirmed (4.84%)
- **H3** (DEBUGBITSTREAM large): ❌ rejected (3.0%)
- **H4** (commands only a few words): ✅ confirmed (largest |Δ| = 0.000%)
- **H5** (encryption about the same size): ✅ confirmed (0.000%)

## 5. Summary

- This study shows that a "fixed bitstream size" holds only for **one fixed set of options**; the options change the size independently of the RTL.

## Appendix: errors

No errors were recorded.
