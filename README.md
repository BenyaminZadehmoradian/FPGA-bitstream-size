# اندازه‌ی بیت‌استریم FPGA: وابستگی به RTL و به منابع دیوایس

**FPGA bitstream size: does it depend on the RTL design or on the device?**

این مخزن نتیجه‌ی یک مطالعه‌ی مستند است: مرور مستندات رسمی AMD/Xilinx، Intel و Lattice و مقالات علمی، به‌اضافه‌ی داده‌ها، اسکریپت تحلیل و یک flow برای Vivado تا نتایج را روی سخت‌افزار و ابزار خودتان تکرار کنید.

## سؤال‌ها

1. برای یک FPGA ثابت و دو کد RTL متفاوت، آیا اندازه‌ی بیت‌استریم و زمان کانفیگ تغییر می‌کند؟
2. اگر FPGA را عوض کنیم، آیا اندازه‌ی بیت‌استریم با منابع (LUT، BRAM و…) متناسب است؟ مثلاً با نصف شدن منابع، دقیقاً نصف می‌شود؟

## خلاصه‌ی نتایج

| موضوع | نتیجه | پایه |
|---|---|---|
| FPGA ثابت، RTL متفاوت، **بدون compression** (AMD 7-series و UltraScale، Intel Cyclone V) | اندازه و زمان کانفیگ **دقیقاً یکسان** است | UG470، UG570، Cyclone V Datasheet |
| FPGA ثابت، RTL متفاوت، **با compression** | اندازه و زمان **به طراحی بستگی دارد** | XAPP586، PG213، Meyer 2011 |
| Intel **Agilex 7 و Stratix 10** | compression همیشه فعال است، پس اندازه و زمان **همیشه** به طراحی بستگی دارد | AN 886، 683738، 683673 |
| تغییر FPGA: آیا اندازه با منابع متناسب است؟ | **نه**. اندازه با تعداد frameهای **دای فیزیکی** تعیین می‌شود. پارت‌هایی با دای مشترک بیت‌استریم یکسان دارند. | تحلیل جدول‌های vendor در این مخزن |
| زمان کانفیگ واقعی | فرمول `bits / (CCLK × width)` فقط **کران پایین** است. در سیستم واقعی ممکن است تا دو مرتبه‌ی بزرگی کندتر باشد. | Papadimitriou 2011، Olivito، Vipin 2018 |

---

## ۱. چرا اندازه‌ی بیت‌استریم کامل ثابت است؟

در FPGAهای SRAM، بیت‌استریم کامل **همه‌ی** frameهای configuration memory را می‌نویسد، حتی بخش‌هایی که طراحی از آن‌ها استفاده نمی‌کند. AMD در UG570 صریحاً می‌گوید طول بیت‌استریم کامل برای هر دیوایس، مستقل از منطق استفاده‌شده، ثابت است و فقط گزینه‌هایی مثل compression آن را تغییر می‌دهند. Intel هم برای Cyclone V می‌گوید هر طراحی روی یک دیوایس اندازه‌ی فایل غیرفشرده‌ی یکسانی دارد.

### بررسی ریاضی (UltraScale/UltraScale+)

```
bitstream_bits = (config_frames × words_per_frame + overhead_words) × 32
```

- frame در UltraScale برابر ۱۲۳ کلمه‌ی ۳۲ بیتی است و در UltraScale+ برابر ۹۳ کلمه.
- این فرمول برای **هر ۴۳ دیوایس** جدول UG570 بیت‌به‌بیت درست است.
- سهم overhead (هدر، sync، دستورها، CRC) بین **۰.۰۰۳٪ تا ۰.۰۷٪** است. یعنی بیت‌استریم عملاً همان کل configuration memory است.

جزئیات کامل: [`results/analysis.txt`](results/analysis.txt)، بخش ۱.

## ۲. آیا اندازه با منابع متناسب است؟ نه

### پارت‌های مختلف با بیت‌استریم دقیقاً یکسان

| طول (بیت) | پارت‌ها |
|---|---|
| 9,934,432 | 7S25، 7A12T، 7A25T |
| 17,536,096 | 7S50، 7A15T، 7A35T، 7A50T |
| 30,606,304 | 7A75T، 7A100T |
| 128,055,264 | KU025، KU035، KU040 |
| 123,449,056 | AU20P، AU25P، KU3P، KU5P |
| 679,913,248 | VU11P، VU37P، VU47P، VU57P |
| 21,061,280 | Cyclone V E A2، A4 |
| 293 Mbit (فشرده) | Agilex 7 AGF006، AGF008 |

دلیل: این پارت‌ها **دای فیزیکی مشترک** دارند و محدودیت منابع پارت کوچک‌تر توسط ابزار اعمال می‌شود. بیت‌استریم همیشه کل دای را کانفیگ می‌کند. فهرست کامل: [`results/analysis.txt`](results/analysis.txt)، بخش ۲.

### نسبت منابع در برابر نسبت بیت‌استریم (AMD 7-series)

| مقایسه | نسبت Logic Cell | نسبت BRAM | نسبت بیت‌استریم |
|---|---|---|---|
| 7A35T → 7A50T | 1.57 | 1.50 | **1.00** |
| 7A12T → 7A25T | 1.82 | 2.25 | **1.00** |
| 7A50T → 7A100T | 1.94 | 1.80 | 1.75 |
| 7A100T → 7A200T | 2.12 | 2.70 | **2.54** |
| 7A35T → 7A100T | 3.05 | 2.70 | 1.75 |
| 7K70T → 7K160T | 2.47 | 2.41 | 2.22 |
| 7K160T → 7K325T | 2.01 | 1.37 | 1.71 |
| 7K325T → 7K410T | 1.25 | 1.79 | 1.39 |
| 7S25 → 7S50 | 2.23 | 1.67 | 1.77 |
| 7S50 → 7S100 | 1.96 | 1.60 | 1.68 |

جمع‌بندی:
- بیت به‌ازای هر Logic Cell عدد ثابتی نیست؛ بین حدود **۲۸۰ تا ۱۰۵۰** تغییر می‌کند.
- وقتی BRAM بیشتر از منطق رشد می‌کند (مثل 100T به 200T)، بیت‌استریم سریع‌تر از Logic Cell رشد می‌کند، چون محتوای BRAM هم در بیت‌استریم کامل نوشته می‌شود.
- Lattice ECP5، که هر پارت دای خودش را دارد، تقریباً خطی است: payload به نسبت ۱ : ۱.۷۹ : ۳.۳۷ و LUT به نسبت ۱ : ۱.۸۳ : ۳.۵۰ (بخش ۴ گزارش).

## ۳. Compression: جایی که RTL مهم می‌شود

- **AMD:** گزینه‌ی `BITSTREAM.GENERAL.COMPRESS` از *multiple frame write* استفاده می‌کند؛ frameهای یکسان، مثلاً خالی، یک بار نوشته می‌شوند. AMD تضمین نمی‌کند اندازه کم شود و توصیه می‌کند برای نسخه‌ی کامل غیرفشرده جا رزرو شود. در Versal این گزینه پیش‌فرض فعال است (RLE).
- **Intel Agilex 7 و Stratix 10:** compression همیشه روشن است. طبق راهنمای Agilex، اندازه‌ی RBF با utilization بیشتر و الگوی منطقی تصادفی‌تر بزرگ می‌شود.
- **Lattice ECP5:** compression اختیاری است و داده‌ی EBR فشرده نمی‌شود.

### اندازه‌گیری‌های منتشرشده

| مطالعه | دیوایس | نتیجه |
|---|---|---|
| Meyer et al., DATE 2011 | Spartan-6 LX45T | ۱۴۵۰ KB → ۹۲۰ KB (۳۶.۶٪ کوچک‌تر). زمان کانفیگ ۲۵ تا ۳۶٪ کمتر شد. |
| Yan et al., TVLSI 2017 | Xilinx و Altera، ۲۸ بیت‌استریم کامل | ۲۳.۸ تا ۵۸.۷٪ صرفه‌جویی، بسته به الگوریتم |
| Yan et al., TVLSI 2017 | Zynq، ۱۱ بیت‌استریم partial | compression خود Xilinx: ۳۰.۲٪ اندازه‌ی اصلی |
| Sellers et al., FPL 2009 | Virtex-4 LX25 | حذف frameهای خالی: حدود ۹۰٪ کاهش (از چکیده) |
| Li & Hauck 2001 | Virtex | ضریب حدود ۴ (شبیه‌سازی) |

کاهش زمان کانفیگ همیشه کمتر از کاهش اندازه است. Meyer و همکاران این را به زمان ثابت *house-cleaning* نسبت می‌دهند که با بالا بردن کلاک کوتاه نمی‌شود.

## ۴. زمان کانفیگ

### کران پایین تئوری (بدون compression)

| دیوایس | SPI x1 @50MHz | SPI x4 @50MHz | SPI x4 @100MHz | SelectMAP x32 @100MHz |
|---|---|---|---|---|
| 7S25 | 198.7 ms | 49.7 ms | 24.8 ms | 3.1 ms |
| 7A35T | 350.7 ms | 87.7 ms | 43.8 ms | 5.5 ms |
| 7A100T | 612.1 ms | 153.0 ms | 76.5 ms | 9.6 ms |
| 7A200T | 1556.9 ms | 389.2 ms | 194.6 ms | 24.3 ms |
| 7K325T | 1831.0 ms | 457.7 ms | 228.9 ms | 28.6 ms |

### در عمل

- **Papadimitriou et al., TRETS 2011:** throughput واقعی هر مرحله خیلی کمتر از مقدار تئوری است؛ مثلاً CF به PPC برابر ۰.۳۳ MB/s در برابر ۶۴ MB/s. نتیجه‌ی مقاله: throughput را نمی‌شود فقط از پهنای باند پورت کانفیگ حساب کرد.
- **Olivito et al., IET CDT (Virtex-5):** از ۲.۵ ms/MB (ICAP با حافظه‌ی on-chip) تا ۲۹۰۰ ms/MB (XPS_HWICAP از Flash).
- **Vipin & Fahmy, CSUR 2018:** throughput کنترلرهای ICAP از ۸.۴۸ MB/s (کنترلر PLB خود Xilinx) تا حدود ۴۰۰ MB/s (DyRACT). PCAP در Zynq برابر ۱۲۸ MB/s.

## ۵. تکرار آزمایش با Vivado

دو طراحی آماده است: [`vivado/top_small.v`](vivado/top_small.v) (یک LED) و [`vivado/top_large.v`](vivado/top_large.v) (۶۴ lane با LFSR و ضرب، به‌اضافه‌ی ROM روی BRAM). اسکریپت [`vivado/run_bitstream_size.tcl`](vivado/run_bitstream_size.tcl) هر ترکیب پارت × طراحی × compression را build می‌کند و اندازه‌ی `.bin` را در `results/vivado_sizes.csv` می‌نویسد:

```bash
vivado -mode batch -source vivado/run_bitstream_size.tcl
```

نتیجه‌ی مورد انتظار طبق مستندات:
- با `COMPRESS=FALSE`: اندازه‌ی `.bin` برای `top_small` و `top_large` روی یک پارت **یکسان** است و برابر عدد UG470 (به بایت).
- با `COMPRESS=FALSE`: 7A35T و 7A50T اندازه‌ی **یکسان** دارند.
- با `COMPRESS=TRUE`: `top_small` به‌مراتب کوچک‌تر از `top_large` است.

> این اسکریپت در محیط این مطالعه اجرا نشد، چون Vivado در دسترس نبود. هر دو فایل Verilog با Yosys سنتز و بررسی شدند. لطفاً خروجی `vivado_sizes.csv` را به مخزن اضافه کنید تا نتایج تجربی کنار نتایج مستند قرار بگیرد.

## ساختار مخزن

```
data/
  amd_7series_bitstream.csv     UG470 + DS180 (Spartan/Artix/Kintex/Virtex-7, Zynq PL)
  amd_ultrascale_bitstream.csv  UG570، ۴۳ دیوایس با frame و overhead
  intel_bitstream.csv           Cyclone V، Cyclone 10 GX، Agilex 7
  lattice_ecp5_frames.csv       ECP5 frame geometry
  measurements.csv              اعداد اندازه‌گیری‌شده از مقالات
scripts/
  analyze.py                    تحلیل (فقط کتابخانه‌ی استاندارد پایتون)
results/
  analysis.txt                  خروجی کامل تحلیل
  ratios_7series.csv            نسبت‌ها
vivado/
  top_small.v, top_large.v      دو طراحی آزمایشی
  run_bitstream_size.tcl        flow آزمایش اندازه
docs/
  references.md                 فهرست کامل منابع، وضعیت دسترسی، و منابعی که در دسترس نبود
```

اجرای تحلیل:

```bash
python3 scripts/analyze.py
```

## محدودیت‌ها

- اعداد Spartan-7 و 7A12T/7A25T از UG470 v1.11 (از طریق کد LiteX) گرفته شده‌اند، نه از PDF رسمی آخرین نسخه (v1.17). تعداد Logic Cell در 7S75، 7S100، 7K420T و 7K480T دوباره از DS180 واکشی نشد.
- تعداد LUT در ECP5 (24K/44K/84K) از نام‌گذاری خانواده است و datasheet آن مستقیم بررسی نشد.
- اندازه‌های Zynq-7000 از هدر u-boot است، نه از UG585.
- چند مقاله‌ی مهم در دسترس نبود. فهرست کامل در [`docs/references.md`](docs/references.md) (بخش ۵) آمده است.
- مقاله‌ای پیدا نشد که مستقیماً رابطه‌ی «منابع ↔ اندازه‌ی بیت‌استریم کامل» را مدل کرده باشد. مرجع قطعی جدول‌های vendor و ساختار frame است.

## منابع

فهرست کامل، با DOI، لینک و وضعیت دسترسی: [`docs/references.md`](docs/references.md)
