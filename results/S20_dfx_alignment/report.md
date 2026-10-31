# S20 — بیت‌استریم partial: ارتفاع و هم‌ترازی pblock، compression و RESET_AFTER_RECONFIG

> این گزارش به‌طور خودکار از `results/results.csv` همین مطالعه ساخته شده است (`python3 experiments/run.py report S20`). هیچ داده‌ای از مطالعه‌های دیگر خوانده نشده است.

## ۱. تعریف مطالعه

**سؤال:** اندازه‌ی partial (و زمان بازپیکربندی) به هم‌ترازی ناحیه با ردیف‌های frame چگونه وابسته است؟ و با compression، آیا محتوای RM هم مهم می‌شود؟

**فرضیه‌ها:**

- H1: بدون compression، همه‌ی RMهای یک pblock partial هم‌اندازه دارند (تکرار S07).
- H2: pblock با نصف ارتفاع CR، اگر داخل یک CR باشد، همان تعداد frame و همان اندازه‌ی partial را دارد که pblock با ارتفاع کامل (frame کل ارتفاع CR را می‌پوشاند).
- H3: pblockی که از مرز CR عبور کند، تعداد frame partial را تقریباً دو برابر می‌کند.
- H4: با compression، اندازه‌ی partial به محتوای RM وابسته می‌شود (RM بزرگ‌تر → partial بزرگ‌تر)؛ blank کوچک‌ترین است.
- H5: RESET_AFTER_RECONFIG اندازه‌ی partial را تغییر می‌دهد (GSR/GRESTORE در partial).

**متغیر مستقل:** شکل pblock (ارتفاع ۱ یا ۰٫۵ CR، جابه‌جایی ۰، ۰٫۲۵، ۰٫۵، ۰٫۷۵ CR) × compression × RESET_AFTER_RECONFIG.

**متغیرهای ثابت (کنترل):** دیوایس، طراحی static، پهنای pblock (۵۰٪ ستون‌های CR)، RMها (شمارنده، ۴ و ۱۲ lane، blank).

**خروجی‌های اندازه‌گیری‌شده:** اندازه و frame partial و full برای هر RM، md5.

## ۲. محیط اجرا

| مورد | مقدار |
|---|---|
| نسخه‌ی Vivado | 2025.2.1 |
| سیستم‌عامل | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 هسته / 91.7 GB |
| commit مخزن | 10b8469 |
| شروع / پایان | 2026-10-29T01:24:48 / 2026-10-29T01:38:24 |
| نقاط اجراشده (موفق/کل) | 11 / 11 |

## ۳. نتایج (partial)

| نقطه | محدوده‌ی pblock | RM | اندازه (B) | frame | md5 |
|---|---|---|---|---|---|
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | blank | 49,080 | 43 | 5268e688 |
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | cnt | 53,040 | 54 | 8e6aff59 |
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | l12 | 159,056 | 336 | 02262609 |
| r050_o00_c | SLICE_X43Y50:SLICE_X57Y74 | l4 | 148,512 | 306 | febf8981 |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | blank | 325,168 | 804 | 612a5def |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | cnt | 325,168 | 804 | fdea96ed |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | l12 | 325,168 | 804 | c9be7470 |
| r050_o00_u | SLICE_X43Y50:SLICE_X57Y74 | l4 | 325,168 | 804 | e3944147 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | blank | 53,568 | 55 | ae764e76 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | cnt | 56,272 | 62 | 031f3303 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | l12 | 162,060 | 344 | 6d6ed852 |
| r050_o25_c | SLICE_X43Y63:SLICE_X57Y87 | l4 | 156,236 | 325 | 8b62ea49 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | blank | 325,168 | 804 | d0bb3a21 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | cnt | 325,168 | 804 | 7b0d61b1 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | l12 | 325,168 | 804 | 87d64285 |
| r050_o25_u | SLICE_X43Y63:SLICE_X57Y87 | l4 | 325,168 | 804 | ecf143eb |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | blank | 62,184 | 57 | 4237f06b |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | cnt | 65,264 | 65 | 6050f8d3 |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | l12 | 233,092 | 510 | e9a9fbb0 |
| r050_o75_c | SLICE_X43Y88:SLICE_X57Y112 | l4 | 190,240 | 394 | bc39ff1b |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | blank | 435,928 | 1,078 | 529f68c9 |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | cnt | 435,928 | 1,078 | 80c73f39 |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | l12 | 435,928 | 1,078 | 06eb03c1 |
| r050_o75_u | SLICE_X43Y88:SLICE_X57Y112 | l4 | 435,928 | 1,078 | 44614699 |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | blank | 49,080 | 43 | 8455f73e |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | cnt | 53,040 | 54 | a3276ddd |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | l12 | 156,168 | 328 | 1fb013d6 |
| r100_o00_c | SLICE_X43Y50:SLICE_X57Y99 | l4 | 135,724 | 273 | 0ba235ea |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | blank | 325,168 | 804 | 14d698c2 |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | cnt | 325,168 | 804 | fb17e5fb |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | l12 | 325,168 | 804 | 6c5a50bb |
| r100_o00_u | SLICE_X43Y50:SLICE_X57Y99 | l4 | 325,168 | 804 | e89cd59f |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | blank | 378,596 | 936 | f9398642 |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | cnt | 378,596 | 936 | 5b660d92 |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | l12 | 378,596 | 936 | 4316f89f |
| r100_o00_u_reset | SLICE_X43Y50:SLICE_X57Y99 | l4 | 378,596 | 936 | e79b1ed6 |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | blank | 61,608 | 55 | 43e75261 |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | cnt | 65,824 | 67 | 2b0ce66d |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | l12 | 229,576 | 501 | 7057a653 |
| r100_o50_c | SLICE_X43Y75:SLICE_X57Y124 | l4 | 148,792 | 288 | cc5cffb4 |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | blank | 435,928 | 1,078 | 57f6fbdc |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | cnt | 435,928 | 1,078 | 6cd7e280 |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | l12 | 435,928 | 1,078 | cd06267c |
| r100_o50_u | SLICE_X43Y75:SLICE_X57Y124 | l4 | 435,928 | 1,078 | 31235ca2 |

## ۴. بررسی فرضیه‌ها

- **H1**: ✅ تأیید شد
- **H2**: ارتفاع کامل 325,168 B، نصف (پایین) 325,168 B، نصف (وسط) 325,168 B → ✅ تأیید شد
- **H3**: عبور از مرز CR: ارتفاع کامل 435,928 (1.34×)، نصف 435,928 (1.34×)
- **H4** r050_o00_c: blank=49,080، cnt=53,040، l4=148,512، l12=159,056
- **H4** r050_o25_c: blank=53,568، cnt=56,272، l4=156,236، l12=162,060
- **H4** r050_o75_c: blank=62,184، cnt=65,264، l4=190,240، l12=233,092
- **H4** r100_o00_c: blank=49,080، cnt=53,040، l4=135,724، l12=156,168
- **H4** r100_o50_c: blank=61,608، cnt=65,824، l4=148,792، l12=229,576
- **H5**: RESET_AFTER_RECONFIG 378,596 B در برابر 325,168 B (16.43%)

## ۵. جمع‌بندی

- اگر H2 و H3 تأیید شوند، قاعده‌ی طراحی ساده است: ناحیه‌ی قابل بازپیکربندی را با ردیف‌های clock region هم‌تراز کنید؛ ارتفاع کمتر از یک CR صرفه‌جویی ندارد و عبور از مرز هزینه را دو برابر می‌کند.

## پیوست: خطاها

هیچ خطایی ثبت نشد.
