# cafe: کوچک کردن بیت‌استریم با floorplan آگاه از پیکربندی

**cafe** (Configuration-Aware Floorplanning Engine) فریم‌ورکی است که از RTL یا checkpoint سنتز شروع می‌کند و یک floorplan پیدا می‌کند که **بیت‌استریم فشرده** را کوچک‌تر کند، در نتیجه **زمان کانفیگ** هم کم شود. شرطش این است که timing نقض نشود (WNS و WHS ≥ ۰). با `--timing no-worse` شرط سخت‌تر می‌شود: WNS نباید از baseline بدتر باشد.

پایه‌ی آن نتایج S01 تا S27 همین مخزن است:

- اندازه‌ی فشرده را تعداد جفت‌های (ستون tile، clock region) تعیین می‌کند که جایابی و مسیریابی لمس می‌کنند. همبستگی بین ۰٫۹۷ و ۰٫۹۹۸ است (S10، S23، S24)، و درون هر طراحی هم بالاست (میانه‌ی r = ۰٫۹۴ روی ۳۳ جفت S28).
- یک pblock هم‌تراز با ردیف‌های CR، اندازه را ۱۲ تا ۴۰٪ کم می‌کند و نویز جایابی را هم مهار می‌کند (S10، S23، S24).
- پایه‌های I/O دور از منطق اندازه را ۵ تا ۶۹٪ بزرگ‌تر می‌کنند (S26).
- `CONFIG_MODE` حدود ۲٪ اثر دارد. گزینه‌های دیگر bitstream روی اندازه‌ی فشرده بی‌اثرند (S21).

## روش

```
RTL / synth.dcp
  │  cafe_prepare.tcl   سنتز (یک بار)، تقاضا (LUT/FF/BRAM/DSP)، پایه‌های ثابت،
  │                     مدل دیوایس (همه‌ی سایت‌ها با ستون tile و CR؛ یک بار برای هر part، در cache)
  ▼
candidates.py   همه‌ی مستطیل‌های ممکن: ارتفاع k ردیف CR × ردیف شروع × ستون شروع × fill
  │             (۰٫۸۵، ۰٫۷، ۰٫۵۵، ۰٫۴). هر مستطیل از نظر ظرفیت حتماً جا دارد.
  │             هزینه‌ی تحلیلی = جفت‌های (ستون، CR) داخل مستطیل + جریمه‌ی مسیریابی تا پایه‌های ثابت
  ▼
pick            K کاندید متنوع: ارزان‌ترین در هر سطح fill (حاشیه‌ی timing)، بعد ارزان‌ترین‌های بعدی
  ▼
cafe_impl.tcl   پیاده‌سازی موازی هر کاندید و baseline بدون floorplan در Vivado
  │             (opt، pblock، place، route، WNS/TNS، توان، جای‌پای واقعی، بیت‌استریم فشرده)
  ▼
analysis.py     انتخاب کوچک‌ترین بیت‌استریم با routing کامل، WNS و WHS ≥ 0
                (با --timing no-worse: WNS ≥ WNS baseline)؛ اجرایی که داده‌ی route یا timing ندارد رد می‌شود
  ▼
verify          پیاده‌سازی دوباره‌ی فقط با best_pblock.xdc تحویلی (pblock، پایه‌ها، IOSTANDARD،
                CONTAIN_ROUTING، گزینه‌های bitstream) و بررسی همان شرط‌ها؛ best.bit از همین اجراست
```

**مدل هزینه چقدر بدون Vivado کار می‌کند؟** روی نتایج منتشرشده‌ی S10، S23 و S24، هندسه‌ی pblock (تعداد ستون‌ها × تعداد ردیف CR) با اندازه‌ی فشرده‌ی واقعی همبستگی بالایی دارد:

| part | تعداد نقطه | r |
|---|---|---|
| xc7a100t | ۷۹ | ۰٫۹۶۹ |
| xc7a200t | ۸ | ۰٫۹۸۶ |
| xczu3eg | ۱۲ | ۰٫۹۸۵ |

ولی این همبستگی بیشتر از تفاوت طراحی‌ها و اندازه‌ی pblockها می‌آید (برای دو part آخر n کوچک است). تصمیم واقعی cafe انتخاب بین floorplanهای **یک** طراحی است، و آن‌جا مدل فقط رتبه‌بندی تقریبی می‌دهد. روی ۳۳ جفت S28 ([بازتحلیل](../results/S28_cafe_evaluation/reanalysis.md)):

| معیار درون هر جفت (۶ floorplan) | میانه | کمینه |
|---|---|---|
| Spearman ρ(هزینه‌ی تخمینی، اندازه) | ۰٫۵۸ | −۰٫۳۹ |
| Pearson r(هزینه‌ی تخمینی، اندازه) | ۰٫۵۵ | −۰٫۷۱ |
| Pearson r((ستون، CR) پس از route، اندازه) | ۰٫۹۴ | ۰٫۴۱ |

ارزان‌ترین تخمین فقط در ۶ از ۳۳ جفت واقعاً کوچک‌ترین بود. پس سازوکار درست است، ولی تخمین پیش از اجرا دقیق نیست. به همین دلیل cafe چند کاندید را در Vivado پیاده‌سازی می‌کند. این مدل از داده‌ی بعد از route استفاده نمی‌کند، پس نشت اطلاعات مدل ML ([`docs/analysis.md`](../docs/analysis.md) بخش‌های ۱۷٫۵ و ۲۰٫۵) را ندارد.

ثابت‌های اکتشافی (سطوح fill، حاشیه‌ی یک slice، آستانه‌ی ۴ ستون برای «نزدیک» بودن در `pick`، و `--io-weight`) کالیبره نشده‌اند؛ دلیل انتخاب هر کدام در ابتدای [`candidates.py`](candidates.py) آمده است و همه از خط فرمان قابل تغییرند.

## استفاده

پیش‌نیاز: Python 3.8 یا جدیدتر (فقط کتابخانه‌ی استاندارد) و Vivado در PATH.

```bash
source "$VIVADO_SETTINGS"     # مثلاً /tools/Xilinx/Vivado/2025.2/settings64.sh
cd FPGA-bitstream-size        # یا: pip install -e .  و بعد  cafe optimize ...

# از RTL
python3 -m cafe optimize --rtl top.v core.v --top top --part xc7a100tcsg324-1 \
        --xdc pins.xdc --clock clk=10 -k 6 -j 6 -o cafe_runs/mydesign

# از checkpoint سنتز
python3 -m cafe optimize --dcp post_synth.dcp -k 6 -j 6 -o cafe_runs/mydesign

# داخل Vivado (پروژه یا non-project)، روی طراحی سنتزشده‌ی باز
source cafe/tcl/cafe.tcl
cafe::optimize -k 6 -j 6 -out ./cafe_out
cafe::apply ./cafe_out          ;# best_pblock.xdc را به constraintها اضافه می‌کند

# فقط رتبه‌بندی، بدون Vivado
python3 -m cafe candidates --sites cafe_runs/_devices/<part>/sites.csv --demand out/prepare/demand.txt

# آزمون آفلاین
python3 -m cafe optimize --mock -o /tmp/cafe_mock
python3 -m pytest -q cafe/tests tests      # شامل end-to-end با Vivado جعلی
```

گزینه‌های مهم:

| گزینه | کاربرد |
|---|---|
| `-k` | تعداد floorplanهایی که پیاده‌سازی می‌شوند (پیش‌فرض ۶). baseline همیشه جداگانه اضافه می‌شود. |
| `-j` | تعداد اجرای موازی Vivado |
| `--io near` | پورت‌هایی را که پایه‌ی ثابت ندارند کنار مستطیل می‌گذارد (S26). فقط برای آزمایش است، چون پایه‌ها را PCB تعیین می‌کند؛ نتیجه با `board_safe: false` علامت می‌خورد. پیش‌فرض `keep` به پایه‌ها دست نمی‌زند و پایه‌های ثابت را در هزینه حساب می‌کند. |
| `--timing met` / `no-worse` | `met` (پیش‌فرض): WNS و WHS ≥ ۰ (اگر خود baseline منفی باشد، نه بدتر از آن). `no-worse`: WNS نباید از baseline کمتر شود. |
| `--wns-tol` | slack منفی قابل قبول، به ns |
| `--allow-unplaced-io` | DRCهای NSTD-1 و UCIO-1 را به هشدار تبدیل می‌کند تا طراحی بدون قید پایه هم بیت‌استریم بگیرد. **فقط برای اندازه‌گیری؛ این بیت‌استریم برای برد امن نیست.** در این حالت `BOARD_SAFETY.txt` نوشته می‌شود. |
| `--clock clk=10 [...]` | یک یا چند `create_clock` اضافه می‌کند |
| `--no-verify` | اجرای تأیید روی `best_pblock.xdc` را حذف می‌کند |
| `--synthetic-pins scatter\|far\|near` | فقط ارزیابی: همه‌ی پورت‌های بدون قید را با یک نقشه‌ی پایه‌ی ساختگی ثابت می‌کند تا حالت «پایه‌های تعیین‌شده توسط PCB» آزموده شود |
| `--timeout` | حداکثر زمان هر اجرای Vivado (پیش‌فرض ۶ ساعت؛ ۰ = بدون حد). در timeout یا Ctrl-C کل گروه فرایند Vivado بسته می‌شود. |
| `--config-mode SPIx4` | ‏`CONFIG_MODE` و پهنای باس را تنظیم می‌کند (S21) |
| `--fills`، `--max-rows` | فضای جست‌وجو را محدود می‌کنند |
| `--contain-routing` | ‏`CONTAIN_ROUTING` روی pblock. نزدیک لبه‌ی دیوایس ممکن است مسیریابی را غیرممکن کند (S10). |

خروجی‌ها در `-o`:

| فایل | محتوا |
|---|---|
| `report.md` | نتیجه، جدول زمان کانفیگ و بقیه‌ی گزارش |
| `results.csv` | همه‌ی اجراها |
| `candidates.csv` | همه‌ی کاندیدها با هزینه‌ی تحلیلی |
| `best_pblock.xdc` | قیدهای کامل برنده: pblock و سلول‌هایش، پایه‌ها و IOSTANDARD (اگر cafe گذاشته باشد)، `CONTAIN_ROUTING`، `COMPRESS` و گزینه‌های bitstream |
| `best.bit` و `best.bin` | بیت‌استریم اجرای تأیید روی همان `best_pblock.xdc` |
| `summary.json` | خلاصه‌ی ماشین‌خوان (شامل `verify`، `timing_mode`، `board_safe` و `warnings`) |
| `BOARD_SAFETY.txt` | فقط وقتی پایه‌ها قید کامل ندارند یا `--io near` استفاده شده است |

خروجی‌های اجرای قبلی در همان `-o` پیش از انتخاب پاک می‌شوند، پس فایل کهنه‌ای جای نتیجه‌ی تازه نمی‌نشیند. اجرای دوباره کارهای تمام‌شده را فقط وقتی تکرار نمی‌کند که محتوا (checkpoint، منابع، XDC، part، نسخه‌ی Vivado و اسکریپت‌ها) یکی باشد. با `--fresh` همه از نو اجرا می‌شوند. `cafe::apply` فقط وقتی کاری می‌کند که `summary.json` یک floorplan برنده داشته باشد.

## محدودیت‌های فعلی (نسخه‌ی ۰٫۱)

- کل طراحی در یک مستطیل قرار می‌گیرد. چند pblock برای چند ماژول هنوز پیاده نشده است.
- ستون‌های URAM مدل نشده‌اند و هشدار داده می‌شود. Versal پشتیبانی نمی‌شود.
- حالت‌های «نسخه‌ها» (قفل pblock + incremental، از S25) و «DFX» (از S20) در نسخه‌ی بعد اضافه می‌شوند.
- هر floorplan فقط یک بار پیاده‌سازی می‌شود. با floorplan نویز کم است (S24)، ولی برای baseline می‌توان `-k` را بزرگ‌تر کرد یا چند directive را مقایسه کرد.
- مدل هزینه درون یک طراحی تقریبی است (بالا). بهبودهای ممکن: ستون‌های INT، مسیر تا پایه‌ها و کالیبراسیون درون‌طراحی.
- زمان کانفیگ از اندازه و فرمول S08 حساب می‌شود؛ روی برد اندازه‌گیری نشده است (S09).

## ارزیابی (S28)

`cafe/eval/evaluate.py` برنامه‌ی ارزیابی را اجرا می‌کند: ۱۱ طراحی روی ۳ دیوایس (xc7a100t، xc7a200t، ZU3EG).

**طراحی‌ها:**
- PicoRV32، SHA-256، AES و ترکیب آن‌ها؛
- منطق کوچک و بزرگ؛
- DSP، BRAM، LUTRAM و SRL؛
- I/O پهن.

**مراحل برای هر جفت (طراحی، دیوایس):**
1. **کالیبراسیون:** دوره‌ی کلاک طوری انتخاب می‌شود که baseline با حدود ۱۰٪ حاشیه timing را برآورده کند.
2. **cafe:** شش floorplan پیاده‌سازی می‌شود.
3. **مقایسه:** baseline پیش‌فرض و ۴ directive دیگر جایابی (Explore، ExtraNetDelay_high، AltSpreadLogic_high، ExtraTimingOpt).

**گزارش این روش‌ها را مقایسه می‌کند:**
- بهترین directive؛
- مدل تحلیلی به‌تنهایی (ارزان‌ترین floorplan، بدون اجرای Vivado برای انتخاب)؛
- cafe؛
- oracle (کوچک‌ترین نتیجه‌ی مجاز از همه‌ی اجراها).

```bash
python3 cafe/eval/evaluate.py list                       # جفت‌ها
nohup python3 cafe/eval/evaluate.py run -j 6 > eval.log 2>&1 &
python3 cafe/eval/evaluate.py run -j 6 --only '*@a100t'  # فقط یک دیوایس
python3 cafe/eval/evaluate.py report                     # cafe_runs/eval/report.md و eval.csv
python3 -m cafe.eval.reanalyze                           # بازتحلیل داده‌ی منتشرشده، بدون Vivado
bash cafe/eval/run_all2.sh                               # کارزار دوم (پایه‌های ثابت، کد جدید)
```

اجرا از جایی که قطع شده ادامه پیدا می‌کند.

نتیجه‌ی کارزار اول ([`results/S28_cafe_evaluation`](../results/S28_cafe_evaluation/README.md)): حدود ۲۱٪ کاهش بیت‌استریم فشرده بدون نقض timing (میانگین تکرارهای تازه). در این کارزار cafe پایه‌ها را خودش کنار pblock گذاشته است (`--io near`)؛ حالت پایه‌های ثابت در `run_all2.sh` آزموده می‌شود.
