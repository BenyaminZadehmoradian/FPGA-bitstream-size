# S08 — زمان کانفیگ: مدل datasheet و `calc_config_time`

> تعریف مطالعه (این فایل از `META` در `study.py` تولید شده است). نتایج بعد از اجرا در `results/` نوشته می‌شوند.

## سؤال

با اندازه‌های واقعی همین طراحی، زمان کانفیگ کامل برای رابط‌های مختلف چقدر است، و compression چه سهمی از آن را کم می‌کند وقتی بخش ثابت (`TPL`) را هم حساب کنیم؟

## فرضیه‌ها

- H1: بدون compression، زمان کانفیگ برای همه‌ی طراحی‌های یک دیوایس یکسان است (چون اندازه یکسان است) — از S01 نتیجه می‌شود و این‌جا با `calc_config_time` چک می‌شود.
- H2: سود زمانی compression از سود اندازه‌ای کمتر است، چون `TPL` ثابت است؛ و هر چه رابط سریع‌تر باشد، این اختلاف بیشتر می‌شود.
- H3: `calc_config_time` (اگر در این نسخه‌ی Vivado موجود باشد) با مدل `TPL + bits/(width × f)` سازگار است.

## طراحی آزمایش

| مورد | مقدار |
|---|---|
| متغیر مستقل | دیوایس × حالت کانفیگ (SPIx1، SPIx4، BPI16، SelectMAP32) × compression. |
| متغیرهای کنترل | RTL (۳۰٪ LUT ناهمگن + شمارنده)، Vivado، directiveها. |
| خروجی‌ها | اندازه‌ی بیت‌استریم، `calc_config_time` (typical/min/max، با clk_freq و POR ramp) برای هر CONFIG_MODE، زمان مدل datasheet. |
| flow | `build` (`experiments/common/build.tcl`) |
| دیوایس‌های کاندید (به ترتیب ترجیح) | `xc7a35t`, `xc7a100t`, `xc7a200t`, `xc7z020`, `xc7k160t`, `xcau25p`, `xcku3p`, `xczu3eg` |

## انتظار از ادبیات

UG470/UG570 (calc_config_time)؛ DS181–183، DS922/923/925 (TPL/TPOR)؛ Meyer 2011.

## استقلال

- هر نقطه یک فرایند Vivado جدا در `work/S08/<point>/` است؛ هیچ checkpoint یا فایلی بین نقاط مشترک نیست.
- variantهای bitstream یک نقطه هر کدام از یک `open_checkpoint` تازه‌ی همان طراحی مسیریابی‌شده نوشته می‌شوند.
- گزارش فقط `results/results.csv` همین مطالعه را می‌خواند.

## اجرا

```bash
python3 experiments/run.py run S08 -j 2
```

## خروجی

- `results/results.csv` — یک سطر برای هر (نقطه، variant)
- `results/report.md` — گزارش کامل با بررسی فرضیه‌ها
- `results/environment.json` — نسخه‌ی Vivado، سیستم‌عامل، CPU/RAM، commit
