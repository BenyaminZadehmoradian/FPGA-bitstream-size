# S21 — همه‌ی خواص bitstream و همه‌ی مقادیر مجازشان (فهرست از خود Vivado)

> این گزارش به‌طور خودکار از `results/results.csv` همین مطالعه ساخته شده است (`python3 experiments/run.py report S21`). هیچ داده‌ای از مطالعه‌های دیگر خوانده نشده است.

## ۱. تعریف مطالعه

**سؤال:** کدام خواص `BITSTREAM.*` و `CONFIG_*` اندازه‌ی بیت‌استریم (بدون و با compression) را عوض می‌کنند؟ به‌جای فهرست دستی (S05)، Vivado خودش همه‌ی خواص و مقادیر مجاز را می‌دهد.

**فرضیه‌ها:**

- H1: اکثر خواص اندازه را تغییر نمی‌دهند (فقط مقدار چند رجیستر در header).
- H2: خواصی که اندازه را تغییر می‌دهند محدودند: COMPRESS، PERFRAMECRC، DEBUGBITSTREAM، (در US+) چند خاصیت دیگر؛ همه‌ی آن‌ها با تغییر داده‌ی FDRI یا افزودن دستور به هر frame توضیح داده می‌شوند.
- H3: هیچ مقدار مجازی اندازه را کمتر از COMPRESS=TRUE نمی‌کند.

**متغیر مستقل:** هر (خاصیت، مقدار مجاز غیرپیش‌فرض) یک variant، یک بار بدون و یک بار با COMPRESS.

**متغیرهای ثابت (کنترل):** یک طراحی مسیریابی‌شده‌ی ثابت در هر دیوایس (هر variant از open_checkpoint تازه).

**خروجی‌های اندازه‌گیری‌شده:** اندازه، md5، خطای write_bitstream برای هر variant.

## ۲. محیط اجرا

| مورد | مقدار |
|---|---|
| نسخه‌ی Vivado | 2025.2.1 |
| سیستم‌عامل | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 هسته / 91.7 GB |
| commit مخزن | 10b8469 |
| شروع / پایان | 2026-10-28T13:25:21 / 2026-10-28T19:01:54 |
| نقاط اجراشده (موفق/کل) | 13 / 13 |

## ۳. نتایج

### `7` (xc7a35tcpg236-1) — مبنا: بدون compression 2,192,012 B، با compression 983,224 B

- تکرارپذیری: مبنای فشرده در 5 chunk → 1 md5 متمایز (قطعی ✅)

**خواصی که اندازه را تغییر می‌دهند (40):**

| خاصیت | مقدار | پیش‌فرض | بدون comp. (B) | Δ | با comp. (B) | Δ | خطا |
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

**بدون اثر روی اندازه (135 variant):** `BITSTREAM.CONFIG.BPI_1ST_READ_CYCLE`، `BITSTREAM.CONFIG.BPI_PAGE_SIZE`، `BITSTREAM.CONFIG.BPI_SYNC_MODE`، `BITSTREAM.CONFIG.CCLKPIN`، `BITSTREAM.CONFIG.CCLK_TRISTATE`، `BITSTREAM.CONFIG.CONFIGFALLBACK`، `BITSTREAM.CONFIG.CONFIGRATE`، `BITSTREAM.CONFIG.DCIUPDATEMODE`، `BITSTREAM.CONFIG.DONEPIN`، `BITSTREAM.CONFIG.EXTMASTERCCLK_EN`، `BITSTREAM.CONFIG.INITPIN`، `BITSTREAM.CONFIG.INITSIGNALSERROR`، `BITSTREAM.CONFIG.M0PIN`، `BITSTREAM.CONFIG.M1PIN`، `BITSTREAM.CONFIG.M2PIN`، `BITSTREAM.CONFIG.NEXT_CONFIG_REBOOT`، `BITSTREAM.CONFIG.OVERTEMPPOWERDOWN`، `BITSTREAM.CONFIG.PERSIST`، `BITSTREAM.CONFIG.PROGPIN`، `BITSTREAM.CONFIG.REVISIONSELECT_TRISTATE`، `BITSTREAM.CONFIG.REVISIONSELECT`، `BITSTREAM.CONFIG.SELECTMAPABORT`، `BITSTREAM.CONFIG.SPI_32BIT_ADDR`، `BITSTREAM.CONFIG.SPI_BUSWIDTH`، `BITSTREAM.CONFIG.SPI_FALL_EDGE`، `BITSTREAM.CONFIG.TCKPIN`، `BITSTREAM.CONFIG.TDIPIN`، `BITSTREAM.CONFIG.TDOPIN`، `BITSTREAM.CONFIG.TMSPIN`، `BITSTREAM.CONFIG.UNUSEDPIN`، `BITSTREAM.ENCRYPTION.ENCRYPTKEYSELECT`، `BITSTREAM.ENCRYPTION.ENCRYPT`، `BITSTREAM.GENERAL.COMPRESS`، `BITSTREAM.GENERAL.CRC`، `BITSTREAM.GENERAL.DEBUGBITSTREAM`، `BITSTREAM.GENERAL.DISABLE_JTAG`، `BITSTREAM.GENERAL.JTAG_XADC`، `BITSTREAM.GENERAL.PERFRAMECRC`، `BITSTREAM.GENERAL.XADCENHANCEDLINEARITY`، `BITSTREAM.GENERAL.XADCPOWERDOWN`، `BITSTREAM.READBACK.ACTIVERECONFIG`، `BITSTREAM.READBACK.ICAP_SELECT`، `BITSTREAM.READBACK.SECURITY`، `BITSTREAM.READBACK.XADCPARTIALRECONFIG`، `BITSTREAM.STARTUP.DONEPIPE`، `BITSTREAM.STARTUP.DONE_CYCLE`، `BITSTREAM.STARTUP.GTS_CYCLE`، `BITSTREAM.STARTUP.GWE_CYCLE`، `BITSTREAM.STARTUP.LCK_CYCLE`، `BITSTREAM.STARTUP.MATCH_CYCLE`، `BITSTREAM.STARTUP.STARTUPCLK`، `CFGBVS`، `CONFIG_MODE`

**خطا (8):**

| خاصیت | مقدار | پیش‌فرض | بدون comp. (B) | Δ | با comp. (B) | Δ | خطا |
|---|---|---|---|---|---|---|---|
| BITSTREAM.CONFIG.PERSIST | YES |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| BITSTREAM.READBACK.ICAP_SELECT | BOTTOM |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.READBACK.ICAP_SELECT | TOP |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.STARTUP.STARTUPCLK | USERCLK |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| CONFIG_VOLTAGE | 1.5 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| CONFIG_VOLTAGE | 1.8 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| CONFIG_VOLTAGE | 2.5 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |
| CONFIG_VOLTAGE | 3.3 |  | — | — | — | — | write_bitstream: ERROR: [Common 17-39] 'write_bitstream' failed due to earlier e |

- **H1**: 135 از 183 (خاصیت، مقدار) بدون اثر → ✅
- **H3**: مقادیری که با compression از مبنای فشرده کوچک‌ترند: CONFIG_MODE=BPI16، CONFIG_MODE=BPI8، CONFIG_MODE=B_SCAN، CONFIG_MODE=M_SELECTMAP، CONFIG_MODE=M_SELECTMAP16، CONFIG_MODE=M_SERIAL، CONFIG_MODE=SPIx1، CONFIG_MODE=SPIx2، CONFIG_MODE=SPIx4، CONFIG_MODE=S_SELECTMAP، CONFIG_MODE=S_SELECTMAP16، CONFIG_MODE=S_SERIAL

### `usp` (xczu3eg-sbva484-1-e) — مبنا: بدون compression 5,568,668 B، با compression 3,515,840 B

- تکرارپذیری: مبنای فشرده در 8 chunk → 1 md5 متمایز (قطعی ✅)

**خواصی که اندازه را تغییر می‌دهند (12):**

| خاصیت | مقدار | پیش‌فرض | بدون comp. (B) | Δ | با comp. (B) | Δ | خطا |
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

**بدون اثر روی اندازه (62 variant):** `BITSTREAM.CONFIG.DCIUPDATEMODE`، `BITSTREAM.CONFIG.INITSIGNALSERROR`، `BITSTREAM.CONFIG.OVERTEMPSHUTDOWN`، `BITSTREAM.CONFIG.PUDC_B`، `BITSTREAM.CONFIG.UNUSEDPIN`، `BITSTREAM.GENERAL.COMPRESS`، `BITSTREAM.GENERAL.CRC`، `BITSTREAM.GENERAL.DISABLE_JTAG`، `BITSTREAM.GENERAL.MCAP_ACCESS`، `BITSTREAM.GENERAL.PERFRAMECRC`، `BITSTREAM.READBACK.ACTIVERECONFIG`، `BITSTREAM.READBACK.ICAP_SELECT`، `BITSTREAM.READBACK.SECURITY`، `BITSTREAM.STARTUP.DONE_CYCLE`، `BITSTREAM.STARTUP.GTS_CYCLE`، `BITSTREAM.STARTUP.GWE_CYCLE`، `BITSTREAM.STARTUP.LCK_CYCLE`، `BITSTREAM.STARTUP.MATCH_CYCLE`، `CONFIG_MODE`

**خطا (2):**

| خاصیت | مقدار | پیش‌فرض | بدون comp. (B) | Δ | با comp. (B) | Δ | خطا |
|---|---|---|---|---|---|---|---|
| BITSTREAM.READBACK.ICAP_SELECT | BOTTOM |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |
| BITSTREAM.READBACK.ICAP_SELECT | TOP |  | — | — | — | — | write_bitstream: ERROR: [Common 17-69] Command failed: Bitgen failed.  |

- **H1**: 62 از 76 (خاصیت، مقدار) بدون اثر → ✅
- **H3**: مقادیری که با compression از مبنای فشرده کوچک‌ترند: هیچ (✅)

فهرست کامل خواص و مقادیر هر دیوایس: `work/S21/auto_*_000/auto_variants.csv`. هر نقطه (chunk) ۴۰ خاصیت-مقدار را می‌نویسد؛ مبنای u/c همه‌ی chunkها باید یکسان باشد (Vivado قطعی است).

## پیوست: خطاها و اجراهای ناموفق

این نقاط در تحلیل بالا شرکت داده نشده‌اند. لاگ کامل: `work/<study>/<point>/vivado.log`.

| نقطه | variant | وضعیت | پیام |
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
