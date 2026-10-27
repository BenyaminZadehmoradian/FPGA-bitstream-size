# تحلیل عمیق: اندازه‌ی بیت‌استریم و زمان کانفیگ

این سند جمع‌بندی تحلیلی کل مطالعه است: سازوکارها، مدل‌های کمّی، و جاهایی که منابع با هم سازگار یا ناسازگارند. داده‌ی خام در `data/` و `results/` است و منابع در [`references.md`](references.md).

دو نوع شواهد در این سند هست و همه‌جا مشخص شده‌اند:
- **[مستند]:** عددی که مستقیم از جدول vendor یا مقاله آمده است.
- **[تحلیل]:** نتیجه‌ای که از داده‌ها محاسبه شده است. اسکریپت هر تحلیل ادبیات در `literature_analysis/` و آزمایش‌های Vivado در `experiments/` است.

---

## ۱. جواب کوتاه

| سؤال | جواب | قطعیت |
|---|---|---|
| یک FPGA، دو RTL، بدون compression: اندازه عوض می‌شود؟ | **نه**، در AMD (7-series، UltraScale/US+) و Intel (Cyclone V، Cyclone 10 GX). **بله** در Lattice ECP5 (تا ۲۲–۲۵٪، وابسته به EBRهای مقداردهی‌شده). | بالا |
| یک FPGA، دو RTL، با compression؟ | **بله.** مقدار تغییر به نوع compression بستگی دارد (بخش ۴). | بالا |
| زمان کانفیگ برای یک FPGA و دو RTL؟ | بدون compression یکسان است. با compression فقط بخش وابسته به اندازه تغییر می‌کند؛ بخش ثابت هر دیوایس (۲۰ تا بیش از ۵۰۰ ms) ثابت می‌ماند. | بالا |
| نصف شدن منابع یعنی نصف شدن اندازه؟ | **نه.** اندازه تابع **دای فیزیکی** است، نه منابع اعلام‌شده‌ی پارت. | بالا |

---

## ۲. مدل اندازه‌ی بیت‌استریم کامل

### ۲.۱ ساختار

[مستند] بیت‌استریم کامل = تعداد frameهای دای × طول frame + overhead کوچک.

| خانواده | طول frame | منبع |
|---|---|---|
| Virtex-4 / Virtex-5 | ۴۱ کلمه | Sellers 2009؛ تأیید [تحلیل] روی بیت‌استریم‌های XC5VLX30 |
| 7-series | ۱۰۱ کلمه (۱۰۰ برای tileها + ۱ برای clock row) | Project X-Ray؛ تأیید [تحلیل] روی بیت‌استریم‌های Zynq |
| UltraScale | ۱۲۳ کلمه | UG570 |
| UltraScale+ | ۹۳ کلمه | UG570 |
| Virtex-II / Spartan-3 | وابسته به ارتفاع دیوایس (۵۳ تا ۱۲۶ کلمه در بنچمارک) | [تحلیل] از رجیستر FLR |

در UltraScale/US+ فرمول `(frames × words + overhead) × 32` برای هر ۴۳ دیوایس بیت‌به‌بیت درست است و overhead بین ۰.۰۰۳٪ تا ۰.۰۷٪ است.

### ۲.۲ اندازه تابع دای است، نه پارت

[مستند] پارت‌هایی که دای مشترک دارند، دقیقاً هم‌اندازه‌اند:

| خانواده | پارت‌های هم‌اندازه | نسبت منابع منطقی بزرگ‌ترین به کوچک‌ترین |
|---|---|---|
| Artix-7 / Spartan-7 | 7S50، 7A15T، 7A35T، 7A50T | 52,160 / 16,640 LC = **3.1×** |
| Cyclone 10 GX | GX085، GX105، GX150، GX220 | حدود **2.6×** (بر اساس نام پارت) |
| Kintex UltraScale | KU025، KU035، KU040 | — |
| UltraScale+ | AU20P، AU25P، KU3P، KU5P | — |
| Cyclone II | EP2C15، EP2C20 | [تحلیل] فایل .sof هر دو ۴۷۵,۷۱۵ بایت |
| ECP5 | LFE5-12، LFE5-25 | 24K / 12K LUT = **2×** |

[تحلیل] اگر برای هر دای بزرگ‌ترین پارت را مبنا بگیریم، در 7-series (۱۲ دای مستقل) بیت به‌ازای هر slice بین **۱,۸۰۰ تا ۲,۷۰۰** است (میانگین حدود ۲,۱۰۰). پس بیت‌استریم با «سیلیکون دای» متناسب است.

مدل‌های چندمتغیره (slice + BRAM + DSP + IO) به‌خاطر هم‌خطی منابع ضریب‌های بی‌معنی (منفی) می‌دهند و قابل استفاده نیستند. نتیجه‌ی قابل اعتماد فقط همین نسبت تقریبی به‌ازای slice است.

### ۲.۳ استثناها و شرط‌ها

| مورد | اثر | منبع |
|---|---|---|
| ECP5: EBR مقداردهی‌شده | +۲۲ تا ۲۵٪ حتی بدون compression | TN-02039 جدول ۴.۱ |
| CRC به‌ازای هر frame (Xilinx) | +۴.۳٪ (۴۱۸,۴۹۶ → ۴۳۶,۴۴۴ بایت) | Yan 2017، تأیید [تحلیل] |
| نسخه‌ی ابزار (Intel) | اندازه‌ی «ثابت» فقط برای یک نسخه‌ی Quartus ثابت است | Cyclone V و Cyclone 10 GX Datasheet |
| هدر فایل `.bit` | چند بایت اختلاف (نام طراحی، تاریخ) | [تحلیل] بنچمارک Virtex-5: 1,046,822 تا 1,046,828 بایت با payload یکسان |

[تحلیل] در بنچمارک عمومی Koch، payload پیکربندی (FDRI) برای همه‌ی طراحی‌های یک دیوایس **دقیقاً یکسان** است:
- XC5VLX30: هفت طراحی، همه ۱,۰۴۵,۶۶۴ بایت
- XC3S1000: پنج طراحی، همه ۴۰۲,۳۸۴ بایت
- XC2V1000: پنج طراحی، همه ۵۱۰,۰۷۲ بایت

[تحلیل] **شاهد مستقیم از Vivado مدرن** (پروژه‌ی منتشرشده‌ی VERSATILE، Vivado، XC7Z020، [`results/versatile_frames.csv`](../literature_analysis/results/versatile_frames.csv)):
- پنج پیکربندی کامل با ماژول‌های متفاوت (Layer4-1 تا Layer4-5): **هر پنج فایل `.bin` دقیقاً ۴,۰۴۵,۵۶۴ بایت** = ۳۲,۳۶۴,۵۱۲ بیت، یعنی عیناً عدد UG585 برای 7z020. محتوای هر پنج فایل متفاوت است (md5 متفاوت).
- پنج بیت‌استریم partial همان ناحیه: همه ۱,۲۳۸,۳۰۸ بایت (۳۰۶۴ frame)، با وجود ۲۰۹۲ تا ۲۱۷۰ slice استفاده‌شده.
- ولی **محتوا** کمی فرق دارد: frameهای غیرصفر کامل ۳۴.۹ تا ۳۵.۱٪، gzip ۱۰.۵ تا ۱۰.۷٪؛ در partial، frameهای یکتا ۴۱.۰ تا ۴۱.۸٪ و gzip ۲۳.۳ تا ۲۴.۲٪. یعنی با compression اختلاف چند درصدی پیدا می‌شود.
- Wang 2021 هم صریحاً می‌گوید: «No matter what the circuit function to be configured is… the configuration data describes all resources… to the same type of FPGA devices, the size of configuration data is the same» و برای XCZU9EG، ۶,۶۲۷,۱۸۰ کلمه (۲۱۲,۰۶۹,۷۶۰ بیت) داده‌ی FDRI گزارش می‌کند.

---

## ۳. چرا «نصف منابع، نصف اندازه» برقرار نیست

1. **دای مشترک:** پارت کوچک‌تر همان دای را دارد و فقط ابزار استفاده را محدود می‌کند. اندازه یکسان است، با منابع ۲ تا ۳ برابر کمتر.
2. **ترکیب منابع:** بین دای‌های مستقل، BRAM و DSP و IO و ترنسیور با نسبت‌های متفاوت رشد می‌کنند. مثلاً 7A100T → 7A200T: منطق ۲.۱۲×، BRAM ۲.۷×، بیت‌استریم ۲.۵۴×.
3. **عدد ثابت ندارد:** بیت به‌ازای هر Logic Cell اعلام‌شده بین ۲۸۰ تا ۱,۰۵۰ است، و حتی به‌ازای slice دای واقعی بین ۱,۸۰۰ تا ۲,۷۰۰.

در ECP5، که 25، 45 و 85 دای‌های مستقل دارند، رابطه تقریباً خطی است: payload به نسبت ۱ : ۱.۷۹ : ۳.۳۷ و LUT به نسبت ۱ : ۱.۸۳ : ۳.۵۰.

---

## ۴. سازوکار compression: دو خانواده‌ی کاملاً متفاوت

### ۴.۱ حذف frameهای تکراری (Xilinx `BITSTREAM.GENERAL.COMPRESS`)

[مستند] Xilinx از multiple frame write استفاده می‌کند: هر frame یکتا یک بار نوشته می‌شود و نسخه‌های تکراری با دستور MFWR.

[تحلیل] روی ۱۱ بیت‌استریم partial بنچمارک Yan (Zynq، یک ناحیه‌ی ثابت با ۱,۰۳۵ frame) این مدل دقیقاً برقرار است:

| ماژول | Slice Distribution | frame یکتا | فشرده با Xilinx | gzip | xz |
|---|---|---|---|---|---|
| loopback | 2.5% | 11.5% | 19.8% | 0.84% | 0.57% |
| blank | 5.1% | 11.8% | 20.8% | 0.71% | 0.47% |
| crc | 6.4% | 21.2% | 28.0% | 1.57% | 1.24% |
| fifo | 7.0% | 20.6% | 27.9% | 1.67% | 1.32% |
| des | 22.6% | 24.8% | 31.6% | 4.00% | 3.37% |
| cordic | 27.6% | 27.8% | 34.1% | 3.84% | 3.16% |
| addsub | 29.1% | 27.3% | 33.7% | 4.20% | 3.51% |
| div | 34.3% | 27.1% | 33.6% | 4.15% | 3.42% |
| dct | 63.1% | 28.0% | 34.1% | 8.95% | 7.69% |
| aes | 66.8% | 28.0% | 34.1% | 10.94% | 9.59% |
| aesi | 98.5% | 28.0% | 34.1% | 16.50% | 14.49% |

نتیجه‌ها:
- اندازه‌ی فشرده با Xilinx = frameهای یکتا + حدود ۶ تا ۸ واحد درصد overhead دستورهای MFW. این برای هر ۱۱ ماژول برقرار است.
- frameهای یکتا بعد از حدود ۲۵٪ Slice Distribution در **۲۹۰ frame (۲۸٪) اشباع** می‌شوند. از آن به بعد خروجی Xilinx compression دیگر به طراحی بستگی ندارد.
- همبستگی Xilinx compression با Slice Distribution فقط r = 0.69 است (به‌خاطر اشباع).
- در ناحیه‌ی کاملاً اشغال‌شده هم فقط ۷۱ از ۱,۰۳۵ frame صفرند، ولی ۷۴۵ frame تکراری‌اند. پس تکرار فقط از frameهای خالی نمی‌آید.

نتایج مشابه در منابع دیگر:
- **Martina 2006 (XCV300):** ابزار Xilinx روی Cordic با ۲۴٪ منطق به ۹۵.۵٪ می‌رسد، و روی Mac1 با ۳٪ منطق به ۵۷.۹٪. در Virtex قدیمی اشباع در حدود ۹۶ تا ۱۰۰٪ است، نه ۳۴٪.
- **Sellers 2009:** طراحی‌ای با ۲.۴٪ slice هنوز ۱۰ تا ۲۱٪ بیت‌استریم را لازم دارد، چون هر frame چند slice را پوشش می‌دهد و routing از frameهای بیشتری عبور می‌کند. خود مقاله می‌نویسد وقتی منابع کاملاً استفاده شده‌اند، frameهای مشابه کمی هست و سود compression حداقل است.
- [تحلیل] **بنچمارک کامل Koch، با ≥۹۰٪ LUT:** frameهای یکتا ۶۶ تا ۸۸٪ کل‌اند. پس multiple frame write روی یک دیوایس پر حداکثر ۱۲ تا ۳۴٪ کم می‌کند.

### ۴.۲ فشرده‌سازی محتوا (Intel، Lattice، Versal، ZIP، LZ و arithmetic)

[تحلیل] این نوع، برخلاف ۴.۱، **اشباع نمی‌شود** و تقریباً با مقدار اطلاعات طراحی متناسب است:
- **ناحیه‌ی partial Zynq:** همبستگی gzip با LUT% برابر r = 0.98 و با Slice Distribution برابر r = 0.99؛ تقریباً `gzip% ≈ 0.5 + 0.23 × LUT%`.
- **بیت‌استریم کامل در utilization بالا (XC5VLX30، ۵۵ تا ۹۸٪ LUT):** gzip از ۲۵ تا ۴۷٪؛ همبستگی با LUT فقط r = 0.62. در این ناحیه **محتوای طراحی** از درصد utilization مهم‌تر است.
- [مستند] **Stefan 2008 (XC4VLX25):** بعد از حذف frameهای خالی، ۸ طراحی از ۱۲.۱٪ تا ۵۰.۵٪ فشرده شدند (روش apc6x3).
- [مستند] **Cyclone V Handbook:** کاهش ۳۰ تا ۵۵٪، بسته به طراحی.

### ۴.۳ محتوای BRAM

- [مستند] Koch 2007: داده‌ی preload RAM به‌طور متوسط حدود ۱۴٪ بیت‌استریم است و اغلب آنتروپی بالایی دارد.
- [تحلیل، از UG380 جدول ۵-۲۲] در Spartan-6 frameهای Type 1 (BRAM) از **۱۶٪ (LX150) تا ۲۲٪ (LX4)** کل بیت‌استریم‌اند ([`data/amd_spartan6_bitstream.csv`](../data/amd_spartan6_bitstream.csv)). UG380 گزینه‌ی BitGen `INIT_SKIP` را هم معرفی می‌کند که مقداردهی BRAM را حذف می‌کند؛ یعنی این بخش تنها بخش «وابسته به محتوا»ی بزرگی است که ابزار اجازه‌ی حذفش را می‌دهد.
- [تحلیل] اثر BRAM به **محتوای** مقداردهی بستگی دارد، نه به درصد استفاده:
  - Spartan-3 RC5 با ۱۰۰٪ RAM: بدترین نسبت gzip (۵۳٪)
  - Virtex-5 SoC با ۶۲٪ RAM: بهترین نسبت (۲۵٪)
- [مستند] در ECP5 داده‌ی EBR اصلاً فشرده نمی‌شود.

---

## ۵. یک طراحی روی دیوایس‌های مختلف

[مستند] Sellers 2009، یک طراحی کوچک روی ۷ دیوایس Virtex-4 (constrained base، `-g compress`):

| دیوایس | FX12 | LX25 | SX35 | LX60 | SX55 | LX200 | FX140 |
|---|---|---|---|---|---|---|---|
| درصد از بیت‌استریم کامل | 32.9% | 21.5% | 17.7% | 17.5% | 15.8% | 14.2% | 14.2% |

نتیجه: وقتی طراحی ثابت است، **درصد** فشرده‌سازی با بزرگ شدن دیوایس بهتر می‌شود.

**[تحلیل] اندازه‌ی مطلق** (درصدهای Sellers × طول بیت‌استریم کامل از UG071 جدول ۷-۱: `(config_frames × 41 + 1312) × 4` بایت). داده: [`data/sellers_absolute_sizes.csv`](../data/sellers_absolute_sizes.csv)

| دیوایس | کامل (KB) | `-g compress` (constrained) | BCuPR (constrained) |
|---|---|---|---|
| FX12 | 582 | 191 KB | 139 KB |
| LX25 | 955 | 205 KB | 98 KB |
| SX35 | 1672 | 296 KB | 105 KB |
| LX60 | 2163 | 379 KB | 129 KB |
| SX55 | 2776 | 439 KB | 113 KB |
| FX140 | 5842 | 830 KB | 136 KB |
| LX200 | 6270 | 890 KB | 149 KB |

- ادعای «اندازه‌ی مطلق تقریباً ثابت» فقط برای **BCuPR** (حذف frame) درست است: ۹۸ تا ۱۴۹ KB روی دیوایس‌هایی که ۱۱ برابر اختلاف اندازه دارند.
- برای `-g compress` خود Xilinx (MFW) **درست نیست**: اندازه‌ی مطلق با دیوایس ۴.۷ برابر رشد می‌کند (۱۹۱ تا ۸۹۰ KB) و تقریباً ۱۴٪ از دای بزرگ ثابت می‌ماند. علت: در MFW هر frame خالی هنوز آدرس و دستور می‌خواهد، پس سربار با تعداد frameهای دای رشد می‌کند.
- نتیجه‌ی عملی: با compression استاندارد Vivado/ISE، یک طراحی کوچک روی دیوایس بزرگ‌تر **همچنان** بیت‌استریم بزرگ‌تری دارد؛ فقط کف آن حدود ۱۴٪ دای است.

---

## ۶. مدل زمان کانفیگ

### ۶.۱ مدل

```
T  ≈  T_fixed(die)  +  S_transfer / BW_link        (اگر لینک گلوگاه باشد)
T  ≥  T_fixed(die)  +  S_uncompressed / BW_CRAM     (سقف نوشتن داخلی یا decompression)
```

- `S_transfer`: اندازه‌ای که واقعاً منتقل می‌شود (با compression، اندازه‌ی فشرده).
- `T_fixed`: پاک کردن حافظه‌ی کانفیگ (house-cleaning)، بارگذاری firmware (در Agilex)، و startup. این بخش به **دای** بستگی دارد، نه به طراحی.

### ۶.۲ شواهد

**[تحلیل] Meyer 2011 (Spartan-6 LX45T):** برازش خطی روی سه اندازه (۱۴۵۰، ۹۲۰ و ۳۱۴ KB):

| حالت | T_fixed | پهنای باند برازش‌شده | پهنای باند اسمی | بیشینه‌ی خطا |
|---|---|---|---|---|
| SPI x1 CR40 | 28.0 ms | 5.49 MB/s | ~5 MB/s | 0.4 ms |
| SPI x2 CR40 | 29.5 ms | 11.0 MB/s | ~10 MB/s | 0.0 ms |
| SPI x4 CR40 | 30.7 ms | 21.8 MB/s | ~20 MB/s | 0.2 ms |
| SPI x4 CR2 | 26.7 ms | 1.10 MB/s | ~1 MB/s | 5.2 ms |

مدل تقریباً کامل برقرار است. پهنای باند حدود ۱۰٪ بیشتر از مقدار اسمی است، که با تلورانس اسیلاتور داخلی سازگار است. بخش ثابت حدود ۲۰ تا ۳۰ ms است. همین توضیح می‌دهد چرا کاهش زمان کمتر از کاهش اندازه است.

**[تحلیل] Agilex 7 (جدول ۱۵):** بخش ثابت **بزرگ است و با دای رشد می‌کند**:

| دیوایس | اندازه‌ی worst-case | T_fixed (AS x4) | T_fixed (AVST x32) |
|---|---|---|---|
| AGF008 | 293 Mb | 142 ms | 156 ms |
| AGF012/014 | 511 Mb | 220 ms | 144 ms |
| AGF019/023 | 628 Mb | 368 ms | 348 ms |
| AGF022/027 | 928 Mb | 388 ms | 365 ms |
| AGI035/040 | 1436 Mb | 488 ms | 537 ms |

تقریباً `T_fixed ≈ 84 ms + 0.31 ms × Mb` (r ≈ 0.93؛ داده‌ی محدود، چون Intel چند دیوایس را در یک ردیف آورده است). پهنای باند برازش‌شده‌ی AS x4 بین ۶۸ تا ۸۴ MB/s است، در برابر ۸۳ MB/s اسمی. نتیجه: روی Agilex بخش بزرگی از زمان کانفیگ **به طراحی ربطی ندارد**.

**[مستند] بقیه‌ی شواهد:**
- **Cyclone V جدول ۶۶:** «حداقل زمان» Intel دقیقاً `bits / (width × clock)` است (مثلاً A9: جدول ۲۵۷ ms، فرمول ۲۵۷.۲ ms). یعنی بخش ثابت را در نظر نمی‌گیرد.
- **Koch 2007:** اگر حافظه کند باشد، `d_conf = min(d_FPGA, d_MEM / r)`. ولی بخش‌های کم‌فشرده (مثل BRAM init) پورت را متوقف می‌کنند: در مثال مقاله، نسبت ۴۹٪ فقط **۱۵٪** کاهش زمان داد. با حافظه‌ی سریع، compression هیچ سودی در زمان ندارد.
- **Versal (UG909):** decompression پهنای باند را به ۲.۵۶ تا ۳.۲ GB/s محدود می‌کند، پس روی DDR یا PCIe، image غیرفشرده سریع‌تر است.
- **Agilex:** برای فایل‌های کوچک گلوگاه decompression است و رابط سریع‌تر تقریباً بی‌اثر است.
- **Agilex 5 (Intel 813773، جدول ۱۷، نسخه‌ی PDF):** ⚠️ **اصلاح:** در دور قبل گمان کرده بودم سه ردیف ۳.۱، ۱۲.۱ و ۱۵ MB سه دیوایس مختلف‌اند. نسخه‌ی PDF نشان می‌دهد این‌ها **سه اندازه‌ی فایل (سه طراحی) روی یک گروه دای** (A5E043/052/065) هستند. این برای سؤال اصلی حتی مفیدتر است: **روی یک دیوایس، فقط به‌خاطر طراحی**، زمان کانفیگ AS x4 از ۲۲۰ تا ۳۵۰ ms تغییر می‌کند. Intel صریحاً می‌گوید «higher logic utilization with randomized logic patterns produces larger configuration file sizes». برازش (`[تحلیل]`):

  | گروه دای | حالت | بخش ثابت | شیب | 
  |---|---|---|---|
  | A5E005B/007B (۱ تا ۲.۳ MB) | AS x4 | ۳۶ ms | ۲۳ ms/MB |
  | A5E008/013 (۱ تا ۴ MB) | AS x4 | ۱۱۰ ms | ۱۰ ms/MB |
  | A5E008/013 | AVST x16 | ۷۰ ms | **صفر** (۷۰ ms برای ۱، ۲ و ۴ MB) |
  | A5E043/052/065 (۳.۱ تا ۱۵ MB) | AS x4 | ۱۸۶ ms | ۱۱ ms/MB |
  | A5E043/052/065 | AVST x16 | ۱۱۰ ms | ۳.۴ ms/MB |

  دو نتیجه: (۱) بخش ثابت با دای رشد می‌کند (۳۶ → ۱۱۰ → ۱۸۶ ms در AS x4)؛ (۲) با رابط سریع (AVST x16) روی A5E008، زمان **کاملاً مستقل از طراحی** است، چون گلوگاه decompression و نوشتن همان تعداد بیت CRAM است.
- **PG213 (UltraScale+ PCIe Tandem):** زمان‌های جدول ۱ دقیقاً `bits / (16 × 50 MHz)` هستند (AU25P: ۱۱۷.۷ Mb → ۱۴۷.۲ ms؛ VU9P: ۶۱۱.۶ Mb → ۷۶۴.۵ ms) و صریحاً **TPOR را شامل نمی‌شوند**؛ پس مثل Cyclone V فقط بخش انتقال‌اند. نکته‌ی مهم‌تر: Tandem Stage 1 روی سه دیوایس با اندازه‌ی ۵.۲ برابر متفاوت تقریباً ثابت است (۱۴.۴ تا ۱۷.۶ Mb)، چون اندازه‌ی یک بیت‌استریم **partial** تابع ناحیه است، نه دای. ([`data/amd_tandem_pg213.csv`](../data/amd_tandem_pg213.csv))
- **بخش ثابت رسمی AMD (datasheetها، [`data/amd_powerup_timing.csv`](../data/amd_powerup_timing.csv)):**

  | خانواده | `TPL` (پاک‌سازی حافظه، حداکثر) | `TPOR` (min/max) | تلورانس CCLK داخلی |
  |---|---|---|---|
  | Spartan-6 (DS162) | ۴ ms (‎-1L: ۵) | ۵ / ۳۰ تا ۴۰ ms | ±۵۰٪ |
  | Artix/Kintex/Virtex-7 (DS181–183) | ۵ ms | ۱۰ / ۵۰ ms | ±۵۰٪ |
  | Kintex UltraScale+ (DS922) | ۷.۵ ms (KU19P: ۸.۵) | ۰ / ۶۵ ms (با POR_OVERRIDE: ۵ / ۱۵) | ±۱۵٪ |
  | Virtex UltraScale+ (DS923) | ۸.۵ ms (VU19P: **۱۲**) | ۰ / ۶۵ ms | ±۱۵٪ |

  - `TPL` (پاک کردن حافظه‌ی کانفیگ) با دای رشد می‌کند (بزرگ‌ترین دای‌ها مقدار جدا دارند) ولی کوچک است. بخش بزرگ‌تر `TPOR` است که به ramp تغذیه بستگی دارد، نه به طراحی.
  - برازش Meyer روی Spartan-6 (۲۰ تا ۳۱ ms ثابت) **داخل بازه‌ی رسمی** `TPOR + TPL` (حدود ۵ تا ۴۴ ms) است. ✅
  - پهنای باند برازش‌شده‌ی Meyer حدود ۱۰٪ بالاتر از اسمی بود؛ تلورانس ±۵۰٪ CCLK داخلی Spartan-6 این را کاملاً توضیح می‌دهد. در UltraScale+ تلورانس ±۱۵٪ است، پس پیش‌بینی زمان دقیق‌تر است.

### ۶.۳ مسیر سیستم (partial reconfiguration)

| مطالعه | یافته |
|---|---|
| Papadimitriou 2011 | CF به PPC: ۰.۳۳ MB/s، در برابر ۶۴ MB/s تئوری. «throughput را نمی‌شود فقط از پهنای باند پورت حساب کرد.» |
| Claus 2008 | کنترلر OPB HWICAP خود Xilinx: ۴.۸ تا ۵.۱ MB/s؛ PLB ICAP: ۸۹.۹ MB/s (V2P) و ۲۹۵.۴ MB/s (V4) |
| Olivito | ۲.۵ تا ۲۹۰۰ ms/MB (حدود ۱۰۰۰ برابر اختلاف) |
| Liu 2009 | DMA کاملاً streaming: حدود ۳۹۹ MB/s؛ با compression، throughput مؤثر تا ۱۲۰۳ MB/s |
| Beckhoff 2014 | ۷۳ تا ۹۷ MB/s؛ نسبت فشرده‌سازی با utilization منطق و routing همبستگی دارد |
| Duhem 2012 (IET CDT) | Virtex-5، partial ۹۷,۶۷۶ B: xps_hwicap ۷۲.۸ ms (۱.۳ MB/s) → FaRM ۰.۷۳ ms (۱۲۸ MB/s) → FaRM+O-RLE ۰.۵۴ ms؛ با preload و ICAP ۲۰۰ MHz: ۸۰۰ MB/s. یعنی **یک بیت‌استریم، ۱۰۰ برابر اختلاف زمان** فقط به‌خاطر کنترلر. |
| Bonamy 2012 (UPaRC، DATE) | ICAP ۳۶۲.۵ MHz: ۱.۴۴ GB/s برای ۲۴۷ KB ولی ۱.۱۴ GB/s برای ۶.۵ KB (۷۸.۸٪ تئوری) → سربار ثابت حدود ۱ µs به‌ازای هر reconfiguration |
| **Ibrahim 2025 (VERSATILE، TRETS)** | XC7Z020، سه ناحیه (۵۳۴، ۷۹۹، ۱۲۳۸ KB). برازش `[تحلیل]`: PCAP ۱۲۴ MB/s، ICAP+DMA ۴۰۰ MB/s، VERSATILE ۱۳۶۰ MB/s؛ **عرض از مبدأ در هر سه تقریباً صفر** (۰ تا ۰.۰۵ ms). یعنی در partial reconfiguration زمان دقیقاً متناسب با اندازه است و بخش ثابتِ کانفیگ کامل وجود ندارد. |

---

## ۷. ناسازگاری‌ها و ظرافت‌ها

1. **«اندازه ثابت است»** فقط برای بیت‌استریم کامل، بدون compression، با یک مجموعه گزینه‌ی ثابت و یک نسخه‌ی ابزار درست است. ECP5 حتی در این شرایط هم استثناست.
2. **جدول اندازه‌ی Agilex** worst-case است. فایل واقعی می‌تواند چند برابر کوچک‌تر باشد: AGF008 با worst-case ۲۹۳ Mb (حدود ۳۶.۶ MB)، در جدول زمان با فایل‌های ۱۰.۷ و ۱۹.۵ MB آمده است.
3. **اشباع compression خود Xilinx** بین نسل‌ها فرق می‌کند: Virtex قدیمی حدود ۹۶ تا ۱۰۰٪ (Martina)، Zynq در یک ناحیه‌ی partial حدود ۳۴٪ (Yan). فرضیه: در 7-series داده‌ی BRAM content روی bus جداگانه است و در ناحیه‌ای بدون BRAM مقداردهی‌شده frameهای یکسان زیادی تولید می‌کند. این **تأیید نشده** است.
4. **utilization شاخص ضعیفی** برای compression در ناحیه‌ی بالاست (r = 0.62)، ولی در کل بازه شاخص قوی (r ≈ 0.98). ⚠️ داده‌ی Iša 2017 (بخش ۱۱.۳) نشان می‌دهد این همبستگی بین طراحی‌های **ناهمگن** برقرار نیست.
5. **در جدول Dandalis** اندازه‌ی FFT-256 ۳۰ بیت کمتر از بقیه‌ی طراحی‌های همان دیوایس است، که احتمالاً اشتباه تایپی است.

---

## ۸. کد و داده‌ی منتشرشده‌ی مقالات

| مخزن | مقاله / کاربرد | وضعیت |
|---|---|---|
| [jian1/lossless-compression-decoders](https://github.com/jian1/lossless-compression-decoders) | Yan et al., TVLSI 2017 (مرجع [45] مقاله). شامل ۲۸ بیت‌استریم کامل بنچمارک Koch (ReCoNets) و ۳۳ بیت‌استریم partial | ✅ موجود؛ در این تحلیل استفاده شد |
| [FPGA-Research-Manchester/byteman](https://github.com/FPGA-Research-Manchester/byteman) | Manev, Powell, Mätas, Koch, *byteman: A Bitstream Manipulation Framework*, FPT 2022. پشتیبانی از 7-series، UltraScale و UltraScale+ | ✅ موجود |
| [vipinkmenon/zycap](https://github.com/vipinkmenon/zycap) | ZyCAP (Vipin & Fahmy)، کنترلر PR برای Zynq | ✅ موجود |
| [f4pga/prjxray](https://github.com/f4pga/prjxray) | مستندات frameهای 7-series | ✅ موجود |
| [f4pga/prjuray](https://github.com/f4pga/prjuray) | مستندات UltraScale+ | ✅ موجود |
| [YosysHQ/prjtrellis](https://github.com/YosysHQ/prjtrellis) | مستندات بیت‌استریم ECP5 | ✅ موجود |
| [Ravenslofty/mistral](https://github.com/Ravenslofty/mistral) | بیت‌استریم Cyclone V | ✅ موجود |
| [Xilinx/RapidWright](https://github.com/Xilinx/RapidWright) | ابزار رسمی AMD برای کار با طراحی و بیت‌استریم | ✅ موجود |
| GoAhead (Beckhoff, Koch) | در [سایت دانشگاه اسلو](https://mn.uio.no/ifi/english/research/projects/cosrecos/goahead)، نه GitHub | 🟡 |
| DyRACT (Vipin & Fahmy, FPL 2014)، BitMan (Pham, Horta, Koch) | مخزن عمومی پیدا نشد | ❌ |
| reconets.de (بنچمارک Koch) | سایت اصلی در دسترس نیست؛ فایل‌ها در مخزن Yan موجودند | 🟡 |

---

## ۹. خلأها و داده‌ی لازم برای بستن آن‌ها

| خلأ | چه چیزی لازم است |
|---|---|
| ~~اندازه‌ی مطلق فشرده در Sellers~~ | ✅ بسته شد با UG071 (بخش ۵) |
| ~~تأیید ۴۱ کلمه برای XC5VLX30~~ | ✅ بسته شد با UG191 |
| ~~house-cleaning رسمی Spartan-6~~ | ✅ بسته شد با DS162 (بخش ۶.۲) |
| ~~نگاشت جدول زمان Agilex 5~~ | ✅ بسته شد با 813773؛ تفسیر قبلی اصلاح شد |
| ~~TPOR/TPL در 7-series و UltraScale+~~ | ✅ بسته شد با DS181–183 و DS922/923 |
| `TPL` به‌ازای دیوایس در 7-series (آیا برای 7A12T و 7V2000T یکی است؟) | datasheet فقط حداکثر ۵ ms را می‌دهد؛ نیاز به اندازه‌گیری |
| اشباع ۳۴٪ در Zynq: آیا از frameهای BRAM content است؟ | مطالعه‌ی S04 در `experiments/` |
| زمان کانفیگ واقعی دو RTL روی یک دیوایس مدرن (نه از جدول) | اندازه‌گیری روی سخت‌افزار، مثلاً با DONE pin و اسیلوسکوپ |

---

## ۱۰. ادبیات تکمیلی (جست‌وجوی عمیق‌تر)

| منبع | چه می‌گوید | وضعیت دسترسی |
|---|---|---|
| **PG213** – UltraScale+ PCIe Integrated Block، جدول *Example Bitstream Size and Configuration Times* | اندازه‌ی کامل AU25P/KU15P/VU9P و Tandem Stage 1 تقریباً ثابت (بخش ۶.۲) | ✅ وب |
| **UG909 v2022.1**، بخش *Configuration Time* | «The speed of configuration is directly related to the size of the partial BIT file»؛ پهنای باند پورت‌ها: ICAP/MCAP ۶.۴ Gb/s (SSI: ۴.۰)، QSPI ۵۰۰ Mb/s، JTAG ۶۶ Mb/s (SSI: ۲۰) | ✅ (نسخه‌ی ۲۰۲۶.۱ در پوشه) |
| **Lai et al. 2025**، *An Improved LZO Compression Algorithm for FPGA Configuration Bitstream Files*، CMC 82(2)، DOI 10.32604/cmc.2025.058688 | LZO بهبودیافته روی XC7VX690T، XC7K325T، XC5VFX130T، XC4VX55؛ نسبت فشرده‌سازی زیر ۵۰٪؛ کد منتشر نشده | ✅ دسترسی آزاد |
| **Iša & Matoušek**، DDECS 2017 | بخش ۱۱.۳ | ✅ در پوشه |
| **Ibrahim, Pillement, Pinna, Le Nours**، *VERSATILE*، ACM TRETS 18(3) 2025 | بخش ۱۱.۱ | ✅ در پوشه + مخزن GitLab |
| **PRCC** (Papadimitriou، TUC) | ماشین‌حساب وب مدل P1؛ ورودی‌ها: نوع حافظه، باس، cache، اندازه‌ی partial | ✅ وب |
| **Wang, Kang, Feng, Li, Wu, Xing**، *Lossless Compression of Bitstream Configuration Files: Towards FPGA Cloud*، IEEE ISPA/BDCloud 2021، DOI 10.1109/ISPA-BDCloud-SocialCom-SustainCom52081.2021.00192 | بخش ۱۱.۲ | ✅ در پوشه |
| **Duhem, Muller, Lorenzini**، IET CDT 6(2) 2012، DOI 10.1049/iet-cdt.2011.0033 | بخش ۱۱.۴ | ✅ در پوشه |
| **Bonamy et al.**، *UPaRC*، DATE 2012 | ۱.۴۳۳ GB/s بدون compression؛ X-MatchPRO ۷۴.۲٪ صرفه‌جویی | ✅ وب (DATE archive) |
| **Abdelhadi & Lemieux**، *Configuration Bitstream Reduction … by Enumerating LUT Input Permutations*، ReConFig 2011 | حذف ⌊log₂(k!)⌋ بیت از هر LUT (۶-LUT: ۱۴٪ از بیت‌های LUT)؛ می‌گوید «the majority of the configuration bits are dedicated for routing» | ✅ وب |

[تحلیل] هیچ‌کدام از منابع جدید با نتیجه‌ی اصلی تناقض ندارند: اندازه‌ی کامل غیرفشرده تابع دای است؛ اندازه‌ی partial تابع ناحیه؛ و هر compression (MFW یا LZ) وابسته به طراحی است.

---

## ۱۱. تحلیل عمیق مقالات جدید

### ۱۱.۱ VERSATILE (Ibrahim et al., TRETS 2025) + مخزن کد

- [مستند] جدول ۶: پنج ماژول LeNet با ۲۰۹۲ تا ۲۱۷۰ slice در یک ناحیه‌ی ۲۴۰۰ slice: «Since all RMs are part of the same RR, the size of all partial bitstreams is identical, totaling 1,238,312 bytes, even if not all resources are used.»
- [مستند] جدول ۱: یک ناحیه‌ی **هم‌شکل و هم‌مکان** (۵۰۰ slice، ۱۰ BRAM) روی Artix-7 100T برابر ۳۸۲,۱۷۲ بایت و روی Kintex-7 325T برابر ۵۶۴,۹۸۸ بایت است. یعنی حتی بیت‌استریم partial هم به چیدمان ستون‌ها و ارتفاع clock region دای بستگی دارد، نه فقط به تعداد منابع.
- [تحلیل] زمان در برابر اندازه (جدول ۴) کاملاً خطی و با عرض از مبدأ صفر است (بخش ۶.۳).
- [مستند] انرژی به‌ازای KB: PCAP ۰.۷۴۸، ICAP+DMA ۰.۴۰۴، VERSATILE ۰.۳۶۶ µJ/KB. پس انرژی reconfiguration هم با اندازه‌ی بیت‌استریم (یعنی ناحیه) مقیاس می‌شود.
- [مستند] ICAP بالای ۳۵۰ MHz روی بعضی بردها (PYNQ) هنگ می‌کند؛ سقف عملی ۱.۴ GB/s است.
- **مخزن:** [gitlab.univ-nantes.fr/…/versatile-very-fast-partial-reconfiguration-controller](https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller) (۴۱۷ MB). README عملاً خالی است، ولی فایل پروژه‌ی Vivado شامل **۱۰ بیت‌استریم واقعی** است که در بخش ۲.۳ تحلیل شد.

### ۱۱.۲ Wang et al., ISPA 2021 (FPGA Cloud)

- [مستند] ۸ طراحی مختلف (پارتیشن‌های یک CNN) روی ZCU102: **همه ۲۵.۲ MB**؛ پس از فشرده‌سازی ۵.۵۳ تا ۵.۹۲ MB (نسبت بخش داده ۲۱.۹ تا ۲۳.۵٪).
- [مستند] ۸ طراحی روی Alveo U280: **همه ۴۴.۳ MB**؛ فشرده ۱۰.۲۷ تا ۱۱.۱۴ MB (۲۳.۲ تا ۲۵.۱٪).
- [تحلیل] پراکندگی اندازه‌ی فشرده بین طراحی‌ها حدود ±۴٪ است؛ ولی این طراحی‌ها همه پارتیشن‌های یک شبکه‌اند و احتمالاً utilization نزدیکی دارند. پس این داده **کران پایین** تنوع است، نه نمونه‌ی عمومی.
- [مستند] فایل `.bit` سه بخش دارد: header (نام، دیوایس، تاریخ)، داده، و tail (چند `0x20000000` برای کلاک startup). header و tail ناچیزند.
- [مستند] روی شبکه‌ی ۱۰ Mbit/s، ارسال ۸ فایل ۲۰۱.۶ s → ۸۷.۲ s (با زمان فشرده‌سازی و decompression). در کاربرد ابری، **انتقال شبکه** گلوگاه است، نه پورت کانفیگ.
- [مستند] روی Spartan-3، Virtex-II و Virtex-5 در برابر ۷ الگوریتم (RLE، LZSS، Huffman، gzip، MH-RLE) تا ۳۹.۵٪ بهتر است. کد منتشر نشده است.

### ۱۱.۳ Iša & Matoušek, DDECS 2017

- [مستند] ۷ بیت‌استریم کامل Virtex-7 (690T و 580HT). بهترین نسبت LZSS ۱۶ بیتی:

  | طراحی | utilization | نسبت LZSS |
  |---|---|---|
  | FIR | ۹۶.۷٪ DSP | **۰.۰۳** |
  | S100G1 | ۳۴.۹٪ LUT | ۰.۳۹ |
  | DES | ۸۴.۸٪ LUT | ۰.۴۱ |
  | S10G8 | ۳۴.۹٪ LUT | ۰.۴۶ |
  | H10G10 | ۴۸.۴٪ LUT | ۰.۴۷ |
  | JPEG | ۸۵.۷٪ LUT | ۰.۴۸ |
  | H100G2 | ۵۳.۶٪ LUT | ۰.۵۱ |

- [تحلیل] **این داده با همبستگی r ≈ 0.98 که از بنچمارک Yan به دست آمد ناسازگار به نظر می‌رسد:** DES با ۸۵٪ LUT بهتر از H100G2 با ۵۴٪ فشرده می‌شود، و FIR با ۹۷٪ DSP تقریباً ۳۰ برابر کوچک می‌شود. توضیح: درصد utilization فقط تعداد منابع را می‌شمارد، نه **تنوع محتوا**. DES و FIR چندین نسخه‌ی **یکسان** از یک IP هستند (تکرار → فشرده‌سازی خوب)؛ طراحی‌های H/S برنامه‌های واقعی ناهمگن با PCIe و DMA‌اند. پس جمع‌بندی اصلاح می‌شود: utilization فقط وقتی پیش‌بین خوبی است که طراحی‌ها از یک نوع باشند (مثل ماژول‌های Yan روی یک ناحیه).

### ۱۱.۴ Duhem, Muller, Lorenzini, IET CDT 2012

- [مستند] سه ماژول در یک ناحیه‌ی ۵۹۰ frame روی Virtex-5: AES encoder، AES decoder و black box (خالی)، **هر سه ۹۷,۶۷۶ بایت**. [تحلیل] تأیید: ۵۹۰ × ۴۱ × ۴ = ۹۶,۷۶۰ بایت + سربار.
- [مستند] صرفه‌جویی O-RLE: decoder ۲۳.۴٪، encoder ۳۱٪، black box **۹۰.۸٪**. ZIP: ۵۷، ۶۷.۶ و ۹۷.۳٪. یعنی با compression، ناحیه‌ی خالی ۸ تا ۱۰ برابر کوچک‌تر از ناحیه‌ی پُر است.
- [مستند] BRAM content در frame address جداگانه و **در انتهای بیت‌استریم** می‌آید؛ چون اغلب صفر است، در انتها فشرده‌سازی زیاد و ICAP گلوگاه می‌شود. این مستقیماً حدس بخش ۷ (مورد ۳) را درباره‌ی نقش BRAM در اشباع compression تقویت می‌کند.
- [مستند] مدل هزینه: `t = latency + t_burst × ⌈N/N_burst⌉ …`؛ با compression فقط **کران پایین و بالا** قابل محاسبه است، چون زمان به **محل** داده‌های فشرده در فایل بستگی دارد، نه فقط به نسبت فشرده‌سازی.
- [مستند] مدل Papadimitriou را نقد می‌کند: اختلاف ۳۰ تا ۶۰٪ با اندازه‌گیری. مدل خودش بدون compression «excellent» است.
- کد منتشر نشده است.

### ۱۱.۵ UG116 (Device Reliability Report)

- [مستند] نرخ خطای نرم CRAM به‌ازای Mb: از ۲۶۳ FIT/Mb (Virtex-4) تا ۵ (UltraScale+) و ۰.۲۵ (Versal).
- [تحلیل] پیامد جانبی: چون تعداد بیت CRAM تابع دای است، **نرخ upset خام** هم تابع دای است و به RTL ربطی ندارد؛ فقط تعداد «essential bits» (که upset آن‌ها واقعاً اثر دارد) به طراحی بستگی دارد. این همان دوگانگی «ظرف ثابت، محتوای متغیر» است.

### ۱۱.۶ جمع‌بندی اصلاح‌شده

1. **اندازه‌ی غیرفشرده:** با یک ابزار و یک دیوایس، برای هر RTL ثابت است. این بار با ۱۰ بیت‌استریم واقعی Vivado هم تأیید شد.
2. **اندازه‌ی partial:** تابع شکل و محل ناحیه روی همان دای است؛ ناحیه‌ی هم‌اندازه روی دای دیگر اندازه‌ی دیگری دارد (VERSATILE: ۳۸۲ در برابر ۵۶۵ KB).
3. **اندازه‌ی فشرده:** وابسته به طراحی؛ از ۳٪ (طراحی تکراری) تا بیش از ۵۰٪. **utilization به‌تنهایی پیش‌بین قابل اعتمادی نیست**؛ تنوع و تکرار محتوا مهم‌تر است.
4. **زمان کانفیگ کامل:** `TPOR + TPL + S/BW` (+ firmware و decompression در Intel). بخش ثابت با دای رشد می‌کند. با رابط سریع در Intel، زمان ممکن است کاملاً مستقل از طراحی باشد.
5. **زمان partial:** تقریباً `S/BW` خالص با عرض از مبدأ صفر؛ BW بسته به کنترلر از ۱.۳ MB/s تا ۱.۴ GB/s (۱۰۰۰ برابر).

---

## ۱۲. دور سوم: ZyCAP، Liu 2009، RV-CAP، UG1085 و datasheet Agilex 5

### ۱۲.۱ UG1085 (Zynq UltraScale+ TRM، v2.5) – جدول ۱۱-۱۰

- [مستند] طول بیت‌استریم PL برای ۲۹ پارت ZU+ ([`data/amd_zynq_usplus_bitstream.csv`](../data/amd_zynq_usplus_bitstream.csv)). frame در US+ ۹۳ کلمه و سربار ۵۱۵ کلمه است.
- [مستند] جمله‌ی رسمی AMD: «compressed bitstreams can change in size between design iterations, adequate memory should be reserved for the full uncompressed bitstream». یعنی AMD خودش تأیید می‌کند اندازه‌ی فشرده تابع طراحی است و اندازه‌ی غیرفشرده نه.
- [تحلیل] **دای مشترک بین FPGA و MPSoC:** ZU17/ZU19 و KU15P هر سه ۲۹۰,۷۴۴,۸۹۶ بیت (۹۷,۶۹۱ frame) هستند؛ ZU6 و ZU9 هر دو ۲۱۲,۰۸۶,۲۴۰ بیت. یعنی PL یک MPSoC همان دای FPGA مستقل است.
- [تحلیل] **تأیید متقابل:** Wang 2021 برای ZCU102 (ZU9EG) ۶,۶۲۷,۱۸۰ کلمه داده‌ی FDRI گزارش کرده؛ UG1085 دقیقاً همین عدد را برای Configuration Array Size می‌دهد.
- [تحلیل] **ناسازگاری داخلی سند** (مثل UG071): در ZU4/ZU5، `frames × 93` برابر ۱,۹۴۸,۹۰۸ است، نه ۱,۹۴۸,۹۳۹، و هیچ‌کدام با ۶۱,۲۶۹,۸۸۸ بیت جور نیست. در ZU1 و ZU42/63–67، عدد بیت دقیقاً `array × 32` است، یعنی سربار ۵۱۵ کلمه حساب نشده. بقیه‌ی ۲۱ ردیف کاملاً سازگارند. این ستون‌ها در CSV علامت خورده‌اند.
- [تحلیل] اعداد PG213 (Mb) در واقع **Mibit** هستند: KU15P: ۲۹۰,۷۴۴,۸۹۶ / ۲²⁰ = ۲۷۷.۳ و VU9P: ۶۴۱,۲۷۲,۸۶۴ / ۲²⁰ = ۶۱۱.۶.

### ۱۲.۲ ZyCAP (Vipin & Fahmy, IEEE ESL 2014) + مخزن

- [مستند] «a full Zynq bitstream would be **4,045,564 Bytes**» (XC7Z020، PlanAhead 14.6، سال ۲۰۱۴).
- [تحلیل] **همان عدد** در ۱۰ بیت‌استریم Vivado ۲۰۲۵ مخزن VERSATILE (بخش ۲.۳) و در UG585. یعنی اندازه‌ی کامل غیرفشرده در ۱۱ سال و دو ابزار متفاوت (ISE/PlanAhead و Vivado) **عوض نشده** است. پس اثر نسخه‌ی ابزار، که در Intel دیده شد، در AMD 7-series دیده نمی‌شود.
- [مستند] partial برای PRR با ۲۳۰۰ CLB، ۶۰ DSP و ۵۰ BRAM: ۱,۰۱۸,۰۸۰ بایت.
- [مستند] Throughput روی Zynq: AXI_HWICAP ۱۹ MB/s، AXI_HWICAP+DMA ۶۷، PCAP ۱۲۸، ZyCAP ۳۸۲ MB/s (۹۵.۵٪ سقف ICAP).
- **مخزن:** [archntu/zycap](https://github.com/archntu/zycap) (مرجع [9] مقاله؛ در دسترس) و [vipinkmenon/zycap](https://github.com/vipinkmenon/zycap).

### ۱۲.۳ Liu, Kuehn, Lu, Jantsch (FPL 2009)

- [مستند] Virtex-4 FX20، ۵ کنترلر، ۴ اندازه‌ی partial (۷.۷ تا ۸۲ KB). Throughput میانگین: OPB HWICAP بدون cache ۰.۶۱، XPS با cache ۱۹.۱، DMA ۸۲.۱، MST ۲۳۴.۵ و BRAM ۳۳۲ تا ۳۷۱ MB/s.
- [تحلیل] برازش خطی زمان در برابر اندازه:

  | کنترلر | شیب (پهنای باند) | عرض از مبدأ |
  |---|---|---|
  | DMA HWICAP | ۸۲.۸ MB/s | ۲ µs |
  | MST HWICAP | ۲۳۵ MB/s | ۰.۳ µs |
  | BRAM HWICAP | **۴۰۰ MB/s** (دقیقاً سقف ICAP ۳۲ بیت × ۱۰۰ MHz) | ۸.۶ µs |

  همان نتیجه‌ی VERSATILE: در partial reconfiguration بخش ثابت ناچیز است (میکروثانیه) و زمان `S/BW` است.
- [مستند] **نکته‌ی مهم در پاورقی ۱:** «we fit the PR region in the same rectangular area… However the sizes of partial bitstreams vary a little due to the difference of design implementation». در ناحیه‌ی یکسان، اندازه از ۷۴.۶ تا ۸۱.۹ KB (حدود ۱۰٪) تغییر کرده است.
- [تحلیل] این با Vivado مدرن (VERSATILE: پنج ماژول، اندازه‌ی کاملاً یکسان) فرق دارد. توضیح محتمل: در flow قدیمی ISE/EAPR برای Virtex-4، بیت‌استریم partial فقط frameهای **استفاده‌شده** را می‌نوشت؛ در Vivado کل pblock (همه‌ی frameها) نوشته می‌شود. **این تأیید نشده است** و منشأ دقیق تفاوت را مقاله نمی‌گوید.

### ۱۲.۴ RV-CAP (Charaf, Kamaleldin, Thümmler, Göhringer, IPDPSW 2021)

- [مستند] Kintex-7 325T (Genesys2)، Vivado 2019.1، ناحیه‌ی ۳۲۰۰ LUT، ۶۴۰۰ FF، ۲۰ DSP، ۳۰ BRAM: partial **۶۵۰,۸۹۲ بایت**.
- [مستند] همان فایل: AXI_HWICAP با پردازنده‌ی Ariane ۱۵۶.۴۵ ms (۴.۱۶ MB/s؛ با loop unrolling ۸.۲۳ MB/s) در برابر RV-CAP با DMA ۱.۶۵ ms (۳۹۸ MB/s). **۹۵ برابر اختلاف** برای یک بیت‌استریم.
- [مستند] زمان تصمیم (decision time) ۱۸ µs؛ در برابر زمان reconfiguration ناچیز است.
- کد عمومی پیدا نشد.

### ۱۲.۵ Agilex 5 Device Data Sheet (813918، 2026.10.28)

- [مستند] جدول ۱۱۷: اندازه‌ی **فشرده‌ی worst-case**: A5E005/007 ۳۸ Mb، A5E008/013 ۶۲ Mb، A5E028 ۹۸ Mb، A5E043/052/065 ۱۹۳ Mb، A5D051/064 ۲۵۵ Mb، A5D110/130/160 ۵۹۸ Mb.
- [تحلیل] مقایسه با فایل‌های واقعی جدول ۱۷ (813773):

  | گروه دای | worst-case | فایل‌های جدول زمان | نسبت |
  |---|---|---|---|
  | A5E005/007 | ۴.۷۵ MB | ۱ تا ۲.۳ MB | ۲۱ تا ۴۸٪ |
  | A5E008/013 | ۷.۷۵ MB | ۱ تا ۴ MB | ۱۳ تا ۵۲٪ |
  | A5E043/052/065 | ۲۴.۱ MB | ۳.۱ تا ۱۵ MB | ۱۳ تا ۶۲٪ |

  یعنی در Agilex 5 که compression همیشه روشن است، **اندازه‌ی فایل روی یک دیوایس تا ۵ برابر به طراحی بستگی دارد**.
- [مستند] جدول ۱۱۲، POR delay: حالت عادی ۱۱.۵ تا ۲۰.۲ ms؛ AS Fast ۱.۵ تا ۷.۶ ms. [تحلیل] زمان جدول ۱۷ از بالا رفتن nSTATUS (یعنی **بعد از** POR) اندازه‌گیری شده است؛ پس بخش ثابت ۳۶ تا ۱۸۶ msِ برازش‌شده، بارگذاری firmware SDM و مقداردهی CRAM است و POR را هم باید به آن اضافه کرد.

### ۱۲.۶ تصویر نهایی از throughput (همه‌ی مقالات)

| مسیر | throughput | منبع |
|---|---|---|
| OPB HWICAP، PowerPC بدون cache | ۰.۶ MB/s | Liu 2009 |
| xps_hwicap | ۱.۳ MB/s | Duhem 2012 |
| AXI_HWICAP روی Ariane | ۴ تا ۸ MB/s | RV-CAP 2021 |
| AXI_HWICAP روی ARM | ۱۹ MB/s | ZyCAP 2014، VERSATILE 2025 |
| PCAP (Zynq-7000) | ۱۲۴ تا ۱۲۸ MB/s | ZyCAP، VERSATILE |
| ICAP + DMA در ۱۰۰ MHz | ۳۸۰ تا ۴۰۰ MB/s | ZyCAP، RV-CAP، Liu، VERSATILE |
| ICAP overclock (۲۰۰ تا ۳۶۲ MHz) | ۸۰۰ تا ۱۴۳۳ MB/s | FaRM، UPaRC، VERSATILE |

[تحلیل] **دامنه‌ی ۲۴۰۰ برابری** در throughput برای یک بیت‌استریم ثابت. پس در partial reconfiguration، کنترلر خیلی بیشتر از RTL روی زمان اثر دارد. RTL فقط از طریق اندازه‌ی ناحیه (و در صورت compression، محتوا) اثر می‌گذارد.
