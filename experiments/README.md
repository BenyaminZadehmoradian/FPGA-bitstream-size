# آزمایش‌های Vivado: اندازه‌ی بیت‌استریم و زمان کانفیگ

این پوشه ۹ مطالعه‌ی **مستقل** دارد که ادعاهای بخش تحلیل (`docs/analysis.md`) را روی Vivado خود شما می‌آزمایند.

## اصول طراحی آزمایش

1. **هر مطالعه یک سؤال و فرضیه‌های مشخص دارد** (`SNN_*/README.md`) و فقط یک متغیر مستقل را تغییر می‌دهد.
2. **استقلال کامل:**
   - هر نقطه‌ی هر مطالعه یک فرایند Vivado جدا است، در پوشه‌ی جدای `work/SNN/<point>/`. هیچ checkpoint، IP یا فایل موقتی بین نقاط یا مطالعه‌ها مشترک نیست.
   - variantهای bitstream (مثلاً بدون/با compression) از یک طراحی مسیریابی‌شده‌ی **یکسان** نوشته می‌شوند. هر variant از یک `open_checkpoint` تازه شروع می‌شود تا گزینه‌ها به هم نشت نکنند. این کار اثر compression را دقیق جدا می‌کند.
   - هر مطالعه فقط در `SNN_*/results/` خودش می‌نویسد و گزارشش فقط `results.csv` خودش را می‌خواند.
3. **بعد از هر نقطه** `results.csv` به‌روز می‌شود (اگر اجرا قطع شود، نتایج تا آن لحظه می‌مانند). **بعد از هر مطالعه** `report.md` کامل ساخته می‌شود.
4. **قابل ادامه:** نقاطی که قبلاً تمام شده‌اند دوباره اجرا نمی‌شوند، مگر با `--force`.
5. **مقایسه با سند:** اندازه‌ی هر بیت‌استریم غیرفشرده خودکار با جدول‌های `data/` (UG470، UG570، UG1085) مقایسه می‌شود.
6. **ایمنی برد:** فقط S09 به برد دست می‌زند. طراحی آن هیچ پورت I/O ندارد و قبل از برنامه‌ریزی تأیید می‌گیرد.

## پیش‌نیاز

- Linux، Python ≥ 3.8 (فقط کتابخانه‌ی استاندارد)، Vivado (ML Standard رایگان کافی است) با device support برای Artix-7 و Spartan-7 و در صورت امکان Zynq-7000، Kintex-7 و UltraScale+.
- حدود ۴ تا ۸ GB RAM به‌ازای هر job موازی و ۲۰ تا ۴۰ GB فضای دیسک در `work/`.
- S07 (DFX) به لایسنس Dynamic Function eXchange نیاز دارد که در Vivado ML رایگان است.

## اجرا

```bash
cd FPGA-bitstream-size
source /tools/Xilinx/Vivado/<version>/settings64.sh      # یا: export VIVADO=/path/to/vivado
python3 experiments/run.py preflight                     # نسخه‌ی Vivado و پارت‌های نصب‌شده
python3 experiments/run.py list                          # نقاط هر مطالعه
python3 experiments/run.py run S01                       # یک مطالعه
python3 experiments/run.py run all -j 2                  # همه (به‌جز S09)
python3 experiments/run.py summary                       # experiments/SUMMARY.md
# اختیاری، فقط اگر برد 7-series وصل است:
python3 experiments/run.py hw --part xc7a35tcpg236-1 --repeats 5
```

گزینه‌ها: `-j N` تعداد Vivado موازی، `--force` اجرای دوباره، `--keep-dcp` نگه داشتن checkpointها، `--timeout` (ثانیه، پیش‌فرض ۴ ساعت برای هر نقطه).

## مطالعه‌ها

| مطالعه | سؤال | نقاط | زمان تقریبی (j=1) |
|---|---|---|---|
| [S01](S01_same_device_different_rtl/README.md) | یک FPGA، ۸ RTL | ۸ | ۳۰ تا ۶۰ دقیقه |
| [S02](S02_same_rtl_different_devices/README.md) | یک RTL، همه‌ی دیوایس‌های نصب‌شده | تا ۴۰ | ۱ تا ۴ ساعت |
| [S03](S03_utilization_sweep/README.md) | جاروب utilization، همگن/ناهمگن | ۲۲ | ۲ تا ۵ ساعت |
| [S04](S04_bram_content/README.md) | محتوای BRAM | ۷ | ۳۰ تا ۶۰ دقیقه |
| [S05](S05_bitstream_options/README.md) | گزینه‌های bitstream | ۱ (۱۲ variant) | ۱۵ دقیقه |
| [S06](S06_implementation_noise/README.md) | نویز پیاده‌سازی | ۷ | ۴۰ تا ۸۰ دقیقه |
| [S07](S07_partial_reconfiguration/README.md) | DFX / partial | ۳ | ۳۰ تا ۶۰ دقیقه |
| [S08](S08_configuration_time/README.md) | زمان کانفیگ | تا ۸ | ۱ تا ۲ ساعت |
| [S09](S09_hardware_programming_time/README.md) | زمان واقعی روی برد (اختیاری) | ۲ build + برنامه‌ریزی | ۱۵ دقیقه |

## خروجی هر مطالعه

```
SNN_*/results/results.csv        یک سطر برای هر (نقطه، variant)
SNN_*/results/report.md          گزارش کامل: تعریف، محیط، جدول‌ها، بررسی فرضیه‌ها، جمع‌بندی، خطاها
SNN_*/results/environment.json   نسخه‌ی Vivado، سیستم‌عامل، CPU، RAM، commit
work/SNN/<point>/                خروجی خام: vivado.log، util.rpt، v_<variant>.bin، facts.txt، stages.csv
```

ستون‌های اصلی `results.csv`: `point`، `variant`، `part`، `status`، `bin_bytes`، `bin_md5`، `doc_bits`، `match_doc`، `frames`، `nonzero_frac`، `unique_frac`، `gzip`، `xz`، `mfwr`، `lut_used/pct`، `ff_used`، `bram_used`، `dsp_used`، `run_seconds` و برچسب‌های هر مطالعه.

## RTL

همه‌ی مدارهای S01 تا S06 و S08 از **یک** فایل پارامتری می‌آیند (`rtl/top.v` + `rtl/lane.v`)، با فقط سه پورت `clk`، `din` و `dout`. بنابراین در هر پکیجی جا می‌شوند و هیچ قید پایه‌ای لازم ندارند. چون پایه‌ها قید ندارند، DRCهای `NSTD-1` و `UCIO-1` به هشدار تبدیل شده‌اند. **این بیت‌استریم‌ها را روی برد بار نکنید.** فقط بیت‌استریم S09 برای برد امن است.

| پارامتر | اثر |
|---|---|
| `LANES` | تعداد lane (هر lane: LFSR ۳۲ بیتی + انباشتگر ۳۲ بیتی، حدود ۷۵ LUT و ۶۴ FF) |
| `HETERO` | ۰: laneها هم‌منطق (فقط seed متفاوت)؛ ۱: tap، چرخش و ثابت هر lane متفاوت |
| `MULT_LANES` | laneهای ضرب‌کننده (DSP) |
| `NBRAM` | تعداد بانک BRAM ۱۰۲۴×۳۲ با محتوای `bram_init.mem` (برای هر نقطه تولید می‌شود) |
| `COUNTER` | شمارنده‌ی ۳۲ بیتی |

## اعتبارسنجی بدون Vivado

کل زنجیره (runner، Tcl، تحلیل bin، گزارش‌ها) با یک Vivado شبیه‌سازی‌شده (stub در tclsh) آزموده شده است. RTL با Yosys (`synth_xilinx -family xc7`) سنتز شد: هر lane حدود ۷۵ LUT است، BRAM به RAMB36E1 و ضرب به DSP48E1 نگاشت می‌شود. اعداد واقعی فقط از اجرای Vivado شما به دست می‌آیند.

## عیب‌یابی

- **`vivado not found`**: `settings64.sh` را source کنید یا `export VIVADO=/path/to/bin/vivado`.
- **دیوایسی در فهرست نیست**: خروجی `preflight` دیوایس‌های نصب‌نشده را نشان می‌دهد. با Vivado Installer → Add Design Tools or Devices نصبشان کنید و مطالعه را دوباره اجرا کنید (نقاط انجام‌شده تکرار نمی‌شوند).
- **نقطه‌ی FAILED**: `work/SNN/<point>/vivado.log` و `FAILED` را ببینید. گزارش، خطاها را در پیوست می‌آورد.
- **کمبود RAM**: `-j 1`.
- **`calc_config_time`**: اگر در S08 خروجی عددی نداد، بخش `@@CCT_HELP` در `work/S08/*/vivado.log` راهنمای آن را دارد؛ همان را بفرستید.
