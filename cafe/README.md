# cafe: کوچک کردن بیت‌استریم با floorplan آگاه از پیکربندی

**cafe** (Configuration-Aware Floorplanning Engine) فریم‌ورکی است که از RTL یا checkpoint سنتز شروع می‌کند و یک floorplan پیدا می‌کند که **بیت‌استریم فشرده** را کوچک‌تر کند، در نتیجه **زمان کانفیگ** هم کم شود. شرطش این است که timing بدتر نشود.

پایه‌ی آن نتایج S01 تا S27 همین مخزن است:

- اندازه‌ی فشرده را تعداد جفت‌های (ستون tile، clock region) تعیین می‌کند که جایابی و مسیریابی لمس می‌کنند. همبستگی بین ۰٫۹۷ و ۰٫۹۹۸ است (S10، S23، S24).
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
analysis.py     انتخاب کوچک‌ترین بیت‌استریم با WNS ≥ 0 (یا دست‌کم به خوبیِ baseline)،
                جبهه‌ی Pareto، برازش مدل هزینه، زمان کانفیگ، report.md، best_pblock.xdc
```

**اعتبار مدل هزینه پیش از اجرای Vivado:** روی نتایج منتشرشده‌ی S10، S23 و S24 فقط هندسه‌ی pblock را در نظر گرفتیم (تعداد ستون‌ها × تعداد ردیف CR). همبستگی آن با اندازه‌ی فشرده‌ی واقعی چنین بود:

| part | تعداد نقطه | r |
|---|---|---|
| xc7a100t | ۷۹ | ۰٫۹۶۹ |
| xc7a200t | ۸ | ۰٫۹۸۶ |
| xczu3eg | ۱۲ | ۰٫۹۸۵ |

پس رتبه‌بندی بدون هیچ اجرای place و route هم تقریباً درست است. Vivado فقط برای تأیید timing و اندازه‌گیری نهایی لازم است. برخلاف مدل ML بخش ۱۴، این مدل از داده‌ی بعد از route استفاده نمی‌کند، پس مشکل نشت اطلاعات ندارد.

## استفاده

پیش‌نیاز: Python 3.8 یا جدیدتر (فقط کتابخانه‌ی استاندارد) و Vivado در PATH.

```bash
source /mnt/data/Apps/2025.2.1/Vivado/settings64.sh
cd FPGA-bitstream-size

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
python3 cafe/tests/test_cafe.py
```

گزینه‌های مهم:

| گزینه | کاربرد |
|---|---|
| `-k` | تعداد floorplanهایی که پیاده‌سازی می‌شوند (پیش‌فرض ۶). baseline همیشه جداگانه اضافه می‌شود. |
| `-j` | تعداد اجرای موازی Vivado |
| `--io near` | پورت‌هایی را که پایه‌ی ثابت ندارند کنار مستطیل می‌گذارد (S26). پیش‌فرض `keep` به پایه‌ها دست نمی‌زند و پایه‌های ثابت را در هزینه حساب می‌کند. |
| `--wns-tol` | slack منفی قابل قبول، به ns |
| `--config-mode SPIx4` | ‏`CONFIG_MODE` و پهنای باس را تنظیم می‌کند (S21) |
| `--fills`، `--max-rows` | فضای جست‌وجو را محدود می‌کنند |
| `--contain-routing` | ‏`CONTAIN_ROUTING` روی pblock. نزدیک لبه‌ی دیوایس ممکن است مسیریابی را غیرممکن کند (S10). |

خروجی‌ها در `-o`:

| فایل | محتوا |
|---|---|
| `report.md` | نتیجه، جدول زمان کانفیگ و بقیه‌ی گزارش |
| `results.csv` | همه‌ی اجراها |
| `candidates.csv` | همه‌ی کاندیدها با هزینه‌ی تحلیلی |
| `best_pblock.xdc` | floorplan برنده |
| `best.bit` و `best.bin` | بیت‌استریم برنده |
| `summary.json` | خلاصه‌ی ماشین‌خوان |

اجرای دوباره با همان `-o` کارهای تمام‌شده را تکرار نمی‌کند. با `--fresh` همه از نو اجرا می‌شوند.

## محدودیت‌های فعلی (نسخه‌ی ۰٫۱)

- کل طراحی در یک مستطیل قرار می‌گیرد. چند pblock برای چند ماژول هنوز پیاده نشده است.
- ستون‌های URAM مدل نشده‌اند و هشدار داده می‌شود. Versal پشتیبانی نمی‌شود.
- حالت‌های «نسخه‌ها» (قفل pblock + incremental، از S25) و «DFX» (از S20) در نسخه‌ی بعد اضافه می‌شوند.
- هر floorplan فقط یک بار پیاده‌سازی می‌شود. با floorplan نویز کم است (S24)، ولی برای baseline می‌توان `-k` را بزرگ‌تر کرد یا چند directive را مقایسه کرد.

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
```

اجرا از جایی که قطع شده ادامه پیدا می‌کند.
