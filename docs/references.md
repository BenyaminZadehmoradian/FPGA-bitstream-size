# منابع (References)

همه‌ی منابعی که در این مطالعه بررسی شد، با لینک، نام فایل محلی، وضعیت دسترسی و داده‌ای که از هر کدام استخراج شد.

**فایل‌های PDF در مخزن نیستند.** مستندات AMD، Intel و Lattice و مقالات IEEE و ACM حق نشر دارند. چند نسخه‌ی IEEE هم با لایسنس دانشگاهی (University of Gent) از IEEE Xplore دانلود شده‌اند و انتشار مجددشان مجاز نیست. ستون «فایل محلی» نام فایل PDF در آرشیو محلی نویسنده است (خارج از مخزن).

راهنمای وضعیت:
- ✅ متن کامل خوانده شد و داده با PDF تطبیق داده شد
- 🟡 فقط آنلاین، چکیده یا بخشی از متن
- ❌ دسترسی ممکن نشد

---

## ۱. مستندات رسمی AMD/Xilinx

| # | سند | فایل محلی | وضعیت | چه چیزی استخراج شد |
|---|---|---|---|---|
| A1 | **UG570** – UltraScale Architecture Configuration User Guide, v1.20.1 (2025-03-04) | `ug570-ultrascale-configuration.pdf` | ✅ | جدول ۱: ۴۳ دیوایس، همه‌ی ۶ ستون با داده‌ی مخزن مطابق. «A complete bitstream for each device has a fixed length… independent of the logic used.» دستور `calc_config_time`. |
| A3 | **UG470** – 7 Series FPGAs Configuration User Guide, **v1.17** (2023-12-05) | `ug470_7Series_Config.pdf` | ✅ | جدول ۱-۱: ۳۲ دیوایس، همه با داده‌ی مخزن مطابق. «A complete bitstream for each FPGA part type has a fixed length.» |
| A6 | **DS180** – 7 Series FPGAs Data Sheet: Overview (v2.6.1, 2020-09-08) | `ds180_7Series_Overview.pdf` | ✅ | Logic Cell، slice، DSP، BRAM برای ۲۱ پارت Spartan/Artix/Kintex-7؛ همه مطابق |
| A7 | **XAPP586** – Using SPI Flash with 7 Series FPGAs | `xapp586-spi-flash.pdf` | ✅ | تعریف `BITSTREAM.GENERAL.COMPRESS` (multiple frame write) |
| A8 | **UG908** – Vivado Programming and Debugging, v2026.1 | `ug908-vivado-programming-debugging-en-us-2026.1.pdf` | ✅ | `COMPRESS`: پیش‌فرض False برای 7-series و UltraScale؛ «Using Compress does not guarantee that the size of the bitstream shrinks.» گزینه‌های `-bin_file` و `-raw_bitfile`. |
| A9 | **UG909** – Dynamic Function eXchange, v2026.1 (2026-07-01) | `ug909-vivado-partial-reconfiguration-en-us-2026.1.pdf` | ✅ | جدول‌های ۲۵ تا ۲۷ (پهنای باند حداکثر پورت‌ها)؛ compression در Versal پیش‌فرض است و پهنای باند را به 2.56 یا 3.2 GB/s محدود می‌کند؛ compression و per-frame CRC برای partial هم‌زمان ممکن نیست |
| A10 | **PG213** – UltraScale+ PCIe, *Using Bitstream Compression* و *Example Bitstream Size and Configuration Times* | — | 🟡 (وب) | میزان فشرده‌سازی از طراحی به طراحی فرق می‌کند؛ جدول ۱: AU25P ۱۱۷.۷، KU15P ۲۷۷.۳، VU9P ۶۱۱.۶ Mb؛ Tandem Stage 1 حدود ۱۴ تا ۱۸ Mb؛ زمان = bits ÷ (16 × 50 MHz)، بدون TPOR |
| A11 | **WP152** – Xilinx FPGA Configuration Data Compression and Decompression (2001) | — | 🟡 | هیچ عدد نسبت فشرده‌سازی ندارد |
| A12 | **UG585** – Zynq-7000 TRM, v1.7 | `ug585-Zynq-7000-TRM.pdf` | ✅ | جدول ۲۱-۲: 7z010 ۱۶,۶۶۹,۹۲۰؛ 7z020 ۳۲,۳۶۴,۵۱۲؛ 7z030 ۴۷,۸۳۹,۳۲۸؛ 7z045 ۱۰۶,۵۷۱,۲۳۲؛ 7z100 ۱۳۹,۳۳۰,۷۸۴ بیت (با u-boot مطابق) |
| A14 | **UG071** – Virtex-4 FPGA Configuration User Guide, v1.12 (2017) | `ug071.pdf` | ✅ | جدول ۷-۱: frame، ۴۱ کلمه، سربار ۱۳۱۲ کلمه برای ۱۷ دیوایس. ستون Device Frames برای LX160/LX200 ناسازگار است (خطای سند). |
| A15 | **UG191** – Virtex-5 FPGA Configuration User Guide | `ug191.pdf` | ✅ | ۴۱ کلمه در هر frame؛ تعداد frame XC5VLX30 تأیید شد |
| A16 | **UG380** – Spartan-6 FPGA Configuration User Guide, v2.11 (2019) | `ug380.pdf` | ✅ | جدول ۵-۵ (طول بیت‌استریم ۱۳ پارت) و ۵-۲۲ (frameها)؛ BRAM ۱۶ تا ۲۲٪؛ `INIT_SKIP`؛ LX4 و LX9 دای مشترک (۲۰۲۸ frame هسته) |
| A13 | AMD Adaptive Support – *Bitstream Length Query* | — | 🟡 | snippet جست‌وجو: 7A15T/35T/50T دای مشترک دارند |

لینک‌ها: [UG570](https://docs.amd.com/r/en-US/ug570-ultrascale-configuration/Device-Resources-and-Configuration-Bitstream-Lengths) · [UG470](https://docs.amd.com/v/u/en-US/ug470_7Series_Config) · [DS180](https://www.physics.umd.edu/hep/drew/495/7%20Series%20FPGA%20Overview.pdf) · [XAPP586](https://docs.amd.com/r/en-US/xapp586-spi-flash/SPI-Flash-configuration-Options?contentId=~hqPc_Gs7ZaZbtyDnPbn4g) · [UG908](https://docs.amd.com/r/en-US/ug908-vivado-programming-debugging/Changing-the-Bitstream-File-Format-Settings) · [PG213](https://docs.amd.com/r/en-US/pg213-pcie4-ultrascale-plus/Using-Bitstream-Compression) · [WP152](https://docs.amd.com/v/u/en-US/wp152) · [u-boot zynqpl.h](https://nv-tegra.nvidia.com/r/plugins/gitiles/3rdparty/u-boot/+/bd8f138f5a1ed9bcd1339b0fb1daa2d024b472d1/include/zynqpl.h) · [AMD forum](https://adaptivesupport.amd.com/s/question/0D52E00006hpbGVSAY/bitstream-length-query?language=en_US)

## ۲. مستندات رسمی Intel/Altera

| # | سند | فایل محلی | وضعیت | چه چیزی استخراج شد |
|---|---|---|---|---|
| I1 | **Cyclone V Device Datasheet** 683801 (CV-51002), 2023.05.23 | `cv_51002-1299765.pdf` | ✅ | جدول ۶۵: ۲۳ ردیف، همه مطابق؛ جدول ۶۶: حداقل زمان کانفیگ (= bits ÷ width × clock) |
| I2 | **Cyclone V Device Handbook Vol. 1** 683375 | `683375_666995.pdf` | ✅ | compression اندازه را ۳۰ تا ۵۵٪ کاهش می‌دهد (داده‌ی اولیه، بسته به طراحی)؛ فرمول زمان AS |
| I3 | **Cyclone 10 GX Device Datasheet** 683828, 2022.02.14 | `c10gx-51002-683828-667057.pdf` | ✅ | جدول ۵۴: GX085، GX105، GX150 و GX220 **همه ۹۱,۷۲۹,۶۳۲ بیت**؛ اندازه‌ها تخمینی‌اند و بین نسخه‌های Quartus ممکن است تغییر کنند |
| I4 | **Agilex 7 F/I-Series Device Data Sheet** 683301, 2023.04.19 | `agfa027r24c2e3v.pdf` (متن تصویری؛ با OCR خوانده شد) | ✅ | جدول ۱۰۱: ۱۵ دیوایس، همه مطابق. اندازه‌ها «worst-case» هستند و اندازه‌ی واقعی معمولاً به‌مراتب کوچک‌تر است. |
| I5 | **Agilex 7 Configuration User Guide** 683673, 2025.12.23 (Quartus 25.1) | `683673_849880.pdf` | ✅ | جدول ۱۵: زمان کانفیگ برای چند اندازه‌ی RBF روی هر دیوایس. compression همیشه فعال است و خاموش نمی‌شود. گلوگاه decompression. |
| I6 | **AN 886** – Agilex 7 Device Design Guidelines | — | 🟡 | compression همیشه فعال است |
| I7 | **Stratix 10 Device Design Guidelines** 683738 | — | 🟡 | compression همیشه فعال است |
| I8 | Intel Community – *EPCS Memory size calculation* | — | 🟡 (غیررسمی) | حدود ۹.۵ مگابیت غیرفشرده در برابر ۳.۵ مگابیت فشرده |

لینک‌ها: [683801](https://intel.com/content/www/us/en/docs/programmable/683801/current/configuration-files.html) · [683375](https://intel.com/content/www/us/en/docs/programmable/683375/current/estimating-the-active-serial-configuration.html) · [683828](https://intel.com/content/www/us/en/docs/programmable/683828/current/configuration-files.html) · [683301](https://www.intel.com/content/www/us/en/docs/programmable/683301/current/configuration-bit-stream-sizes.html) · [683673](https://intel.com/content/www/us/en/docs/programmable/683673/24-3/configuration-time-estimation-fm.html) · [AN 886](https://www.intel.com/content/www/us/en/docs/programmable/683634/current/configuration-features.html) · [683738](https://www.intel.com/content/www/us/en/docs/programmable/683738/current/configuration-features.html) · [community](https://community.intel.com/t5/Programmable-Devices/EPCS-Memory-size-calculation/m-p/216977)

## ۳. Lattice

| # | سند | فایل محلی | وضعیت | چه چیزی استخراج شد |
|---|---|---|---|---|
| L1 | **Project Trellis** – ECP5 Bitstream Format (متن‌باز) | — | 🟡 (آنلاین) | تعداد frame و بیت در هر frame |
| L2 | **ECP5 and ECP5-5G sysCONFIG User Guide** FPGA-TN-02039-2.3 | `FPGA-TN-02039-2-3-ECP5-and-ECP5-5G-sysCONFIG.pdf` | ✅ | جدول ۴.۱: اندازه‌ی بدون EBR و با حداکثر EBR. اندازه «variable» است. `COMPRESS_CONFIG` پیش‌فرض ON. داده‌ی EBR فشرده نمی‌شود. |
| L3 | **ECP5 Automotive Family Data Sheet** FPGA-DS-02014-1.7 (Dec 2022) | `FPGA-DS-02014-1-7-ECP5-Automotive-Family.pdf` | ✅ | جدول ۱.۱: LUT برای 12/25/45 |
| L4 | **ECP5 and ECP5-5G Family Data Sheet** FPGA-DS-02012-2.4 | `FPGA_DS_02012_2_4_ECP5_ECP5G_Family_Data_Sheet-1022822.pdf` | ✅ | جدول ۱.۱: LFE5-85 دارای 84K LUT و ۲۰۸ بلوک EBR |

لینک: [Project Trellis](https://prjtrellis.readthedocs.io/en/latest/architecture/bitstream_format.html)

## ۴. مقالات علمی

| # | مقاله | فایل محلی | وضعیت | چه چیزی استخراج شد |
|---|---|---|---|---|
| P1 | K. Papadimitriou, A. Dollas, S. Hauck, *Performance of Partial Reconfiguration in FPGA Systems: A Survey and a Cost Model*, ACM TRETS 4(4), 2011. DOI: 10.1145/2068716.2068722 | `2009trets-SurveyModelPR.pdf` | ✅ | مدل هزینه‌ی زمان reconfiguration؛ throughput واقعی در برابر تئوری؛ خطای مدل ۲۵ تا ۶۳٪ |
| P2 | J. Yan, J. Yuan, P. Leong, W. Luk, L. Wang, *Lossless Compression Decoders for Bitstreams and Software Binaries Based on HLS*, IEEE TVLSI 25(10), 2017. DOI: 10.1109/TVLSI.2017.2713527 | `tvlsi17jy.pdf` | ✅ | ۲۸ بیت‌استریم کامل: ۲۳.۸ تا ۵۸.۷٪ صرفه‌جویی؛ partial: compression خود Xilinx ۳۰.۱۷٪ |
| P3 | J. Meyer, J. Noguera, M. Hübner و همکاران, *Fast Start-up for Spartan-6 FPGAs using Dynamic Partial Reconfiguration*, DATE 2011 | `12.2_1.pdf` | ✅ | ۱۴۵۰ → ۹۲۰ KB؛ جدول کامل زمان کانفیگ (SPI x1/x2/x4) |
| P4 | K. Vipin, S. A. Fahmy, *FPGA Dynamic and Partial Reconfiguration: A Survey…*, ACM CSUR 51(4), 2018. DOI: 10.1145/3193827 | `WRAP-FPGA-dynamic-partial-reconfiguration-methods-Fahmy-2018.pdf` | ✅ | ساختار frame نسل‌ها؛ جدول throughput کنترلرها |
| P5 | J. Olivito, F. Serrano, J. A. Clemente, H. Mecha, J. Resano, *Analysis of the reconfiguration latency and energy overheads for a Xilinx Virtex-5 FPGA*, IET CDT | `texto_completo.pdf` | ✅ | ۲.۵ تا ۲۹۰۰ ms/MB بسته به معماری |
| P6 | X. Qin, C. Murthy, P. Mishra, *Decoding-Aware Compression of FPGA Bitstreams*, IEEE TVLSI 19(3), 2011 | `tvlsi09fpga.pdf` | ✅ | مقایسه‌ی نسبی روش‌ها؛ وابستگی به utilization بررسی نشده |
| P7 | J. H. Pan, T. Mitra, W.-F. Wong, *Configuration Bitstream Compression for Dynamically Reconfigurable FPGAs*, ICCAD 2004 | `iccad04.pdf` | 🟡 | نسبت‌ها فقط در نمودار؛ utilization بنچمارک‌ها ۵۶ تا ۹۶٪ |
| P8 | Z. Li, S. Hauck, *Configuration Compression for Virtex FPGAs*, FCCM 2001 | `VirtexCompressJ.pdf` | ✅ | ضریب حدود ۴ (شبیه‌سازی) |
| P9 | S. Hauck, W. D. Wilson, *Runlength Compression Techniques for FPGA Configurations*, FCCM 1999 | — | 🟡 | چکیده: ضریب ۳.۶ |
| P10 | Z. Li, S. Hauck, *Don't Care Discovery for FPGA Configuration Compression*, FPGA 1999 | — | 🟡 | چکیده: ضریب ۷ (XC6200) |
| P11 | **B. Sellers, J. Heiner, M. Wirthlin, J. Kalb**, *Bitstream Compression through Frame Removal and Partial Reconfiguration*, FPL 2009, pp. 476–480. DOI: 10.1109/FPL.2009.5272502 | `Bitstream_compression_through_frame_removal_and_partial_reconfiguration.pdf` | ✅ | **جدول ۱: یک طراحی روی ۷ دیوایس Virtex-4.** طراحی با ۲.۴٪ slice هنوز ۱۰ تا ۲۱٪ بیت‌استریم را لازم دارد. |
| P12 | **D. Koch, C. Beckhoff, J. Teich**, *Hardware Decompression Techniques for FPGA-based Embedded Systems*, ACM TRETS 2(2), 2009. DOI: 10.1145/1534916.1534919 | `1534916.1534919.pdf` | ✅ | Fig. 10: روی بیت‌استریم‌های ≥۹۰٪ LUT، gzip حدود ۳۰–۴۵٪ (تقریبی، از نمودار) |
| P13 | **D. Koch, C. Beckhoff, J. Teich**, *Bitstream Decompression for High Speed FPGA Configuration from Slow Memories*, ICFPT 2007. DOI: 10.1109/FPT.2007.4439245 | `Bitstream_Decompression_for_High_Speed_FPGA_Configuration_from_Slow_Memories.pdf` | ✅ | جدول I (بنچمارک و utilization)؛ preload RAM حدود ۱۴٪؛ با حافظه‌ی سریع، compression سودی در زمان ندارد |
| P14 | **R. Stefan, S. D. Cotofana**, *Bitstream Compression Techniques for Virtex 4 FPGAs*, FPL 2008, pp. 323–328 | `Bitstream_compression_techniques_for_Virtex_4_FPGAs.pdf` | ✅ | جدول ۲: ۸ طراحی روی XC4VLX25، از ۱۲.۱ تا ۵۰.۵٪ (frameهای خالی حذف‌شده) |
| P15 | **F. Duhem, F. Müller, P. Lorenzini**, *Reconfiguration Time Overhead on FPGAs: Reduction and Cost Model*, IET CDT 6(2), 2012 | `Reconfiguration_time_overhead_.pdf` | ✅ | در دور بعد به دست آمد؛ جدول‌های ۲ و ۳ در `data/` (جزئیات در بخش P15 پایین‌تر) |
| P16 | **C. Claus, B. Zhang, W. Stechele, L. Braun, M. Hübner, J. Becker**, *A Multi-Platform Controller Allowing for Maximum Dynamic Partial Reconfiguration Throughput*, FPL 2008 | `A_multi-platform_controller_allowing_for_maximum_Dynamic_Partial_Reconfiguration_throughput.pdf` | ✅ | PLB ICAP: ۸۹.۹ و ۲۹۵.۴ MB/s؛ OPB HWICAP: ۴.۸ تا ۵.۱ MB/s |
| P17 | **S. Liu, R. N. Pittman, A. Forin**, *Minimizing Partial Reconfiguration Overhead with Fully Streaming DMA Engines and Intelligent ICAP Controller*, Microsoft Research **MSR-TR-2009-150** (Sept. 2009) | `Minimizing20Partial20…ICAP20Controller.pdf` (عنوان metadata فایل اشتباه است، ولی محتوا درست است) | ✅ | جدول ۱: دو طراحی کامل هم‌اندازه با ضریب ۱.۶۸ و ۳.۹۳؛ throughput حدود ۳۹۹ MB/s |
| P18 | **M. Martina, G. Masera, A. Molino, F. Vacca, L. Sterpone, M. Violante**, *A New Approach to Compress the Configuration Information of Programmable Devices*, DATE 2006 (Designers' Forum) | `A_new_approach_to_compress_the_configuration_information_of_programmable_devices.pdf` | ✅ | **جدول‌های ۱ و ۲: شش طراحی روی XCV300، همه ۲۱۹,۰۵۲ بایت؛ ابزار Xilinx ۵۷.۹ تا ۹۹.۹۷٪** |
| P19 | **Y. Gao, H. Ye, J. Wang, J. Lai**, *FPGA Bitstream Compression and Decompression Based on LZ77 Algorithm and BMC Technique*, ASICON 2015 | `FPGA_bitstream_compression_and_decompression_based_on_LZ77_algorithm_and_BMC_technique.pdf` | ✅ | میانگین LZ77+BMC ۲۸.۳٪، LZSS ۳۷.۶٪، fdic ۴۱.۲٪ |
| P20 | **A. Dandalis, V. K. Prasanna**, *Configuration Compression for FPGA-based Embedded Systems*, FPGA 2001, pp. 173–182 | `p173_dandalis.pdf` | ✅ | جدول ۱: اندازه‌ی یکسان برای طراحی‌های مختلف روی یک دیوایس؛ صرفه‌جویی ۱۱ تا ۴۱٪ |
| P21 | **M. Hübner, M. Ullmann, F. Weissel, J. Becker**, *Real-time Configuration Code Decompression for Dynamic FPGA Self-Reconfiguration*, IPDPS 2004 | `Real-time_configuration_code_decompression_for_dynamic_FPGA_self-reconfiguration.pdf` | ✅ | XCV2000E: LZSS به‌طور متوسط ۲۵.۵٪ (۸.۹ تا ۸۱.۴٪) |
| P22 | **C. Beckhoff, D. Koch, J. Torresen**, *Portable Module Relocation and Bitstream Compression for Xilinx FPGAs*, FPL 2014 | `Portable_module_relocation_and_bitstream_compression_for_Xilinx_FPGAs.pdf` | ✅ | ۷۳ تا ۹۷ MB/s؛ نسبت فشرده‌سازی با utilization منطق و routing همبستگی دارد |

لینک‌های آزاد: [P1](https://users.isc.tuc.gr/~kpapadimitriou/publications/2009trets-SurveyModelPR.pdf) · [P2](https://www.doc.ic.ac.uk/~wl/papers/17/tvlsi17jy.pdf) · [P3](https://past.date-conference.com/proceedings-archive/2011/DATE11/PDFFILES/12.2_1.PDF) · [P4](https://wrap.warwick.ac.uk/id/eprint/100301/7/WRAP-FPGA-dynamic-partial-reconfiguration-methods-Fahmy-2018.pdf) · [P5](https://zaguan.unizar.es/record/69465/files/texto_completo.pdf) · [P6](https://www.cise.ufl.edu/research/cad/Publications/tvlsi09fpga.pdf) · [P7](https://www.comp.nus.edu.sg/~tulika/iccad04.pdf) · [P8](https://people.ece.uw.edu/hauck/publications/VirtexCompressJ.pdf) · [P9](https://people.ece.uw.edu/hauck/publications/runlength.PDF) · [P10](https://people.ece.uw.edu/hauck/publications/dontcareJ.pdf) · [P11 record](https://sandia.gov/research/publications/details/bitstream-compression-through-frame-removal-and-partial-reconfiguration-2009-11-25) · [P12 record](https://mn.uio.no/ifi/english/research/projects/cosrecos/publications/paper/trets09koch.html) · [P13 record](https://cris.fau.de/publications/117899584/) · [P14 record](https://pure.tudelft.nl/portal/en/publications/bitstream-compression-techniques-for-virtex-4-fpgas(b3aba131-eef7-4ffb-8aaf-4449cac294e7).html) · [P15 HAL](https://hal.archives-ouvertes.fr/hal-00662158) · [P16 record](https://portal.fis.tum.de/en/publications/a-multi-platform-controller-allowing-for-maximum-dynamic-partial-/)

## ۵. داده و کد منتشرشده

| # | منبع | وضعیت | استفاده در این مطالعه |
|---|---|---|---|
| D1 | [jian1/lossless-compression-decoders](https://github.com/jian1/lossless-compression-decoders) (کد و بنچمارک Yan et al. 2017، مرجع [45] مقاله) | ✅ | ۲۸ بیت‌استریم کامل (بنچمارک ReCoNets، Koch) و ۳۳ بیت‌استریم partial؛ تحلیل frame در `results/benchmark_*_frames.csv`. اندازه‌ها دقیقاً با جدول I مقاله‌ی Yan مطابق‌اند. |
| D2 | [f4pga/prjxray](https://github.com/f4pga/prjxray) و [مستندات configuration](https://prjxray-docs.readthedocs.io/en/stable/architecture/configuration.html) | ✅ | frame در 7-series ۱۰۱ کلمه است؛ bus جداگانه برای BRAM content؛ ستون CLB ۳۶ frame |
| D3 | [FPGA-Research-Manchester/byteman](https://github.com/FPGA-Research-Manchester/byteman) – Manev, Powell, Mätas, Koch, FPT 2022 | ✅ (فقط README) | ابزار دستکاری بیت‌استریم برای 7-series، UltraScale و UltraScale+ |
| D4 | [vipinkmenon/zycap](https://github.com/vipinkmenon/zycap) – ZyCAP | ✅ (فقط فهرست فایل‌ها) | کنترلر PR برای Zynq |
| D5 | [f4pga/prjuray](https://github.com/f4pga/prjuray)، [YosysHQ/prjtrellis](https://github.com/YosysHQ/prjtrellis)، [Ravenslofty/mistral](https://github.com/Ravenslofty/mistral)، [Xilinx/RapidWright](https://github.com/Xilinx/RapidWright) | ✅ (وجود تأیید شد) | مستندات و ابزار بیت‌استریم UltraScale+، ECP5، Cyclone V و AMD |
| D6 | [GoAhead](https://mn.uio.no/ifi/english/research/projects/cosrecos/goahead) (Beckhoff, Koch) | 🟡 | روی سایت دانشگاه اسلو، نه GitHub |
| D7 | DyRACT (Vipin & Fahmy, FPL 2014)، BitMan (Pham, Horta, Koch)، reconets.de | ❌ | مخزن یا سایت عمومی پیدا نشد |

## ۶. هنوز در دسترس نیست

همه‌ی موارد دور قبل بسته شد ✅ (Duhem IET CDT 2012، DS162، DS181–183، DS922/923، Intel 813773، VERSATILE، Iša 2017، Wang 2021).

پیشنهادهای دور قبل همه رسید ✅ (UG1085، Agilex 5 Data Sheet، RV-CAP، ZyCAP، Liu FPL 2009). فقط DS925 هنوز نیامده است.

DS925 هم رسید ✅. فهرست منابع برای این مرحله کامل است.

### منابع وب جدید
- Lai et al. 2025, CMC 82(2), DOI [10.32604/cmc.2025.058688](https://doi.org/10.32604/cmc.2025.058688) (دسترسی آزاد)
- [PG213 Sample Bitstream Sizes](https://docs.amd.com/r/en-US/pg213-pcie4-ultrascale-plus/Sample-Bitstream-Sizes)
- [UG909 Configuration Time](https://docs.amd.com/r/2022.1-English/ug909-vivado-partial-reconfiguration/Configuration-Time)
- [PRCC](https://users.isc.tuc.gr/~kpapadimitriou/prcc.html)
- [UPaRC, DATE 2012](https://past.date-conference.com/proceedings-archive/2012/PDFFILES/11.6_3.PDF)
- [Abdelhadi & Lemieux, ReConFig 2011](https://people.ece.ubc.ca/~lemieux/publications/abdelhadi-reconfig2011.pdf)
- [VERSATILE GitLab](https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller)

## ۷. منابع اضافه‌شده در این دور (در پوشه‌ی محلی)

| # | منبع | فایل محلی | چه چیزی استخراج شد |
|---|---|---|---|
| P15 | F. Duhem, F. Muller, P. Lorenzini, *Reconfiguration time overhead on FPGAs: reduction and cost model*, IET CDT 6(2):105–113, 2012, DOI 10.1049/iet-cdt.2011.0033 | `Reconfiguration_time_overhead_.pdf` | جدول ۲ (۱۲ بیت‌استریم partial، سه ماژول هم‌اندازه)، جدول ۳ (زمان‌ها)، مدل هزینه |
| P23 | J. Wang, Y. Kang, Y. Feng, Y. Li, W. Wu, G. Xing, *Lossless Compression of Bitstream Configuration Files: Towards FPGA Cloud*, IEEE ISPA/BDCloud 2021, pp. 1410–1419 | `264600b410.pdf` | جدول‌های V و VII: ۸ طراحی روی ZCU102 (همه ۲۵.۲ MB) و U280 (همه ۴۴.۳ MB) |
| P24 | M. Ibrahim, S. Pillement, A. Pinna, S. Le Nours, *VERSATILE: Very Fast Partial Reconfiguration Controller*, ACM TRETS 18(3), Art. 42, 2025, DOI 10.1145/3748728 | `3748728.pdf` | جدول‌های ۱، ۳، ۴، ۶ و ۸؛ مخزن GitLab با ۱۰ بیت‌استریم |
| P25 | R. Iša, J. Matoušek, *A Novel Architecture for LZSS Compression of Configuration Bitstreams Within FPGA*, DDECS 2017, pp. 171–176, DOI 10.1109/DDECS.2017.7934587 | `A_novel_architecture_for_LZSS_compression_of_configuration_bitstreams_within_FPGA.pdf` | جدول‌های I و II (۷ بیت‌استریم Virtex-7) |
| A17 | **DS162** – Spartan-6 DC and Switching Characteristics | `ds162.pdf` | جدول ۴۷: TPL، TPOR، FMCCK، تلورانس |
| A18 | **DS181/DS182/DS183** – Artix/Kintex/Virtex-7 Data Sheets | `ds181_…`, `ds182_…`, `ds183_…` | TPL ۵ ms، TPOR ۱۰/۵۰ ms |
| A19 | **DS922/DS923** – Kintex/Virtex UltraScale+ Data Sheets | `ds922-…`, `ds923-…` | جدول ۸۲: TPL ۷.۵ تا ۱۲ ms، TPOR ۶۵ ms |
| A20 | **UG116** v10.21 – Device Reliability Report | `ug116.pdf` | جدول ۱۹: نرخ خطای نرم CRAM به‌ازای Mb |
| I9 | **Intel 813773** – Agilex 5 Device Configuration User Guide (2026.01.05) | `813773_866871.pdf` | جدول ۱۷ (نگاشت درست)؛ compression همیشه فعال |
| D8 | [VERSATILE GitLab](https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller) | — | پروژه‌ی Vivado با ۵ بیت‌استریم کامل و ۵ partial برای XC7Z020؛ تحلیل در `results/versatile_frames.csv` |
| P26 | K. Vipin, S. A. Fahmy, *ZyCAP: Efficient Partial Reconfiguration Management on the Xilinx Zynq*, IEEE ESL 6(3):41–44, 2014, DOI 10.1109/LES.2014.2314390 | `2014-esl-vipin.pdf` | full XC7Z020 = ۴,۰۴۵,۵۶۴ B؛ PCAP ۱۲۸ و ZyCAP ۳۸۲ MB/s؛ مخزن [archntu/zycap](https://github.com/archntu/zycap) |
| P27 | M. Liu, W. Kuehn, Z. Lu, A. Jantsch, *Run-time Partial Reconfiguration Speed Investigation and Architectural Design Space Exploration*, FPL 2009 | `FPL-MingLiu.pdf` | جدول ۱: ۵ کنترلر × ۴ اندازه روی Virtex-4 FX20 |
| P28 | N. Charaf, A. Kamaleldin, M. Thümmler, D. Göhringer, *RV-CAP: Enabling Dynamic Partial Reconfiguration for FPGA-Based RISC-V System-on-Chip*, IPDPSW 2021, pp. 172–179 | `RV-CAP_Enabling_…System-on-Chip.pdf` | partial ۶۵۰,۸۹۲ B؛ ۱۵۶.۴۵ ms در برابر ۱.۶۵ ms |
| A21 | **UG1085** v2.5 (2025-03-21) – Zynq UltraScale+ Device TRM | `ug1085-zynq-ultrascale-trm.pdf` | جدول ۱۱-۱۰: ۲۹ پارت؛ ZU4/ZU5 و ZU1/ZU42/63–67 ناسازگاری داخلی |
| I10 | **Intel 813918** v2026.10.28 – Agilex 5 FPGAs and SoCs Device Data Sheet | `813918_813919.pdf` | جدول ۱۱۷ (اندازه‌ی فشرده‌ی worst-case)، جدول ۱۱۲ (POR delay) |
| A22 | **DS925** – Zynq UltraScale+ MPSoC Data Sheet | `ds925-zynq-ultrascale-plus.pdf` | جدول ۳۷: TPL ۷.۵ ms، TPOR ۶۵ ms؛ FPCAPCK حداکثر ۲۰۰ MHz |
| P29 | C. Qian, C. Cichiwskyj, T. Ling, G. Schiele, *Idle is the New Sleep: Configuration-Aware Alternative to Powering Off FPGA-Based DL Accelerators During Inactivity*, arXiv 2407.12027v2 (2026) | `2407.12027v2.pdf` (در پوشه‌ی مخزن) | XC7S15: Setup ثابت ۲۷ ms با ~۲۸۸ mW؛ کانفیگ ۳۶.۱۵ ms و ۱۱.۸۵ mJ (QSPI 66 MHz + compression) تا ۴۷۵.۶ mJ (SPI x1، ۳ MHz)؛ XC7S25: ۳۸.۱ ms و ۱۳.۷۵ mJ |
| P30 | S. Liu, R. N. Pittman, A. Forin, J.-L. Gaudiot, *On Energy Efficiency of Reconfigurable Systems with Run-Time Partial Reconfiguration*, IEEE ASAP 2010 | `On_energy_efficiency_of_reconfigurable_systems_with_run-time_partial_reconfiguration.pdf` | توان تراشه در حین PR ≈ توان پایه (۰.۶۰۷ در برابر ۰.۶۰۴ W)؛ ۱۹۰ KB با ۳۱۸ KB/s → ۰.۵ s و ۰.۳۵ J |
| P31 | R. Bonamy, D. Chillet, S. Bilavarn, O. Sentieys, *Power Consumption Model for Partial and Dynamic Reconfiguration*, ReConFig 2012 | `Power_consumption_model_for_partial_and_dynamic_reconfiguration.pdf` | Virtex-5 LX50T: partial ۲۲۷,۷۰۰ B در ۴۲۲ ms؛ انرژی ۷.۹۷ تا ۱۰.۴۱ mJ بسته به RM قبل/بعد؛ مدل coarse/medium/fine؛ جهش‌های توان روی frameهای BRAM |

پیشنهاد دانلود بعدی: **C. Fritzsch, J. Hoffmann, M. Bogdan, *Reduction of bitstream size for low-cost iCE40 FPGAs*, FPL 2022, pp. 117–122** (مرجع Qian) و **Cichiwskyj, Qian, Schiele, *Time to learn: Temporal accelerators…*, 2020**.


## ۸. دور چهارم: کارهای مشابه (جایابی/floorplan برای داده‌ی پیکربندی، نویز جایابی، فشرده‌سازها)

| شناسه | منبع | دسترسی | نتیجه‌ی گزارش‌شده |
|---|---|---|---|
| P32 | C. Tan, R. F. DeMara, *A Physical Resource Management Approach to Minimizing FPGA Partial Reconfiguration Overhead*, ReConFig 2006 ([PDF](https://cal.ucf.edu/wp-content/uploads/2020/06/c_tan_demara_reconfig_06.pdf)) | ✅ وب | Virtex-II Pro VP7، ISE 6.3: هم‌ترازی ستونی دستی + پایه‌ها روی یک لبه → partial ۱۴ تا ۳۳٪ کوچک‌تر (SECDED ۳۳٪)، تأخیر برابر یا بهتر؛ فقط ۵ طراحی کوچک |
| P33 | W. Chen, Y. Wang, X. Wang, C. Peng (Fudan), *A New Placement Approach to Minimizing FPGA Reconfiguration Data*, ICESS 2008, pp. 169–174, DOI 10.1109/ICESS.2008.20 ([IEEE 4595554](https://ieeexplore.ieee.org/document/4595554/)) | ✅ PDF (کاربر) | روش RAPA: annealing در VPR با جمله‌ی هزینه‌ی سوم `CLB_cost` = تعداد بیت‌های LUT متفاوت با طراحی مرجع (wt=0.3، wc=0.1). روی VPR و MCNC (۹ جفت مدار): بیت‌های LUT متفاوت به‌طور میانگین **۴۷٫۶٪ کمتر**؛ زمان جایابی +۱۸٫۴٪، تأخیر بحرانی ۶٫۱٪ بدتر، پهنای کانال برابر. روی Virtex XCV300 (JBits، difference-based PR، ۱۰ جفت): frameهای partial فقط **۱٫۲ تا ۱۰٫۹٪ کمتر** (میانگین حدود ۶٪)، چون frame تمام‌ارتفاع است و بیت‌های متفاوت در frameهای زیادی پخش می‌شوند. روش ترتیب ورودی LUT [Raghuraman 2005] تقریباً بی‌اثر (−۱٫۸ تا +۰٫۷٪). نه فشرده‌سازی، نه full bitstream، نه ابزار تجاری، نه اندازه‌گیری زمان؛ پیش‌بینی می‌کند در Virtex-4 (frame ۱۶ ردیفی) سود بیشتر باشد ولی آزمون نکرده است |
| P34 | K. Vipin, S. A. Fahmy, *Architecture-Aware Reconfiguration-Centric Floorplanning for Partial Reconfiguration*, ARC 2012 ([PDF](https://vipinkizheppatt.github.io/publications/arc2012-vipin.pdf)) | ✅ وب | Virtex-5: floorplanner ستونی؛ frame هدررفته ۳۸ تا ۵۱٪ کمتر → زمان بازپیکربندی ۷ تا ۹.۵٪ کمتر |
| P35 | C. Huriaux, A. Courtay, O. Sentieys, *Design Flow and Run-Time Management for Compressed FPGA Configurations*, DATE 2015 ([PDF](https://past.date-conference.com/proceedings-archive/2015/pdf/1007.pdf)) | ✅ وب | قالب مجازی (VBS) روی VTR: ۴۱٪ اندازه‌ی خام (۲.۴×)، با خوشه‌بندی تا ۹ تا ۱۵٪ |
| P36 | C. Fritzsch, J. Hoffmann, M. Bogdan, *Reduction of Bitstream Size for Low-Cost iCE40 FPGAs*, FPL 2022 ([preprint](https://easychair.org/publications/preprint/TPpq)) | ✅ وب | فشرده‌سازی در سطح بیت‌استریم iCE40 HX8K: تا ۷۹٪ کاهش اندازه و زمان |
| P37 | P. N. Matte, D. D. Shah, *Impact of Xilinx ISE MAP and Generate Programming Settings on FPGA Bitstream Size*, JoEDT 9(1), 2018 ([چکیده](https://engineeringjournals.stmjournals.in/index.php/JoEDT/article/view/485)) | 🟡 چکیده | ISE 14.7: تنظیمات MAP + compression → ۴۷.۹۱٪ کاهش؛ جزئیات هر گزینه در چکیده نیست |
| P38 | M. Nguyen, N. Serafin, J. C. Hoe, *Partial Reconfiguration for Design Optimization*, FPL 2020 ([arXiv 2008.00062](https://arxiv.org/pdf/2008.00062)) | ✅ وب | ZU3EG: partial ۵.۵ MB → ۱۲ ms، ۲.۸ MB → ۶ ms (حدود ۴۵۵ MB/s PCAP)؛ زمان PR ∝ اندازه‌ی ناحیه |
| P39 | X. Qin, C. Murthy, P. Mishra, *Decoding-Aware Compression of FPGA Bitstreams* (= P6) | ✅ | BMC+RLE حدود ۱۵٪ بهتر از LZSS؛ decoder ۲۰۰ MHz؛ زمان کانفیگ ۱۵ تا ۲۰٪ کمتر از Koch |
| I11 | Intel 683834 – *Data Compression Comparison* ([وب](https://intel.com/content/www/us/en/docs/programmable/683834/24-1/data-compression-comparison.html)) | 🟡 | compression استاندارد ۳۰ تا ۴۵٪، enhanced ۵۵ تا ۷۵٪ کاهش اندازه‌ی .rbf؛ وابسته به طراحی |
| P40 | W. Chen, B. Zhou, C. Peng, *A New Routing Approach to Minimizing FPGA Reconfiguration Data*, ERSA 2007, pp. 147–151 | ❌ (ارجاع در P33) | همتای مسیریابی P33: استفاده‌ی دوباره از منابع مسیریابی طراحی قبلی |
| P41 | U. Malik, O. Diessel, *On the Placement and Granularity of FPGA Configurations*, FPT 2004, pp. 161–168 | ❌ (ارجاع در P33) | XCV1000: با جایابی ثابت فقط ۱٪ frameهای مشترک بین مدارهای متوالی؛ frame ۱۶ بایتی → ۴۱٪ کاهش کل |
| P42 | K. P. Raghuraman, H. Wang, S. Tragoudas, *A Novel Approach to Minimizing Reconfiguration Cost for LUT-Based FPGAs*, VLSI Design 2005, pp. 673–676 (و ISQED 2006 *…at Logic Level*) | ❌ (ارجاع در P33) | ترتیب ورودی LUT برای جمع کردن بیت‌های تغییرکننده در frameهای مشترک؛ طبق P33 روی Virtex عملاً بی‌اثر |
| P43 | M. Rullmann, R. Merker, *A Reconfiguration Aware Circuit Mapper for FPGAs*, IPDPS (RAW) 2007 | ❌ (ارجاع در P33) | نگاشت netlist با بیشینه کردن LB و اتصال‌های مشترک بین وظایف متوالی |
| P44 | L. Singhal, E. Bozorgzadeh, *Multi-layer Floorplanning on a Sequence of Reconfigurable Designs*, FPL 2006 | ❌ (ارجاع در P33) | floorplan مشترک برای دنباله‌ای از طراحی‌ها با استفاده‌ی دوباره از اجزا |
| W1 | Plunify, *53 % improvement in WNS from placement seeds in Vivado* (2018) ([وب](https://support.plunify.com/en/2018/10/03/how-to-get-53-improvement-in-wns-from-running-placement-seeds-in-vivado/)) | 🟡 غیرعلمی | جابه‌جایی تصادفی رجیسترهای غیربحرانی → WNS در ۲۰ تا ۳۰ اجرا بین −۰.۶۹ و −۰.۱۹ ns؛ شاهد نویز جایابی Vivado |
| A23 | **UG904** – Incremental Implementation (`read_checkpoint -incremental`) و UG949 *Reduce QoR Variability* | 🟡 وب | پایه‌ی S25 |

**P33 خوانده شد (۲۰۲۶-۱۱-۰۲).** گروه Fudan است، نه UCF. هدفش کمینه کردن *تفاوت* بین دو مدار متوالی (difference-based PR) است، نه اندازه‌ی full bitstream یا اندازه‌ی فشرده. نزدیک‌ترین آزمایش ما به آن S25 است. مقایسه در `analysis.md` بخش ۱۸.۱ آمده است.

---

## ۹. دور پنجم: مرور کامل ادبیات (۲۰۲۶-۱۲-۱۲)

- **روش:** گلوله‌برفی روی گراف ارجاع (Semantic Scholar + OpenAlex) از ۶۶ بذر، به‌علاوه‌ی ۴۶ جست‌وجوی کلیدواژه‌ای.
- **حجم:** ۴٬۳۲۹ رکورد یکتا؛ ۱٬۱۳۵ مرتبط در [`literature_analysis/review/corpus.csv`](../literature_analysis/review/corpus.csv).
- **نتیجه:** نقشه‌ی کامل، کار پیشین نزدیک برای هر ایده، و ایده‌های تازه در [`literature_review.md`](literature_review.md).
- **وضعیت دسترسی:** 🟡 یعنی فقط چکیده یا متن آزاد خوانده شد. هیچ‌کدام از این‌ها PDF کامل محلی ندارند.

| شناسه | منبع | دسترسی | چرا مهم است |
|---|---|---|---|
| P45 | P. Stepien, M. Vasilko, *On Feasibility of FPGA Bitstream Compression During Placement and Routing*, FPL 2006, DOI 10.1109/fpl.2006.311306 | 🟡 | **نزدیک‌ترین کار به cafe:** P&R برای کم کردن پخش داده‌ی پیکربندی؛ تا ۵ برابر بدون خراب شدن timing |
| P46 | A. Montone, F. Redaelli, M. D. Santambrogio, S. O. Memik, *A Reconfiguration-Aware Floorplacer for FPGAs*, ReConFig 2008, DOI 10.1109/reconfig.2008.36 | 🟡 | floorplan با دانه‌بندی پیکربندی |
| P47 | L. Bozzoli, L. Sterpone, *An Optimized Frame-Driven Routing Algorithm for Reconfigurable SRAM-Based FPGAs*, IEEE Access 2020, DOI 10.1109/access.2020.2978632 | 🟡 | routing با frame کمتر؛ زمان بازپیکربندی تا ۴۰٪ کمتر |
| P48 | A. Kulkarni, T. Davidson, K. Heyse, D. Stroobandt, *Improving reconfiguration speed for dynamic circuit specialization using placement constraints*, ReConFig 2014, DOI 10.1109/reconfig.2014.7032534 | 🟡 | قید مکان: بازپیکربندی ۱۴ برابر سریع‌تر (دانشگاه گنت) |
| P49 | *Configuration Sharing Optimized Placement and Routing*, ReConFig 2010, DOI 10.1109/ReConFig.2010.58 | ❌ عنوان | P&R برای بیت‌های مشترک |
| P50 | B. Al Farisi, K. Heyse, K. Bruneel, J. M. P. Cardoso, D. Stroobandt, *Enabling FPGA routing configuration sharing in DPR*, DAES 2014, DOI 10.1007/s10617-014-9143-8 | ❌ عنوان | اشتراک routing بین حالت‌ها |
| P51 | U. Malik, O. Diessel, *The Entropy of FPGA Reconfiguration*, FPL 2006, DOI 10.1109/fpl.2006.311223 | 🟡 | کران نظری فشرده‌سازی |
| P52 | U. Malik, *Configuration encoding techniques for fast FPGA reconfiguration*, PhD UNSW 2006, DOI 10.26190/unsworks/16104 | 🟡 | کدگذاری نسبت به «پیکربندی تهی»؛ فاصله‌ی ۵٪ تا حد نظری |
| P53 | S. A. Razavi, M. Saheb Zamani, *Improving bitstream compression by modifying FPGA architecture*, FPGA 2013, DOI 10.1145/2435264.2435294 | 🟡 | ترتیب ورودی mux؛ فشرده‌سازی ۴۶٪ بهتر |
| P54 | A. Abdelhadi, G. Lemieux, *Configuration Bitstream Reduction for SRAM-based FPGAs by Enumerating LUT Input Permutations*, ReConFig 2011, DOI 10.1109/reconfig.2011.20 | 🟡 | ۱۴٪ بیت کمتر برای LUT6 (ایده‌ی ۲۴) |
| P55 | F. Hussain و همکاران، *Exploring FPGA Logic Block Architecture for Reduced Configuration Memory*, AECE 2022, DOI 10.4316/aece.2022.03002 | 🟡 | اشتراک جدول LUT با NPN؛ ۳۰٪ کمتر |
| P56 | S. Ma, P. Ampadu, *Self-decompressing FPGA Bitstreams*, MWSCAS 2019, DOI 10.1109/mwscas.2019.8885346 | 🟡 | decompressor داخل خود FPGA |
| P57 | Y. Guo و همکاران، *An Improved LZO Compression Algorithm for FPGA Configuration Bitstream Files*, CMC 2025, DOI 10.32604/cmc.2025.058688 | 🟡 | فشرده‌سازی در کاربرد فضایی |
| P58 | J. Meyer, J. Noguera, M. Hübner و همکاران، *Embedded Systems Start-Up under Timing Constraints on Modern FPGAs*, FPL 2011, DOI 10.1109/fpl.2011.28 | 🟡 | boot دومرحله‌ای (ایده‌ی ۲۱) |
| P59 | M. Hübner, J. Meyer و همکاران، *Fast Sequential FPGA Startup Based on Partial and Dynamic Reconfiguration*, ISVLSI 2010, DOI 10.1109/isvlsi.2010.19 | 🟡 | راه‌اندازی ترتیبی |
| P60 | P. Ostler, M. Wirthlin, *Reducing Rad-Hard Memories for FPGA Configuration Storage on Space-bound Payloads*, USU 2011 | 🟡 | bootstrap فشرده کمتر از ۲٪ بزرگ‌ترین FPGA |
| P61 | C. Sozio, G. Skipper, D. Hansen, A. Lukefahr و همکاران، *MicroBitstreams: Reducing Configuration Time of Encrypted Bitstreams*, PAINE 2023, DOI 10.1109/paine58317.2023.10317966 | 🟡 | ۸۸٫۷٪ زمان کمتر از encrypted |
| P62 | I. Kennedy, *Fast reconfiguration through difference compression*, FCCM 2003, DOI 10.1109/FPGA.2003.1227263 | 🟡 | تفاوت + فشرده‌سازی |
| P63 | S. Gören و همکاران، *Enabling difference-based dynamic partial self reconfiguration for large differences*, IDT 2013, DOI 10.1109/idt.2013.6727108 | 🟡 | flow تفاضلی |
| P64 | J. Vliegen, N. Mentens, I. Verbauwhede, *A single-chip solution for the secure remote configuration of FPGAs using bitstream compression*, ReConFig 2013, DOI 10.1109/reconfig.2013.6732330 | 🟡 | به‌روزرسانی امن فشرده |
| P65 | S. Mehra, T. Stefanov, N. Mentens, *FPGA-Diff: Differential Bitstream Mechanisms for Efficient Secure Remote Updates of FPGAs*, DSD 2026, DOI 10.23919/dsdcps00089.2026.00046 ([PDF](https://liacs.leidenuniv.nl/~stefanovtp/pdf/DSD_26_Sumiran.pdf)) | 🟡 | تفاوت full bitstream؛ تا ۹۷٪ زمان کمتر (ایده‌ی ۲۲) |
| P66 | Y. Xiao, A. Hota, D. Park, A. DeHon, *HiPR*, FPL 2022, DOI 10.1109/fpl57034.2022.00022؛ *ExHiPR*, TRETS 2024, DOI 10.1145/3617837 | 🟡 | کامپایل incremental با PR |
| P67 | L. Guo, P. Maidee, Y. Zhou, C. Lavin و همکاران، *RapidStream 2.0*, TRETS 2023, DOI 10.1145/3593025 | 🟡 | پیاده‌سازی موازی با PR |
| P68 | M. Rabozzi و همکاران، MILP floorplanning، FCCM 2014، DOI 10.1109/fccm.2014.61؛ relocation-aware، IPDPSW 2015، DOI 10.1109/ipdpsw.2015.52 | 🟡 | floorplan PR |
| P69 | A. Morales-Villanueva, A. Gordon-Ross, *Partial Region and Bitstream Cost Models*, IPDPSW 2015, DOI 10.1109/ipdpsw.2015.148 | 🟡 | مدل هزینه‌ی ناحیه |
| P70 | PRFloor (FPGA 2016، DOI 10.1145/2847263.2847270)؛ FLORA (TECS 2019، DOI 10.1145/3358202)؛ DUPRFloor (TCAD 2020، DOI 10.1109/tcad.2020.3022345) | ❌ عنوان | floorplannerهای PR |
| P71 | M. Nguyen, J. C. Hoe, *Amorphous Dynamic Partial Reconfiguration with Flexible Boundaries*, arXiv 1710.08270 (2017) | 🟡 | ناحیه‌ی غیرمستطیلی (ایده‌ی ۲) |
| P72 | K. Manev, J. Powell, K. Matas, D. Koch, *byteman*, FPT 2022, DOI 10.1109/icfpt56656.2022.9974549؛ BitMan، DATE 2017 | 🟡 | relocation روی 7-series و US+ (ایده‌ی ۲۷) |
| P73 | Bozzoli و Sterpone، *COMET* (2018)؛ De Sio و همکاران، *PyXEL*، SMACD 2023، DOI 10.1109/smacd58065.2023.10192116؛ Cao و همکاران، Integration 2026، DOI 10.1016/j.vlsi.2026.102916 | 🟡 | ابزارهای تحلیل حافظه‌ی پیکربندی |
| P74 | J. A. Clemente و همکاران، *Configuration Mapping Algorithms to Reduce Energy and Time Reconfiguration Overheads*, TVLSI 2013, DOI 10.1109/tvlsi.2013.2271917 | 🟡 | انرژی و زمان |
| P75 | A. Nafkha, Y. Louët, *Accurate measurement of power consumption overhead during FPGA DPR*, ISWCS 2016, DOI 10.1109/iswcs.2016.7600972 | 🟡 | روش اندازه‌گیری روی برد (S09) |
| P76 | B. Schmidt, D. Ziener, J. Teich و همکاران، *Optimizing Scrubbing by Netlist Analysis … and Floorplanning*, Integration 2017, DOI 10.1016/j.vlsi.2017.06.012 | ✅ arXiv 1707.08134 | floorplan برای MTTR (ایده‌ی ۲۳) |
| P77 | M. Mousavi و همکاران، *MTTR reduction of FPGA scrubbing*, MICPRO 2023, DOI 10.1016/j.micpro.2023.104841 | 🟡 | MTTR به‌طور میانگین ۲۵٪ کمتر |
| P78 | C. Fibich, M. Horauer, R. Obermaisser, *Automated Bitstream-Level Cost-Reliability DSE*, TCAD 2025, DOI 10.1109/tcad.2025.3573225 | 🟡 | Pareto قابلیت اطمینان روی 7-series |
| P79 | Al-Hyari و همکاران، FPL 2019، DOI 10.1109/fpl.2019.00060؛ Szentimrey و همکاران، TODAES 2020، DOI 10.1145/3373269؛ Pui و همکاران، ICCAD 2017، DOI 10.1109/iccad.2017.8203880؛ Yang و همکاران، TODAES 2025، DOI 10.1145/3773770 | 🟡 | ML برای routability و congestion |
| P80 | M. Elgammal, K. Murray, V. Betz, *RLPlace*, TCAD 2021, DOI 10.1109/tcad.2021.3109863؛ A. Mirhoseini و همکاران، *Chip placement with deep RL*، arXiv 2004.10746 | 🟡 | RL برای placement |
| P81 | N. Kapre و همکاران، *InTime*، FPGA 2015، DOI 10.1145/2684746.2689081؛ *Driving Timing Convergence … ML and Cloud*، FCCM 2015، DOI 10.1109/fccm.2015.36 | 🟡 | تنظیم ابزار با ML |
| P82 | G. Liu و همکاران، *DATuner*، FPGA 2018، DOI 10.1145/3174243.3174978؛ Paletti و همکاران، *Dovado*، 2021، DOI 10.1109/ipdpsw52791.2021.00027؛ AutoDSE، TODAES 2022، DOI 10.1145/3494534 | 🟡 | autotuning و bandit |
| P83 | L. Li و همکاران، *Hyperband* (arXiv 1603.06560)؛ S. Falkner و همکاران، *BOHB*، ICML 2018 (arXiv 1807.01774)؛ S. Belakaria و همکاران، *MESMO*، NeurIPS 2019 | 🟡 | جست‌وجوی چندسطحی و چندهدفه (ایده‌های ۱۴، ۱۹ و ۲۶) |
| P84 | H. Wu و همکاران، *ChatEDA*، TCAD 2024، DOI 10.1109/tcad.2024.3383347؛ J. Pan و همکاران، *LLMs for EDA survey*، TODAES 2025، DOI 10.1145/3715324 | 🟡 | LLM برای EDA |
| P85 | H. Lin و همکاران، *PACT*، arXiv 2608.23602 (2026)؛ S. Gu و همکاران، *LATCH*، arXiv 2610.16625 (2026) | 🟡 | عامل LLM روی DCP خود Vivado (ایده‌ی ۲۸) |
| P86 | M. Trofin و همکاران، *MLGO*، arXiv 2101.04808 (2021) | 🟡 | ML برای اندازه‌ی کد در LLVM؛ تا ۷٪ |
| P87 | L. Guo و همکاران، *AutoBridge*، FPGA 2021، DOI 10.1145/3431920.3439289 | 🟡 | floorplan درشت‌دانه در HLS (ایده‌ی ۳۰) |
| P88 | A. Arora و همکاران، *Koios*، FPL 2021، DOI 10.1109/fpl53798.2021.00068؛ *VTR 9*، TRETS 2025، DOI 10.1145/3734798 | 🟡 | بنچمارک باز (ایده‌ی ۱۷) |
| P89 | K. Arakadakis و همکاران، *Firmware Over-the-air Programming Techniques for IoT Networks – A Survey*، ACM CSUR 2021، DOI 10.1145/3472292 | 🟡 | delta + فشرده‌سازی در نرم‌افزار |
| P90 | *Cycle-accurate configuration layer model for Xilinx Virtex FPGAs*، RADECS 2011، DOI 10.1109/radecs.2011.6131394 | 🟡 | شبیه‌سازی منطقی لایه‌ی کانفیگ؛ بدون توان |
| P91 | X. Tang و همکاران، *FPGA-SPICE*، TVLSI 2018، DOI 10.1109/tvlsi.2018.2883923 | 🟡 | SPICE برای معماری آکادمیک؛ نه دای AMD |
| P92 | *Time models of dynamic and static reconfiguration in FPGAs*، ELEKTRO 2014، DOI 10.1109/elektro.2014.6848936 | 🟡 | مدل زمان از پارامتر دیوایس و طول فایل |
| P93 | *Dynamic Partial Reconfiguration Profitability for Real-Time Systems*، IEEE LES 2020، DOI 10.1109/les.2020.3004302 | 🟡 | کران بدترین‌حالت زمان DPR |
| P94 | *Energy Efficiency Evaluation of DPR in FPGAs*، Energies 2018، DOI 10.3390/en11040739 | 🟡 | انرژی DPR روی ZedBoard (اندازه‌گیری) |
| A25 | AMD UG900، *SelectMAP Simulation* (`SIM_CONFIGE2/E3`) ([وب](https://docs.amd.com/r/2025.2-English/ug900-vivado-logic-simulation/SelectMAP-Simulation)) | ✅ وب | مدل رسمی موتور کانفیگ؛ CRC، IDCODE، DONE؛ بدون توان و بدون ذخیره‌ی داده |
| A24 | AMD UG909، *Tandem Configuration and PCIe* ([وب](https://docs.amd.com/r/en-US/ug909-vivado-partial-reconfiguration/Tandem-Configuration-and-PCIe)) | 🟡 وب | مرحله‌ی اول زیر ۱۲۰ ms (ایده‌ی ۲۱) |
| D9 | Project X-Ray database ([prjxray-db](https://github.com/f4pga/prjxray-db)) | ✅ کد | ۴٬۹۷۴ از ۵٬۴۰۸ آدرس frame سری xc7a50t (۹۲٪) را دارد |
