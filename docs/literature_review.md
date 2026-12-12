# مرور کامل ادبیات، ایده‌های تازه و ایده‌های ترکیبی

> وضعیت: ۱۲ دسامبر ۲۰۲۶.
>
> این سند سه کار می‌کند:
> 1. همه‌ی کارهای مرتبط را در FPGA، هوش مصنوعی و حوزه‌های نزدیک (کامپایلر، به‌روزرسانی از راه دور، قابلیت اطمینان) جمع و دسته‌بندی می‌کند.
> 2. برای هر یک از ۱۸ ایده‌ی قبلی، نزدیک‌ترین کار پیشین را نشان می‌دهد.
> 3. ایده‌های تازه (۱۹ تا ۳۱) را تعریف می‌کند. چند تا از آن‌ها ترکیب چند ایده‌اند.
>
> هر جا عددی آمده، یا از متن مقاله است (با ارجاع)، یا از اندازه‌گیری خود ما روی فایل‌ها و اجراهای موجود (S31، S36).
>
> فهرست وضعیت ۱۸ ایده‌ی قبلی: [`ideas_report.md`](ideas_report.md). منابع پیشین (P1 تا P44): [`references.md`](references.md).

## ۰. روش جست‌وجو

**گلوله‌برفی (snowball) روی گراف ارجاع.** این کار با اسکریپت در [`literature_analysis/review/`](../literature_analysis/review/) انجام شد و قابل تکرار است.
- **بذرها (۶۶ مقاله):** همه‌ی P1 تا P44 به‌علاوه‌ی ۲۲ مقاله‌ی کلیدی هوش مصنوعی و ابزار. چند نمونه:
  - RL برای placement (Mirhoseini)
  - InTime، DATuner، Hyperband
  - RapidWright، BitMan، byteman، GoAhead
  - MicroBitstreams، FPGA-Diff
- **تطبیق و گراف ارجاع:**
  - هر بذر با Semantic Scholar به شناسه‌ی دقیق تطبیق داده شد.
  - سپس از OpenAlex همه‌ی مقاله‌هایی که به آن ارجاع داده‌اند (تا ۸۰۰ مقاله) و همه‌ی مقاله‌هایی که خودش ارجاع داده گرفته شد.
  - ۵ بذر تطبیق پیدا نکرد: P15، P37 و سه عنوان کلی.
- **۴۶ جست‌وجوی کلیدواژه‌ای،** هر کدام ۱۰۰ نتیجه. نمونه‌ها: فشرده‌سازی، floorplan، relocation، به‌روزرسانی تفاضلی، scrubbing، Tandem، ML برای placement و routing، LLM برای EDA، Bayesian optimization، کامپایلر و اندازه‌ی کد، به‌روزرسانی firmware از راه دور (OTA).
- **جست‌وجوی وب برای کارهای ۲۰۲۴ تا ۲۰۲۶** که هنوز در گراف‌ها نیستند. نمونه‌ها: FPGA-Diff (DSD 2026)، PACT و LATCH (arXiv 2026)، TopoGeoNet.

**نتیجه‌ی غربال:**
- ۴٬۳۲۹ رکورد یکتا.
- ۱٬۱۳۵ رکورد با امتیاز ارتباط ≥ ۸: کلیدواژه‌های bitstream، configuration، frame، floorplan و … ، به‌علاوه‌ی تعداد پیوند با بذرها. این فهرست در [`literature_analysis/review/corpus.csv`](../literature_analysis/review/corpus.csv) است.
- ۳۶۰ رکورد هسته (امتیاز ≥ ۱۲): عنوان همه خوانده شد.
- حدود ۹۰ مقاله: چکیده خوانده شد.

**محدودیت‌ها:**
- متن کامل بیشتر مقاله‌های IEEE و ACM بسته است.
- مقاله‌هایی که فقط چکیده‌شان خوانده شد، در جدول‌ها با 🟡 مشخص شده‌اند.
- Google Scholar در دسترس نبود.
- فهرست ارجاع‌های مقاله‌های IEEE در Semantic Scholar پنهان است، ولی OpenAlex آن را داشت.

---

## ۱. نقشه‌ی ادبیات (۱۲ حوزه)

### ۱-۱. نزدیک‌ترین کارها به ادعای اصلی پروژه: جای‌گذاری و مسیریابی برای کم کردن داده‌ی پیکربندی

| کار | چه کرد | نتیجه‌ی گزارش‌شده | فرق ما |
|---|---|---|---|
| **P. Stepien, M. Vasilko, *On Feasibility of FPGA Bitstream Compression During Placement and Routing*, FPL 2006** ([doi](https://doi.org/10.1109/fpl.2006.311306)) 🟡 | P&R را طوری بهینه می‌کند که داده‌ی پیکربندی پخش نشود و فشرده‌سازی بهتر شود | نسبت فشرده‌سازی تا ۵ برابر، بدون خراب شدن timing، «برای برخی طرح‌ها» | **پیشین‌ترین کار هم‌هدف با cafe؛ در منابع ما نبود.** ما با Vivado تجاری بدون تغییر و فقط با pblock کار می‌کنیم. اندازه را روی فشرده‌ساز خود AMD (MFW) در 7-series و US+ اندازه گرفته‌ایم، و نویز جای‌گذاری و آمار را هم در نظر گرفته‌ایم |
| A. Montone و همکاران، *A Reconfiguration-Aware Floorplacer for FPGAs*، ReConFig 2008 ([doi](https://doi.org/10.1109/reconfig.2008.36)) 🟡 | partitioning و floorplan با در نظر گرفتن دانه‌بندی پیکربندی | — | هدف PR است، نه اندازه‌ی full فشرده |
| L. Bozzoli, L. Sterpone، *An Optimized Frame-Driven Routing Algorithm for Reconfigurable SRAM-Based FPGAs*، IEEE Access 2020 ([doi](https://doi.org/10.1109/access.2020.2978632)) 🟡 | مسیریابی که تعداد frameهای استفاده‌شده را کم می‌کند | زمان بازپیکربندی تا ۴۰٪ کمتر | همتای سطح routing برای cafe. ما همین را با `CONTAIN_ROUTING` در Vivado سنجیده‌ایم (ایده‌ی ۲۵) |
| A. Kulkarni, T. Davidson, K. Heyse, D. Stroobandt (دانشگاه گنت)، *Improving reconfiguration speed for dynamic circuit specialization using placement constraints*، ReConFig 2014 ([doi](https://doi.org/10.1109/reconfig.2014.7032534)) 🟡 | قید جای‌گذاری روی منطق وابسته به پارامتر | بازپیکربندی ۱۴ برابر سریع‌تر، با حدود ۶٪ کاهش کارایی | همان سازوکار (frame کمتر با قید مکان)، ولی برای DCS (Dynamic Circuit Specialization)، نه full bitstream |
| *Configuration Sharing Optimized Placement and Routing*، ReConFig 2010 ([doi](https://doi.org/10.1109/ReConFig.2010.58))؛ B. Al Farisi و همکاران، *Enabling FPGA routing configuration sharing in DPR*، DAES 2014 ([doi](https://doi.org/10.1007/s10617-014-9143-8)) | P&R که بیت‌های مشترک بین حالت‌ها را بیشینه می‌کند | — | پایه‌ی ایده‌ی ۳ و ۲۴ |
| P32 (Tan و DeMara 2006)، P33 (Chen 2008)، P40 تا P44، U. Malik و O. Diessel (FPT 2004) | پیش‌تر در `references.md` آمده‌اند | | |

**پیامد برای ادعای نوآوری.** ما اولین کسانی نیستیم که جای‌گذاری را برای کوچک کردن داده‌ی پیکربندی جهت می‌دهند. Stepien و Vasilko (۲۰۰۶) و Bozzoli و Sterpone (۲۰۲۰) هم همین هدف را داشته‌اند. ادعای درست این‌هاست:
1. ابزار تجاری امروزی بدون تغییر؛ فقط pblock و پایه‌ها.
2. اندازه‌ی full با فشرده‌ساز داخلی خود AMD، روی 7-series و US+.
3. سازوکار اندازه‌گیری‌شده: (ستون × CR) با r ≈ ۰٫۹۵ تا ۰٫۹۹.
4. نویز جای‌گذاری و آزمون آماری؛ هیچ‌کدام از این کارها آن را گزارش نکرده‌اند.
5. ابزار باز با آزمون timing.

جدول ۱۸٫۱ در `analysis.md` باید این دو کار را هم داشته باشد. این کار انجام شد.

### ۱-۲. الگوریتم‌های فشرده‌سازی bitstream و decompressor سخت‌افزاری

- **کارهای قبلی در منابع ما:** P2، P6 تا P10، P12 تا P14، P18 تا P21، P23 و P25.
- **کارهای تازه‌ای که پیدا شد:**
  - U. Malik و O. Diessel، *The Entropy of FPGA Reconfiguration*، FPL 2006 ([doi](https://doi.org/10.1109/fpl.2006.311223)): کران نظری فشرده‌سازی (آنتروپی). فشرده‌سازهای ساده ۱ تا ۱۰٪ با این کران فاصله دارند.
  - U. Malik، پایان‌نامه‌ی *Configuration encoding techniques for fast FPGA reconfiguration*، UNSW 2006 ([doi](https://doi.org/10.26190/unsworks/16104)): مدار فقط چند بیت از «پیکربندی تهی» را عوض می‌کند. با کدگذاری مناسب، فاصله تا حد نظری ۵٪ است.
  - S. A. Razavi و M. Saheb Zamani، *Improving bitstream compression by modifying FPGA architecture*، FPGA 2013 ([doi](https://doi.org/10.1145/2435264.2435294)): ترتیب ورودی‌های mux در switch box، فشرده‌سازی را ۴۶٪ بهتر می‌کند. نیاز به تغییر معماری دارد.
  - A. Abdelhadi و G. Lemieux، *Configuration Bitstream Reduction … by Enumerating LUT Input Permutations*، ReConFig 2011 ([doi](https://doi.org/10.1109/reconfig.2011.20)): ⌊log2(k!)⌋ بیت از هر LUT حذف می‌شود؛ ۱۴٪ برای LUT6.
  - F. Hussain و همکاران، *Exploring FPGA Logic Block Architecture for Reduced Configuration Memory*، AECE 2022 ([doi](https://doi.org/10.4316/aece.2022.03002)): اشتراک جدول LUT با رده‌بندی NPN؛ ۳۰٪ حافظه‌ی LUT کمتر.
  - LZW تطبیقی برای partial: H. Gu و C. Shurong، CISP 2008 ([doi](https://doi.org/10.1109/cisp.2008.253)).
  - *An Improved LZO Compression Algorithm for FPGA Configuration Bitstream Files*، CMC 2025 ([doi](https://doi.org/10.32604/cmc.2025.058688)): برای کاربرد فضایی.
  - L. Ren و همکاران، *Low complexity decompression method for FPGA bitstreams*، IJIS 2025 ([doi](https://doi.org/10.1007/s10207-025-00982-9)).
  - S. Ma و P. Ampadu، *Self-decompressing FPGA Bitstreams*، MWSCAS 2019 ([doi](https://doi.org/10.1109/mwscas.2019.8885346)): مثل آرشیو خوداستخراج؛ خود FPGA از راه PR باز می‌کند.
  - *ZipStream*، IDT 2013 ([doi](https://doi.org/10.1109/idt.2013.6727128)).
  - چند کار کم‌اعتبارتر در ژورنال‌های غیرشاخص: RLE بهبودیافته، Golomb و bit-mask (۲۰۱۳ و ۲۰۲۳).
- **رابطه با ما:**
  - S27 نشان داده بود فشرده‌سازهای عمومی ۶ تا ۷ برابر کوچک‌تر از MFW می‌دهند.
  - S36 (ایده‌ی ۲۰) نشان می‌دهد وقتی decompressor در دسترس است، بازنویسی سطح frame فقط ۰٫۲ تا ۲٫۵ واحد درصد اضافه می‌کند.

### ۱-۳. حذف frame، boot دومرحله‌ای و bitstream کوچک برای شروع

- **حذف frame:** P11 (Sellers و همکاران ۲۰۰۹).
- **boot دومرحله‌ای:**
  - P3: J. Meyer و همکاران، Fast Start-up for Spartan-6، DATE 2011.
  - J. Meyer و همکاران، *Embedded Systems Start-Up under Timing Constraints on Modern FPGAs*، FPL 2011 ([doi](https://doi.org/10.1109/fpl.2011.28)): راه‌اندازی دومرحله‌ای در خودرو.
  - M. Hübner و همکاران، *Fast Sequential FPGA Startup Based on PR*، ISVLSI 2010 ([doi](https://doi.org/10.1109/isvlsi.2010.19)).
  - P. Ostler، *FPGA Bootstrapping Using Partial Reconfiguration*، BYU 2011.
  - P. Ostler و M. Wirthlin، *Reducing Rad-Hard Memories for FPGA Configuration Storage on Space-bound Payloads*، 2011: طرح bootstrap فشرده کمتر از ۲٪ بزرگ‌ترین FPGA.
  - C. Sozio و همکاران، *MicroBitstreams: Reducing Configuration Time of Encrypted Bitstreams*، PAINE 2023 ([doi](https://doi.org/10.1109/paine58317.2023.10317966)): bitstream کوچک «حیاتی» + PR. زمان پیکربندی ۸۸٫۷٪ کمتر از encrypted و ۵۷٫۶٪ کمتر از encrypted+compressed.
  - **AMD Tandem Configuration** ([UG909](https://docs.amd.com/r/en-US/ug909-vivado-partial-reconfiguration/Tandem-Configuration-and-PCIe)): مرحله‌ی اول، PCIe را زیر ۱۲۰ ms آماده می‌کند.
- **رابطه با ما:**
  - این کارها ثابت کرده‌اند که مرحله‌ی اول کوچک ارزش دارد.
  - هیچ‌کدام مرحله‌ی اول را با floorplan و بازنویسی frame کوچک‌تر نکرده‌اند. این همان ایده‌ی ۲۱ است.

### ۱-۴. به‌روزرسانی تفاضلی و از راه دور

- **کارهای قبلی:** P33 (Chen 2008)، P40 و P44.
- **کارهای تازه:**
  - I. Kennedy، *Fast reconfiguration through difference compression*، FCCM 2003 ([doi](https://doi.org/10.1109/FPGA.2003.1227263)).
  - S. Gören و همکاران، *Enabling difference-based DPSR for large differences*، IDT 2013 ([doi](https://doi.org/10.1109/idt.2013.6727108)).
  - J. Vliegen و همکاران، *A single-chip solution for the secure remote configuration of FPGAs using bitstream compression*، ReConFig 2013 ([doi](https://doi.org/10.1109/reconfig.2013.6732330)).
  - **S. Mehra، T. Stefanov، N. Mentens، *FPGA-Diff: Differential Bitstream Mechanisms for Efficient Secure Remote Updates of FPGAs*، DSD 2026 ([doi](https://doi.org/10.23919/dsdcps00089.2026.00046))**: تفاوت دو full bitstream در flash نوشته می‌شود. زمان به‌روزرسانی برای تغییر کوچک تا ۹۷٪ و انرژی تا ۷۰٪ کمتر است؛ برای تغییر پیچیده دست‌کم ۱۵٪ و ۱۰٪.
  - G. Kornaros و همکاران، *Flexible Updating of IoT Computing Functions through Optimizing DPR*، TECS 2024 ([doi](https://doi.org/10.1145/3643825)).
  - تمرکز روی کامپایل incremental:
    - Y. Xiao و همکاران، *HiPR*، FPL 2022 ([doi](https://doi.org/10.1109/fpl57034.2022.00022)) و *ExHiPR*، TRETS 2024 ([doi](https://doi.org/10.1145/3617837)).
    - L. Guo و همکاران، *RapidStream 2.0*، TRETS 2023 ([doi](https://doi.org/10.1145/3593025)).
  - حوزه‌ی نزدیک: K. Arakadakis و همکاران، *Firmware Over-the-air Programming Techniques for IoT Networks – A Survey*، ACM CSUR 2021 ([doi](https://doi.org/10.1145/3472292)). در نرم‌افزار، delta و فشرده‌سازی با هم به کار می‌روند.
- **رابطه با ما:**
  - FPGA-Diff تفاوت را روی بایت‌های فایل می‌گیرد.
  - ما می‌توانیم تفاوت را روی محتوای واقعی حافظه‌ی پیکربندی بگیریم (`cfgmem7`)، با فرمان‌های خود دستگاه بنویسیم، و با ایده‌ی ۱۱ (pblock + incremental) خود تفاوت را کوچک کنیم. این همان ایده‌ی ۲۲ است.

### ۱-۵. floorplan برای ناحیه‌های قابل‌تعویض (DFX/PR)

- **کار قبلی:** P34 (Vipin و Fahmy 2012).
- **کارهای تازه:**
  - M. Rabozzi و همکاران، MILP floorplanning، FCCM 2014 ([doi](https://doi.org/10.1109/fccm.2014.61)) و relocation-aware floorplanning، IPDPSW 2015 ([doi](https://doi.org/10.1109/ipdpsw.2015.52)).
  - A. Morales-Villanueva و A. Gordon-Ross، *Partial Region and Bitstream Cost Models*، IPDPSW 2015 ([doi](https://doi.org/10.1109/ipdpsw.2015.148)).
  - PRFloor، FPGA 2016 ([doi](https://doi.org/10.1145/2847263.2847270)).
  - FLORA، TECS 2019 ([doi](https://doi.org/10.1145/3358202)).
  - DUPRFloor، TCAD 2020 ([doi](https://doi.org/10.1109/tcad.2020.3022345)).
  - HETRIS، FPT 2015 ([doi](https://doi.org/10.1109/fpt.2015.7393136)).
  - M. Nguyen و J. Hoe، *Amorphous DPR*، 2017 ([arXiv](https://doi.org/10.48550/arxiv.1710.08270)): مرز ناحیه‌ها انعطاف‌پذیر است.
- **رابطه با ما:**
  - ایده‌ی ۱۲ (شکلی که مجموع partialها را کمینه کند) در این کارها هدف اصلی نیست. آن‌ها مساحت، wirelength و تعداد frame هدررفته را کمینه می‌کنند.
  - ایده‌ی ۱۲ تازه است، ولی ابزارهای آن آماده‌اند.

### ۱-۶. relocation و دست‌کاری bitstream (ابزار)

- **کار قبلی:** P22 (Beckhoff و همکاران 2014).
- **ابزارها و کارهای تازه:**
  - BitMan، DATE 2017 ([dl.acm](https://dl.acm.org/doi/pdf/10.5555/3130379.3130592)).
  - K. Manev و همکاران، **byteman**، FPT 2022 ([doi](https://doi.org/10.1109/icfpt56656.2022.9974549); [GitHub](https://github.com/FPGA-Research-Manchester/byteman)): 7-series و US+، شامل چند-دای.
  - GoAhead (2012).
  - AutoReloc 2016، RePaBit 2016، REPLICA 2005 و 2006.
  - L. Bozzoli و L. Sterpone، *COMET*، 2018: ابزار تحلیل حافظه‌ی پیکربندی.
  - C. De Sio و همکاران، *PyXEL*، SMACD 2023 ([doi](https://doi.org/10.1109/smacd58065.2023.10192116)).
  - F. Cao و همکاران، *Direct modification of FPGA bitstream under physical resource-configuration frame mapping*، Integration 2026 ([doi](https://doi.org/10.1016/j.vlsi.2026.102916)).
  - E. Puschner و همکاران، *Patching FPGAs*، ASHES 2024 ([doi](https://doi.org/10.1145/3689939.3695779)).
  - Project X-Ray، پایگاه داده‌ی bit-level سری ۷ ([prjxray-db](https://github.com/f4pga/prjxray-db)).
- **رابطه با ما:**
  - `cfgmem7` با این ابزارها هم‌خانواده است، ولی هدفش اندازه است.
  - آزمایش ما: پایگاه prjxray برای xc7a50t، ۴٬۹۷۴ از ۵٬۴۰۸ آدرس frame (۹۲٪) را دارد. ستون‌های بی‌سند (۴۳۴ frame) جا مانده‌اند. پس ترتیب کامل آدرس فقط از بیت‌استریم debug خود Vivado به دست می‌آید (S30).
  - byteman پایه‌ی ایده‌ی ۲۷ است.

### ۱-۷. زمان، توان و انرژی پیکربندی

- **کارهای قبلی:** P1، P5، P15 تا P17، P24، P26 تا P31.
- **کارهای تازه:**
  - J. A. Clemente و همکاران، *Configuration Mapping Algorithms to Reduce Energy and Time Reconfiguration Overheads*، TVLSI 2013 ([doi](https://doi.org/10.1109/tvlsi.2013.2271917)).
  - A. Nafkha و Y. Louët، *Accurate measurement of power consumption overhead during FPGA DPR*، ISWCS 2016 ([doi](https://doi.org/10.1109/iswcs.2016.7600972)): روش اندازه‌گیری روی برد، که به کار S09 می‌آید.
  - Z. Li و S. Hauck، *Configuration prefetching*، FPGA 2002 ([doi](https://doi.org/10.1145/503048.503076)).
  - FaRM (2011)، UPaRC (2012).
- **رابطه با ما:** پایه‌ی ادعای «فایل کوچک‌تر یعنی زمان و انرژی کمتر». در این پروژه بدون برد فقط زمان، و از روی فرمول، قابل محاسبه است.

### ۱-۸. قابلیت اطمینان: essential bits و scrubbing

- B. Schmidt، D. Ziener، J. Teich و همکاران، *Optimizing Scrubbing by Netlist Analysis for FPGA Configuration Bit Classification and Floorplanning*، Integration 2017 ([doi](https://doi.org/10.1016/j.vlsi.2017.06.012); [arXiv](https://arxiv.org/abs/1707.08134)): floorplan به‌عنوان ابزار کاهش MTTR.
- M. Mousavi و همکاران، *MTTR reduction of FPGA scrubbing*، MICPRO 2023 ([doi](https://doi.org/10.1016/j.micpro.2023.104841)): MTTR به‌طور میانگین ۲۵٪ و در بهترین حالت ۶۸٪ کمتر.
- C. Fibich و همکاران، *Automated Bitstream-Level Cost-Reliability DSE*، TCAD 2025 ([doi](https://doi.org/10.1109/tcad.2025.3573225)): Pareto برای partial TMR روی 7-series.
- L. Sterpone، الگوریتم‌های placement قابل‌اطمینان (2010).
- BAFFI، DATE 2023 ([doi](https://doi.org/10.23919/date56975.2023.10137300)).
- **رابطه با ما:** cafe تعداد frameهای لمس‌شده را کم می‌کند. پس احتمالاً essential frames و زمان scrubbing را هم کم می‌کند. این فرضیه‌ی ایده‌ی ۲۳ است و با فایل `.ebd` خود Vivado اندازه‌گیری می‌شود.

### ۱-۹. ML برای placement، routing و timing در FPGA

- **پیش‌بینی routability و congestion:**
  - A. Al-Hyari و همکاران، FPL 2019 ([doi](https://doi.org/10.1109/fpl.2019.00060)): CNN.
  - H. Szentimrey و همکاران، TODAES 2020 ([doi](https://doi.org/10.1145/3373269)).
  - C.-W. Pui و همکاران، ICCAD 2017 ([doi](https://doi.org/10.1109/iccad.2017.8203880)).
  - Q. Yang و همکاران، cGAN + GNN، TODAES 2025 ([doi](https://doi.org/10.1145/3773770)).
  - TopoGeoNet، TODAES 2026 ([dl.acm](https://dl.acm.org/doi/10.1145/3808232)).
- **RL برای placement:**
  - M. Elgammal، K. Murray، V. Betz، *RLPlace*، TCAD 2021 ([doi](https://doi.org/10.1109/tcad.2021.3109863)).
  - A. Mirhoseini و همکاران، *Chip placement with deep RL*، 2020 و 2021 ([arXiv](https://doi.org/10.48550/arxiv.2004.10746)).
- **پیش‌بینی timing و منابع در HLS:** Pyramid، FPL 2019 ([doi](https://doi.org/10.1109/fpl.2019.00069)).
- **رابطه با ما:**
  - هیچ‌کدام اندازه‌ی bitstream یا footprint (ستون × CR) را پیش‌بینی نمی‌کنند.
  - ایده‌ی ۵ ما نشان داد ویژگی‌های ساده کافی نیستند (S31).
  - ولی footprint پس از placement با Spearman ۰٫۹۴۳ اندازه‌ی نهایی را رتبه‌بندی می‌کند. پایه‌ی ایده‌ی ۱۹ همین است.

### ۱-۱۰. تنظیم خودکار ابزار و جست‌وجو (autotuning، BO، bandit)

- **تنظیم خودکار ابزار FPGA:**
  - N. Kapre و همکاران، *InTime*، FPGA 2015 ([doi](https://doi.org/10.1145/2684746.2689081)) و *Driving Timing Convergence … ML and Cloud*، FCCM 2015 ([doi](https://doi.org/10.1109/fccm.2015.36)).
  - G. Liu و همکاران، *DATuner*، FPGA 2018 ([doi](https://doi.org/10.1145/3174243.3174978)): bandit روی چند روش جست‌وجو.
  - D. Paletti و همکاران، *Dovado*، 2021 ([doi](https://doi.org/10.1109/ipdpsw52791.2021.00027)).
  - AutoDSE، TODAES 2022 ([doi](https://doi.org/10.1145/3494534)).
- **روش‌های عمومی جست‌وجو:**
  - L. Li و همکاران، *Hyperband*، JMLR ([arXiv](https://doi.org/10.48550/arxiv.1603.06560)).
  - S. Falkner و همکاران، *BOHB*، ICML 2018 ([arXiv](https://doi.org/10.48550/arxiv.1807.01774)).
  - S. Belakaria و همکاران، *MESMO*، NeurIPS 2019: BO چندهدفه.
  - مرور MF-BO، 2023 ([arXiv](https://arxiv.org/html/2311.13050v2)).
- **رابطه با ما:**
  - این کارها timing را هدف می‌گیرند. هیچ‌کدام اندازه‌ی bitstream یا شکل pblock را تنظیم نکرده‌اند.
  - ایده‌ی ۱۴ با Hyperband و BOHB هم‌خانواده است.
  - ایده‌ی ۲۶ (BOHB با placement به‌عنوان وفاداری پایین) ترکیبی تازه است.

### ۱-۱۱. LLM و عامل‌های هوشمند برای EDA و FPGA

- H. Wu و همکاران، *ChatEDA*، TCAD 2024 ([doi](https://doi.org/10.1109/tcad.2024.3383347)).
- M. Liu و همکاران، *ChipNeMo*، 2023.
- J. Pan و همکاران، *A Survey of Research in LLMs for EDA*، TODAES 2025 ([doi](https://doi.org/10.1145/3715324)).
- **PACT: Post-route Agentic Checkpoint Tuning for FPGA Timing Closure**، 2026 ([arXiv](https://arxiv.org/html/2608.23602v2)): روی DCP خود Vivado.
- **LATCH**، 2026 ([arXiv](https://arxiv.org/abs/2610.16625)): روی ۱۶ طرح و ۷ LLM.
  - نرخ قبولی دستورالعمل‌های نوشته‌ی متخصص ۹۸٫۲٪ است، عملیات مستقیم EDA ۷۱٫۴٪، و رویه‌هایی که خود LLM می‌سازد ۱۷٫۹٪.
  - بهبود Fmax در اجراهای موفق حدود ۳٫۲ تا ۳٫۴٪ است.
- VTR-LLM، TRETS 2026 ([dl.acm](https://dl.acm.org/doi/10.1145/3829373)).
- TimelyHLS (2025) و FPGAgent (2026).
- **رابطه با ما:**
  - ایده‌ی ۱۶ دیگر «اکتشافی و بی‌سابقه» نیست. PACT و LATCH نشان داده‌اند که عامل باید داخل یک «harness قطعی» با دستورالعمل‌های ثابت کار کند.
  - هیچ‌کدام اندازه‌ی bitstream را هدف نگرفته‌اند. این همان ایده‌ی ۲۸ است.

### ۱-۱۲. حوزه‌های نزدیک: کامپایلر، داده‌ی باز و floorplan در HLS

- **کامپایلر:** M. Trofin و همکاران، *MLGO*، 2021 ([arXiv](https://doi.org/10.48550/arxiv.2101.04808)): ML برای inlining با هدف اندازه‌ی کد؛ تا ۷٪ کوچک‌تر، در LLVM واقعی.
  - همتای نرم‌افزاری کار ماست: «اندازه‌ی خروجی» به‌عنوان هدف یک ابزار تجاری.
  - درس آن: مدل باید داخل خود ابزار و با سیاست یادگرفته روی تصمیم‌های محلی باشد، نه پیش‌بین بیرونی. این با منفی بودن ایده‌ی ۵ سازگار است.
- **floorplan درشت‌دانه در HLS:**
  - L. Guo و همکاران، *AutoBridge*، FPGA 2021 ([doi](https://doi.org/10.1145/3431920.3439289)).
  - TAPA (2023)، RapidStream IR (2024).
  - ماژول‌ها را به slotهای ناحیه‌ی ساعت می‌دهند؛ هدفشان فرکانس است. ایده‌ی ۳۰ هزینه‌ی frame را به آن اضافه می‌کند.
- **بنچمارک:** Koios، FPL 2021 ([doi](https://doi.org/10.1109/fpl53798.2021.00068)) و VTR 9، TRETS 2025 ([doi](https://doi.org/10.1145/3734798)). الگوی ایده‌ی ۱۷.

---

## ۲. نزدیک‌ترین کار پیشین برای هر یک از ۱۸ ایده

| # | ایده | نزدیک‌ترین کار پیشین | چه چیزی تازه می‌ماند |
|---|---|---|---|
| ۱ | تمیزکاری بعد از جای‌گذاری | Stepien و Vasilko 2006؛ Configuration Sharing P&R 2010 | با Vivado تجاری و hook روی DCP، روی ۳۳ جفت S28 |
| ۲ | حصار غیرمستطیلی | Amorphous DPR 2017؛ Rabozzi 2014 | هدف: full فشرده، نه PR |
| ۳ | فریم‌های عمداً یکسان | Beckhoff 2014 (relocation)؛ Al Farisi 2014 (اشتراک routing) | ترکیب با MFW؛ ایده‌ی ۲۷ |
| ۴ | جمع کردن BRAMها | کار مستقیمی پیدا نشد | تازه |
| ۵ | پیش‌بینی footprint | Pyramid 2019؛ Al-Hyari 2019 (routability) | منفی بود؛ ایده‌ی ۱۹ جایگزین آن است |
| ۶ | جست‌وجوی هوشمند حصار | InTime، DATuner، Dovado | هدف اندازه و شکل pblock، نه گزینه‌های ابزار |
| ۷ | Pareto | MESMO 2019؛ Fibich 2025 | از اجراهایی که cafe در هر حال می‌سازد؛ بدون اجرای اضافه |
| ۸ | ریسک timing | Kapre 2015؛ مدل‌های routability | منفی بود |
| ۹ | بازنویسی فایل | Sellers 2009؛ Malik 2006؛ MicroBitstreams 2023 | با فرمان‌های خود Vivado، با درستی ثابت‌شده روی ۲۰۶ فایل |
| ۱۰ | مدل حافظه‌ی پیکربندی | prjxray، COMET، byteman، PyXEL | وارسی دقیق دو فایل (replay) |
| ۱۱ | حصار برای به‌روزرسانی | P33 (Chen 2008)؛ FPGA-Diff 2026؛ HiPR | اندازه‌گیری روی Vivado امروزی با pblock + incremental |
| ۱۲ | شکل ناحیه‌ی DFX | Vipin 2012؛ PRFloor؛ FLORA؛ Morales-Villanueva 2015 | هدف «مجموع partialها» |
| ۱۳ | پایه‌ها و حصار با هم | Tan و DeMara 2006 (پایه‌ها روی یک لبه) | جست‌وجوی خودکار وزن I/O |
| ۱۴ | اجرای کمتر | Hyperband، BOHB، DATuner | روی نویز جای‌گذاری Vivado، اندازه‌گیری‌شده |
| ۱۵ | انتقال بین تراشه‌ها | Mirhoseini 2021 (انتقال بین بلوک‌ها) | منفی بود |
| ۱۶ | دستیار LLM | ChatEDA، PACT، LATCH (2026) | دیگر بی‌سابقه نیست؛ ایده‌ی ۲۸ |
| ۱۷ | بنچمارک باز | Koios، VTR 9 | معیار اندازه‌ی bitstream در هیچ بنچمارکی نیست |
| ۱۸ | افزونه‌ی Vivado | InTime و Plunify (تجاری) | باز و قابل‌بازتولید |

---

## ۳. ایده‌های تازه (۱۹ تا ۳۱)

✅ اندازه‌گیری شد و جواب داد · ➖ اندازه‌گیری شد و سود کمی داشت · ⏳ مطالعه آماده است و منتظر اجرای Vivado است · ❔ با ابزارهای فعلی قابل آزمون نیست

| # | ایده | ترکیب از | پایه در ادبیات | وضعیت | نتیجه |
|---|---|---|---|---|---|
| **۱۹** | **غربال با جای‌گذاری تنها:** هر ۶ حصار فقط تا placement ساخته می‌شوند و فقط k تا که کمترین footprint پس از placement را دارند route می‌شوند | ۵ + ۶ + ۱۴ + سازوکار S10 | Hyperband و BOHB (وفاداری چندسطحی) | ✅ S31 | route کردن ۲ تا از ۶: در ۶۰ از ۶۶ مجموعه همان برنده پیدا شد. میانگین ضرر ۰٫۶۹ واحد درصد (میانه ۰) و **۳۳٫۴٪ زمان Vivado کمتر**. route کردن ۱ تا: ۴۶ از ۶۶، و ۴۲٪ زمان کمتر |
| **۲۰** | **فشرده‌سازی لایه‌ای:** بازنویسی frame و بعد یک فشرده‌ساز عمومی | ۹ + S27 | Malik 2006؛ Self-decompressing 2019 | ➖ S36 | LZMA روی فایل Vivado: ۸۵٫۰٪ کوچک‌تر. روی فایل بازنویسی‌شده: ۸۵٫۲٪. سود بازنویسی وقتی decompressor هست ۰٫۲ تا ۲٫۵ واحد درصد است. بازنویسی فقط جایی مهم است که decompressor نیست |
| **۲۱** | **boot دومرحله‌ای کوچک‌شده:** مرحله‌ی اول (ناحیه‌ی خالی) با بازنویسی frame | ۹ + ۱۲ + Tandem/MicroBitstreams | Meyer 2011؛ Ostler 2011؛ Sozio 2023 | ✅ روی یک طرح (S36)؛ ⏳ S37 برای طرح واقعی | مرحله‌ی اول: Vivado ۲۵۸٬۸۸۴ B؛ بازنویسی‌شده ۷۶٬۲۹۶ B. یعنی **۲۲٫۵٪** فایل کامل با ماژول (۳۳۹٬۰۰۴ B). مرحله‌ی دوم (partial) ۱۵۶٬۱۶۸ B |
| **۲۲** | **به‌روزرسانی تفاضلی دقیق:** تفاوت دو نسخه روی محتوای حافظه، نوشته‌شده با فرمان‌های خود دستگاه | ۹ + ۱۰ + ۱۱ | Kennedy 2003؛ FPGA-Diff 2026 | ⏳ بعد از S30 (ترتیب آدرس xc7a100t) روی همان ۲۴ جفت S25، بدون اجرای تازه | — |
| **۲۳** | **essential bits:** آیا حصار cafe تعداد essential frames را هم کم می‌کند (scrubbing سریع‌تر)؟ | cafe + قابلیت اطمینان | Schmidt 2017؛ Mousavi 2023؛ Fibich 2025 | ⏳ مرحله‌ی B (`ebd`/`febd`) | — |
| **۲۴** | **جای‌گشت ورودی LUT و قفل پایه:** برای فریم‌های یکسان‌تر یا صفرتر | ۳ + ادبیات معماری | Abdelhadi و Lemieux 2011؛ Razavi 2013؛ Hussain 2022 | ❔ نیاز به RapidWright یا prjxray | — |
| **۲۵** | **اول `CONTAIN_ROUTING`، بعد حصار cafe به‌عنوان پشتیبان** | ۲ + routing فریم‌محور | Bozzoli و Sterpone 2020 | ✅ از ablation S28 | فقط در ۸ از ۳۳ جفت route شد. در آن ۸ جفت ۳۸٫۰٪ در برابر ۲۸٫۷٪ صرفه‌جویی. روی همه‌ی ۳۳ جفت: میانگین **۲۲٫۸ → ۲۵٫۰٪**، با یک اجرای اضافه برای هر جفت |
| **۲۶** | **BOHB برای شکل حصار:** placement به‌عنوان وفاداری پایین، route فقط برای بهترین‌ها | ۶ + ۱۴ + ۱۹ | Falkner 2018؛ MF-BO | ⏳ تحلیل روی داده‌ی k18 (مرحله‌ی D)، بدون اجرای اضافه | — |
| **۲۷** | **ماژول‌های یکسان با relocation:** یک بار پیاده‌سازی و کپی bitstream به ناحیه‌های هم‌تراز، تا frameها ذاتاً یکسان شوند و MFW تکرار را یک بار بنویسد | ۳ + ۱۲ + byteman | Beckhoff 2014؛ byteman 2022 | ❔ نیاز به نصب byteman و مطالعه‌ی تازه | — |
| **۲۸** | **عامل LLM داخل harness قطعی cafe:** فقط دستورالعمل‌های ثابت (hookهای ۱، ۲، ۴، ۲۵)؛ هر پیشنهاد با یک اجرای Vivado سنجیده می‌شود؛ خروجی Pareto | ۱۶ + ۷ + ۱۹ | PACT 2026؛ LATCH 2026 | ❔ تکرارپذیر نیست؛ فقط با مدل و prompt ثابت و چند تکرار قابل گزارش است | — |
| **۲۹** | **hookها با هم:** BRAM جمع + برش ستون‌های خالی + تمیزکاری، در یک اجرا | ۱ + ۲ + ۴ | — | ⏳ مرحله‌ی B (`combo`) | — |
| **۳۰** | **floorplan درشت‌دانه‌ی HLS با هزینه‌ی frame** | ۵ + AutoBridge | AutoBridge 2021؛ TAPA 2023 | ❔ این پروژه طرح HLS ندارد | — |
| **۳۱** | **cafe برای Dynamic Circuit Specialization:** منطق وابسته به پارامتر در کمترین frame | ۴ + ۱۲ | Kulkarni و همکاران 2014 (گنت) | ❔ طرح DCS ندارد؛ کم‌هزینه‌ترین مسیر، همکاری با گروه Stroobandt است | — |

### جزئیات ایده‌هایی که اندازه‌گیری شدند

**ایده‌ی ۱۹: غربال با جای‌گذاری تنها** ([`results/S31_ideas_offline/report.md`](../results/S31_ideas_offline/report.md)، بخش Idea 19)

| روش | مجموعه | همان برنده | میانگین ضرر (واحد درصد) | زمان Vivado کمتر |
|---|---|---|---|---|
| route کردن ۱ تا | ۶۶ | ۴۶ | ۱٫۱۰ | ۴۱٫۹٪ |
| route کردن ۲ تا | ۶۶ | ۶۰ | ۰٫۶۹ | ۳۳٫۴٪ |
| route کردن ۳ تا | ۶۶ | ۶۵ | ۰٫۴۶ | ۲۵٫۰٪ |
| مقایسه: ساختن ۲ تا با کمترین `est_cost` (ایده‌ی ۵) | ۶۶ | ۳۲ | ۲٫۳۳ | — |

- Vivado قطعی است: placement هر حصار همان است که در اجرای کامل بود. پس این عددها برای همین داده دقیق‌اند.
- زمان‌ها از زمان‌های اندازه‌گیری‌شده‌ی هر مرحله آمده است: opt، place، route، measure و bitstream.
- بیشینه‌ی ضرر (۳۰٫۳ واحد درصد) از یک مجموعه است که حصارهای کوچک timing را رد کردند. همین مورد در همه‌ی روش‌ها تکرار می‌شود.
- **حکم:** ✅ یک‌سوم زمان cafe کم می‌شود و در ۹۱٪ مجموعه‌ها همان نتیجه به دست می‌آید. این باید گزینه‌ی پیش‌فرض cafe شود (`--route-top 2`). کد cafe هنوز تغییر نکرده است.

**ایده‌ی ۲۰: فشرده‌سازی لایه‌ای** ([`results/S36_new_ideas_offline/report.md`](../results/S36_new_ideas_offline/report.md))

| فایل ← فشرده‌ساز (۱۰۳ فایل، میانه نسبت به فایل MFW خود Vivado) | zlib-9 | LZMA-9 | Zstd-19 | LZ4-HC |
|---|---|---|---|---|
| فایل Vivado (MFW) | −۸۱٫۷٪ | −۸۵٫۰٪ | −۸۴٫۱٪ | −۷۸٫۹٪ |
| بازنویسی‌شده (skip_zero) | −۸۳٫۲٪ | −۸۵٫۲٪ | −۸۴٫۵٪ | −۸۱٫۴٪ |
| غیرفشرده (۴۸ فایل) | −۸۳٫۵٪ | −۸۶٫۱٪ | −۸۵٫۴٪ | −۸۱٫۱٪ |

- **حکم:** ➖ اگر پیش از درگاه پیکربندی بشود چیزی را باز کرد (PS در Zynq، میکروکنترلر، یا bitstream خودباز‌شونده)، فشرده‌ساز عمومی ۸۰ تا ۸۵٪ کوچک‌تر می‌دهد و بازنویسی frame تقریباً بی‌اثر است.
- ایده‌ی ۹ فقط برای پیکربندی مستقیم از SPI یا BPI ارزش دارد.

**ایده‌ی ۲۱: boot دومرحله‌ای** (S36؛ طرح DFX مطالعه‌ی S20 روی xc7a35t)

| فایل full | Vivado MFW (B) | keep_zero (B) | skip_zero (B) | frame غیرصفر |
|---|---|---|---|---|
| ناحیه‌ی خالی (مرحله‌ی اول) | ۲۵۸٬۸۸۴ | ۲۲۳٬۸۴۸ | **۷۶٬۲۹۶** | ۱۳۶ |
| با ماژول ۱۲ lane | ۳۳۹٬۰۰۴ | ۳۰۴٬۳۴۸ | ۱۶۲٬۷۳۲ | ۳۴۸ |

- بازپخش هر ۸ فایل بازنویسی‌شده با فایل Vivado برابر بود.
- منطق ثابت این طرح کوچک است (یک شمارنده و رابط DFX). پس این فقط اثبات امکان است.
- S37 باید با منطق «حیاتی» واقعی اندازه بگیرد. این مطالعه هنوز ساخته نشده است.

**ایده‌ی ۲۵: `CONTAIN_ROUTING` اول، بعد حصار cafe**

- **داده:** S28، ستون CONTAIN_ROUTING جدول ablation.
- **روی همه‌ی ۳۳ جفت:** میانگین صرفه‌جویی از ۲۲٫۸ به ۲۵٫۰٪ می‌رسد، با بهتری از این دو.
- **در ۸ جفتی که route شد:** ۳۸٫۰٪ در برابر ۲۸٫۷٪، و WNS همه مثبت ماند.
- **شکست‌ها:** در ۲۲ جفت route شکست خورد و در ۳ جفت place.
- **حکم:** ✅ به‌عنوان یک نامزد اضافه، نه پیش‌فرض.

---

## ۴. چه چیزی اول انجام شود (به ترتیب سود به هزینه)

1. **ایده‌ی ۱۹ در خود cafe:** گزینه‌ی `--route-top k` (کد، بدون آزمایش تازه). یک‌سوم زمان کمتر.
2. **ایده‌ی ۲۵ در cafe:** نامزد `CONTAIN_ROUTING` کنار ۶ حصار. +۲٫۲ واحد درصد میانگین.
3. **ایده‌ی ۷:** گزارش Pareto (کد).
4. **پس از اجرای رانر:** ایده‌های ۲۲ (به S30 نیاز دارد)، ۲۳، ۲۶، ۲۹، و ۱، ۲، ۴.
5. **مطالعه‌های تازه با Vivado:** S37 (ایده‌ی ۲۱ با طرح واقعی) و ایده‌ی ۲۷ (byteman).
6. **پژوهشی و پرریسک:** ایده‌های ۲۴، ۲۸، ۳۰ و ۳۱.

## ۵. بازتولید

```bash
# جست‌وجوی ادبیات (اینترنت؛ حدود ۴۰ دقیقه به‌خاطر محدودیت نرخ API)
cd literature_analysis/review && python3 run2.py && python3 merge.py
# اندازه‌گیری‌های بدون Vivado
python3 -I experiments/analysis/ideas_offline.py                       # ایده‌ی ۱۹ و ایده‌های ۵ تا ۱۵
python3 -I experiments/analysis/new_ideas_offline.py <work> <debug.bin> # ایده‌های ۲۰، ۲۱ و ۲۵
```
