# S33 — حصار برای به‌روزرسانی نسخه‌ها (ایده‌ی ۱۱): frameهای متفاوت بین دو نسخه

> تعریف مطالعه (این فایل از `META` در `study.py` تولید شده است). نتایج بعد از اجرا در `results/` نوشته می‌شوند.

## سؤال

آیا pblock و پیاده‌سازی incremental تعداد frameهای متفاوت بین نسخه‌ی ۱ و ۲ را روی تغییرهای بیشتر، دو پرشدگی pblock و دو دیوایس هم کم می‌کنند (گسترش S25)؟

## فرضیه‌ها

- H1: pblock + incremental کمترین frame متفاوت را در همه‌ی تغییرها و هر دو دیوایس دارد.
- H2: pblock پرتر (fill 0.85) frame متفاوت کمتری از pblock کم‌پرتر (fill 0.5) می‌دهد.
- H3: بدون incremental، pblock به‌تنهایی frame متفاوت را کم نمی‌کند (S25: آزاد و pblock تازه هر دو بزرگ‌اند).

## طراحی آزمایش

| مورد | مقدار |
|---|---|
| متغیر مستقل | تغییر (۵ نوع) × جایابی (آزاد، pblock fill 0.85، pblock fill 0.5) × پیاده‌سازی (تازه، incremental) × طراحی (۵٪ و ۱۲٪ LUT) × دیوایس (xc7a100t، xc7a200t). |
| متغیرهای کنترل | کلاک ۱۰ ns، گزینه‌های پیش‌فرض، RTL ثابت top2. |
| خروجی‌ها | frameهای متفاوت بین دو بیت‌استریم غیرفشرده (tools/bitstream_frames.py frame_diff)، اندازه‌ی فشرده‌ی هر دو نسخه. |
| flow | `build` (`experiments/common/build.tcl`) |
| دیوایس‌های کاندید (به ترتیب ترجیح) | `xc7a100t`, `xc7a200t` |

## انتظار از ادبیات

—

## استقلال

- هر نقطه یک فرایند Vivado جدا در `work/S33/<point>/` است؛ هیچ checkpoint یا فایلی بین نقاط مشترک نیست.
- variantهای bitstream یک نقطه هر کدام از یک `open_checkpoint` تازه‌ی همان طراحی مسیریابی‌شده نوشته می‌شوند.
- گزارش فقط `results/results.csv` همین مطالعه را می‌خواند.

## اجرا

```bash
python3 experiments/run.py run S33 -j 2
```

## خروجی

- `results/results.csv` — یک سطر برای هر (نقطه، variant)
- `results/report.md` — گزارش کامل با بررسی فرضیه‌ها
- `results/environment.json` — نسخه‌ی Vivado، سیستم‌عامل، CPU/RAM، commit
