# S21 — All bitstream properties and all their allowed values (list from Vivado itself)

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S21`). No data from other studies is read.

## 1. Study definition

**Question:** Which `BITSTREAM.*` and `CONFIG_*` properties change the bitstream size (without and with compression)? Instead of a manual list (S05), Vivado itself gives all properties and allowed values.

**Hypotheses:**

- H1: Most properties do not change the size (only the value of a few registers in the header).
- H2: The properties that change the size are few: COMPRESS, PERFRAMECRC, DEBUGBITSTREAM, (on US+) a few others; all are explained by a change of the FDRI data or by a command added to each frame.
- H3: No allowed value makes the size smaller than COMPRESS=TRUE.

**Independent variable:** Each (property, non-default allowed value) is one variant, once without and once with COMPRESS.

**Fixed (controlled) variables:** One fixed routed design per device (each variant from a fresh open_checkpoint).

**Measured outputs:** Size, md5, write_bitstream error for each variant.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-28T13:25:21 / 2026-10-28T19:01:54 |
| Points run (successful/total) | 13 / 13 |

## 3. Results

### `7` (xc7a35tcpg236-1) — base: uncompressed 2,192,012 B, compressed 983,224 B

- Reproducibility: compressed base in 5 chunks → 1 distinct md5 (deterministic ✅)

**Properties that change the size (40):**

| Property | Value | Default | Uncompressed (B) | Δ | Compressed (B) | Δ | Error |
|---|---|---|---|---|---|---|---|
| BITSTREAM.CONFIG.CCLKPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.DONEPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.INITPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.M0PIN | PULLDOWN |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.CONFIG.M0PIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.M1PIN | PULLDOWN |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.CONFIG.M1PIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.M2PIN | PULLDOWN |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.M2PIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.PROGPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.TCKPIN | PULLDOWN |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.CONFIG.TCKPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.TDIPIN | PULLDOWN |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.CONFIG.TDIPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.TDOPIN | PULLDOWN |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.TDOPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.TMSPIN | PULLDOWN |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.CONFIG.TMSPIN | PULLNONE |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.CONFIG.UNUSEDPIN | PULLNONE |  | 2,192,012 | +0 | 986,584 | +3360 |  |
| BITSTREAM.CONFIG.UNUSEDPIN | PULLUP |  | 2,192,012 | +0 | 986,584 | +3360 |  |
| BITSTREAM.GENERAL.COMPRESS | TRUE |  | 983,224 | -1208788 | 983,224 | +0 |  |
| BITSTREAM.GENERAL.DEBUGBITSTREAM | YES |  | 2,256,908 | +64896 | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.GENERAL.DISABLE_JTAG | YES |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.GENERAL.JTAG_XADC | DISABLE |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.GENERAL.JTAG_XADC | STATUSONLY |  | 2,192,012 | +0 | 984,408 | +1184 |  |
| BITSTREAM.GENERAL.PERFRAMECRC | YES |  | 2,298,000 | +105988 | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.GENERAL.XADCENHANCEDLINEARITY | ON |  | 2,192,012 | +0 | 984,032 | +808 |  |
| BITSTREAM.GENERAL.XADCPOWERDOWN | ENABLE |  | 2,192,012 | +0 | 983,720 | +496 |  |
| CONFIG_MODE | BPI16 |  | 2,192,012 | +0 | 966,840 | -16384 |  |
| CONFIG_MODE | BPI8 |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | B_SCAN |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | M_SELECTMAP |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | M_SELECTMAP16 |  | 2,192,012 | +0 | 966,840 | -16384 |  |
| CONFIG_MODE | M_SERIAL |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | SPIx1 |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | SPIx2 |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | SPIx4 |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | S_SELECTMAP |  | 2,192,012 | +0 | 958,648 | -24576 |  |
| CONFIG_MODE | S_SELECTMAP16 |  | 2,192,012 | +0 | 966,840 | -16384 |  |
| CONFIG_MODE | S_SERIAL |  | 2,192,012 | +0 | 958,648 | -24576 |  |

**No effect on size (135 variants):** `BITSTREAM.CONFIG.BPI_1ST_READ_CYCLE`, `BITSTREAM.CONFIG.BPI_PAGE_SIZE`, `BITSTREAM.CONFIG.BPI_SYNC_MODE`, `BITSTREAM.CONFIG.CCLKPIN`, `BITSTREAM.CONFIG.CCLK_TRISTATE`, `BITSTREAM.CONFIG.CONFIGFALLBACK`, `BITSTREAM.CONFIG.CONFIGRATE`, `BITSTREAM.CONFIG.DCIUPDATEMODE`, `BITSTREAM.CONFIG.DONEPIN`, `BITSTREAM.CONFIG.EXTMASTERCCLK_EN`, `BITSTREAM.CONFIG.INITPIN`, `BITSTREAM.CONFIG.INITSIGNALSERROR`, `BITSTREAM.CONFIG.M0PIN`, `BITSTREAM.CONFIG.M1PIN`, `BITSTREAM.CONFIG.M2PIN`, `BITSTREAM.CONFIG.NEXT_CONFIG_REBOOT`, `BITSTREAM.CONFIG.OVERTEMPPOWERDOWN`, `BITSTREAM.CONFIG.PERSIST`, `BITSTREAM.CONFIG.PROGPIN`, `BITSTREAM.CONFIG.REVISIONSELECT_TRISTATE`, `BITSTREAM.CONFIG.REVISIONSELECT`, `BITSTREAM.CONFIG.SELECTMAPABORT`, `BITSTREAM.CONFIG.SPI_32BIT_ADDR`, `BITSTREAM.CONFIG.SPI_BUSWIDTH`, `BITSTREAM.CONFIG.SPI_FALL_EDGE`, `BITSTREAM.CONFIG.TCKPIN`, `BITSTREAM.CONFIG.TDIPIN`, `BITSTREAM.CONFIG.TDOPIN`, `BITSTREAM.CONFIG.TMSPIN`, `BITSTREAM.CONFIG.UNUSEDPIN`, `BITSTREAM.ENCRYPTION.ENCRYPTKEYSELECT`, `BITSTREAM.ENCRYPTION.ENCRYPT`, `BITSTREAM.GENERAL.COMPRESS`, `BITSTREAM.GENERAL.CRC`, `BITSTREAM.GENERAL.DEBUGBITSTREAM`, `BITSTREAM.GENERAL.DISABLE_JTAG`, `BITSTREAM.GENERAL.JTAG_XADC`, `BITSTREAM.GENERAL.PERFRAMECRC`, `BITSTREAM.GENERAL.XADCENHANCEDLINEARITY`, `BITSTREAM.GENERAL.XADCPOWERDOWN`, `BITSTREAM.READBACK.ACTIVERECONFIG`, `BITSTREAM.READBACK.ICAP_SELECT`, `BITSTREAM.READBACK.SECURITY`, `BITSTREAM.READBACK.XADCPARTIALRECONFIG`, `BITSTREAM.STARTUP.DONEPIPE`, `BITSTREAM.STARTUP.DONE_CYCLE`, `BITSTREAM.STARTUP.GTS_CYCLE`, `BITSTREAM.STARTUP.GWE_CYCLE`, `BITSTREAM.STARTUP.LCK_CYCLE`, `BITSTREAM.STARTUP.MATCH_CYCLE`, `BITSTREAM.STARTUP.STARTUPCLK`, `CFGBVS`, `CONFIG_MODE`

**Errors (8):**

| Property | Value | Default | Uncompressed (B) | Δ | Compressed (B) | Δ | Error |
|---|---|---|---|---|---|---|---|
| BITSTREAM.CONFIG.PERSIST | YES |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| BITSTREAM.READBACK.ICAP_SELECT | BOTTOM |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.READBACK.ICAP_SELECT | TOP |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.STARTUP.STARTUPCLK | USERCLK |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| CONFIG_VOLTAGE | 1.5 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| CONFIG_VOLTAGE | 1.8 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| CONFIG_VOLTAGE | 2.5 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| CONFIG_VOLTAGE | 3.3 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |

- **H1**: 135 of 183 (property, value) without effect → ✅
- **H3**: values that are smaller than the compressed base with compression: CONFIG_MODE=BPI16, CONFIG_MODE=BPI8, CONFIG_MODE=B_SCAN, CONFIG_MODE=M_SELECTMAP, CONFIG_MODE=M_SELECTMAP16, CONFIG_MODE=M_SERIAL, CONFIG_MODE=SPIx1, CONFIG_MODE=SPIx2, CONFIG_MODE=SPIx4, CONFIG_MODE=S_SELECTMAP, CONFIG_MODE=S_SELECTMAP16, CONFIG_MODE=S_SERIAL

### `usp` (xczu3eg-sbva484-1-e) — base: uncompressed 5,568,668 B, compressed 3,515,840 B

- Reproducibility: compressed base in 8 chunks → 1 distinct md5 (deterministic ✅)

**Properties that change the size (12):**

| Property | Value | Default | Uncompressed (B) | Δ | Compressed (B) | Δ | Error |
|---|---|---|---|---|---|---|---|
| BITSTREAM.CONFIG.PUDC_B | PULLDOWN |  | 5,568,668 | +0 | 3,516,820 | +980 |  |
| BITSTREAM.CONFIG.PUDC_B | PULLNONE |  | 5,568,668 | +0 | 3,516,528 | +688 |  |
| BITSTREAM.CONFIG.UNUSEDPIN | PULLNONE |  | 5,568,668 | +0 | 3,519,760 | +3920 |  |
| BITSTREAM.CONFIG.UNUSEDPIN | PULLUP |  | 5,568,668 | +0 | 3,519,380 | +3540 |  |
| BITSTREAM.GENERAL.COMPRESS | TRUE |  | 3,515,840 | -2052828 | 3,515,840 | +0 |  |
| BITSTREAM.GENERAL.DISABLE_JTAG | YES |  | 5,568,668 | +0 | 3,516,820 | +980 |  |
| BITSTREAM.GENERAL.JTAG_SYSMON | DISABLE |  | 5,568,668 | +0 | 3,517,508 | +1668 |  |
| BITSTREAM.GENERAL.JTAG_SYSMON | ENABLE |  | 5,568,668 | +0 | 3,516,528 | +688 |  |
| BITSTREAM.GENERAL.JTAG_SYSMON | STATUSONLY |  | 5,568,668 | +0 | 3,517,508 | +1668 |  |
| BITSTREAM.GENERAL.PERFRAMECRC | YES |  | 5,865,720 | +297052 | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.GENERAL.SYSMONPOWERDOWN | DISABLE |  | 5,568,668 | +0 | 3,516,528 | +688 |  |
| BITSTREAM.GENERAL.SYSMONPOWERDOWN | ENABLE |  | 5,568,668 | +0 | 3,517,216 | +1376 |  |

**No effect on size (62 variants):** `BITSTREAM.CONFIG.DCIUPDATEMODE`, `BITSTREAM.CONFIG.INITSIGNALSERROR`, `BITSTREAM.CONFIG.OVERTEMPSHUTDOWN`, `BITSTREAM.CONFIG.PUDC_B`, `BITSTREAM.CONFIG.UNUSEDPIN`, `BITSTREAM.GENERAL.COMPRESS`, `BITSTREAM.GENERAL.CRC`, `BITSTREAM.GENERAL.DISABLE_JTAG`, `BITSTREAM.GENERAL.MCAP_ACCESS`, `BITSTREAM.GENERAL.PERFRAMECRC`, `BITSTREAM.READBACK.ACTIVERECONFIG`, `BITSTREAM.READBACK.ICAP_SELECT`, `BITSTREAM.READBACK.SECURITY`, `BITSTREAM.STARTUP.DONE_CYCLE`, `BITSTREAM.STARTUP.GTS_CYCLE`, `BITSTREAM.STARTUP.GWE_CYCLE`, `BITSTREAM.STARTUP.LCK_CYCLE`, `BITSTREAM.STARTUP.MATCH_CYCLE`, `CONFIG_MODE`

**Errors (2):**

| Property | Value | Default | Uncompressed (B) | Δ | Compressed (B) | Δ | Error |
|---|---|---|---|---|---|---|---|
| BITSTREAM.READBACK.ICAP_SELECT | BOTTOM |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.READBACK.ICAP_SELECT | TOP |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |

- **H1**: 62 of 76 (property, value) without effect → ✅
- **H3**: values that are smaller than the compressed base with compression: none (✅)

Full list of properties and values for each device: `work/S21/auto_*_000/auto_variants.csv`. Each point (chunk) writes 40 property-values; the u/c base of all chunks must be identical (Vivado is deterministic).

## Appendix: errors and failed runs

These points are not included in the analysis above. Full log: `work/<study>/<point>/vivado.log`.

| Point | variant | Status | Message |
|---|---|---|---|
| auto_7_040 | ap055 | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_040 | ap055c | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_080 | ap098c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_080 | ap105c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_080 | ap113 | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_080 | ap113c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_080 | ap114 | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_080 | ap114c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_160 | ap162 | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_160 | ap162c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_7_160 | ap179 | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_160 | ap179c | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_160 | ap180 | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_160 | ap180c | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_160 | ap181 | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_160 | ap181c | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_160 | ap182 | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_7_160 | ap182c | ERROR | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier errors.  |
| auto_usp_000 | ap025c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_usp_000 | ap031 | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_usp_000 | ap031c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_usp_000 | ap032 | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| auto_usp_000 | ap032c | ERROR | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
