# S12 — گزینه‌های پیاده‌سازی (opt، power_opt، place، phys_opt، route) یکی‌یکی

> تعریف مطالعه (این فایل از `META` در `study.py` تولید شده است). نتایج بعد از اجرا در `results/` نوشته می‌شوند.

## سؤال

با RTL و سنتز ثابت، کدام مرحله و کدام directive پیاده‌سازی اندازه‌ی فشرده را عوض می‌کند؟ آیا directiveهای مبتنی بر یادگیری ماشینِ خود Vivado (`Auto_1..3`) هم اثری دارند؟

## فرضیه‌ها

- H1: اندازه‌ی غیرفشرده ثابت است.
- H2: directiveهای place بیشترین اثر را دارند (S06: تا +۱۶٪ با AltSpreadLogic_high)؛ route و phys_opt اثر کمتری دارند.
- H3: power_opt_design اندازه را تغییر می‌دهد (BRAM enable gating و clock gating منطق اضافه می‌کند).
- H4: directiveهایی که منطق را پخش می‌کنند (SpreadLogic، ExtraNetDelay) ستون×CR و اندازه‌ی فشرده را بالا می‌برند.

## طراحی آزمایش

| مورد | مقدار |
|---|---|
| متغیر مستقل | یک گزینه در هر نقطه: opt_design (۸ directive + بدون opt)، power_opt قبل/بعد از place، place_design (همه‌ی directiveها + no_timing_driven)، phys_opt_design (۹ directive)، route_design (۹ directive + no_timing_driven)، phys_opt بعد از route؛ + Auto_1..3 روی UltraScale+. |
| متغیرهای کنترل | RTL ترکیبی (۲۰٪ LUT، DSP، BRAM، حافظه، SRL)، سنتز پیش‌فرض، دیوایس، کلاک ۸ ns. |
| خروجی‌ها | LUT/FF، WNS، توان، frame غیرصفر، ستون×CR، اندازه‌ی بدون/با compression، زمان اجرا. |
| flow | `build` (`experiments/common/build.tcl`) |
| دیوایس‌های کاندید (به ترتیب ترجیح) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## انتظار از ادبیات

UG904 (directiveهای opt/place/phys_opt/route و Auto_n مبتنی بر ML)؛ S06: تا +۱۶٪ با AltSpreadLogic_high.

## استقلال

- هر نقطه یک فرایند Vivado جدا در `work/S12/<point>/` است؛ هیچ checkpoint یا فایلی بین نقاط مشترک نیست.
- variantهای bitstream یک نقطه هر کدام از یک `open_checkpoint` تازه‌ی همان طراحی مسیریابی‌شده نوشته می‌شوند.
- گزارش فقط `results/results.csv` همین مطالعه را می‌خواند.

## اجرا

```bash
python3 experiments/run.py run S12 -j 2
```

## خروجی

- `results/results.csv` — یک سطر برای هر (نقطه، variant)
- `results/report.md` — گزارش کامل با بررسی فرضیه‌ها
- `results/environment.json` — نسخه‌ی Vivado، سیستم‌عامل، CPU/RAM، commit
