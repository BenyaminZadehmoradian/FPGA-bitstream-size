# آزمایش‌های Vivado: اندازه‌ی بیت‌استریم و زمان کانفیگ

این پوشه ۲۶ مطالعه‌ی **مستقل** (S01 تا S26) دارد که ادعاهای بخش تحلیل (`docs/analysis.md`) را روی Vivado خود شما می‌آزمایند. S27 (`run.py compressors`) بدون Vivado روی بیت‌استریم‌های تولیدشده اجرا می‌شود و S28 ارزیابی فریم‌ورک cafe است (`cafe/eval/evaluate.py`).

- S01 تا S09: پرسش‌های اصلی.
- S10 تا S21: همه‌ی عوامل پیاده‌سازی، به‌علاوه‌ی یک مطالعه‌ی هوش مصنوعی (S19).
- S22 تا S26: تکرار مطالعه‌ی AI، floorplan در برابر utilization، نویز با floorplan، نسخه‌های طراحی و محل پایه‌ها.
- نتایج منتشرشده در [`results/`](../results/) هستند و جمع‌بندی همه در [`results/SUMMARY.md`](../results/SUMMARY.md).
- نقشه‌ی کامل عوامل و نقش AI: [`docs/factors_and_ai.md`](../docs/factors_and_ai.md).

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

گزینه‌ها:

- `-j N`: تعداد Vivado موازی.
- `--force`: اجرای دوباره.
- `--keep-dcp`: نگه داشتن checkpointها.
- `--timeout`: ثانیه، پیش‌فرض ۴ ساعت برای هر نقطه؛ S21 خودش حداقل ۱۶ ساعت می‌گیرد.
- `--only`: فقط نقاط انتخاب‌شده.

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
| [S10](S10_floorplan_compaction/README.md) | floorplan: مساحت، شکل، هم‌ترازی با ردیف frame، محل pblock | ۳۷ | ۴ ساعت |
| [S11](S11_synthesis_options/README.md) | همه‌ی گزینه‌های `synth_design` (۲ طراحی) | ۷۶ | ۹ ساعت |
| [S12](S12_implementation_options/README.md) | همه‌ی گزینه‌های opt/power_opt/place/phys_opt/route و `Auto_n` | ۵۶ | ۷ ساعت |
| [S13](S13_timing_constraint/README.md) | جاروب قید کلاک | ۱۸ | ۲ ساعت |
| [S14](S14_real_designs/README.md) | PicoRV32، SHA-256، AES: پیکربندی، تکثیر و ترکیب | ۲۶ | ۵ ساعت |
| [S15](S15_implementation_style/README.md) | BRAM/LUTRAM/FF، DSP/LUT، SRL/FF (فاکتوریل) | ۱۲ | ۱٫۵ ساعت |
| [S16](S16_io_clocking/README.md) | تعداد و استاندارد I/O، کلاک و MMCM، UNUSEDPIN | ۲۲ | ۲٫۵ ساعت |
| [S17](S17_speed_temperature_grade/README.md) | درجه‌ی سرعت/دما/ولتاژ، xa/xq روی یک دای | ۵۴ | ۴ ساعت |
| [S18](S18_random_doe/README.md) | ۱۶۰ نقطه‌ی تصادفی روی همه‌ی عوامل + ۱۲ تکرار نویز (داده‌ی ML) | ۱۷۲ | ۹ ساعت |
| [S19](S19_ai_guided_optimization/README.md) | **AI**: مدل جانشین در برابر جست‌وجوی تصادفی (تطبیقی، ۸ دور) | ۶۴ | ۴ ساعت |
| [S20](S20_dfx_alignment/README.md) | partial: ارتفاع و هم‌ترازی pblock، compression، reset | ۱۱ | ۲ ساعت |
| [S21](S21_all_bitstream_properties/README.md) | همه‌ی خواص bitstream و همه‌ی مقادیر مجاز (از خود Vivado) | ۲ (چند صد variant) | ۳ تا ۸ ساعت |
| [S22](S22_ai_search_replicated/README.md) | **AI نسخه‌ی ۲**: random forest، پیش‌بررسی شدنی بودن، ۳ تکرار مستقل | ۱۴۴ (۱۸ دور) | ۴ ساعت با -j 8 |
| [S23](S23_floorplan_utilization/README.md) | floorplan × utilization (تا ۶۰٪) × دیوایس (7A100T، 7A200T، US+) | حدود ۴۰ | ۵ ساعت با -j 6 |
| [S24](S24_noise_under_floorplan/README.md) | نویز جایابی (۱۰ seed) با و بدون floorplan؛ آزمون Welch | ۶۰ | ۶ ساعت با -j 6 |
| [S25](S25_design_revisions/README.md) | دو نسخه‌ی طراحی: frameهای متفاوت (آزاد/pblock × تازه/incremental) | ۲۴ (هر کدام ۲ پیاده‌سازی) | ۳ ساعت |
| [S26](S26_io_placement/README.md) | محل پایه‌های I/O نسبت به منطق | ۱۶ | ۱٫۵ ساعت |
| S27 (`run.py compressors`) | فشرده‌سازهای ادبیات روی بیت‌استریم‌های تولیدشده، بدون Vivado | تا ۴۰۰ بیت‌استریم | ۲۰ دقیقه |

زمان‌های S10 تا S21 تخمینی و برای `-j 1` روی یک دسکتاپ هستند (هر نقطه روی xc7a100t حدود ۴ تا ۸ دقیقه). با `-j 6` تقریباً بر ۵ تقسیم می‌شوند.

### ابزارهای جدید (S10 به بعد)

- **`rtl/top2.v`:** نسخه‌ی گسترش‌یافته‌ی `top.v` با:
  - سبک حافظه، ضرب و شیفت؛
  - تعداد I/O، تعداد کلاک و MMCM؛
  - `SEED` (برای تکرار نویز).
- **`rtl/real_top.v`:** هسته‌های واقعی (`rtl/third_party`) پشت سه پایه.
- **`common/build.tcl`** knobهای تازه دارد (همه اختیاری؛ پیش‌فرض‌ها همان رفتار S01 تا S08 را می‌دهند):
  - قید کلاک و XDC؛
  - directive برای opt، power_opt، phys_opt و phys_opt بعد از route؛
  - **pblock خودکار** با پارامترهای fill، ارتفاع بر حسب clock region، جابه‌جایی و محل؛
  - **معیارهای جای‌پا**: ستون × clock region که جایابی و مسیریابی لمس می‌کنند؛
  - WNS، TNS، توان، تعداد control set و ترکیب سلول‌ها؛
  - **فهرست خودکار همه‌ی خواص bitstream**.
- **`run.py run SNN --only a,b*`:** فقط چند نقطه را اجرا می‌کند (برای آزمون سریع).
- **`run.py ml`:** تحلیل یادگیری ماشین روی نتایج همه‌ی مطالعه‌ها. خروجی در `ml/results/report.md` نوشته می‌شود. با scikit-learn از random forest و gradient boosting استفاده می‌کند؛ بدون آن، ridge خالص پایتون.
- **مطالعه‌ی تطبیقی (S19):**
  - runner آن را دور به دور اجرا می‌کند و نتایج هر دور به `propose()` دور بعد داده می‌شود.
  - اگر اجرا قطع شود، دورهای انجام‌شده دوباره استفاده می‌شوند.

## خروجی هر مطالعه

```
SNN_*/results/results.csv        یک سطر برای هر (نقطه، variant)
SNN_*/results/report.md          گزارش کامل: تعریف، محیط، جدول‌ها، بررسی فرضیه‌ها، جمع‌بندی، خطاها
SNN_*/results/environment.json   نسخه‌ی Vivado، سیستم‌عامل، CPU، RAM، commit، بازه‌ی واقعی اجرای نقاط
work/SNN/<point>/                خروجی خام: vivado.log، util.rpt، v_<variant>.bin، facts.txt، stages.csv
```

`SNN_*/results/` محلی است و در git نمی‌آید. برای انتشار، `python3 experiments/run.py publish all` فایل‌های آن را (بدون بیت‌استریم) در `results/SNN_*/` کپی می‌کند و `python3 experiments/run.py summary` فایل `results/SUMMARY.md` را می‌سازد.

ستون‌های اصلی `results.csv`: `point`، `variant`، `part`، `status`، `bin_bytes`، `bin_md5`، `doc_bits`، `match_doc`، `frames`، `nonzero_frac`، `unique_frac`، `gzip`، `xz`، `mfwr`، `lut_used/pct`، `ff_used`، `bram_used`، `dsp_used`، `run_seconds` و برچسب‌های هر مطالعه.

## RTL

همه‌ی مدارهای S01 تا S06 و S08 از **یک** فایل پارامتری می‌آیند (`rtl/top.v` + `rtl/lane.v`)، با فقط سه پورت `clk`، `din` و `dout`. بنابراین در هر پکیجی جا می‌شوند و هیچ قید پایه‌ای لازم ندارند. چون پایه‌ها قید ندارند، DRCهای `NSTD-1` و `UCIO-1` به هشدار تبدیل شده‌اند. **این بیت‌استریم‌ها را روی برد بار نکنید.** فقط بیت‌استریم S09 برای برد امن است.

| پارامتر | اثر |
|---|---|
| `LANES` | تعداد lane (هر lane: LFSR ۳۲ بیتی + انباشتگر ۳۲ بیتی، حدود ۶۳ LUT در Vivado (عددی که S23 استفاده می‌کند) و حدود ۷۵ LUT در Yosys، و ۶۴ FF) |
| `HETERO` | ۰: laneها هم‌منطق (فقط seed متفاوت)؛ ۱: tap، چرخش و ثابت هر lane متفاوت |
| `MULT_LANES` | laneهای ضرب‌کننده (DSP) |
| `NBRAM` | تعداد بانک BRAM ۱۰۲۴×۳۲ با محتوای `bram_init.mem` (برای هر نقطه تولید می‌شود) |
| `COUNTER` | شمارنده‌ی ۳۲ بیتی |

## اعتبارسنجی بدون Vivado

کل زنجیره (runner، Tcl، تحلیل bin، گزارش‌ها) با یک Vivado شبیه‌سازی‌شده (stub در tclsh) آزموده شده است. RTL با Yosys (`synth_xilinx -family xc7`) سنتز شد: هر lane حدود ۷۵ LUT است (در Vivado حدود ۶۳)، BRAM به RAMB36E1 و ضرب به DSP48E1 نگاشت می‌شود. اعداد واقعی فقط از اجرای Vivado شما به دست می‌آیند.

## عیب‌یابی

- **`vivado not found`**: `settings64.sh` را source کنید یا `export VIVADO=/path/to/bin/vivado`.
- **دیوایسی در فهرست نیست**: خروجی `preflight` دیوایس‌های نصب‌نشده را نشان می‌دهد. با Vivado Installer → Add Design Tools or Devices نصبشان کنید و مطالعه را دوباره اجرا کنید (نقاط انجام‌شده تکرار نمی‌شوند).
- **نقطه‌ی FAILED**: `work/SNN/<point>/vivado.log` و `FAILED` را ببینید. گزارش، خطاها را در پیوست می‌آورد.
- **کمبود RAM**: `-j 1`.
- **`calc_config_time`**: اگر در S08 خروجی عددی نداد، بخش `@@CCT_HELP` در `work/S08/*/vivado.log` راهنمای آن را دارد؛ همان را بفرستید.
