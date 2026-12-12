# اندازه‌ی بیت‌استریم FPGA: وابستگی به RTL و به منابع دیوایس

**FPGA bitstream size: does it depend on the RTL design or on the device?**

این مخزن نتیجه‌ی یک مطالعه‌ی مستند است: مرور مستندات رسمی AMD/Xilinx، Intel و Lattice و ۱۸ مقاله‌ی علمی، به‌اضافه‌ی داده‌ها، اسکریپت تحلیل و یک flow برای Vivado تا نتایج را روی سخت‌افزار و ابزار خودتان تکرار کنید.

همه‌ی اعداد مستندات رسمی با نسخه‌ی PDF محلی تطبیق داده شده‌اند: UG470 v1.17، UG570 v1.20.1، DS180 v2.6.1، Cyclone V Datasheet 2023.05.23، Cyclone 10 GX Datasheet 2022.02.14، Agilex 7 Datasheet 2023.04.19، Agilex 7 Configuration UG 2025.12.23 و Lattice TN-02039 / DS-02012 / DS-02014. هیچ اختلافی پیدا نشد.

**اسلایدهای ارائه:** [`docs/slides`](docs/slides/README.md) · **نتایج نهایی در یک صفحه:** [`docs/findings.md`](docs/findings.md) · **تحلیل عمیق و سیر کار:** [`docs/analysis.md`](docs/analysis.md) · **پاسخ به بازبینی مستقل:** [`docs/review_response.md`](docs/review_response.md) · **بررسی ایده‌های ادامه‌ی کار (کدام جواب می‌دهد):** [`docs/ideas_report.md`](docs/ideas_report.md) · **مرور کامل ادبیات و ایده‌های تازه و ترکیبی:** [`docs/literature_review.md`](docs/literature_review.md) · **زمان و انرژی کانفیگ بدون برد (شبیه‌سازی):** [`docs/config_time_energy_simulation.md`](docs/config_time_energy_simulation.md)

**English summary:** [`README.en.md`](README.en.md)

**نتایج تجربی Vivado 2025.2.1 (مطالعه‌های S01 تا S28):** جمع‌بندی همه‌ی مطالعه‌ها در [`results/SUMMARY.md`](results/SUMMARY.md) و تحلیل در [`docs/analysis.md`](docs/analysis.md):

- **روی یک FPGA:** بدون compression اندازه برای هر RTL **دقیقاً ثابت** است (برابر UG470).
- **با compression:** اندازه ۶٫۷ برابر تغییر می‌کند (r = 1.00 با تعداد frameهای لمس‌شده)، از کف ۹٫۵٪ تا اشباع حدود ۷۳٪.
- **بین FPGAها:** اندازه با **دای** مقیاس می‌خورد، نه با منابع؛ ۱۳ گروه هم‌دای با منابع تا ۳ برابر متفاوت، اندازه‌ی یکسان دارند.
- **زمان کانفیگ:** `calc_config_time` دقیقاً برابر `TPL + bits/(width·f)` است.
- **عامل اصلی اندازه‌ی فشرده:** تعداد (ستون × clock region) لمس‌شده است (r ≈ ۰٫۹۷ تا ۰٫۹۹۸)، نه utilization.
  - جایابی پیش‌فرض Vivado این عدد را کنترل نمی‌کند. در S18، تکرارهایی که فقط پارامتر `SEED` در RTL را عوض می‌کنند تا ۶۸٪ (CV = ۱۸٫۶٪) فرق دارند؛ این تکرارها netlist متفاوتی می‌سازند، پس این عدد نویز طراحی و جایابی با هم است. با netlist ثابت (تکرارهای S28) CV اندازه بدون floorplan به‌طور میانگین ۴٫۲٪ و حداکثر ۱۴٪ است.
  - **یک pblock هم‌تراز با ردیف‌های clock region** بیت‌استریم فشرده را **۱۲ تا ۴۰٪** کم می‌کند، بدون نقض timing (S10؛ [`docs/analysis.md` بخش‌های ۱۵ و ۱۷](docs/analysis.md)). زمان کانفیگ از روی اندازه و فرمول S08 حساب شده است؛ اندازه‌گیری روی برد (S09) هنوز انجام نشده است.
- **یادگیری ماشین (توضیح، نه پیش‌بینی):** ویژگی‌های جای‌پا (تعداد (ستون، CR) پس از place و route) اندازه‌ی فشرده را با R² = ۰٫۹۶ توضیح می‌دهند (با اعتبارسنجی گروهی بر اساس طراحی ۰٫۸۸ تا ۰٫۹۱؛ فقط utilization: ۰٫۷۸). این ویژگی‌ها از همان پیاده‌سازی اندازه‌گیری می‌شوند، پس این عدد قدرت پیش‌بینی پیش از اجرا نیست ([`docs/analysis.md` بخش‌های ۱۷٫۵ و ۲۰٫۵](docs/analysis.md)).
  - جست‌وجوی هوشمند (AI) با بودجه‌ی ۴۸ اجرا از جست‌وجوی تصادفی بهتر نبود (۱ از ۳ تکرار).

## سؤال‌ها

1. برای یک FPGA ثابت و دو کد RTL متفاوت، آیا اندازه‌ی بیت‌استریم و زمان کانفیگ تغییر می‌کند؟
2. اگر FPGA را عوض کنیم، آیا اندازه‌ی بیت‌استریم با منابع (LUT، BRAM و…) متناسب است؟ مثلاً با نصف شدن منابع، دقیقاً نصف می‌شود؟

## خلاصه‌ی نتایج

| موضوع | نتیجه | پایه |
|---|---|---|
| FPGA ثابت، RTL متفاوت، **بدون compression**: AMD 7-series، UltraScale/US+ و Intel Cyclone V | اندازه و زمان کانفیگ **یکسان** است | UG470، UG570، Cyclone V Datasheet؛ تأیید تجربی در Martina 2006، Dandalis 2001 و Liu 2009 |
| همان سؤال برای **Lattice ECP5** | **استثنا:** حتی بدون compression، اندازه با تعداد EBRهای مقداردهی‌اولیه‌شده تا حدود **۲۲–۲۵٪** تغییر می‌کند | Lattice TN-02039 جدول ۴.۱ |
| FPGA ثابت، RTL متفاوت، **با compression** | اندازه و زمان **به طراحی بستگی دارد**؛ روی یک دیوایس از ۵۸٪ تا ۱۰۰٪ اندازه‌ی کامل (ابزار Xilinx) | Martina 2006، Liu 2009، Stefan 2008، Cyclone V Handbook |
| Intel **Agilex 7 و Stratix 10**، AMD **Versal** | compression پیش‌فرض است (در Agilex و Stratix 10 قابل خاموش کردن نیست)، پس اندازه و زمان **همیشه** به طراحی بستگی دارد | Agilex 7 Config UG، AN 886، UG909 |
| تغییر FPGA: آیا اندازه با منابع متناسب است؟ | **نه**. اندازه با تعداد frameهای **دای فیزیکی** تعیین می‌شود. پارت‌هایی با دای مشترک بیت‌استریم یکسان دارند. | تحلیل جدول‌های vendor در این مخزن |
| زمان کانفیگ واقعی | فرمول `bits / (CCLK × width)` همان چیزی است که vendor به‌عنوان «حداقل» گزارش می‌کند، و فقط **کران پایین** است. در سیستم واقعی ممکن است تا دو مرتبه‌ی بزرگی کندتر باشد. | Cyclone V جدول ۶۶، Papadimitriou 2011، Olivito، Claus 2008 |

---

## ۱. چرا اندازه‌ی بیت‌استریم کامل ثابت است؟

در FPGAهای SRAM، بیت‌استریم کامل **همه‌ی** frameهای configuration memory را می‌نویسد، حتی بخش‌هایی که طراحی از آن‌ها استفاده نمی‌کند.

- **AMD UG470 v1.17:** «A complete bitstream for each FPGA part type has a fixed length.»
- **AMD UG570 v1.20.1:** طول بیت‌استریم کامل مستقل از منطق استفاده‌شده است و فقط گزینه‌هایی مثل compression آن را تغییر می‌دهند. چون اندازه‌ی فشرده بین iterationهای طراحی عوض می‌شود، باید برای نسخه‌ی کامل غیرفشرده جا رزرو کرد.
- **Intel Cyclone V Datasheet:** «for a specific version of the Intel Quartus Prime software, any design targeted for the same device has the same uncompressed configuration file size.»

### بررسی ریاضی (UltraScale/UltraScale+)

```
bitstream_bits = (config_frames × words_per_frame + overhead_words) × 32
```

- frame در UltraScale برابر ۱۲۳ کلمه‌ی ۳۲ بیتی است و در UltraScale+ برابر ۹۳ کلمه.
- این فرمول برای **هر ۴۳ دیوایس** جدول UG570 بیت‌به‌بیت درست است.
- سهم overhead (هدر، sync، دستورها، CRC) بین **۰.۰۰۳٪ تا ۰.۰۷٪** است.

### تأیید تجربی: طراحی‌های مختلف روی یک دیوایس

| مطالعه | دیوایس | طراحی‌ها | اندازه‌ی غیرفشرده |
|---|---|---|---|
| Martina et al., DATE 2006 | XCV300 | Cordic، DCT، DivI، Mac1، Mac3، 8051 (منطق از ۳٪ تا ۸۲٪) | **۲۱۹,۰۵۲ بایت برای هر شش طراحی** |
| Liu et al., MSR-TR-2009-150 | Virtex-4 | `debug_full` و `static_full` | ۲۴۴,۳۹۶ و ۲۴۴,۳۹۱ کلمه (۵ کلمه اختلاف) |
| Dandalis & Prasanna, FPGA 2001 | Virtex | MARS و Rijndael | هر دو ۳,۶۰۸,۰۰۰ بیت |
| Dandalis & Prasanna, FPGA 2001 | Virtex | RC6 و Serpent | هر دو ۲,۵۴۶,۰۸۰ بیت |
| Dandalis & Prasanna, FPGA 2001 | Virtex | FFT-1024، 4×FIR-256، FIR-1024 | هر سه ۱,۷۵۱,۸۴۰ بیت |
| Wang et al., ISPA 2021 | XCZU9EG (ZCU102) | ۸ پارتیشن CNN | هر هشت ۲۵.۲ MB (فشرده: ۵.۵۳ تا ۵.۹۲ MB) |
| Wang et al., ISPA 2021 | Alveo U280 | ۸ پارتیشن CNN | هر هشت ۴۴.۳ MB (فشرده: ۱۰.۲۷ تا ۱۱.۱۴ MB) |
| Duhem et al., IET CDT 2012 | Virtex-5 (partial، ۵۹۰ frame) | AES encoder، AES decoder، ناحیه‌ی خالی | هر سه ۹۷,۶۷۶ بایت (با O-RLE: ۶۷، ۷۵ و **۹** KB) |
| **[تحلیل] مخزن VERSATILE (Vivado)** | XC7Z020 | ۵ پیکربندی کامل با ماژول‌های متفاوت | هر پنج **۴,۰۴۵,۵۶۴ بایت** (= ۳۲,۳۶۴,۵۱۲ بیت UG585)؛ md5 همه متفاوت |
| Vipin & Fahmy, ESL 2014 (ZyCAP) | XC7Z020 | طراحی ۲۰۱۴ با PlanAhead 14.6 | همان **۴,۰۴۵,۵۶۴ بایت**؛ یعنی ۱۱ سال و دو ابزار متفاوت، اندازه عوض نشده |

در جدول Dandalis، FFT-256 با ۱,۷۵۱,۸۱۰ بیت آمده است (۳۰ بیت کمتر از بقیه روی همان دیوایس)، که احتمالاً اشتباه تایپی در مقاله است.

### استثنا: Lattice ECP5

طبق TN-02039 (بخش ۴.۱)، اندازه‌ی داده‌ی کانفیگ ECP5 «variable» است و به منطق دیوایس و **تعداد EBRهای مقداردهی‌اولیه‌شده** بستگی دارد:

| دیوایس | LUT | بدون EBR | با حداکثر EBR |
|---|---|---|---|
| LFE5-12 | 12K | 4.45 Mb | 5.42 Mb |
| LFE5-25 | 24K | 4.45 Mb | 5.42 Mb |
| LFE5-45 | 44K | 7.86 Mb | 9.74 Mb |
| LFE5-85 | 84K | 14.71 Mb | 18.35 Mb |

پس روی ECP5 حتی بدون compression، طراحی‌ای که BRAMها را با داده پر کند تا حدود ۲۲–۲۵٪ بیت‌استریم بزرگ‌تری دارد. compression در ECP5 به‌طور پیش‌فرض روشن است (`COMPRESS_CONFIG = ON`) و داده‌ی EBR فشرده نمی‌شود.

## ۲. آیا اندازه با منابع متناسب است؟ نه

### پارت‌های مختلف با بیت‌استریم دقیقاً یکسان

| طول | پارت‌ها |
|---|---|
| 9,934,432 بیت | 7S25، 7A12T، 7A25T |
| 17,536,096 بیت | 7S50، 7A15T، 7A35T، 7A50T |
| 30,606,304 بیت | 7A75T، 7A100T |
| 128,055,264 بیت | KU025، KU035، KU040 |
| 123,449,056 بیت | AU20P، AU25P، KU3P، KU5P |
| 679,913,248 بیت | VU11P، VU37P، VU47P، VU57P |
| 21,061,280 بیت | Cyclone V E A2، A4 |
| 91,729,632 بیت | Cyclone 10 GX: GX085، GX105، GX150، GX220 |
| 4.45 / 5.42 Mb | ECP5-12، ECP5-25 (نصف LUT، همان اندازه) |
| 293 Mbit (فشرده، بدترین حالت) | Agilex 7 AGF006، AGF008 |

دلیل: این پارت‌ها **دای فیزیکی مشترک** دارند و محدودیت منابع پارت کوچک‌تر توسط ابزار اعمال می‌شود. بیت‌استریم همیشه کل دای را کانفیگ می‌کند. فهرست کامل: [`literature_analysis/results/analysis.txt`](literature_analysis/results/analysis.txt)، بخش ۲.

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
- وقتی BRAM بیشتر از منطق رشد می‌کند (مثل 100T به 200T)، بیت‌استریم سریع‌تر از Logic Cell رشد می‌کند، چون محتوای BRAM هم در بیت‌استریم کامل نوشته می‌شود. Koch و همکاران (ICFPT 2007) سهم داده‌ی preload RAM را به‌طور متوسط حدود ۱۴٪ بیت‌استریم گزارش کرده‌اند.
- در Lattice ECP5، جایی که پارت‌ها دای مستقل دارند (25، 45، 85)، رابطه تقریباً خطی است: payload به نسبت ۱ : ۱.۷۹ : ۳.۳۷ و LUT به نسبت ۱ : ۱.۸۳ : ۳.۵۰.

## ۳. Compression: جایی که RTL مهم می‌شود

### رفتار vendorها

- **AMD 7-series و UltraScale:** گزینه‌ی `BITSTREAM.GENERAL.COMPRESS` به‌طور پیش‌فرض خاموش است و از *multiple frame write* استفاده می‌کند؛ frameهای **کاملاً یکسان** (معمولاً خالی) یک بار نوشته می‌شوند. UG908 می‌گوید فعال کردنش تضمین نمی‌کند اندازه کم شود. compression و CRC به‌ازای هر frame را نمی‌شود هم‌زمان برای یک بیت‌استریم partial فعال کرد (UG909).
- **AMD Versal:** compression به‌طور پیش‌فرض روشن است. UG909 می‌گوید decompression پهنای باند را به **2.56 GB/s** (کندترین speed grade) یا **3.2 GB/s** محدود می‌کند. پس روی رابط‌های سریع (DDR یا PCIe)، image **غیرفشرده سریع‌تر** کانفیگ می‌شود.
- **Intel Cyclone V:** compression اختیاری است. Handbook می‌گوید داده‌های اولیه کاهش **۳۰ تا ۵۵٪**، بسته به طراحی، نشان می‌دهند.
- **Intel Agilex 7 و Stratix 10:** compression همیشه روشن است. جدول اندازه در datasheet Agilex «بدترین حالت» است و خود Intel می‌نویسد اندازه‌ی واقعی معمولاً به‌مراتب کوچک‌تر است و به پیچیدگی طراحی بستگی دارد.
- **Lattice ECP5:** به‌طور پیش‌فرض روشن است، ولی EBR فشرده نمی‌شود.

### یک دیوایس، طراحی‌های مختلف (Martina et al., DATE 2006, XCV300)

| طراحی | منطق | حافظه | ابزار Xilinx | ZIP |
|---|---|---|---|---|
| Mac1 | 3% | 0% | **57.9%** | 6.1% |
| Mac3 | 19% | 0% | 77.4% | 17.6% |
| Cordic | 24% | 0% | 95.5% | 27.3% |
| DCT | 51% | 12% | 96.0% | 42.3% |
| DivI | 82% | 0% | 95.6% | 39.3% |
| 8051 | 45% | 37% | **99.97%** | 44.3% |

(اندازه‌ی فشرده به‌صورت درصدی از ۲۱۹,۰۵۲ بایت)

نکته: ابزار Xilinx روی Cordic، با فقط ۲۴٪ منطق، تقریباً هیچ کاهشی نمی‌دهد. multiple frame write فقط frameهای **کاملاً یکسان** را حذف می‌کند، پس طراحی‌ای که در ستون‌های زیادی پخش شده سود کمی می‌برد. یک الگوریتم عمومی مثل ZIP همان بیت‌استریم را به ۲۷٪ می‌رساند.

نمونه‌های دیگر از یک دیوایس:
- **Liu et al. (Virtex-4):** دو طراحی کامل با اندازه‌ی تقریباً برابر، یکی ۱.۶۸× و دیگری ۳.۹۳× فشرده شد.
- **Stefan & Cotofana (XC4VLX25):** حتی بعد از حذف frameهای خالی، بهترین روش طراحی‌ها را از **۱۲.۱٪** (dataflow) تا **۵۰.۵٪** (OpenRISC) فشرده کرد. یعنی محتوای طراحی هم مهم است، نه فقط utilization.
- **Koch et al. (TRETS 2009):** روی بیت‌استریم‌های متراکم (≥۹۰٪ LUT)، gzip حدود ۳۰ تا ۴۵٪ و دستگاه‌های کانفیگ vendor (EPC16، XCF16P) حدود ۴۵ تا ۶۰٪ اندازه‌ی اصلی می‌رسند. این اعداد از نمودار Fig. 10 خوانده شده و تقریبی‌اند.

### یک طراحی، دیوایس‌های مختلف (Sellers et al., FPL 2009, Virtex-4)

یک طراحی کوچک ثابت (۲.۴٪ slice روی LX25) روی ۷ دیوایس:

| دیوایس | `-g compress` | حذف frameهای خالی |
|---|---|---|
| XC4VFX12 | 32.9% | 23.9% |
| XC4VLX25 | 21.5% | 10.3% |
| XC4VSX35 | 17.7% | 6.27% |
| XC4VLX60 | 17.5% | 5.94% |
| XC4VSX55 | 15.8% | 4.06% |
| XC4VLX200 | 14.2% | 2.37% |
| XC4VFX140 | 14.2% | 2.32% |

(درصد از بیت‌استریم کامل غیرفشرده‌ی همان دیوایس؛ ستون‌های «constrained base»)

نتیجه‌ها:
- هر چه دیوایس بزرگ‌تر باشد، **درصد** فشرده‌سازی بهتر است.
- **اندازه‌ی مطلق** (محاسبه با UG071): با حذف frameهای خالی تقریباً ثابت است (۹۸ تا ۱۴۹ KB)، ولی با `-g compress` خود Xilinx از ۱۹۱ KB (FX12) تا ۸۹۰ KB (LX200) **رشد می‌کند**؛ یعنی کف حدود ۱۴٪ دای است. جزئیات: [`docs/analysis.md`](docs/analysis.md) بخش ۵.
- طراحی‌ای که فقط ۲.۴٪ slice را استفاده می‌کند هنوز حدود ۱۰ تا ۲۱٪ بیت‌استریم را لازم دارد، چون هر frame چند slice را پوشش می‌دهد و routing از frameهای بیشتری عبور می‌کند.
- مقاله صریحاً می‌گوید وقتی منابع FPGA کاملاً استفاده شده‌اند، frameهای مشابه زیادی وجود ندارد و سود compression حداقل است.

### اندازه‌گیری‌های دیگر

| مطالعه | دیوایس | نتیجه |
|---|---|---|
| Meyer et al., DATE 2011 | Spartan-6 LX45T | ۱۴۵۰ KB → ۹۲۰ KB (۳۶.۶٪ کوچک‌تر). زمان کانفیگ ۲۵ تا ۳۶٪ کمتر شد. |
| Yan et al., TVLSI 2017 | Xilinx و Altera، ۲۸ بیت‌استریم کامل | ۲۳.۸ تا ۵۸.۷٪ صرفه‌جویی، بسته به الگوریتم |
| Yan et al., TVLSI 2017 | Zynq، ۱۱ بیت‌استریم partial | compression خود Xilinx: ۳۰.۲٪ اندازه‌ی اصلی |
| Hübner et al., IPDPS 2004 | XCV2000E، ۸ بیت‌استریم partial | LZSS به‌طور متوسط ۲۵.۵٪ (۸.۹ تا ۸۱.۴٪)؛ زیر ۱۰٪ برای ماژول‌های کم‌مصرف |
| Gao et al., ASICON 2015 | Virtex-4 | LZ77+BMC: ۲۸.۳٪، LZSS: ۳۷.۶٪، fdic: ۴۱.۲٪ (میانگین) |
| Li & Hauck 2001 | Virtex | ضریب حدود ۴ (شبیه‌سازی) |

کاهش زمان کانفیگ همیشه کمتر از کاهش اندازه است. Meyer و همکاران این را به زمان ثابت *house-cleaning* نسبت می‌دهند که با بالا بردن کلاک کوتاه نمی‌شود. Koch و همکاران هم نشان دادند وقتی حافظه با سرعت کامل داده بدهد، compression هیچ سودی در زمان ندارد.

## ۴. زمان کانفیگ

### کران پایین تئوری (بدون compression)

| دیوایس | SPI x1 @50MHz | SPI x4 @50MHz | SPI x4 @100MHz | SelectMAP x32 @100MHz |
|---|---|---|---|---|
| 7S25 | 198.7 ms | 49.7 ms | 24.8 ms | 3.1 ms |
| 7A35T | 350.7 ms | 87.7 ms | 43.8 ms | 5.5 ms |
| 7A100T | 612.1 ms | 153.0 ms | 76.5 ms | 9.6 ms |
| 7A200T | 1556.9 ms | 389.2 ms | 194.6 ms | 24.3 ms |
| 7K325T | 1831.0 ms | 457.7 ms | 228.9 ms | 28.6 ms |

جدول ۶۶ دیتاشیت Cyclone V («Minimum Configuration Time Estimation») دقیقاً همین فرمول است: مثلاً A9 در AS x4 @100MHz، جدول ۲۵۷ ms و فرمول ۲۵۷.۲ ms (بخش ۹ گزارش).

### Agilex 7: یک دیوایس، دو فایل با اندازه‌ی متفاوت

جدول ۱۵ راهنمای کانفیگ Agilex 7 (داده‌ی preliminary):

| AGF008 | AS x4 | AVST x8 | AVST x16 | AVST x32 |
|---|---|---|---|---|
| RBF 10.7 MB | 300 ms | 250 ms | 200 ms | 180 ms |
| RBF 19.5 MB | 430 ms | 330 ms | 250 ms | 200 ms |

Intel توضیح می‌دهد: «Regardless of the configuration file size, the decompression block must decompress the bitstream and configure the same number of CRAM bits.» برای فایل‌های کوچک گلوگاه decompression است، پس رابط سریع‌تر سود کمی دارد. مثلاً AGF006 با RBF 2.6 MB در AS x4 ۱۸۰ ms و در AVST x32 ۱۷۰ ms طول می‌کشد. جدول کامل: [`data/intel_config_time.csv`](data/intel_config_time.csv) (ستون‌های AS x4 و AVST x32؛ برای AGF008 هر چهار ستون).

### در عمل

- **Papadimitriou et al., TRETS 2011:** throughput واقعی هر مرحله خیلی کمتر از مقدار تئوری است؛ مثلاً CF به PPC برابر ۰.۳۳ MB/s در برابر ۶۴ MB/s. نتیجه‌ی مقاله: throughput را نمی‌شود فقط از پهنای باند پورت کانفیگ حساب کرد.
- **Claus et al., FPL 2008:** کنترلر OPB HWICAP خود Xilinx فقط ۴.۸ تا ۵.۱ MB/s؛ کنترلر PLB ICAP آن‌ها ۸۹.۹ MB/s (Virtex-II Pro) و ۲۹۵.۴ MB/s (Virtex-4، در برابر ۴۰۰ MB/s تئوری).
- **Olivito et al., IET CDT (Virtex-5):** از ۲.۵ ms/MB (ICAP با حافظه‌ی on-chip) تا ۲۹۰۰ ms/MB (XPS_HWICAP از Flash).
- **Liu et al., MSR-TR-2009-150:** DMA کاملاً streaming به حدود ۳۹۹ MB/s روی ICAP رسید. با compression، throughput مؤثر انتقال تا ۱۲۰۳ MB/s رسید، یعنی بیش از سقف ۴۰۰ MB/s خود پورت.
- **Vipin & Fahmy, CSUR 2018:** throughput کنترلرهای ICAP از ۸.۴۸ MB/s (کنترلر PLB خود Xilinx) تا حدود ۴۰۰ MB/s (DyRACT). PCAP در Zynq برابر ۱۲۸ MB/s.
- **Duhem et al., IET CDT 2012:** یک بیت‌استریم partial ۹۷,۶۷۶ بایتی روی Virtex-5: با xps_hwicap ۷۲.۸ ms، با FaRM ۰.۷۳ ms، با FaRM+O-RLE ۰.۵۴ ms. **همان فایل، ۱۰۰ برابر اختلاف زمان.**
- **Ibrahim et al., TRETS 2025 (VERSATILE):** روی XC7Z020، زمان در برابر اندازه برای سه ناحیه کاملاً خطی است و عرض از مبدأ تقریباً صفر دارد: PCAP ۱۲۴ MB/s، ICAP+DMA ۴۰۰ MB/s، VERSATILE ۱۳۶۰ MB/s (ICAP در ۳۵۰ MHz).
- **Agilex 5 (Intel 813773 جدول ۱۷):** روی **یک گروه دای** (A5E043/052/065)، فقط به‌خاطر طراحی، فایل از ۳.۱ تا ۱۵ MB و زمان AS x4 از ۲۲۰ تا ۳۵۰ ms تغییر می‌کند. روی A5E008 با AVST x16، زمان برای فایل ۱، ۲ و ۴ MB **همیشه ۷۰ ms** است.
- **Liu et al., FPL 2009 و Charaf et al., IPDPSW 2021 (RV-CAP):** همان رابطه‌ی خطی بدون بخش ثابت؛ کنترلر BRAM در Liu دقیقاً ۴۰۰ MB/s شیب دارد (سقف ICAP). در RV-CAP یک فایل ۶۵۰,۸۹۲ بایتی با AXI_HWICAP ۱۵۶ ms و با DMA ۱.۶۵ ms طول می‌کشد.
- **Agilex 5 Data Sheet:** اندازه‌ی فشرده‌ی worst-case برای A5E043/052/065 برابر ۱۹۳ Mb (۲۴ MB) است؛ فایل‌های واقعی جدول زمان ۳.۱ تا ۱۵ MB‌اند، یعنی ۱۳ تا ۶۲٪، و فقط به طراحی بستگی دارند.
- **بخش ثابت رسمی AMD:** `TPL` (پاک کردن حافظه) ۴ تا ۵ ms در Spartan-6 و 7-series، ۷.۵ تا ۱۲ ms در UltraScale+؛ `TPOR` تا ۴۰ تا ۶۵ ms. برازش Meyer (۲۰ تا ۳۱ ms) در این بازه است.
- **UG909 (پهنای باند حداکثر پورت):** 7-series: ICAP و SelectMAP ۳.۲ Gb/s، JTAG ۶۶ Mb/s. UltraScale+: ICAP ۶.۴ Gb/s، QSPI ۵۰۰ Mb/s.

## ۵. آزمایش‌های Vivado (مطالعه‌های S01 تا S28)

برای آزمودن همه‌ی ادعاهای بالا روی Vivado خودتان، ۲۸ مطالعه‌ی **مستقل** در [`experiments/`](experiments/README.md) تعریف شده است. هر مطالعه سؤال، فرضیه، متغیر مستقل و کنترل مشخص دارد؛ هر نقطه در یک فرایند Vivado جدا اجرا می‌شود؛ و بعد از اجرا `results.csv` و یک گزارش کامل `report.md` ساخته می‌شود. نتایج منتشرشده در [`results/`](results/) هستند (S09 هنوز اجرا نشده است، چون برد لازم دارد).

| مطالعه | سؤال |
|---|---|
| [S01](experiments/S01_same_device_different_rtl/README.md) | یک FPGA، ۸ RTL متفاوت: اندازه بدون/با compression |
| [S02](experiments/S02_same_rtl_different_devices/README.md) | یک RTL روی همه‌ی دیوایس‌های نصب‌شده: مقیاس با منابع، دای مشترک، پکیج |
| [S03](experiments/S03_utilization_sweep/README.md) | جاروب utilization از ۰ تا ۸۰٪، همگن در برابر ناهمگن |
| [S04](experiments/S04_bram_content/README.md) | اثر محتوای BRAM (صفر/ثابت/شمارنده/پراکنده/تصادفی) |
| [S05](experiments/S05_bitstream_options/README.md) | گزینه‌های `write_bitstream` روی یک طراحی ثابت |
| [S06](experiments/S06_implementation_noise/README.md) | نویز پیاده‌سازی (directiveهای placer) |
| [S07](experiments/S07_partial_reconfiguration/README.md) | DFX: اندازه‌ی partial در برابر RM و اندازه‌ی pblock |
| [S08](experiments/S08_configuration_time/README.md) | زمان کانفیگ: مدل datasheet + `calc_config_time` |
| [S09](experiments/S09_hardware_programming_time/README.md) | (با برد، هنوز اجرا نشده) زمان واقعی برنامه‌ریزی JTAG |
| [S10](experiments/S10_floorplan_compaction/README.md) | floorplan آگاه از پیکربندی: مساحت، شکل، هم‌ترازی و محل pblock |
| [S11](experiments/S11_synthesis_options/README.md) | همه‌ی گزینه‌های سنتز |
| [S12](experiments/S12_implementation_options/README.md) | همه‌ی گزینه‌های opt/power_opt/place/phys_opt/route (+ `Auto_n` مبتنی بر ML) |
| [S13](experiments/S13_timing_constraint/README.md) | جاروب قید کلاک |
| [S14](experiments/S14_real_designs/README.md) | IP واقعی (PicoRV32، SHA-256، AES): پیکربندی، تکثیر و ترکیب |
| [S15](experiments/S15_implementation_style/README.md) | سبک پیاده‌سازی: BRAM/LUTRAM/FF، DSP/LUT، SRL/FF |
| [S16](experiments/S16_io_clocking/README.md) | I/O، استاندارد I/O، کلاک و MMCM، UNUSEDPIN |
| [S17](experiments/S17_speed_temperature_grade/README.md) | درجه‌ی سرعت، دما و ولتاژ؛ xa/xq روی یک دای |
| [S18](experiments/S18_random_doe/README.md) | DoE تصادفی روی همه‌ی عوامل + کف نویز (داده‌ی ML) |
| [S19](experiments/S19_ai_guided_optimization/README.md) | **هوش مصنوعی**: مدل جانشین در برابر جست‌وجوی تصادفی |
| [S20](experiments/S20_dfx_alignment/README.md) | partial: ارتفاع و هم‌ترازی pblock، compression، reset |
| [S21](experiments/S21_all_bitstream_properties/README.md) | همه‌ی خواص bitstream با همه‌ی مقادیر مجاز |
| [S22](experiments/S22_ai_search_replicated/README.md) | جست‌وجوی هوشمند در برابر تصادفی، با ۳ تکرار مستقل |
| [S23](experiments/S23_floorplan_utilization/README.md) | floorplan در برابر utilization و دیوایس |
| [S24](experiments/S24_noise_under_floorplan/README.md) | نویز جایابی با و بدون floorplan |
| [S25](experiments/S25_design_revisions/README.md) | دو نسخه‌ی یک طراحی: چند frame عوض می‌شود؟ |
| [S26](experiments/S26_io_placement/README.md) | محل پایه‌های I/O نسبت به منطق |
| [S27](results/S27_compressors/report.md) | فشرده‌سازهای ادبیات روی بیت‌استریم‌های تولیدشده (`run.py compressors`، بدون Vivado) |
| [S28](results/S28_cafe_evaluation/README.md) | ارزیابی فریم‌ورک cafe روی ۱۱ طراحی و ۳ دیوایس (`cafe/eval/evaluate.py`) |

نقشه‌ی همه‌ی عوامل و این‌که هوش مصنوعی کجا کمک می‌کند: [`docs/factors_and_ai.md`](docs/factors_and_ai.md). تحلیل ML روی همه‌ی نتایج: `python3 experiments/run.py ml`.

```bash
source /tools/Xilinx/Vivado/<version>/settings64.sh
python3 experiments/run.py preflight
python3 experiments/run.py run all -j 2
python3 experiments/run.py summary
# انتشار نتایج: work/SNN_*/results/ -> results/SNN_*/ (همان کاری که برای این مخزن انجام شده)
python3 experiments/run.py publish all
```

## فریم‌ورک cafe

[`cafe/`](cafe/README.md) نتایج مطالعه‌ها را به یک ابزار تبدیل می‌کند. ابزار از RTL یا checkpoint سنتز شروع می‌کند و floorplanهای هم‌تراز با clock region را با یک مدل هزینه‌ی تحلیلی رتبه‌بندی می‌کند. این مدل بین طراحی‌ها و اندازه‌های مختلف pblock همبستگی بالایی با اندازه‌ی واقعی دارد، ولی **درون یک طراحی** فقط رتبه‌بندی تقریبی می‌دهد (Spearman میانه ۰٫۵۸ روی ۳۳ جفت S28؛ ارزان‌ترین تخمین فقط در ۶ از ۳۳ جفت واقعاً کوچک‌ترین بود). برای همین cafe چند کاندید را واقعاً در Vivado پیاده‌سازی می‌کند و کوچک‌ترین بیت‌استریم **بدون نقض timing** (WNS و WHS ≥ ۰؛ با `--timing no-worse` نه بدتر از baseline) را انتخاب می‌کند. خروجی شامل `best_pblock.xdc` کامل (pblock، پایه‌ها، IOSTANDARD و گزینه‌های bitstream)، یک اجرای تأیید روی همان فایل و تخمین زمان کانفیگ است.

**ارزیابی (S28):** روی ۱۱ طراحی و ۳ دیوایس، کاهش بیت‌استریم فشرده بدون نقض timing **حدود ۲۱٪** است (میانگین ۵ تکرار تازه؛ اجرای انتخاب‌شده‌ی تکی ۲۲٫۸٪ است ولی کمینه‌ی ۷ اجراست و کمی خوش‌بینانه است). بهترین directive خود Vivado به‌طور میانگین ۴٫۱٪ می‌دهد. روی داده‌ی خام تکرارهای تازه، پس از تصحیح Holm تفاوت در ۲۶ از ۳۳ جفت معنادار است (با Bonferroni ۲۱ از ۳۳)، و آزمون Wilcoxon جفتی روی همه‌ی جفت‌ها p ≈ 6e-7 می‌دهد. در ۱۸ از ۳۳ جفت WNS انتخاب cafe از baseline کمتر است ولی هیچ‌جا منفی نیست. سود از pblock هم‌تراز می‌آید، نه از محل پایه‌ها. کارزار دوم با کد فعلی همان نتیجه را داد (۲۳٫۱٪، تفاوت با کارزار اول p = 0.64) و اجرای تأیید روی `best_pblock.xdc` در هر ۳۳ جفت همان بایت‌ها را تولید کرد. با **پایه‌های ثابت و پراکنده** (مثل یک PCB واقعی) هم صرفه‌جویی ۲۴٫۱٪ است (۳۲ جفت). حالت پایه‌های دور از منطق در حال اجراست. زمان کانفیگ از اندازه حساب شده، نه روی برد. جزئیات: [`results/S28_cafe_evaluation`](results/S28_cafe_evaluation/README.md) و [بازتحلیل](results/S28_cafe_evaluation/reanalysis.md).

```bash
python3 -m cafe optimize --rtl top.v --top top --part xc7a100tcsg324-1 --clock clk=10 -k 6 -j 6 -o cafe_runs/x
```

## ساختار مخزن

```
README.md                       این فایل (خلاصه‌ی نتایج)
docs/
  analysis.md                   تحلیل عمیق ادبیات، مدل اندازه و زمان، ناسازگاری‌ها، خلأها
  references.md                 فهرست کامل منابع، نام فایل محلی، وضعیت دسترسی، مخزن‌های کد
  factors_and_ai.md             نقشه‌ی همه‌ی عوامل مؤثر -> مطالعه، و نقش هوش مصنوعی
data/                           داده‌ی استخراج‌شده از مستندات و مقالات (CSV، هر سطر با منبع)
literature_analysis/            تحلیل داده‌ی ادبیات
  analyze.py                    تحلیل جدول‌های vendor -> results/analysis.txt
  benchmark_frames.py           تحلیل frame بنچمارک Yan/Koch
  versatile_frames.py           تحلیل frame بیت‌استریم‌های VERSATILE
  results/                      خروجی‌ها
tools/
  bitstream_frames.py           parser فقط‌خواندنی بیت‌استریم Xilinx (FDRI، frame صفر/یکتا، gzip/xz)
experiments/                    آزمایش‌های Vivado
  README.md                     راهنمای اجرا
  run.py                        اجراکننده (preflight / run / report / summary / publish / ml / hw / compressors)
  summary.py                    جمع‌بندی بین‌مطالعه‌ای -> SUMMARY.md
  common/                       build.tcl، dfx.tcl، preflight.tcl، hw_program.tcl، lib.py، studylib.py
  rtl/                          top.v، top2.v، lane.v، real_top.v، dfx_*.v، hw_top.v، third_party/ (PicoRV32، SHA-256، AES)
  ml/analyze.py                 تحلیل یادگیری ماشین روی همه‌ی نتایج -> ml/results/
  S01_…/ … S26_…/               هر مطالعه: README.md (تعریف) و study.py
results/                        نتایج منتشرشده‌ی هر مطالعه (S01 تا S28، به‌جز S09) و SUMMARY.md
cafe/                           فریم‌ورک floorplan آگاه از پیکربندی (cafe/README.md)
tests/، cafe/tests/             تست‌ها (pytest؛ Vivado جعلی برای تست end-to-end)
work/                           (git نمی‌شود) خروجی خام Vivado هر نقطه
```

اجرای تحلیل ادبیات:

```bash
python3 literature_analysis/analyze.py
```

## محدودیت‌ها

- اندازه‌های 7z007S و 7z035 از u-boot آمده‌اند (هم‌دای 7z010 و 7z045 در UG585 جدول ۲۱-۲)؛ بقیه‌ی Zynq از UG585 v1.7.
- اعداد Koch و همکاران (gzip و دستگاه‌های vendor) از روی نمودار خوانده شده‌اند و تقریبی‌اند.
- مقاله‌ای پیدا نشد که رابطه‌ی «منابع ↔ اندازه‌ی بیت‌استریم کامل» را مستقیماً مدل کرده باشد. مرجع قطعی جدول‌های vendor و ساختار frame است.

## منابع

فهرست کامل، با DOI، نام فایل محلی و وضعیت دسترسی: [`docs/references.md`](docs/references.md)

فایل‌های PDF در این مخزن قرار داده **نشده‌اند**. مستندات vendor و مقالات IEEE و ACM حق نشر دارند (چند نسخه‌ی IEEE هم با لایسنس دانشگاهی دانلود شده‌اند). نام فایل محلی هر منبع در `docs/references.md` آمده است.

## مجوز

کد تحت [MIT](LICENSE) و داده و متن تحت [CC BY 4.0](LICENSE-data) منتشر می‌شوند. برای ارجاع: [`CITATION.cff`](CITATION.cff).
