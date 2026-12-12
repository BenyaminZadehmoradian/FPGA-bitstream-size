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
| S10 | جایابی آگاه از پیکربندی: مساحت، شکل، هم‌ترازی و محل pblock | 35/37 | [report](S10_floorplan_compaction/report.md) |
| S11 | گزینه‌های سنتز (synth_design) یکی‌یکی | 76/76 | [report](S11_synthesis_options/report.md) |
| S12 | گزینه‌های پیاده‌سازی (opt، power_opt، place، phys_opt، route) یکی‌یکی | 56/56 | [report](S12_implementation_options/report.md) |
| S13 | جاروب قید کلاک (فشار timing) | 18/18 | [report](S13_timing_constraint/report.md) |
| S14 | طراحی‌های واقعی: PicoRV32، SHA-256، AES — پیکربندی، تکثیر و ترکیب | 26/26 | [report](S14_real_designs/report.md) |
| S15 | سبک پیاده‌سازی یک تابع: حافظه (BRAM/LUTRAM/FF)، ضرب (DSP/LUT)، شیفت (SRL/FF) | 12/12 | [report](S15_implementation_style/report.md) |
| S16 | I/O، استاندارد I/O، منابع کلاک و پایه‌های استفاده‌نشده | 22/22 | [report](S16_io_clocking/report.md) |
| S17 | درجه‌ی سرعت، دما، ولتاژ پایین و نسخه‌های خودرویی/نظامی یک دای | 54/54 | [report](S17_speed_temperature_grade/report.md) |
| S18 | طراحی آزمایش تصادفی روی همه‌ی عوامل با هم (+ تکرار برای نویز) — داده‌ی یادگیری ماشین | 170/172 | [report](S18_random_doe/report.md) |
| S19 | جست‌وجوی هوشمند (هوش مصنوعی) در برابر جست‌وجوی تصادفی برای کمینه کردن بیت‌استریم | 53/64 | [report](S19_ai_guided_optimization/report.md) |
| S20 | بیت‌استریم partial: ارتفاع و هم‌ترازی pblock، compression و RESET_AFTER_RECONFIG | 11/11 | [report](S20_dfx_alignment/report.md) |
| S21 | همه‌ی خواص bitstream و همه‌ی مقادیر مجازشان (فهرست از خود Vivado) | 13/13 | [report](S21_all_bitstream_properties/report.md) |
| S22 | جست‌وجوی هوشمند (AI) در برابر تصادفی — نسخه‌ی ۲ با ۳ تکرار مستقل | 144/144 | [report](S22_ai_search_replicated/report.md) |
| S23 | floorplan در برابر utilization و دیوایس: پنجره‌ی کارایی جایابی آگاه از پیکربندی | 42/42 | [report](S23_floorplan_utilization/report.md) |
| S24 | نویز جایابی با و بدون floorplan | 60/60 | [report](S24_noise_under_floorplan/report.md) |
| S25 | دو نسخه‌ی یک طراحی: چند frame عوض می‌شود؟ (هزینه‌ی بازپیکربندی مبتنی بر تفاوت) | 24/24 | [report](S25_design_revisions/report.md) |
| S26 | محل پایه‌های I/O نسبت به منطق (با و بدون floorplan) | 16/16 | [report](S26_io_placement/report.md) |
| S30 | مدل حافظه‌ی پیکربندی و بازنویسی فایل فشرده روی دای‌های دیگر 7-series (ایده‌های ۹ و ۱۰) | اجرا نشده | — |
| S33 | حصار برای به‌روزرسانی نسخه‌ها (ایده‌ی ۱۱): frameهای متفاوت بین دو نسخه | اجرا نشده | — |
| S34 | بهترین شکل ناحیه‌ی قابل‌تعویض (ایده‌ی ۱۲) | اجرا نشده | — |
| S27 | فشرده‌سازهای ادبیات روی بیت‌استریم‌های تولیدشده (`run.py compressors`) | 400 بیت‌استریم | [report](S27_compressors/report.md) |
| S28 | ارزیابی فریم‌ورک cafe (`cafe/eval/evaluate.py`) | 33 جفت | [README](S28_cafe_evaluation/README.md) |

## سؤال ۱: یک FPGA، RTL متفاوت → اندازه و زمان عوض می‌شود؟

- S01، بدون compression: 8 طراحی → 1 اندازه‌ی متمایز (2,192,012 B).
- S01، با compression: 205,668 تا 1,381,216 B (6.72×).
- S06 (کف نویز پیاده‌سازی، همان RTL): CV = 5.93%، بازه 16.06%.
  → اختلاف ناشی از RTL در S01 (571.6%) در برابر نویز (16.06%).
- S03 (homo): r(LUT٪، نسبت compression) = 0.951
- S03 (hetero): r(LUT٪، نسبت compression) = 0.939

## سؤال ۲: نصف منابع → نصف اندازه؟

- S02: 40 پارت (39 دیوایس)، 19 اندازه‌ی متمایز؛ گروه‌های هم‌دای: xc7s6, xc7s15؛ xc7s25, xc7a12t, xc7a25t؛ xc7s50, xc7a15t, xc7a35t, xc7a50t؛ xc7s75, xc7s100؛ xc7a75t, xc7a100t؛ xc7z007s, xc7z010؛ xc7z012s, xc7z015؛ xc7z014s, xc7z020؛ xcku025, xcku035؛ xcau10p, xcau15p؛ xcau20p, xcau25p, xcku3p, xcku5p؛ xczu2eg, xczu3eg, xczu2cg, xczu3cg؛ xczu4ev, xczu5ev
- برابری با سند: 34 از 37

## سؤال ۳: زمان کانفیگ

- S08: جدول مدل زمان و خروجی `calc_config_time` در گزارش S08.
- S07 (DFX): اندازه‌ی partial در هر pblock: pblock_025: 266,992؛ pblock_050: 325,168؛ pblock_100: 713,816

## floorplan آگاه از پیکربندی (S10، S23، S24، S28)

- S10: 37 نقطه؛ جزئیات در گزارش همان مطالعه.
- S23: 42 نقطه؛ جزئیات در گزارش همان مطالعه.
- S24: 60 نقطه؛ جزئیات در گزارش همان مطالعه.
- S28 (cafe): 33 جفت؛ صرفه‌جویی اجرای انتخابی 22.8٪ (بهترین directive خود Vivado 4.1٪).
  میانگین تکرارهای تازه (بدون اثر انتخاب)، آزمون‌های چندگانه و قدرت مدل تحلیلی درون هر طراحی: [`S28_cafe_evaluation/reanalysis.md`](S28_cafe_evaluation/reanalysis.md).
