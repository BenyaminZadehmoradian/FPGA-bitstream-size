# S07 — بازپیکربندی جزئی (DFX): اندازه‌ی بیت‌استریم partial

> تعریف مطالعه (این فایل از `META` در `study.py` تولید شده است). نتایج بعد از اجرا در `results/` نوشته می‌شوند.

## سؤال

اندازه‌ی بیت‌استریم partial به چه بستگی دارد: به محتوای RM یا به اندازه‌ی ناحیه (pblock)؟

## فرضیه‌ها

- H1: در یک pblock ثابت، همه‌ی RMها (شمارنده، ۴ lane، ۸ lane و blank) بیت‌استریم partial **هم‌اندازه** دارند (VERSATILE 2025، Duhem 2012).
- H2: اندازه‌ی partial با اندازه‌ی pblock (تعداد frame) رشد می‌کند.
- H3: بیت‌استریم کامل همه‌ی پیکربندی‌ها هم‌اندازه است.

## طراحی آزمایش

| مورد | مقدار |
|---|---|
| متغیر مستقل | پهنای pblock (۲۵٪، ۵۰٪، ۱۰۰٪ ستون‌های SLICE یک clock region) × RM. |
| متغیرهای کنترل | دیوایس، طراحی static (قفل‌شده در هر اجرا)، Vivado، گزینه‌های bitstream پیش‌فرض. |
| خروجی‌ها | اندازه‌ی partial و full، تعداد frame partial، md5. |
| flow | `dfx` (`experiments/common/dfx.tcl`) |
| دیوایس‌های کاندید (به ترتیب ترجیح) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## انتظار از ادبیات

UG909؛ VERSATILE 2025 (۵ RM، همه ۱,۲۳۸,۳۰۸ B)؛ Duhem 2012 (AES enc/dec/blackbox هم‌اندازه).

## استقلال

- هر نقطه یک فرایند Vivado جدا در `work/S07/<point>/` است؛ هیچ checkpoint یا فایلی بین نقاط مشترک نیست.
- variantهای bitstream یک نقطه هر کدام از یک `open_checkpoint` تازه‌ی همان طراحی مسیریابی‌شده نوشته می‌شوند.
- گزارش فقط `results/results.csv` همین مطالعه را می‌خواند.

## اجرا

```bash
python3 experiments/run.py run S07 -j 2
```

## خروجی

- `results/results.csv` — یک سطر برای هر (نقطه، variant)
- `results/report.md` — گزارش کامل با بررسی فرضیه‌ها
- `results/environment.json` — نسخه‌ی Vivado، سیستم‌عامل، CPU/RAM، commit
