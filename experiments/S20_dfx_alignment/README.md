# S20 — بیت‌استریم partial: ارتفاع و هم‌ترازی pblock، compression و RESET_AFTER_RECONFIG

> تعریف مطالعه (این فایل از `META` در `study.py` تولید شده است). نتایج بعد از اجرا در `results/` نوشته می‌شوند.

## سؤال

اندازه‌ی partial (و زمان بازپیکربندی) به هم‌ترازی ناحیه با ردیف‌های frame چگونه وابسته است؟ و با compression، آیا محتوای RM هم مهم می‌شود؟

## فرضیه‌ها

- H1: بدون compression، همه‌ی RMهای یک pblock partial هم‌اندازه دارند (تکرار S07).
- H2: pblock با نصف ارتفاع CR، اگر داخل یک CR باشد، همان تعداد frame و همان اندازه‌ی partial را دارد که pblock با ارتفاع کامل (frame کل ارتفاع CR را می‌پوشاند).
- H3: pblockی که از مرز CR عبور کند، تعداد frame partial را تقریباً دو برابر می‌کند.
- H4: با compression، اندازه‌ی partial به محتوای RM وابسته می‌شود (RM بزرگ‌تر → partial بزرگ‌تر)؛ blank کوچک‌ترین است.
- H5: RESET_AFTER_RECONFIG اندازه‌ی partial را تغییر می‌دهد (GSR/GRESTORE در partial).

## طراحی آزمایش

| مورد | مقدار |
|---|---|
| متغیر مستقل | شکل pblock (ارتفاع ۱ یا ۰٫۵ CR، جابه‌جایی ۰، ۰٫۲۵، ۰٫۵، ۰٫۷۵ CR) × compression × RESET_AFTER_RECONFIG. |
| متغیرهای کنترل | دیوایس، طراحی static، پهنای pblock (۵۰٪ ستون‌های CR)، RMها (شمارنده، ۴ و ۱۲ lane، blank). |
| خروجی‌ها | اندازه و frame partial و full برای هر RM، md5. |
| flow | `dfx` (`experiments/common/dfx.tcl`) |
| دیوایس‌های کاندید (به ترتیب ترجیح) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## انتظار از ادبیات

UG909 (frame کل ارتفاع clock region؛ RESET_AFTER_RECONFIG؛ SNAPPING_MODE)؛ S07.

## استقلال

- هر نقطه یک فرایند Vivado جدا در `work/S20/<point>/` است؛ هیچ checkpoint یا فایلی بین نقاط مشترک نیست.
- variantهای bitstream یک نقطه هر کدام از یک `open_checkpoint` تازه‌ی همان طراحی مسیریابی‌شده نوشته می‌شوند.
- گزارش فقط `results/results.csv` همین مطالعه را می‌خواند.

## اجرا

```bash
python3 experiments/run.py run S20 -j 2
```

## خروجی

- `results/results.csv` — یک سطر برای هر (نقطه، variant)
- `results/report.md` — گزارش کامل با بررسی فرضیه‌ها
- `results/environment.json` — نسخه‌ی Vivado، سیستم‌عامل، CPU/RAM، commit
