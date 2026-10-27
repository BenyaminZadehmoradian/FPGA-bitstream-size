# S11 — گزینه‌های سنتز (synth_design) یکی‌یکی

> تعریف مطالعه (این فایل از `META` در `study.py` تولید شده است). نتایج بعد از اجرا در `results/` نوشته می‌شوند.

## سؤال

کدام گزینه‌های سنتز اندازه‌ی فشرده‌ی بیت‌استریم (و در نتیجه زمان کانفیگ) را تغییر می‌دهند، چقدر، و با چه هزینه‌ای در منابع و timing؟

## فرضیه‌ها

- H1: اندازه‌ی غیرفشرده برای همه‌ی گزینه‌ها ثابت است.
- H2: دست‌کم یک گزینه اندازه‌ی فشرده را بیش از ۱٪ تغییر می‌دهد.
- H3: گزینه‌هایی که منابع را کم می‌کنند (AreaOptimized_*، resource_sharing) اندازه‌ی فشرده را کم می‌کنند؛ گزینه‌هایی که منطق را به LUT منتقل می‌کنند (max_dsp 0، max_bram 0، no_srlextract) آن را زیاد می‌کنند.
- H4: اثر هر گزینه از طریق تعداد ستون×CR لمس‌شده توضیح داده می‌شود (r بالا).

## طراحی آزمایش

| مورد | مقدار |
|---|---|
| متغیر مستقل | یک گزینه‌ی synth_design در هر نقطه (directive، flatten_hierarchy، fsm_extraction، resource_sharing، shreg_min_size، max_bram/dsp، no_lc، control_set_opt_threshold، keep_equivalent_registers، retiming، cascade_dsp، bufg، fanout_limit، no_srlextract). |
| متغیرهای کنترل | RTL (دو طراحی: ترکیبی مصنوعی و ترکیب واقعی PicoRV32+SHA-256+AES)، دیوایس، کلاک ۱۰ ns، directiveهای پیاده‌سازی پیش‌فرض. |
| خروجی‌ها | LUT/FF/BRAM/DSP، WNS، توان، frame غیرصفر، ستون×CR، اندازه‌ی بدون/با compression. |
| flow | `build` (`experiments/common/build.tcl`) |
| دیوایس‌های کاندید (به ترتیب ترجیح) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## انتظار از ادبیات

UG901 (گزینه‌های synth_design)؛ اثر روی اندازه‌ی بیت‌استریم در ادبیات اندازه‌گیری نشده است.

## استقلال

- هر نقطه یک فرایند Vivado جدا در `work/S11/<point>/` است؛ هیچ checkpoint یا فایلی بین نقاط مشترک نیست.
- variantهای bitstream یک نقطه هر کدام از یک `open_checkpoint` تازه‌ی همان طراحی مسیریابی‌شده نوشته می‌شوند.
- گزارش فقط `results/results.csv` همین مطالعه را می‌خواند.

## اجرا

```bash
python3 experiments/run.py run S11 -j 2
```

## خروجی

- `results/results.csv` — یک سطر برای هر (نقطه، variant)
- `results/report.md` — گزارش کامل با بررسی فرضیه‌ها
- `results/environment.json` — نسخه‌ی Vivado، سیستم‌عامل، CPU/RAM، commit
