# S07 — بازپیکربندی جزئی (DFX): اندازه‌ی بیت‌استریم partial

> این گزارش به‌طور خودکار از `results/results.csv` همین مطالعه ساخته شده است (`python3 experiments/run.py report S07`). هیچ داده‌ای از مطالعه‌های دیگر خوانده نشده است.

## ۱. تعریف مطالعه

**سؤال:** اندازه‌ی بیت‌استریم partial به چه بستگی دارد: به محتوای RM یا به اندازه‌ی ناحیه (pblock)؟

**فرضیه‌ها:**

- H1: در یک pblock ثابت، همه‌ی RMها (شمارنده، ۴ lane، ۸ lane و blank) بیت‌استریم partial **هم‌اندازه** دارند (VERSATILE 2025، Duhem 2012).
- H2: اندازه‌ی partial با اندازه‌ی pblock (تعداد frame) رشد می‌کند.
- H3: بیت‌استریم کامل همه‌ی پیکربندی‌ها هم‌اندازه است.

**متغیر مستقل:** پهنای pblock (۲۵٪، ۵۰٪، ۱۰۰٪ ستون‌های SLICE یک clock region) × RM.

**متغیرهای ثابت (کنترل):** دیوایس، طراحی static (قفل‌شده در هر اجرا)، Vivado، گزینه‌های bitstream پیش‌فرض.

**خروجی‌های اندازه‌گیری‌شده:** اندازه‌ی partial و full، تعداد frame partial، md5.

## ۲. محیط اجرا

| مورد | مقدار |
|---|---|
| نسخه‌ی Vivado | 2025.2.1 |
| سیستم‌عامل | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 هسته / 91.7 GB |
| commit مخزن | e1d57d8 |
| شروع / پایان | 2026-10-27T15:09:59 / 2026-10-27T15:25:29 |
| نقاط اجراشده (موفق/کل) | 3 / 3 |

## ۳. نتایج

دیوایس: `xc7a35tcpg236-1`

| pblock | محدوده | RM | نوع | اندازه (B) | frame | md5 |
|---|---|---|---|---|---|---|
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | blank | full | 2,192,012 | 5,420 | 9aa74db4 |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | cnt | full | 2,192,012 | 5,420 | 5853d83c |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l4 | full | 2,192,012 | 5,420 | e92be37e |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l8 | full | 2,192,012 | 5,420 | bcf951a6 |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | blank | partial | 266,992 | 660 | b2deccef |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | cnt | partial | 266,992 | 660 | 0ad6830c |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l4 | partial | 266,992 | 660 | ba491418 |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l8 | partial | 266,992 | 660 | 5859a511 |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | blank | full | 2,192,012 | 5,420 | 0660c685 |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | cnt | full | 2,192,012 | 5,420 | de93aa1f |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l4 | full | 2,192,012 | 5,420 | 87bf5e3f |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l8 | full | 2,192,012 | 5,420 | 552585cf |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | blank | partial | 325,168 | 804 | 14d698c2 |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | cnt | partial | 325,168 | 804 | fb17e5fb |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l4 | partial | 325,168 | 804 | e89cd59f |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l8 | partial | 325,168 | 804 | 5acc2159 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | blank | full | 2,192,012 | 5,420 | d90c4542 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | cnt | full | 2,192,012 | 5,420 | 95e0d956 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l4 | full | 2,192,012 | 5,420 | 4a91457f |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l8 | full | 2,192,012 | 5,420 | 6864888e |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | blank | partial | 713,816 | 1,766 | 9fb2d144 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | cnt | partial | 713,816 | 1,766 | 5db0f965 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l4 | partial | 713,816 | 1,766 | 8383da7e |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l8 | partial | 713,816 | 1,766 | 2e1c7be3 |

## ۴. بررسی فرضیه‌ها

- **H1** (partial هم‌اندازه در یک pblock): ✅ تأیید شد
  - pblock_025: cnt=266,992 B, l4=266,992 B, l8=266,992 B, blank=266,992 B
  - pblock_050: cnt=325,168 B, l4=325,168 B, l8=325,168 B, blank=325,168 B
  - pblock_100: cnt=713,816 B, l4=713,816 B, l8=713,816 B, blank=713,816 B
- **H2** (partial با pblock رشد می‌کند): ✅ تأیید شد — 25% → 266,992 B (660 frame)، 50% → 325,168 B (804 frame)، 100% → 713,816 B (1,766 frame)
- **H3** (full هم‌اندازه): ✅ تأیید شد (2,192,012)

## ۵. جمع‌بندی

- اگر H1 و H2 تأیید شوند: در DFX، RTL روی اندازه‌ی partial (و در نتیجه زمان reconfiguration) اثری ندارد؛ فقط **شکل و محل ناحیه** مهم است.
- اجرای DFX به لایسنس Partial Reconfiguration نیاز دارد (در Vivado ML رایگان است). اگر شکست خورد، پیوست خطاها را ببینید.

## پیوست: خطاها

هیچ خطایی ثبت نشد.
