# جمع‌بندی همه‌ی مطالعه‌ها

> این فایل با `python3 experiments/run.py summary` از `results.csv` هر مطالعه ساخته می‌شود. هر مطالعه جدا اجرا و جدا گزارش شده است؛ این‌جا فقط اعداد کلیدی کنار هم قرار گرفته‌اند.

## وضعیت مطالعه‌ها

| مطالعه | عنوان | نقاط موفق | گزارش |
|---|---|---|---|
| S01 | یک FPGA ثابت، RTLهای متفاوت | 8/8 | [report](S01_same_device_different_rtl/report.md) |
| S02 | یک RTL ثابت روی دیوایس‌های مختلف (مقیاس با منابع) | 40/40 | [report](S02_same_rtl_different_devices/report.md) |
| S03 | جاروب مصرف منابع: compression در برابر utilization و تنوع محتوا | 22/22 | [report](S03_utilization_sweep/report.md) |
| S04 | اثر محتوای اولیه‌ی BRAM | 8/8 | [report](S04_bram_content/report.md) |
| S05 | گزینه‌های تولید بیت‌استریم (عوامل غیر RTL) | 1/1 | [report](S05_bitstream_options/report.md) |
| S06 | نویز پیاده‌سازی: یک RTL، directiveهای مختلف placer | 7/7 | [report](S06_implementation_noise/report.md) |
| S07 | بازپیکربندی جزئی (DFX): اندازه‌ی بیت‌استریم partial | 3/3 | [report](S07_partial_reconfiguration/report.md) |
| S08 | زمان کانفیگ: مدل datasheet و `calc_config_time` | 8/8 | [report](S08_configuration_time/report.md) |
| S09 | اندازه‌گیری واقعی زمان برنامه‌ریزی روی برد (اختیاری) | اجرا نشده | — |

## سؤال ۱: یک FPGA، RTL متفاوت → اندازه و زمان عوض می‌شود؟

- S01، بدون compression: 8 طراحی → 1 اندازه‌ی متمایز (2,192,012 B).
- S01، با compression: 205,668 تا 1,381,216 B (6.72×).
- S06 (کف نویز پیاده‌سازی، همان RTL): CV = 5.93%، بازه 16.06%.
  → اختلاف ناشی از RTL در S01 (571.6%) در برابر نویز (16.06%).
- S03 (homo): r(LUT٪، نسبت compression) = 0.951
- S03 (hetero): r(LUT٪، نسبت compression) = 0.939

## سؤال ۲: نصف منابع → نصف اندازه؟

- S02: 40 دیوایس، 19 اندازه‌ی متمایز؛ گروه‌های هم‌دای: xc7s6, xc7s15؛ xc7s25, xc7a12t, xc7a25t؛ xc7s50, xc7a15t, xc7a35t, xc7a50t, xc7a35t؛ xc7s75, xc7s100؛ xc7a75t, xc7a100t؛ xc7z007s, xc7z010؛ xc7z012s, xc7z015؛ xc7z014s, xc7z020؛ xcku025, xcku035؛ xcau10p, xcau15p؛ xcau20p, xcau25p, xcku3p, xcku5p؛ xczu2eg, xczu3eg, xczu2cg, xczu3cg؛ xczu4ev, xczu5ev
- برابری با سند: 34 از 37

## سؤال ۳: زمان کانفیگ

- S08: جدول مدل زمان و خروجی `calc_config_time` در گزارش S08.
- S07 (DFX): اندازه‌ی partial در هر pblock: pblock_025: 266,992؛ pblock_050: 325,168؛ pblock_100: 713,816
