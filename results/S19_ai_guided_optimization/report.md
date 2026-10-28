# S19 — جست‌وجوی هوشمند (هوش مصنوعی) در برابر جست‌وجوی تصادفی برای کمینه کردن بیت‌استریم

> این گزارش به‌طور خودکار از `results/results.csv` همین مطالعه ساخته شده است (`python3 experiments/run.py report S19`). هیچ داده‌ای از مطالعه‌های دیگر خوانده نشده است.

## ۱. تعریف مطالعه

**سؤال:** آیا یک بهینه‌ساز مبتنی بر مدل جانشین (surrogate، random forest) با همان بودجه‌ی اجرای Vivado، پیکربندی‌ای پیدا می‌کند که بیت‌استریم فشرده‌ی کوچک‌تری (با timing برآورده) نسبت به جست‌وجوی تصادفی و تنظیمات پیش‌فرض بدهد؟

**فرضیه‌ها:**

- H1: بهترین نتیجه‌ی هر دو روش از پیکربندی پیش‌فرض کوچک‌تر است.
- H2: با بودجه‌ی برابر، بهترین نتیجه‌ی AI از بهترین نتیجه‌ی تصادفی کوچک‌تر است.
- H3: AI زودتر (در دورهای کمتر) به ۹۹٪ بهترین نتیجه می‌رسد.
- H4: پیکربندی‌های برنده‌ی AI قابل تفسیرند (مثلاً pblock فشرده و هم‌تراز) و با یافته‌های S10 تا S12 سازگارند.

**متغیر مستقل:** پیکربندی پیاده‌سازی: directive سنتز، opt، power_opt، place، phys_opt، route، pblock (fill، ارتفاع، هم‌ترازی، محل). ۸ دور × (۴ AI + ۴ تصادفی)، دور ۰ = پیش‌فرض + ۷ تصادفی.

**متغیرهای ثابت (کنترل):** RTL ثابت (طراحی ترکیبی ۳۰٪ LUT با DSP/BRAM/حافظه/SRL)، دیوایس، کلاک ۸ ns، گزینه‌های bitstream.

**خروجی‌های اندازه‌گیری‌شده:** اندازه‌ی فشرده، WNS، منابع، ستون×CR؛ منحنی بهترین-تا-این‌جا برای هر روش.

## ۲. محیط اجرا

| مورد | مقدار |
|---|---|
| نسخه‌ی Vivado | 2025.2.1 |
| سیستم‌عامل | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 هسته / 91.7 GB |
| commit مخزن | 953a4eb |
| شروع / پایان | 2026-10-28T09:14:27 / 2026-10-28T11:02:27 |
| نقاط اجراشده (موفق/کل) | 53 / 64 |

## ۳. نتایج

**بهترین اندازه‌ی فشرده‌ی تا این دور (B؛ نقاط ناموفق یا با WNS<0 جریمه شده‌اند):**

| دور | AI | تصادفی |
|---|---|---|
| 0 | 703,492 | 703,492 |
| 1 | 702,708 | 703,492 |
| 2 | 702,708 | 703,492 |
| 3 | 702,708 | 612,964 |
| 4 | 702,708 | 612,964 |
| 5 | 702,708 | 612,964 |
| 6 | 702,708 | 612,964 |
| 7 | 702,708 | 612,964 |

**۱۰ پیکربندی برتر (با timing برآورده):**

| نقطه | روش | دور | اندازه (B) | WNS | پیکربندی |
|---|---|---|---|---|---|
| r03_rand_0 | rand | 3 | 612,964 | 0.867 | {"fill": 0.9, "opt": "RuntimeOptimized", "pb_on": 1, "phys": "AggressiveExplore", "place": "EarlyBlockPlacement", "power_opt": 1, "route": "NoTimingRe |
| r01_ai_4 | ai | 1 | 702,708 | 0.886 | {"fill": 0.7, "opt": "RuntimeOptimized", "pb_on": 0, "phys": "AggressiveExplore", "place": "Default", "power_opt": 1, "route": "AggressiveExplore", "r |
| r03_ai_7 | ai | 3 | 703,012 | 0.376 | {"fill": 0.7, "opt": "RuntimeOptimized", "pb_on": 0, "phys": "", "place": "EarlyBlockPlacement", "power_opt": 0, "route": "Default", "rows_cr": 1, "sy |
| r00_init_1 | init | 0 | 703,492 | 0.797 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "", "place": "ExtraPostPlacementOpt", "power_opt": 1, "route": "NoTimingRelaxation", "rows_cr": 1, "synth |
| r01_ai_6 | ai | 1 | 703,944 | 0.353 | {"fill": 0.7, "opt": "RuntimeOptimized", "pb_on": 0, "phys": "Explore", "place": "EarlyBlockPlacement", "power_opt": 0, "route": "NoTimingRelaxation", |
| r03_ai_5 | ai | 3 | 715,316 | 1.159 | {"fill": 0.7, "opt": "ExploreArea", "pb_on": 0, "phys": "AggressiveExplore", "place": "EarlyBlockPlacement", "power_opt": 0, "route": "Explore", "rows |
| r02_rand_2 | rand | 2 | 716,568 | 0.730 | {"fill": 0.7, "opt": "ExploreArea", "pb_on": 0, "phys": "AggressiveExplore", "place": "SpreadLogic_low", "power_opt": 0, "route": "AggressiveExplore", |
| r00_init_0 | init | 0 | 717,532 | 0.901 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "", "place": "Default", "power_opt": 0, "route": "Default", "rows_cr": 1, "synth": "Default", "x0_frac":  |
| r00_init_7 | init | 0 | 717,908 | 0.619 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "AggressiveExplore", "place": "SpreadLogic_low", "power_opt": 0, "route": "Default", "rows_cr": 1, "synth |
| r01_rand_3 | rand | 1 | 717,908 | 0.619 | {"fill": 0.7, "opt": "", "pb_on": 0, "phys": "AggressiveExplore", "place": "Explore", "power_opt": 0, "route": "Explore", "rows_cr": 1, "synth": "Perf |

## ۴. بررسی فرضیه‌ها

- **H1** (ai): بهترین 702,708 B در برابر پیش‌فرض 717,532 B → -2.07%
- **H1** (rand): بهترین 612,964 B در برابر پیش‌فرض 717,532 B → -14.57%
- **H2**: AI 702,708 B، تصادفی 612,964 B → ❌ (14.64%)
- **H3**: اولین دوری که به ۱٪ بهترین رسید: AI = None، تصادفی = 3
- **H4**: پیکربندی برنده: `{"fill": 0.9, "opt": "RuntimeOptimized", "pb_on": 1, "phys": "AggressiveExplore", "place": "EarlyBlockPlacement", "power_opt": 1, "route": "NoTimingRelaxation", "rows_cr": 0, "synth": "PerformanceOptimized", "x0_frac": 0, "y0_cr": 0.5}`

## ۵. جمع‌بندی

- این مطالعه پاسخ تجربی به «آیا هوش مصنوعی کمک می‌کند؟» است: با بودجه‌ی برابر اجرای Vivado، مدل جانشین + انتخاب هوشمند را با تصادفی مقایسه می‌کند.
- برای اعتبار آماری، این مطالعه را می‌توان با seedهای دیگر تکرار کرد (تغییر `1000 + k` در `propose`).

## پیوست: خطاها و اجراهای ناموفق

این نقاط در تحلیل بالا شرکت داده نشده‌اند. لاگ کامل: `work/<study>/<point>/vivado.log`.

| نقطه | variant | وضعیت | پیام |
|---|---|---|---|
| r00_init_5 |  | FAILED | pblock: device too small for fill=0.6 rows_cr=1 x0_frac=0.5 |
| r01_rand_2 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=2 x0_frac=0 |
| r02_rand_0 |  | FAILED | pblock: device too small for fill=0.8 rows_cr=1 x0_frac=0.5 |
| r02_rand_1 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=1 x0_frac=0.25 |
| r04_rand_2 |  | FAILED | pblock: device too small for fill=0.9 rows_cr=0.5 x0_frac=0 |
| r05_rand_0 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=2 x0_frac=0 |
| r05_rand_1 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=2 x0_frac=0 |
| r05_rand_2 |  | FAILED | pblock: device too small for fill=0.9 rows_cr=0.5 x0_frac=0.5 |
| r05_rand_3 |  | FAILED | pblock: device too small for fill=0.8 rows_cr=2 x0_frac=0.5 |
| r06_rand_0 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=1 x0_frac=0.5 |
| r06_rand_3 |  | FAILED | pblock: device too small for fill=0.9 rows_cr=1 x0_frac=0.25 |
