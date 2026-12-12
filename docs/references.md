# References

All sources examined in this study, with a link, local file name, access status and the data extracted from each.

**The PDF files are not in the repository.** The AMD, Intel and Lattice documents and the IEEE and ACM papers are copyrighted. Several IEEE copies were downloaded from IEEE Xplore under a university license (University of Gent), and redistributing them is not allowed. The "Local file" column is the name of the PDF in the author's local archive (outside the repository).

Status legend:
- ✅ full text read and the data checked against the PDF
- 🟡 online only, abstract or part of the text
- ❌ access not possible

---

## 1. Official AMD/Xilinx documents

| # | Document | Local file | Status | What was extracted |
|---|---|---|---|---|
| A1 | **UG570** – UltraScale Architecture Configuration User Guide, v1.20.1 (2025-03-04) | `ug570-ultrascale-configuration.pdf` | ✅ | Table 1: 43 devices, all 6 columns match the repository data. "A complete bitstream for each device has a fixed length… independent of the logic used." The `calc_config_time` command. |
| A3 | **UG470** – 7 Series FPGAs Configuration User Guide, **v1.17** (2023-12-05) | `ug470_7Series_Config.pdf` | ✅ | Table 1-1: 32 devices, all match the repository data. "A complete bitstream for each FPGA part type has a fixed length." |
| A6 | **DS180** – 7 Series FPGAs Data Sheet: Overview (v2.6.1, 2020-09-08) | `ds180_7Series_Overview.pdf` | ✅ | Logic cells, slices, DSP, BRAM for 21 Spartan/Artix/Kintex-7 parts; all match |
| A7 | **XAPP586** – Using SPI Flash with 7 Series FPGAs | `xapp586-spi-flash.pdf` | ✅ | Definition of `BITSTREAM.GENERAL.COMPRESS` (multiple frame write) |
| A8 | **UG908** – Vivado Programming and Debugging, v2026.1 | `ug908-vivado-programming-debugging-en-us-2026.1.pdf` | ✅ | `COMPRESS`: default False for 7-series and UltraScale; "Using Compress does not guarantee that the size of the bitstream shrinks." Options `-bin_file` and `-raw_bitfile`. |
| A9 | **UG909** – Dynamic Function eXchange, v2026.1 (2026-07-01) | `ug909-vivado-partial-reconfiguration-en-us-2026.1.pdf` | ✅ | Tables 25 to 27 (maximum port bandwidth); compression is the default on Versal and limits the bandwidth to 2.56 or 3.2 GB/s; compression and per-frame CRC cannot be used together for a partial |
| A10 | **PG213** – UltraScale+ PCIe, *Using Bitstream Compression* and *Example Bitstream Size and Configuration Times* | — | 🟡 (web) | The amount of compression varies from design to design; Table 1: AU25P 117.7, KU15P 277.3, VU9P 611.6 Mb; Tandem Stage 1 about 14 to 18 Mb; time = bits ÷ (16 × 50 MHz), without TPOR |
| A11 | **WP152** – Xilinx FPGA Configuration Data Compression and Decompression (2001) | — | 🟡 | Has no compression-ratio number |
| A12 | **UG585** – Zynq-7000 TRM, v1.7 | `ug585-Zynq-7000-TRM.pdf` | ✅ | Table 21-2: 7z010 16,669,920; 7z020 32,364,512; 7z030 47,839,328; 7z045 106,571,232; 7z100 139,330,784 bits (match u-boot) |
| A14 | **UG071** – Virtex-4 FPGA Configuration User Guide, v1.12 (2017) | `ug071.pdf` | ✅ | Table 7-1: frames, 41 words, 1312-word overhead for 17 devices. The Device Frames column is inconsistent for LX160/LX200 (document error). |
| A15 | **UG191** – Virtex-5 FPGA Configuration User Guide | `ug191.pdf` | ✅ | 41 words per frame; the frame count of XC5VLX30 confirmed |
| A16 | **UG380** – Spartan-6 FPGA Configuration User Guide, v2.11 (2019) | `ug380.pdf` | ✅ | Table 5-5 (bitstream length of 13 parts) and 5-22 (frames); BRAM 16 to 22%; `INIT_SKIP`; LX4 and LX9 share a die (2028 core frames) |
| A13 | AMD Adaptive Support – *Bitstream Length Query* | — | 🟡 | Search snippet: 7A15T/35T/50T share a die |

Links: [UG570](https://docs.amd.com/r/en-US/ug570-ultrascale-configuration/Device-Resources-and-Configuration-Bitstream-Lengths) · [UG470](https://docs.amd.com/v/u/en-US/ug470_7Series_Config) · [DS180](https://www.physics.umd.edu/hep/drew/495/7%20Series%20FPGA%20Overview.pdf) · [XAPP586](https://docs.amd.com/r/en-US/xapp586-spi-flash/SPI-Flash-configuration-Options?contentId=~hqPc_Gs7ZaZbtyDnPbn4g) · [UG908](https://docs.amd.com/r/en-US/ug908-vivado-programming-debugging/Changing-the-Bitstream-File-Format-Settings) · [PG213](https://docs.amd.com/r/en-US/pg213-pcie4-ultrascale-plus/Using-Bitstream-Compression) · [WP152](https://docs.amd.com/v/u/en-US/wp152) · [u-boot zynqpl.h](https://nv-tegra.nvidia.com/r/plugins/gitiles/3rdparty/u-boot/+/bd8f138f5a1ed9bcd1339b0fb1daa2d024b472d1/include/zynqpl.h) · [AMD forum](https://adaptivesupport.amd.com/s/question/0D52E00006hpbGVSAY/bitstream-length-query?language=en_US)

## 2. Official Intel/Altera documents

| # | Document | Local file | Status | What was extracted |
|---|---|---|---|---|
| I1 | **Cyclone V Device Datasheet** 683801 (CV-51002), 2023.05.23 | `cv_51002-1299765.pdf` | ✅ | Table 65: 23 rows, all match; Table 66: minimum configuration time (= bits ÷ width × clock) |
| I2 | **Cyclone V Device Handbook Vol. 1** 683375 | `683375_666995.pdf` | ✅ | Compression reduces the size by 30 to 55% (preliminary data, depending on the design); AS time formula |
| I3 | **Cyclone 10 GX Device Datasheet** 683828, 2022.02.14 | `c10gx-51002-683828-667057.pdf` | ✅ | Table 54: GX085, GX105, GX150 and GX220 **all 91,729,632 bits**; the sizes are estimates and may change between Quartus versions |
| I4 | **Agilex 7 F/I-Series Device Data Sheet** 683301, 2023.04.19 | `agfa027r24c2e3v.pdf` (image text; read with OCR) | ✅ | Table 101: 15 devices, all match. The sizes are "worst-case" and the real size is usually much smaller. |
| I5 | **Agilex 7 Configuration User Guide** 683673, 2025.12.23 (Quartus 25.1) | `683673_849880.pdf` | ✅ | Table 15: configuration time for several RBF sizes on each device. Compression is always on and cannot be turned off. Decompression bottleneck. |
| I6 | **AN 886** – Agilex 7 Device Design Guidelines | — | 🟡 | Compression is always on |
| I7 | **Stratix 10 Device Design Guidelines** 683738 | — | 🟡 | Compression is always on |
| I8 | Intel Community – *EPCS Memory size calculation* | — | 🟡 (unofficial) | About 9.5 megabits uncompressed against 3.5 megabits compressed |

Links: [683801](https://intel.com/content/www/us/en/docs/programmable/683801/current/configuration-files.html) · [683375](https://intel.com/content/www/us/en/docs/programmable/683375/current/estimating-the-active-serial-configuration.html) · [683828](https://intel.com/content/www/us/en/docs/programmable/683828/current/configuration-files.html) · [683301](https://www.intel.com/content/www/us/en/docs/programmable/683301/current/configuration-bit-stream-sizes.html) · [683673](https://intel.com/content/www/us/en/docs/programmable/683673/24-3/configuration-time-estimation-fm.html) · [AN 886](https://www.intel.com/content/www/us/en/docs/programmable/683634/current/configuration-features.html) · [683738](https://www.intel.com/content/www/us/en/docs/programmable/683738/current/configuration-features.html) · [community](https://community.intel.com/t5/Programmable-Devices/EPCS-Memory-size-calculation/m-p/216977)

## 3. Lattice

| # | Document | Local file | Status | What was extracted |
|---|---|---|---|---|
| L1 | **Project Trellis** – ECP5 Bitstream Format (open source) | — | 🟡 (online) | Number of frames and bits per frame |
| L2 | **ECP5 and ECP5-5G sysCONFIG User Guide** FPGA-TN-02039-2.3 | `FPGA-TN-02039-2-3-ECP5-and-ECP5-5G-sysCONFIG.pdf` | ✅ | Table 4.1: size without EBR and with maximum EBR. The size is "variable". `COMPRESS_CONFIG` default ON. EBR data are not compressed. |
| L3 | **ECP5 Automotive Family Data Sheet** FPGA-DS-02014-1.7 (Dec 2022) | `FPGA-DS-02014-1-7-ECP5-Automotive-Family.pdf` | ✅ | Table 1.1: LUTs for 12/25/45 |
| L4 | **ECP5 and ECP5-5G Family Data Sheet** FPGA-DS-02012-2.4 | `FPGA_DS_02012_2_4_ECP5_ECP5G_Family_Data_Sheet-1022822.pdf` | ✅ | Table 1.1: LFE5-85 has 84K LUTs and 208 EBR blocks |

Link: [Project Trellis](https://prjtrellis.readthedocs.io/en/latest/architecture/bitstream_format.html)

## 4. Scientific papers

| # | Paper | Local file | Status | What was extracted |
|---|---|---|---|---|
| P1 | K. Papadimitriou, A. Dollas, S. Hauck, *Performance of Partial Reconfiguration in FPGA Systems: A Survey and a Cost Model*, ACM TRETS 4(4), 2011. DOI: 10.1145/2068716.2068722 | `2009trets-SurveyModelPR.pdf` | ✅ | Cost model of the reconfiguration time; real against theoretical throughput; model error 25 to 63% |
| P2 | J. Yan, J. Yuan, P. Leong, W. Luk, L. Wang, *Lossless Compression Decoders for Bitstreams and Software Binaries Based on HLS*, IEEE TVLSI 25(10), 2017. DOI: 10.1109/TVLSI.2017.2713527 | `tvlsi17jy.pdf` | ✅ | 28 full bitstreams: 23.8 to 58.7% saving; partial: Xilinx's own compression 30.17% |
| P3 | J. Meyer, J. Noguera, M. Hübner et al., *Fast Start-up for Spartan-6 FPGAs using Dynamic Partial Reconfiguration*, DATE 2011 | `12.2_1.pdf` | ✅ | 1450 → 920 KB; complete table of configuration time (SPI x1/x2/x4) |
| P4 | K. Vipin, S. A. Fahmy, *FPGA Dynamic and Partial Reconfiguration: A Survey…*, ACM CSUR 51(4), 2018. DOI: 10.1145/3193827 | `WRAP-FPGA-dynamic-partial-reconfiguration-methods-Fahmy-2018.pdf` | ✅ | Frame structure of the generations; throughput table of controllers |
| P5 | J. Olivito, F. Serrano, J. A. Clemente, H. Mecha, J. Resano, *Analysis of the reconfiguration latency and energy overheads for a Xilinx Virtex-5 FPGA*, IET CDT | `texto_completo.pdf` | ✅ | 2.5 to 2900 ms/MB depending on the architecture |
| P6 | X. Qin, C. Murthy, P. Mishra, *Decoding-Aware Compression of FPGA Bitstreams*, IEEE TVLSI 19(3), 2011 | `tvlsi09fpga.pdf` | ✅ | Relative comparison of methods; dependence on utilization not examined |
| P7 | J. H. Pan, T. Mitra, W.-F. Wong, *Configuration Bitstream Compression for Dynamically Reconfigurable FPGAs*, ICCAD 2004 | `iccad04.pdf` | 🟡 | Ratios only in a chart; benchmark utilization 56 to 96% |
| P8 | Z. Li, S. Hauck, *Configuration Compression for Virtex FPGAs*, FCCM 2001 | `VirtexCompressJ.pdf` | ✅ | Factor of about 4 (simulation) |
| P9 | S. Hauck, W. D. Wilson, *Runlength Compression Techniques for FPGA Configurations*, FCCM 1999 | — | 🟡 | Abstract: factor 3.6 |
| P10 | Z. Li, S. Hauck, *Don't Care Discovery for FPGA Configuration Compression*, FPGA 1999 | — | 🟡 | Abstract: factor 7 (XC6200) |
| P11 | **B. Sellers, J. Heiner, M. Wirthlin, J. Kalb**, *Bitstream Compression through Frame Removal and Partial Reconfiguration*, FPL 2009, pp. 476–480. DOI: 10.1109/FPL.2009.5272502 | `Bitstream_compression_through_frame_removal_and_partial_reconfiguration.pdf` | ✅ | **Table 1: one design on 7 Virtex-4 devices.** A design with 2.4% of the slices still needs 10 to 21% of the bitstream. |
| P12 | **D. Koch, C. Beckhoff, J. Teich**, *Hardware Decompression Techniques for FPGA-based Embedded Systems*, ACM TRETS 2(2), 2009. DOI: 10.1145/1534916.1534919 | `1534916.1534919.pdf` | ✅ | Fig. 10: on bitstreams with ≥90% LUT, gzip about 30–45% (approximate, from the chart) |
| P13 | **D. Koch, C. Beckhoff, J. Teich**, *Bitstream Decompression for High Speed FPGA Configuration from Slow Memories*, ICFPT 2007. DOI: 10.1109/FPT.2007.4439245 | `Bitstream_Decompression_for_High_Speed_FPGA_Configuration_from_Slow_Memories.pdf` | ✅ | Table I (benchmarks and utilization); preloaded RAM about 14%; with fast memory, compression gives no time gain |
| P14 | **R. Stefan, S. D. Cotofana**, *Bitstream Compression Techniques for Virtex 4 FPGAs*, FPL 2008, pp. 323–328 | `Bitstream_compression_techniques_for_Virtex_4_FPGAs.pdf` | ✅ | Table 2: 8 designs on XC4VLX25, from 12.1 to 50.5% (empty frames removed) |
| P15 | **F. Duhem, F. Müller, P. Lorenzini**, *Reconfiguration Time Overhead on FPGAs: Reduction and Cost Model*, IET CDT 6(2), 2012 | `Reconfiguration_time_overhead_.pdf` | ✅ | Obtained in a later round; Tables 2 and 3 in `data/` (details in the P15 row below) |
| P16 | **C. Claus, B. Zhang, W. Stechele, L. Braun, M. Hübner, J. Becker**, *A Multi-Platform Controller Allowing for Maximum Dynamic Partial Reconfiguration Throughput*, FPL 2008 | `A_multi-platform_controller_allowing_for_maximum_Dynamic_Partial_Reconfiguration_throughput.pdf` | ✅ | PLB ICAP: 89.9 and 295.4 MB/s; OPB HWICAP: 4.8 to 5.1 MB/s |
| P17 | **S. Liu, R. N. Pittman, A. Forin**, *Minimizing Partial Reconfiguration Overhead with Fully Streaming DMA Engines and Intelligent ICAP Controller*, Microsoft Research **MSR-TR-2009-150** (Sept. 2009) | `Minimizing20Partial20…ICAP20Controller.pdf` (the file's metadata title is wrong, but the content is correct) | ✅ | Table 1: two full designs of the same size with factors 1.68 and 3.93; throughput about 399 MB/s |
| P18 | **M. Martina, G. Masera, A. Molino, F. Vacca, L. Sterpone, M. Violante**, *A New Approach to Compress the Configuration Information of Programmable Devices*, DATE 2006 (Designers' Forum) | `A_new_approach_to_compress_the_configuration_information_of_programmable_devices.pdf` | ✅ | **Tables 1 and 2: six designs on XCV300, all 219,052 bytes; Xilinx tool 57.9 to 99.97%** |
| P19 | **Y. Gao, H. Ye, J. Wang, J. Lai**, *FPGA Bitstream Compression and Decompression Based on LZ77 Algorithm and BMC Technique*, ASICON 2015 | `FPGA_bitstream_compression_and_decompression_based_on_LZ77_algorithm_and_BMC_technique.pdf` | ✅ | Mean LZ77+BMC 28.3%, LZSS 37.6%, fdic 41.2% |
| P20 | **A. Dandalis, V. K. Prasanna**, *Configuration Compression for FPGA-based Embedded Systems*, FPGA 2001, pp. 173–182 | `p173_dandalis.pdf` | ✅ | Table 1: the same size for different designs on one device; saving 11 to 41% |
| P21 | **M. Hübner, M. Ullmann, F. Weissel, J. Becker**, *Real-time Configuration Code Decompression for Dynamic FPGA Self-Reconfiguration*, IPDPS 2004 | `Real-time_configuration_code_decompression_for_dynamic_FPGA_self-reconfiguration.pdf` | ✅ | XCV2000E: LZSS 25.5% on average (8.9 to 81.4%) |
| P22 | **C. Beckhoff, D. Koch, J. Torresen**, *Portable Module Relocation and Bitstream Compression for Xilinx FPGAs*, FPL 2014 | `Portable_module_relocation_and_bitstream_compression_for_Xilinx_FPGAs.pdf` | ✅ | 73 to 97 MB/s; the compression ratio correlates with logic and routing utilization |

Open links: [P1](https://users.isc.tuc.gr/~kpapadimitriou/publications/2009trets-SurveyModelPR.pdf) · [P2](https://www.doc.ic.ac.uk/~wl/papers/17/tvlsi17jy.pdf) · [P3](https://past.date-conference.com/proceedings-archive/2011/DATE11/PDFFILES/12.2_1.PDF) · [P4](https://wrap.warwick.ac.uk/id/eprint/100301/7/WRAP-FPGA-dynamic-partial-reconfiguration-methods-Fahmy-2018.pdf) · [P5](https://zaguan.unizar.es/record/69465/files/texto_completo.pdf) · [P6](https://www.cise.ufl.edu/research/cad/Publications/tvlsi09fpga.pdf) · [P7](https://www.comp.nus.edu.sg/~tulika/iccad04.pdf) · [P8](https://people.ece.uw.edu/hauck/publications/VirtexCompressJ.pdf) · [P9](https://people.ece.uw.edu/hauck/publications/runlength.PDF) · [P10](https://people.ece.uw.edu/hauck/publications/dontcareJ.pdf) · [P11 record](https://sandia.gov/research/publications/details/bitstream-compression-through-frame-removal-and-partial-reconfiguration-2009-11-25) · [P12 record](https://mn.uio.no/ifi/english/research/projects/cosrecos/publications/paper/trets09koch.html) · [P13 record](https://cris.fau.de/publications/117899584/) · [P14 record](https://pure.tudelft.nl/portal/en/publications/bitstream-compression-techniques-for-virtex-4-fpgas(b3aba131-eef7-4ffb-8aaf-4449cac294e7).html) · [P15 HAL](https://hal.archives-ouvertes.fr/hal-00662158) · [P16 record](https://portal.fis.tum.de/en/publications/a-multi-platform-controller-allowing-for-maximum-dynamic-partial-/)

## 5. Published data and code

| # | Source | Status | Use in this study |
|---|---|---|---|
| D1 | [jian1/lossless-compression-decoders](https://github.com/jian1/lossless-compression-decoders) (code and benchmarks of Yan et al. 2017, reference [45] of the paper) | ✅ | 28 full bitstreams (ReCoNets benchmark, Koch) and 33 partial bitstreams; frame analysis in `results/benchmark_*_frames.csv`. The sizes match Table I of Yan's paper exactly. |
| D2 | [f4pga/prjxray](https://github.com/f4pga/prjxray) and the [configuration documentation](https://prjxray-docs.readthedocs.io/en/stable/architecture/configuration.html) | ✅ | A 7-series frame is 101 words; a separate bus for BRAM content; a CLB column has 36 frames |
| D3 | [FPGA-Research-Manchester/byteman](https://github.com/FPGA-Research-Manchester/byteman) – Manev, Powell, Mätas, Koch, FPT 2022 | ✅ (README only) | Bitstream manipulation tool for 7-series, UltraScale and UltraScale+ |
| D4 | [vipinkmenon/zycap](https://github.com/vipinkmenon/zycap) – ZyCAP | ✅ (file list only) | PR controller for Zynq |
| D5 | [f4pga/prjuray](https://github.com/f4pga/prjuray), [YosysHQ/prjtrellis](https://github.com/YosysHQ/prjtrellis), [Ravenslofty/mistral](https://github.com/Ravenslofty/mistral), [Xilinx/RapidWright](https://github.com/Xilinx/RapidWright) | ✅ (existence confirmed) | Bitstream documentation and tools for UltraScale+, ECP5, Cyclone V and AMD |
| D6 | [GoAhead](https://mn.uio.no/ifi/english/research/projects/cosrecos/goahead) (Beckhoff, Koch) | 🟡 | On the University of Oslo site, not on GitHub |
| D7 | DyRACT (Vipin & Fahmy, FPL 2014), BitMan (Pham, Horta, Koch), reconets.de | ❌ | No public repository or site was found |

## 6. Not available yet

All items of the previous round were closed ✅ (Duhem IET CDT 2012, DS162, DS181–183, DS922/923, Intel 813773, VERSATILE, Iša 2017, Wang 2021).

All suggestions of the previous round arrived ✅ (UG1085, Agilex 5 Data Sheet, RV-CAP, ZyCAP, Liu FPL 2009). Only DS925 had not arrived yet.

DS925 arrived too ✅. The reference list is complete for this stage.

### New web sources
- Lai et al. 2025, CMC 82(2), DOI [10.32604/cmc.2025.058688](https://doi.org/10.32604/cmc.2025.058688) (open access)
- [PG213 Sample Bitstream Sizes](https://docs.amd.com/r/en-US/pg213-pcie4-ultrascale-plus/Sample-Bitstream-Sizes)
- [UG909 Configuration Time](https://docs.amd.com/r/2022.1-English/ug909-vivado-partial-reconfiguration/Configuration-Time)
- [PRCC](https://users.isc.tuc.gr/~kpapadimitriou/prcc.html)
- [UPaRC, DATE 2012](https://past.date-conference.com/proceedings-archive/2012/PDFFILES/11.6_3.PDF)
- [Abdelhadi & Lemieux, ReConFig 2011](https://people.ece.ubc.ca/~lemieux/publications/abdelhadi-reconfig2011.pdf)
- [VERSATILE GitLab](https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller)

## 7. Sources added in this round (in the local folder)

| # | Source | Local file | What was extracted |
|---|---|---|---|
| P15 | F. Duhem, F. Muller, P. Lorenzini, *Reconfiguration time overhead on FPGAs: reduction and cost model*, IET CDT 6(2):105–113, 2012, DOI 10.1049/iet-cdt.2011.0033 | `Reconfiguration_time_overhead_.pdf` | Table 2 (12 partial bitstreams, three modules of the same size), Table 3 (times), cost model |
| P23 | J. Wang, Y. Kang, Y. Feng, Y. Li, W. Wu, G. Xing, *Lossless Compression of Bitstream Configuration Files: Towards FPGA Cloud*, IEEE ISPA/BDCloud 2021, pp. 1410–1419 | `264600b410.pdf` | Tables V and VII: 8 designs on ZCU102 (all 25.2 MB) and U280 (all 44.3 MB) |
| P24 | M. Ibrahim, S. Pillement, A. Pinna, S. Le Nours, *VERSATILE: Very Fast Partial Reconfiguration Controller*, ACM TRETS 18(3), Art. 42, 2025, DOI 10.1145/3748728 | `3748728.pdf` | Tables 1, 3, 4, 6 and 8; GitLab repository with 10 bitstreams |
| P25 | R. Iša, J. Matoušek, *A Novel Architecture for LZSS Compression of Configuration Bitstreams Within FPGA*, DDECS 2017, pp. 171–176, DOI 10.1109/DDECS.2017.7934587 | `A_novel_architecture_for_LZSS_compression_of_configuration_bitstreams_within_FPGA.pdf` | Tables I and II (7 Virtex-7 bitstreams) |
| A17 | **DS162** – Spartan-6 DC and Switching Characteristics | `ds162.pdf` | Table 47: TPL, TPOR, FMCCK, tolerance |
| A18 | **DS181/DS182/DS183** – Artix/Kintex/Virtex-7 Data Sheets | `ds181_…`, `ds182_…`, `ds183_…` | TPL 5 ms, TPOR 10/50 ms |
| A19 | **DS922/DS923** – Kintex/Virtex UltraScale+ Data Sheets | `ds922-…`, `ds923-…` | Table 82: TPL 7.5 to 12 ms, TPOR 65 ms |
| A20 | **UG116** v10.21 – Device Reliability Report | `ug116.pdf` | Table 19: CRAM soft-error rate per Mb |
| I9 | **Intel 813773** – Agilex 5 Device Configuration User Guide (2026.01.05) | `813773_866871.pdf` | Table 17 (correct mapping); compression always on |
| D8 | [VERSATILE GitLab](https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller) | — | Vivado project with 5 full and 5 partial bitstreams for XC7Z020; analysis in `results/versatile_frames.csv` |
| P26 | K. Vipin, S. A. Fahmy, *ZyCAP: Efficient Partial Reconfiguration Management on the Xilinx Zynq*, IEEE ESL 6(3):41–44, 2014, DOI 10.1109/LES.2014.2314390 | `2014-esl-vipin.pdf` | Full XC7Z020 = 4,045,564 B; PCAP 128 and ZyCAP 382 MB/s; repository [archntu/zycap](https://github.com/archntu/zycap) |
| P27 | M. Liu, W. Kuehn, Z. Lu, A. Jantsch, *Run-time Partial Reconfiguration Speed Investigation and Architectural Design Space Exploration*, FPL 2009 | `FPL-MingLiu.pdf` | Table 1: 5 controllers × 4 sizes on Virtex-4 FX20 |
| P28 | N. Charaf, A. Kamaleldin, M. Thümmler, D. Göhringer, *RV-CAP: Enabling Dynamic Partial Reconfiguration for FPGA-Based RISC-V System-on-Chip*, IPDPSW 2021, pp. 172–179 | `RV-CAP_Enabling_…System-on-Chip.pdf` | Partial 650,892 B; 156.45 ms against 1.65 ms |
| A21 | **UG1085** v2.5 (2025-03-21) – Zynq UltraScale+ Device TRM | `ug1085-zynq-ultrascale-trm.pdf` | Table 11-10: 29 parts; ZU4/ZU5 and ZU1/ZU42/63–67 internally inconsistent |
| I10 | **Intel 813918** v2026.10.28 – Agilex 5 FPGAs and SoCs Device Data Sheet | `813918_813919.pdf` | Table 117 (worst-case compressed size), Table 112 (POR delay) |
| A22 | **DS925** – Zynq UltraScale+ MPSoC Data Sheet | `ds925-zynq-ultrascale-plus.pdf` | Table 37: TPL 7.5 ms, TPOR 65 ms; FPCAPCK max 200 MHz |
| P29 | C. Qian, C. Cichiwskyj, T. Ling, G. Schiele, *Idle is the New Sleep: Configuration-Aware Alternative to Powering Off FPGA-Based DL Accelerators During Inactivity*, arXiv 2407.12027v2 (2026) | `2407.12027v2.pdf` (in the repository folder) | XC7S15: fixed setup 27 ms at ~288 mW; configuration 36.15 ms and 11.85 mJ (QSPI 66 MHz + compression) up to 475.6 mJ (SPI x1, 3 MHz); XC7S25: 38.1 ms and 13.75 mJ |
| P30 | S. Liu, R. N. Pittman, A. Forin, J.-L. Gaudiot, *On Energy Efficiency of Reconfigurable Systems with Run-Time Partial Reconfiguration*, IEEE ASAP 2010 | `On_energy_efficiency_of_reconfigurable_systems_with_run-time_partial_reconfiguration.pdf` | Chip power during PR ≈ base power (0.607 against 0.604 W); 190 KB at 318 KB/s → 0.5 s and 0.35 J |
| P31 | R. Bonamy, D. Chillet, S. Bilavarn, O. Sentieys, *Power Consumption Model for Partial and Dynamic Reconfiguration*, ReConFig 2012 | `Power_consumption_model_for_partial_and_dynamic_reconfiguration.pdf` | Virtex-5 LX50T: partial 227,700 B in 422 ms; energy 7.97 to 10.41 mJ depending on the RM before/after; coarse/medium/fine model; power surges on the BRAM frames |

Suggested next downloads: **C. Fritzsch, J. Hoffmann, M. Bogdan, *Reduction of bitstream size for low-cost iCE40 FPGAs*, FPL 2022, pp. 117–122** (Qian's reference) and **Cichiwskyj, Qian, Schiele, *Time to learn: Temporal accelerators…*, 2020**.


## 8. Fourth round: similar work (placement/floorplan for configuration data, placement noise, compressors)

| ID | Source | Access | Reported result |
|---|---|---|---|
| P32 | C. Tan, R. F. DeMara, *A Physical Resource Management Approach to Minimizing FPGA Partial Reconfiguration Overhead*, ReConFig 2006 ([PDF](https://cal.ucf.edu/wp-content/uploads/2020/06/c_tan_demara_reconfig_06.pdf)) | ✅ web | Virtex-II Pro VP7, ISE 6.3: manual column alignment + pins on one edge → partial 14 to 33% smaller (SECDED 33%), equal or better delay; only 5 small designs |
| P33 | W. Chen, Y. Wang, X. Wang, C. Peng (Fudan), *A New Placement Approach to Minimizing FPGA Reconfiguration Data*, ICESS 2008, pp. 169–174, DOI 10.1109/ICESS.2008.20 ([IEEE 4595554](https://ieeexplore.ieee.org/document/4595554/)) | ✅ PDF (user) | The RAPA method: annealing in VPR with a third cost term `CLB_cost` = number of LUT bits that differ from a reference design (wt=0.3, wc=0.1). On VPR and MCNC (9 circuit pairs): differing LUT bits **47.6% fewer** on average; placement time +18.4%, critical delay 6.1% worse, equal channel width. On Virtex XCV300 (JBits, difference-based PR, 10 pairs): partial frames only **1.2 to 10.9% fewer** (about 6% on average), because a frame spans the full height and the differing bits are spread over many frames. The LUT input ordering method [Raghuraman 2005] has almost no effect (−1.8 to +0.7%). No compression, no full bitstream, no commercial tool, no time measurement; it predicts a larger gain on Virtex-4 (16-row frames) but did not test it |
| P34 | K. Vipin, S. A. Fahmy, *Architecture-Aware Reconfiguration-Centric Floorplanning for Partial Reconfiguration*, ARC 2012 ([PDF](https://vipinkizheppatt.github.io/publications/arc2012-vipin.pdf)) | ✅ web | Virtex-5: column-based floorplanner; 38 to 51% fewer wasted frames → reconfiguration time 7 to 9.5% shorter |
| P35 | C. Huriaux, A. Courtay, O. Sentieys, *Design Flow and Run-Time Management for Compressed FPGA Configurations*, DATE 2015 ([PDF](https://past.date-conference.com/proceedings-archive/2015/pdf/1007.pdf)) | ✅ web | Virtual format (VBS) on VTR: 41% of the raw size (2.4×), with clustering down to 9 to 15% |
| P36 | C. Fritzsch, J. Hoffmann, M. Bogdan, *Reduction of Bitstream Size for Low-Cost iCE40 FPGAs*, FPL 2022 ([preprint](https://easychair.org/publications/preprint/TPpq)) | ✅ web | Compaction at bitstream level on iCE40 HX8K: up to 79% reduction of size and time |
| P37 | P. N. Matte, D. D. Shah, *Impact of Xilinx ISE MAP and Generate Programming Settings on FPGA Bitstream Size*, JoEDT 9(1), 2018 ([abstract](https://engineeringjournals.stmjournals.in/index.php/JoEDT/article/view/485)) | 🟡 abstract | ISE 14.7: MAP settings + compression → 47.91% reduction; the details of each option are not in the abstract |
| P38 | M. Nguyen, N. Serafin, J. C. Hoe, *Partial Reconfiguration for Design Optimization*, FPL 2020 ([arXiv 2008.00062](https://arxiv.org/pdf/2008.00062)) | ✅ web | ZU3EG: partial 5.5 MB → 12 ms, 2.8 MB → 6 ms (about 455 MB/s PCAP); PR time ∝ region size |
| P39 | X. Qin, C. Murthy, P. Mishra, *Decoding-Aware Compression of FPGA Bitstreams* (= P6) | ✅ | BMC+RLE about 15% better than LZSS; 200 MHz decoder; configuration time 15 to 20% shorter than Koch |
| I11 | Intel 683834 – *Data Compression Comparison* ([web](https://intel.com/content/www/us/en/docs/programmable/683834/24-1/data-compression-comparison.html)) | 🟡 | Standard compression 30 to 45%, enhanced 55 to 75% reduction of the .rbf size; depends on the design |
| P40 | W. Chen, B. Zhou, C. Peng, *A New Routing Approach to Minimizing FPGA Reconfiguration Data*, ERSA 2007, pp. 147–151 | ❌ (cited in P33) | The routing counterpart of P33: reuse of the routing resources of the previous design |
| P41 | U. Malik, O. Diessel, *On the Placement and Granularity of FPGA Configurations*, FPT 2004, pp. 161–168 | ❌ (cited in P33) | XCV1000: with fixed placement only 1% of frames shared between consecutive circuits; 16-byte frames → 41% total reduction |
| P42 | K. P. Raghuraman, H. Wang, S. Tragoudas, *A Novel Approach to Minimizing Reconfiguration Cost for LUT-Based FPGAs*, VLSI Design 2005, pp. 673–676 (and ISQED 2006 *…at Logic Level*) | ❌ (cited in P33) | LUT input ordering to gather the changing bits in shared frames; according to P33 practically no effect on Virtex |
| P43 | M. Rullmann, R. Merker, *A Reconfiguration Aware Circuit Mapper for FPGAs*, IPDPS (RAW) 2007 | ❌ (cited in P33) | Netlist mapping that maximizes the shared LBs and connections between consecutive tasks |
| P44 | L. Singhal, E. Bozorgzadeh, *Multi-layer Floorplanning on a Sequence of Reconfigurable Designs*, FPL 2006 | ❌ (cited in P33) | A shared floorplan for a sequence of designs with reuse of components |
| W1 | Plunify, *53 % improvement in WNS from placement seeds in Vivado* (2018) ([web](https://support.plunify.com/en/2018/10/03/how-to-get-53-improvement-in-wns-from-running-placement-seeds-in-vivado/)) | 🟡 non-academic | Random moves of non-critical registers → WNS between −0.69 and −0.19 ns over 20 to 30 runs; evidence of Vivado placement noise |
| A23 | **UG904** – Incremental Implementation (`read_checkpoint -incremental`) and UG949 *Reduce QoR Variability* | 🟡 web | Basis of S25 |

**P33 was read (2026-11-02).** It is the Fudan group, not UCF. Its goal is to minimize the *difference* between two consecutive circuits (difference-based PR), not the full bitstream size or the compressed size. Our closest experiment to it is S25. The comparison is in `analysis.md` section 18.1.

---

## 9. Fifth round: full literature review (2026-12-12)

- **Method:** snowballing on the citation graph (Semantic Scholar + OpenAlex) from 66 seeds, plus 46 keyword searches.
- **Volume:** 4,329 unique records; 1,135 relevant in [`literature_analysis/review/corpus.csv`](../literature_analysis/review/corpus.csv).
- **Result:** the full map, the closest prior work for each idea, and new ideas in [`literature_review.md`](literature_review.md).
- **Access status:** 🟡 means only the abstract or open text was read. None of these has a full local PDF.

| ID | Source | Access | Why it matters |
|---|---|---|---|
| P45 | P. Stepien, M. Vasilko, *On Feasibility of FPGA Bitstream Compression During Placement and Routing*, FPL 2006, DOI 10.1109/fpl.2006.311306 | 🟡 | **The closest work to cafe:** P&R to reduce the spread of configuration data; up to 5 times without harming timing |
| P46 | A. Montone, F. Redaelli, M. D. Santambrogio, S. O. Memik, *A Reconfiguration-Aware Floorplacer for FPGAs*, ReConFig 2008, DOI 10.1109/reconfig.2008.36 | 🟡 | Floorplanning with configuration granularity |
| P47 | L. Bozzoli, L. Sterpone, *An Optimized Frame-Driven Routing Algorithm for Reconfigurable SRAM-Based FPGAs*, IEEE Access 2020, DOI 10.1109/access.2020.2978632 | 🟡 | Routing with fewer frames; reconfiguration time up to 40% shorter |
| P48 | A. Kulkarni, T. Davidson, K. Heyse, D. Stroobandt, *Improving reconfiguration speed for dynamic circuit specialization using placement constraints*, ReConFig 2014, DOI 10.1109/reconfig.2014.7032534 | 🟡 | Location constraints: reconfiguration 14 times faster (Ghent University) |
| P49 | *Configuration Sharing Optimized Placement and Routing*, ReConFig 2010, DOI 10.1109/ReConFig.2010.58 | ❌ title | P&R for shared bits |
| P50 | B. Al Farisi, K. Heyse, K. Bruneel, J. M. P. Cardoso, D. Stroobandt, *Enabling FPGA routing configuration sharing in DPR*, DAES 2014, DOI 10.1007/s10617-014-9143-8 | ❌ title | Routing sharing between modes |
| P51 | U. Malik, O. Diessel, *The Entropy of FPGA Reconfiguration*, FPL 2006, DOI 10.1109/fpl.2006.311223 | 🟡 | Theoretical compression bound |
| P52 | U. Malik, *Configuration encoding techniques for fast FPGA reconfiguration*, PhD UNSW 2006, DOI 10.26190/unsworks/16104 | 🟡 | Encoding relative to the "null configuration"; 5% from the theoretical limit |
| P53 | S. A. Razavi, M. Saheb Zamani, *Improving bitstream compression by modifying FPGA architecture*, FPGA 2013, DOI 10.1145/2435264.2435294 | 🟡 | Mux input ordering; compression 46% better |
| P54 | A. Abdelhadi, G. Lemieux, *Configuration Bitstream Reduction for SRAM-based FPGAs by Enumerating LUT Input Permutations*, ReConFig 2011, DOI 10.1109/reconfig.2011.20 | 🟡 | 14% fewer bits for LUT6 (idea 24) |
| P55 | F. Hussain et al., *Exploring FPGA Logic Block Architecture for Reduced Configuration Memory*, AECE 2022, DOI 10.4316/aece.2022.03002 | 🟡 | LUT table sharing with NPN; 30% less |
| P56 | S. Ma, P. Ampadu, *Self-decompressing FPGA Bitstreams*, MWSCAS 2019, DOI 10.1109/mwscas.2019.8885346 | 🟡 | Decompressor inside the FPGA itself |
| P57 | Y. Guo et al., *An Improved LZO Compression Algorithm for FPGA Configuration Bitstream Files*, CMC 2025, DOI 10.32604/cmc.2025.058688 | 🟡 | Compression for space use |
| P58 | J. Meyer, J. Noguera, M. Hübner et al., *Embedded Systems Start-Up under Timing Constraints on Modern FPGAs*, FPL 2011, DOI 10.1109/fpl.2011.28 | 🟡 | Two-stage boot (idea 21) |
| P59 | M. Hübner, J. Meyer et al., *Fast Sequential FPGA Startup Based on Partial and Dynamic Reconfiguration*, ISVLSI 2010, DOI 10.1109/isvlsi.2010.19 | 🟡 | Sequential start-up |
| P60 | P. Ostler, M. Wirthlin, *Reducing Rad-Hard Memories for FPGA Configuration Storage on Space-bound Payloads*, USU 2011 | 🟡 | Compressed bootstrap below 2% of the largest FPGA |
| P61 | C. Sozio, G. Skipper, D. Hansen, A. Lukefahr et al., *MicroBitstreams: Reducing Configuration Time of Encrypted Bitstreams*, PAINE 2023, DOI 10.1109/paine58317.2023.10317966 | 🟡 | 88.7% less time than encrypted |
| P62 | I. Kennedy, *Fast reconfiguration through difference compression*, FCCM 2003, DOI 10.1109/FPGA.2003.1227263 | 🟡 | Difference + compression |
| P63 | S. Gören et al., *Enabling difference-based dynamic partial self reconfiguration for large differences*, IDT 2013, DOI 10.1109/idt.2013.6727108 | 🟡 | Differential flow |
| P64 | J. Vliegen, N. Mentens, I. Verbauwhede, *A single-chip solution for the secure remote configuration of FPGAs using bitstream compression*, ReConFig 2013, DOI 10.1109/reconfig.2013.6732330 | 🟡 | Secure compressed update |
| P65 | S. Mehra, T. Stefanov, N. Mentens, *FPGA-Diff: Differential Bitstream Mechanisms for Efficient Secure Remote Updates of FPGAs*, DSD 2026, DOI 10.23919/dsdcps00089.2026.00046 ([PDF](https://liacs.leidenuniv.nl/~stefanovtp/pdf/DSD_26_Sumiran.pdf)) | 🟡 | Difference of full bitstreams; up to 97% less time (idea 22) |
| P66 | Y. Xiao, A. Hota, D. Park, A. DeHon, *HiPR*, FPL 2022, DOI 10.1109/fpl57034.2022.00022; *ExHiPR*, TRETS 2024, DOI 10.1145/3617837 | 🟡 | Incremental compilation with PR |
| P67 | L. Guo, P. Maidee, Y. Zhou, C. Lavin et al., *RapidStream 2.0*, TRETS 2023, DOI 10.1145/3593025 | 🟡 | Parallel implementation with PR |
| P68 | M. Rabozzi et al., MILP floorplanning, FCCM 2014, DOI 10.1109/fccm.2014.61; relocation-aware, IPDPSW 2015, DOI 10.1109/ipdpsw.2015.52 | 🟡 | PR floorplanning |
| P69 | A. Morales-Villanueva, A. Gordon-Ross, *Partial Region and Bitstream Cost Models*, IPDPSW 2015, DOI 10.1109/ipdpsw.2015.148 | 🟡 | Region cost model |
| P70 | PRFloor (FPGA 2016, DOI 10.1145/2847263.2847270); FLORA (TECS 2019, DOI 10.1145/3358202); DUPRFloor (TCAD 2020, DOI 10.1109/tcad.2020.3022345) | ❌ title | PR floorplanners |
| P71 | M. Nguyen, J. C. Hoe, *Amorphous Dynamic Partial Reconfiguration with Flexible Boundaries*, arXiv 1710.08270 (2017) | 🟡 | Non-rectangular region (idea 2) |
| P72 | K. Manev, J. Powell, K. Matas, D. Koch, *byteman*, FPT 2022, DOI 10.1109/icfpt56656.2022.9974549; BitMan, DATE 2017 | 🟡 | Relocation on 7-series and US+ (idea 27) |
| P73 | Bozzoli and Sterpone, *COMET* (2018); De Sio et al., *PyXEL*, SMACD 2023, DOI 10.1109/smacd58065.2023.10192116; Cao et al., Integration 2026, DOI 10.1016/j.vlsi.2026.102916 | 🟡 | Configuration-memory analysis tools |
| P74 | J. A. Clemente et al., *Configuration Mapping Algorithms to Reduce Energy and Time Reconfiguration Overheads*, TVLSI 2013, DOI 10.1109/tvlsi.2013.2271917 | 🟡 | Energy and time |
| P75 | A. Nafkha, Y. Louët, *Accurate measurement of power consumption overhead during FPGA DPR*, ISWCS 2016, DOI 10.1109/iswcs.2016.7600972 | 🟡 | Measurement method on a board (S09) |
| P76 | B. Schmidt, D. Ziener, J. Teich et al., *Optimizing Scrubbing by Netlist Analysis … and Floorplanning*, Integration 2017, DOI 10.1016/j.vlsi.2017.06.012 | ✅ arXiv 1707.08134 | Floorplanning for MTTR (idea 23) |
| P77 | M. Mousavi et al., *MTTR reduction of FPGA scrubbing*, MICPRO 2023, DOI 10.1016/j.micpro.2023.104841 | 🟡 | MTTR 25% lower on average |
| P78 | C. Fibich, M. Horauer, R. Obermaisser, *Automated Bitstream-Level Cost-Reliability DSE*, TCAD 2025, DOI 10.1109/tcad.2025.3573225 | 🟡 | Reliability Pareto on 7-series |
| P79 | Al-Hyari et al., FPL 2019, DOI 10.1109/fpl.2019.00060; Szentimrey et al., TODAES 2020, DOI 10.1145/3373269; Pui et al., ICCAD 2017, DOI 10.1109/iccad.2017.8203880; Yang et al., TODAES 2025, DOI 10.1145/3773770 | 🟡 | ML for routability and congestion |
| P80 | M. Elgammal, K. Murray, V. Betz, *RLPlace*, TCAD 2021, DOI 10.1109/tcad.2021.3109863; A. Mirhoseini et al., *Chip placement with deep RL*, arXiv 2004.10746 | 🟡 | RL for placement |
| P81 | N. Kapre et al., *InTime*, FPGA 2015, DOI 10.1145/2684746.2689081; *Driving Timing Convergence … ML and Cloud*, FCCM 2015, DOI 10.1109/fccm.2015.36 | 🟡 | Tool tuning with ML |
| P82 | G. Liu et al., *DATuner*, FPGA 2018, DOI 10.1145/3174243.3174978; Paletti et al., *Dovado*, 2021, DOI 10.1109/ipdpsw52791.2021.00027; AutoDSE, TODAES 2022, DOI 10.1145/3494534 | 🟡 | Autotuning and bandits |
| P83 | L. Li et al., *Hyperband* (arXiv 1603.06560); S. Falkner et al., *BOHB*, ICML 2018 (arXiv 1807.01774); S. Belakaria et al., *MESMO*, NeurIPS 2019 | 🟡 | Multi-fidelity and multi-objective search (ideas 14, 19 and 26) |
| P84 | H. Wu et al., *ChatEDA*, TCAD 2024, DOI 10.1109/tcad.2024.3383347; J. Pan et al., *LLMs for EDA survey*, TODAES 2025, DOI 10.1145/3715324 | 🟡 | LLMs for EDA |
| P85 | H. Lin et al., *PACT*, arXiv 2608.23602 (2026); S. Gu et al., *LATCH*, arXiv 2610.16625 (2026) | 🟡 | LLM agent on Vivado's own DCP (idea 28) |
| P86 | M. Trofin et al., *MLGO*, arXiv 2101.04808 (2021) | 🟡 | ML for code size in LLVM; up to 7% |
| P87 | L. Guo et al., *AutoBridge*, FPGA 2021, DOI 10.1145/3431920.3439289 | 🟡 | Coarse-grained floorplanning in HLS (idea 30) |
| P88 | A. Arora et al., *Koios*, FPL 2021, DOI 10.1109/fpl53798.2021.00068; *VTR 9*, TRETS 2025, DOI 10.1145/3734798 | 🟡 | Open benchmarks (idea 17) |
| P89 | K. Arakadakis et al., *Firmware Over-the-air Programming Techniques for IoT Networks – A Survey*, ACM CSUR 2021, DOI 10.1145/3472292 | 🟡 | Delta + compression in software |
| P90 | *Cycle-accurate configuration layer model for Xilinx Virtex FPGAs*, RADECS 2011, DOI 10.1109/radecs.2011.6131394 | 🟡 | Logic simulation of the configuration layer; no power |
| P91 | X. Tang et al., *FPGA-SPICE*, TVLSI 2018, DOI 10.1109/tvlsi.2018.2883923 | 🟡 | SPICE for academic architectures; not an AMD die |
| P92 | *Time models of dynamic and static reconfiguration in FPGAs*, ELEKTRO 2014, DOI 10.1109/elektro.2014.6848936 | 🟡 | Time model from device parameters and file length |
| P93 | *Dynamic Partial Reconfiguration Profitability for Real-Time Systems*, IEEE LES 2020, DOI 10.1109/les.2020.3004302 | 🟡 | Worst-case bound of the DPR time |
| P94 | *Energy Efficiency Evaluation of DPR in FPGAs*, Energies 2018, DOI 10.3390/en11040739 | 🟡 | DPR energy on ZedBoard (measured) |
| A25 | AMD UG900, *SelectMAP Simulation* (`SIM_CONFIGE2/E3`) ([web](https://docs.amd.com/r/2025.2-English/ug900-vivado-logic-simulation/SelectMAP-Simulation)) | ✅ web | Official model of the configuration engine; CRC, IDCODE, DONE; no power and no data storage |
| A24 | AMD UG909, *Tandem Configuration and PCIe* ([web](https://docs.amd.com/r/en-US/ug909-vivado-partial-reconfiguration/Tandem-Configuration-and-PCIe)) | 🟡 web | First stage under 120 ms (idea 21) |
| D9 | Project X-Ray database ([prjxray-db](https://github.com/f4pga/prjxray-db)) | ✅ code | Has 4,974 of 5,408 frame addresses of the xc7a50t series (92%) |
