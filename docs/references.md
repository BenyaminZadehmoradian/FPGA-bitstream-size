# منابع (References)

همه‌ی منابعی که در این مطالعه بررسی شد، با لینک، وضعیت دسترسی و داده‌ای که از هر کدام استخراج شد.

فایل PDF هیچ‌کدام از این منابع در مخزن قرار داده نشده است. مستندات AMD و Intel و مقالات IEEE/ACM حق نشر دارند و انتشار مجددشان در یک مخزن عمومی مجاز نیست. به‌جای آن لینک رسمی، DOI و داده‌ی استخراج‌شده آمده است.

راهنمای وضعیت:
- ✅ متن کامل خوانده شد
- 🟡 فقط چکیده، metadata یا بخشی از متن
- ❌ دسترسی ممکن نشد

---

## ۱. مستندات رسمی AMD/Xilinx

| # | سند | وضعیت | چه چیزی استخراج شد | لینک |
|---|---|---|---|---|
| A1 | **UG570** – UltraScale Architecture Configuration User Guide, v1.20.1 (2025-03-04), بخش *Device Resources and Configuration Bitstream Lengths* | ✅ | جدول کامل طول بیت‌استریم، تعداد frame، کلمه در هر frame و overhead برای ۴۳ دیوایس UltraScale/UltraScale+. جمله‌ی رسمی: طول بیت‌استریم کامل مستقل از منطق استفاده‌شده است، مگر با گزینه‌هایی مثل compression؛ و باید برای نسخه‌ی کامل غیرفشرده جا رزرو کرد. | [docs.amd.com](https://docs.amd.com/r/en-US/ug570-ultrascale-configuration/Device-Resources-and-Configuration-Bitstream-Lengths) |
| A2 | **UG570 v1.9.1** (2018) | 🟡 | معادله‌ی زمان کانفیگ: BitstreamSize / (ConfigurationRate × DatabusWidth) | [0x04.net mirror](https://0x04.net/~mwk/xidocs/ug/ug570-ultrascale-configuration.pdf) |
| A3 | **UG470** – 7 Series FPGAs Configuration User Guide, **v1.10** (2015-06-24) | ✅ | جدول ۱-۱ برای Artix-7، Kintex-7 و Virtex-7. جمله‌ی رسمی: طول بیت‌استریم کامل هر پارت ثابت است. ابزار `calc_config_time` در Vivado. | [auburn.edu mirror](https://www.eng.auburn.edu/~nelsovp/courses/elec4200/FPGA/ug470_7Series_Config.pdf) |
| A4 | **UG470 v1.11** (2016) – داده‌ی جدول ۱-۱ از طریق کد LiteX/HDMI2USB | 🟡 | اعداد Spartan-7 و 7A12T/7A25T (نسخه‌ی v1.10 این پارت‌ها را نداشت) | [GitHub xilinx.py](https://github.com/mithro/HDMI2USB-litex-firmware/blob/cfdaa0de9610b0903f5d8f750bf979de33a4ec6d/platforms/xilinx.py) |
| A5 | **UG470 v1.17** (2023-12-05) – آخرین نسخه | ❌ | خود PDF رسمی باز نشد. برای تأیید اعداد Spartan-7 لازم است. | [docs.amd.com](https://docs.amd.com/v/u/en-US/ug470_7Series_Config) |
| A6 | **DS180** – 7 Series FPGAs Data Sheet: Overview (v2.6.1) | 🟡 | تعداد Logic Cell و BRAM برای Spartan-7، Artix-7 و Kintex-7 | [physics.umd.edu mirror](https://www.physics.umd.edu/hep/drew/495/7%20Series%20FPGA%20Overview.pdf) |
| A7 | **XAPP586** – Using SPI Flash with 7 Series FPGAs | ✅ (بخش مربوط) | تعریف `BITSTREAM.GENERAL.COMPRESS`: از multiple frame write استفاده می‌کند و تضمینی برای کوچک‌شدن نمی‌دهد | [docs.amd.com](https://docs.amd.com/r/en-US/xapp586-spi-flash/SPI-Flash-configuration-Options?contentId=~hqPc_Gs7ZaZbtyDnPbn4g) |
| A8 | **UG908** – Vivado Programming and Debugging, *Versal PDI Settings* | ✅ (بخش مربوط) | در Versal، `COMPRESS` به‌طور پیش‌فرض True است و از run-length encoding استفاده می‌کند | [docs.amd.com](https://docs.amd.com/r/2023.2-English/ug908-vivado-programming-debugging/Versal-Adaptive-SoC-Programmable-Device-Image-PDI-Settings) |
| A9 | **UG908** – *Changing the Bitstream File Format Settings* | ✅ | گزینه‌های `-bin_file` و `-raw_bitfile` در `write_bitstream` | [docs.amd.com](https://docs.amd.com/r/en-US/ug908-vivado-programming-debugging/Changing-the-Bitstream-File-Format-Settings) |
| A10 | **PG213** – UltraScale+ PCIe, *Using Bitstream Compression* | ✅ | میزان فشرده‌سازی از طراحی به طراحی فرق می‌کند (Tandem Configuration) | [docs.amd.com](https://docs.amd.com/r/en-US/pg213-pcie4-ultrascale-plus/Using-Bitstream-Compression) |
| A11 | **WP152** – Xilinx FPGA Configuration Data Compression and Decompression (2001) | ✅ | هیچ عدد نسبت فشرده‌سازی ندارد؛ فقط توضیح کلی LZ77 | [docs.amd.com](https://docs.amd.com/v/u/en-US/wp152) |
| A12 | **UG585** – Zynq-7000 TRM: اندازه‌ی بیت‌استریم PL | 🟡 | اندازه‌ها از هدر u-boot (`zynqpl.h`) گرفته شد، نه مستقیم از UG585 | [u-boot zynqpl.h](https://nv-tegra.nvidia.com/r/plugins/gitiles/3rdparty/u-boot/+/bd8f138f5a1ed9bcd1339b0fb1daa2d024b472d1/include/zynqpl.h) |
| A13 | AMD Adaptive Support – *Bitstream Length Query* | 🟡 | فقط snippet جست‌وجو (صفحه رندر نشد): 7A15T/35T/50T یک دای مشترک دارند | [adaptivesupport.amd.com](https://adaptivesupport.amd.com/s/question/0D52E00006hpbGVSAY/bitstream-length-query?language=en_US) |

## ۲. مستندات رسمی Intel/Altera

| # | سند | وضعیت | چه چیزی استخراج شد | لینک |
|---|---|---|---|---|
| I1 | **Cyclone V Device Datasheet** (683801)، جدول ۶۵: Uncompressed .rbf Sizes | ✅ | اندازه برای همه‌ی واریانت‌ها. جمله‌ی رسمی: برای یک نسخه‌ی مشخص Quartus، هر طراحی روی یک دیوایس اندازه‌ی فایل غیرفشرده‌ی یکسانی دارد. | [intel.com](https://intel.com/content/www/us/en/docs/programmable/683801/current/configuration-files.html) |
| I2 | **Cyclone V Handbook**، *Estimating the AS Configuration Time* | ✅ | فرمول زمان در AS x1/x4. میزان کاهش زمان با compression به طراحی بستگی دارد. | [intel.com](https://intel.com/content/www/us/en/docs/programmable/683375/current/estimating-the-active-serial-configuration.html) |
| I3 | **Cyclone 10 GX Datasheet** (683828) | 🟡 | GX085: ۹۱,۷۲۹,۶۳۲ بیت. اندازه‌ها «تخمینی» و قابل تغییر بین نسخه‌های Quartus اعلام شده‌اند. | [intel.com](https://intel.com/content/www/us/en/docs/programmable/683828/current/configuration-files.html) |
| I4 | **Agilex 7 F/I Device Data Sheet** (683301)، *Configuration Bit Stream Sizes* | ✅ | جدول اندازه‌ها، که همه «فشرده» گزارش شده‌اند | [intel.com](https://www.intel.com/content/www/us/en/docs/programmable/683301/current/configuration-bit-stream-sizes.html) |
| I5 | **Agilex 7 Configuration User Guide** (683673)، *Configuration Time Estimation* | ✅ | اندازه‌ی RBF به پیچیدگی طراحی بستگی دارد: utilization بالاتر و الگوی تصادفی‌تر یعنی فایل بزرگ‌تر. در فایل‌های کوچک، decompression گلوگاه است. | [intel.com](https://intel.com/content/www/us/en/docs/programmable/683673/24-3/configuration-time-estimation-fm.html) |
| I6 | **AN 886** – Agilex 7 Device Design Guidelines | ✅ | compression در Agilex 7 همیشه فعال است | [intel.com](https://www.intel.com/content/www/us/en/docs/programmable/683634/current/configuration-features.html) |
| I7 | **Stratix 10 Device Design Guidelines** (683738) | ✅ | compression در Stratix 10 همیشه فعال است | [intel.com](https://www.intel.com/content/www/us/en/docs/programmable/683738/current/configuration-features.html) |
| I8 | Intel Community – *EPCS Memory size calculation* | 🟡 (انجمن، غیررسمی) | گزارش یک کاربر: حدود ۹.۵ مگابیت غیرفشرده در برابر ۳.۵ مگابیت فشرده | [community.intel.com](https://community.intel.com/t5/Programmable-Devices/EPCS-Memory-size-calculation/m-p/216977) |

## ۳. Lattice

| # | سند | وضعیت | چه چیزی استخراج شد | لینک |
|---|---|---|---|---|
| L1 | **Project Trellis** – ECP5 Bitstream Format (مستندات متن‌باز، مهندسی معکوس) | ✅ | تعداد frame و بیت در هر frame برای 25/45/85. compression اختیاری است و داده‌ی EBR فشرده نمی‌شود. | [prjtrellis.readthedocs.io](https://prjtrellis.readthedocs.io/en/latest/architecture/bitstream_format.html) |
| L2 | **ECP5 sysCONFIG Usage Guide** (FPGA-TN-02039) – سند رسمی Lattice | ❌ | باز نشد؛ صفحه‌ی FAQ Macnica هم خالی برگشت | [macnica FAQ](https://www.macnica.co.jp/en/business/semiconductor/support/faqs/lattice/135386/) |

## ۴. مقالات علمی

| # | مقاله | وضعیت | چه چیزی استخراج شد | لینک |
|---|---|---|---|---|
| P1 | K. Papadimitriou, A. Dollas, S. Hauck, *Performance of Partial Reconfiguration in FPGA Systems: A Survey and a Cost Model*, ACM TRETS 4(4), 2011. DOI: 10.1145/2068716.2068722 | ✅ | مدل هزینه‌ی زمان reconfiguration؛ throughput هر مرحله در برابر مقدار تئوری؛ خطای مدل ۲۵ تا ۶۳٪ | [tuc.gr PDF](https://users.isc.tuc.gr/~kpapadimitriou/publications/2009trets-SurveyModelPR.pdf) |
| P2 | J. Yan, J. Yuan, P. Leong, W. Luk, L. Wang, *Lossless Compression Decoders for Bitstreams and Software Binaries Based on HLS*, IEEE TVLSI 25(10), 2017. DOI: 10.1109/TVLSI.2017.2713527 | ✅ | روی ۲۸ بیت‌استریم کامل: ۲۳.۸ تا ۵۸.۷٪ صرفه‌جویی. partialها: compression خود Xilinx به ۳۰.۱۷٪ اندازه‌ی اصلی می‌رسد. | [ic.ac.uk PDF](https://www.doc.ic.ac.uk/~wl/papers/17/tvlsi17jy.pdf) |
| P3 | J. Meyer, J. Noguera, M. Hübner و همکاران, *Fast Start-up for Spartan-6 FPGAs using Dynamic Partial Reconfiguration*, DATE 2011 | ✅ | اندازه‌گیری واقعی: ۱۴۵۰ KB → ۹۲۰ KB با compression؛ جدول کامل زمان کانفیگ | [date-conference.com PDF](https://past.date-conference.com/proceedings-archive/2011/DATE11/PDFFILES/12.2_1.PDF) |
| P4 | K. Vipin, S. A. Fahmy, *FPGA Dynamic and Partial Reconfiguration: A Survey of Architectures, Methods, and Applications*, ACM CSUR 51(4), 2018. DOI: 10.1145/3193827 | ✅ (نسخه‌ی accepted) | ساختار frame در نسل‌های مختلف؛ جدول throughput کنترلرها (۸.۴۸ تا حدود ۴۰۰ MB/s) | [warwick.ac.uk PDF](https://wrap.warwick.ac.uk/id/eprint/100301/7/WRAP-FPGA-dynamic-partial-reconfiguration-methods-Fahmy-2018.pdf) |
| P5 | J. Olivito, F. Serrano, J. A. Clemente, H. Mecha, J. Resano, *Analysis of the reconfiguration latency and energy overheads for a Xilinx Virtex-5 FPGA*, IET Computers & Digital Techniques | ✅ (۹۳٪ متن؛ ۷۰۰۰ کاراکتر آخر خوانده نشد) | تأخیر به‌ازای هر مگابایت از ۲.۵ تا ۲۹۰۰ ms، بسته به معماری | [unizar.es PDF](https://zaguan.unizar.es/record/69465/files/texto_completo.pdf) |
| P6 | X. Qin, C. Murthy, P. Mishra, *Decoding-Aware Compression of FPGA Bitstreams*, IEEE TVLSI 19(3), 2011 | ✅ | مقایسه‌ی نسبی روش‌ها (BMC، LZSS، DV)؛ وابستگی به utilization بررسی نشده | [ufl.edu PDF](https://www.cise.ufl.edu/research/cad/Publications/tvlsi09fpga.pdf) |
| P7 | J. H. Pan, T. Mitra, W.-F. Wong, *Configuration Bitstream Compression for Dynamically Reconfigurable FPGAs*, ICCAD 2004 | 🟡 | متن باز شد، ولی نسبت‌ها فقط در نمودار بودند. utilization بنچمارک‌ها ۵۶ تا ۹۶٪. | [nus.edu.sg PDF](https://www.comp.nus.edu.sg/~tulika/iccad04.pdf) |
| P8 | Z. Li, S. Hauck, *Configuration Compression for Virtex FPGAs*, FCCM 2001 | 🟡 | فقط چکیده و بخش اول: ضریب فشرده‌سازی حدود ۴ (شبیه‌سازی) | [uw.edu PDF](https://people.ece.uw.edu/hauck/publications/VirtexCompressJ.pdf) |
| P9 | S. Hauck, W. D. Wilson, *Runlength Compression Techniques for FPGA Configurations*, FCCM 1999 | 🟡 | چکیده: ضریب ۳.۶ | [uw.edu PDF](https://people.ece.uw.edu/hauck/publications/runlength.PDF) |
| P10 | Z. Li, S. Hauck, *Don't Care Discovery for FPGA Configuration Compression*, FPGA 1999 | 🟡 | چکیده: ضریب ۷ (XC6200) | [uw.edu PDF](https://people.ece.uw.edu/hauck/publications/dontcareJ.pdf) |
| P11 | **B. Sellers, J. Heiner, M. Wirthlin, J. Kalb**, *Bitstream Compression through Frame Removal and Partial Reconfiguration*, FPL 2009, pp. 476–480. DOI: 10.1109/FPL.2009.5272502 | ❌ (فقط چکیده) | حدود ۹۰٪ کاهش برای V4 LX25؛ سود با بزرگ‌تر شدن دیوایس بیشتر می‌شود. OSTI با robots مسدود بود و DOI در allowlist نبود. | [Sandia record](https://sandia.gov/research/publications/details/bitstream-compression-through-frame-removal-and-partial-reconfiguration-2009-11-25) · [OSTI](https://www.osti.gov/servlets/purl/1141665) |
| P12 | **D. Koch, C. Beckhoff, J. Teich**, *Hardware Decompression Techniques for FPGA-based Embedded Systems*, ACM TRETS 2(2), 2009. DOI: 10.1145/1534916.1534919 | ❌ | پشت paywall | [uio.no record](https://mn.uio.no/ifi/english/research/projects/cosrecos/publications/paper/trets09koch.html) |
| P13 | **D. Koch, C. Beckhoff, J. Teich**, *Bitstream Decompression for High Speed FPGA Configuration from Slow Memories*, ICFPT 2007, pp. 161–168. DOI: 10.1109/FPT.2007.4439245 | ❌ | پشت paywall؛ بنچمارک اصلی compression در همین مقاله است | [FAU record](https://cris.fau.de/publications/117899584/) |
| P14 | **R. Stefan, S. D. Cotofana**, *Bitstream Compression Techniques for Virtex 4 FPGAs*, FPL 2008, pp. 323–328 | ❌ | TU Delft فقط metadata داشت؛ ResearchGate خطا داد | [TU Delft record](https://pure.tudelft.nl/portal/en/publications/bitstream-compression-techniques-for-virtex-4-fpgas(b3aba131-eef7-4ffb-8aaf-4449cac294e7).html) |
| P15 | **F. Duhem, F. Müller, P. Lorenzini**, *Reconfiguration Time Overhead on FPGAs: Reduction and Cost Model*, IET CDT 6(2), 2012, pp. 105–113 | ❌ | HAL با bot-protection مسدود کرد | [HAL](https://hal.archives-ouvertes.fr/hal-00662158) |
| P16 | **C. Claus و همکاران**, *A Multi-Platform Controller Allowing for Maximum Dynamic Partial Reconfiguration Throughput*, FPL 2008 | ❌ | فقط صفحه‌ی پورتال TUM | [TUM portal](https://portal.fis.tum.de/en/publications/a-multi-platform-controller-allowing-for-maximum-dynamic-partial-/) |
| P17 | **S. Liu, R. N. Pittman, A. Forin**, *Minimizing Partial Reconfiguration Overhead with Fully Streaming DMA Engines and Intelligent ICAP Controller*, FPGA 2010 | 🟡 | فقط چکیده: بیش از ۱۰۰۰ برابر کاهش زمان | [wisc.edu](https://kmorrow.ece.wisc.edu/isfpga/32.html) |

## ۵. فایل‌هایی که برای تکمیل مطالعه لازم است

اگر این فایل‌ها را دانلود کنید (مثلاً از طریق دسترسی دانشگاهی)، داده‌شان به `data/` و گزارش اضافه می‌شود. به ترتیب اهمیت:

1. P11 – Sellers et al., FPL 2009 (مستقیم‌ترین ارتباط با سؤال: نسبت frameهای خالی به utilization)
2. P12 – Koch et al., TRETS 2009
3. P13 – Koch et al., ICFPT 2007
4. P14 – Stefan & Cotofana, FPL 2008
5. P15 – Duhem et al., IET CDT 2012
6. P16 – Claus et al., FPL 2008
7. A5 – UG470 v1.17 (PDF رسمی)
8. L2 – Lattice FPGA-TN-02039
