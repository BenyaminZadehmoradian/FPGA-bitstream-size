# FPGA bitstream size: dependence on the RTL and on the device resources

**FPGA bitstream size: does it depend on the RTL design or on the device?**

This repository is the result of a documented study: a review of the official AMD/Xilinx, Intel and Lattice documentation and 18 scientific papers, plus the data, analysis scripts and a Vivado flow so that you can reproduce the results on your own hardware and tools.

All numbers from the official documentation were checked against a local PDF copy: UG470 v1.17, UG570 v1.20.1, DS180 v2.6.1, Cyclone V Datasheet 2023.05.23, Cyclone 10 GX Datasheet 2022.02.14, Agilex 7 Datasheet 2023.04.19, Agilex 7 Configuration UG 2025.12.23 and Lattice TN-02039 / DS-02012 / DS-02014. No discrepancy was found.

**Presentation slides:** [`docs/slides`](docs/slides/README.md) · **Final results on one page:** [`docs/findings.md`](docs/findings.md) · **In-depth analysis and history of the work:** [`docs/analysis.md`](docs/analysis.md) · **Response to the independent review:** [`docs/review_response.md`](docs/review_response.md) · **Review of the follow-up ideas (which ones work):** [`docs/ideas_report.md`](docs/ideas_report.md) · **Full literature review with new and combined ideas:** [`docs/literature_review.md`](docs/literature_review.md) · **Configuration time and energy without a board (simulation):** [`docs/config_time_energy_simulation.md`](docs/config_time_energy_simulation.md)

**Experimental results with Vivado 2025.2.1 (studies S01 to S28):** the summary of all studies is in [`results/SUMMARY.md`](results/SUMMARY.md) and the analysis in [`docs/analysis.md`](docs/analysis.md):

- **On one FPGA:** without compression the size is **exactly constant** for every RTL (equal to UG470).
- **With compression:** the size varies by a factor of 6.7 (r = 1.00 with the number of touched frames), from a floor of 9.5% to a saturation of about 73%.
- **Across FPGAs:** the size scales with the **die**, not with the resources; 13 shared-die groups with up to 3 times different resources have the same size.
- **Configuration time:** `calc_config_time` is exactly `TPL + bits/(width·f)`.
- **Main factor of the compressed size:** the number of touched (column × clock region) (r ≈ 0.97 to 0.998), not utilization.
  - Vivado's default placement does not control this number. In S18, replicates that only change the `SEED` parameter in the RTL differ by up to 68% (CV = 18.6%); these replicates produce different netlists, so this number is design and placement noise together. With a fixed netlist (S28 replicates), the CV of the size without a floorplan is 4.2% on average and 14% at most.
  - **A pblock aligned with the clock-region rows** reduces the compressed bitstream by **12 to 40%**, without a timing violation (S10; [`docs/analysis.md` sections 15 and 17](docs/analysis.md)). The configuration time is computed from the size with the S08 formula; a measurement on a board (S09) has not been done yet.
- **Machine learning (explanation, not prediction):** footprint features (number of (column, CR) after place and route) explain the compressed size with R² = 0.96 (0.88 to 0.91 with grouped validation by design; utilization alone: 0.78). These features are measured from the same implementation, so this number is not a predictive power before the run ([`docs/analysis.md` sections 17.5 and 20.5](docs/analysis.md)).
  - Smart search (AI) with a budget of 48 runs was not better than random search (1 of 3 replicates).

## Questions

1. For a fixed FPGA and two different RTL designs, do the bitstream size and the configuration time change?
2. If the FPGA is changed, is the bitstream size proportional to the resources (LUT, BRAM, …)? For example, does it halve exactly when the resources halve?

## Summary of the results

| Topic | Result | Basis |
|---|---|---|
| Fixed FPGA, different RTL, **without compression**: AMD 7-series, UltraScale/US+ and Intel Cyclone V | Size and configuration time are **the same** | UG470, UG570, Cyclone V Datasheet; confirmed experimentally in Martina 2006, Dandalis 2001 and Liu 2009 |
| The same question for **Lattice ECP5** | **Exception:** even without compression, the size changes by up to about **22–25%** with the number of initialized EBRs | Lattice TN-02039 Table 4.1 |
| Fixed FPGA, different RTL, **with compression** | Size and time **depend on the design**; on one device from 58% to 100% of the full size (Xilinx tool) | Martina 2006, Liu 2009, Stefan 2008, Cyclone V Handbook |
| Intel **Agilex 7 and Stratix 10**, AMD **Versal** | Compression is the default (on Agilex and Stratix 10 it cannot be turned off), so size and time **always** depend on the design | Agilex 7 Config UG, AN 886, UG909 |
| Changing the FPGA: is the size proportional to the resources? | **No**. The size is set by the number of frames of the **physical die**. Parts that share a die have the same bitstream. | Analysis of the vendor tables in this repository |
| Real configuration time | The formula `bits / (CCLK × width)` is what the vendor reports as the "minimum", and it is only a **lower bound**. In a real system it can be up to two orders of magnitude slower. | Cyclone V Table 66, Papadimitriou 2011, Olivito, Claus 2008 |

---

## 1. Why is the size of the full bitstream constant?

In SRAM FPGAs, the full bitstream writes **all** frames of the configuration memory, even the parts that the design does not use.

- **AMD UG470 v1.17:** "A complete bitstream for each FPGA part type has a fixed length."
- **AMD UG570 v1.20.1:** the length of the full bitstream is independent of the logic used, and only options such as compression change it. Because the compressed size changes between design iterations, space must be reserved for the full uncompressed version.
- **Intel Cyclone V Datasheet:** "for a specific version of the Intel Quartus Prime software, any design targeted for the same device has the same uncompressed configuration file size."

### Mathematical check (UltraScale/UltraScale+)

```
bitstream_bits = (config_frames × words_per_frame + overhead_words) × 32
```

- A frame is 123 32-bit words on UltraScale and 93 words on UltraScale+.
- This formula is bit-exact for **all 43 devices** of the UG570 table.
- The overhead share (header, sync, commands, CRC) is between **0.003% and 0.07%**.

### Experimental confirmation: different designs on one device

| Study | Device | Designs | Uncompressed size |
|---|---|---|---|
| Martina et al., DATE 2006 | XCV300 | Cordic, DCT, DivI, Mac1, Mac3, 8051 (logic from 3% to 82%) | **219,052 bytes for all six designs** |
| Liu et al., MSR-TR-2009-150 | Virtex-4 | `debug_full` and `static_full` | 244,396 and 244,391 words (5 words difference) |
| Dandalis & Prasanna, FPGA 2001 | Virtex | MARS and Rijndael | both 3,608,000 bits |
| Dandalis & Prasanna, FPGA 2001 | Virtex | RC6 and Serpent | both 2,546,080 bits |
| Dandalis & Prasanna, FPGA 2001 | Virtex | FFT-1024, 4×FIR-256, FIR-1024 | all three 1,751,840 bits |
| Wang et al., ISPA 2021 | XCZU9EG (ZCU102) | 8 CNN partitions | all eight 25.2 MB (compressed: 5.53 to 5.92 MB) |
| Wang et al., ISPA 2021 | Alveo U280 | 8 CNN partitions | all eight 44.3 MB (compressed: 10.27 to 11.14 MB) |
| Duhem et al., IET CDT 2012 | Virtex-5 (partial, 590 frames) | AES encoder, AES decoder, empty region | all three 97,676 bytes (with O-RLE: 67, 75 and **9** KB) |
| **[analysis] VERSATILE repository (Vivado)** | XC7Z020 | 5 full configurations with different modules | all five **4,045,564 bytes** (= 32,364,512 bits of UG585); all md5 different |
| Vipin & Fahmy, ESL 2014 (ZyCAP) | XC7Z020 | 2014 design with PlanAhead 14.6 | the same **4,045,564 bytes**; i.e. 11 years and two different tools, the size did not change |

In Dandalis's table, FFT-256 is listed with 1,751,810 bits (30 bits fewer than the others on the same device), which is probably a typo in the paper.

### Exception: Lattice ECP5

According to TN-02039 (section 4.1), the size of the ECP5 configuration data is "variable" and depends on the device logic and **the number of initialized EBRs**:

| Device | LUT | Without EBR | With maximum EBR |
|---|---|---|---|
| LFE5-12 | 12K | 4.45 Mb | 5.42 Mb |
| LFE5-25 | 24K | 4.45 Mb | 5.42 Mb |
| LFE5-45 | 44K | 7.86 Mb | 9.74 Mb |
| LFE5-85 | 84K | 14.71 Mb | 18.35 Mb |

So on ECP5, even without compression, a design that fills its BRAMs with data has a bitstream up to about 22–25% larger. Compression is on by default on ECP5 (`COMPRESS_CONFIG = ON`), and the EBR data are not compressed.

## 2. Is the size proportional to the resources? No

### Different parts with exactly the same bitstream

| Length | Parts |
|---|---|
| 9,934,432 bits | 7S25, 7A12T, 7A25T |
| 17,536,096 bits | 7S50, 7A15T, 7A35T, 7A50T |
| 30,606,304 bits | 7A75T, 7A100T |
| 128,055,264 bits | KU025, KU035, KU040 |
| 123,449,056 bits | AU20P, AU25P, KU3P, KU5P |
| 679,913,248 bits | VU11P, VU37P, VU47P, VU57P |
| 21,061,280 bits | Cyclone V E A2, A4 |
| 91,729,632 bits | Cyclone 10 GX: GX085, GX105, GX150, GX220 |
| 4.45 / 5.42 Mb | ECP5-12, ECP5-25 (half the LUTs, same size) |
| 293 Mbit (compressed, worst case) | Agilex 7 AGF006, AGF008 |

Reason: these parts share a **physical die**, and the resource limit of the smaller part is enforced by the tool. The bitstream always configures the whole die. Full list: [`literature_analysis/results/analysis.txt`](literature_analysis/results/analysis.txt), section 2.

### Resource ratio against bitstream ratio (AMD 7-series)

| Comparison | Logic Cell ratio | BRAM ratio | Bitstream ratio |
|---|---|---|---|
| 7A35T → 7A50T | 1.57 | 1.50 | **1.00** |
| 7A12T → 7A25T | 1.82 | 2.25 | **1.00** |
| 7A50T → 7A100T | 1.94 | 1.80 | 1.75 |
| 7A100T → 7A200T | 2.12 | 2.70 | **2.54** |
| 7A35T → 7A100T | 3.05 | 2.70 | 1.75 |
| 7K70T → 7K160T | 2.47 | 2.41 | 2.22 |
| 7K160T → 7K325T | 2.01 | 1.37 | 1.71 |
| 7K325T → 7K410T | 1.25 | 1.79 | 1.39 |
| 7S25 → 7S50 | 2.23 | 1.67 | 1.77 |
| 7S50 → 7S100 | 1.96 | 1.60 | 1.68 |

Summary:
- Bits per Logic Cell is not a constant; it varies between about **280 and 1050**.
- When BRAM grows faster than logic (as from 100T to 200T), the bitstream grows faster than the Logic Cells, because the BRAM content is also written in the full bitstream. Koch et al. (ICFPT 2007) report the share of preloaded RAM data as about 14% of the bitstream on average.
- On Lattice ECP5, where the parts have independent dies (25, 45, 85), the relation is roughly linear: payload in the ratio 1 : 1.79 : 3.37 and LUTs in the ratio 1 : 1.83 : 3.50.

## 3. Compression: where the RTL starts to matter

### Vendor behaviour

- **AMD 7-series and UltraScale:** the option `BITSTREAM.GENERAL.COMPRESS` is off by default and uses *multiple frame write*; **completely identical** frames (usually empty) are written once. UG908 says that enabling it does not guarantee that the size shrinks. Compression and per-frame CRC cannot both be enabled for one partial bitstream (UG909).
- **AMD Versal:** compression is on by default. UG909 says that decompression limits the bandwidth to **2.56 GB/s** (slowest speed grade) or **3.2 GB/s**. So on fast interfaces (DDR or PCIe), an **uncompressed** image configures **faster**.
- **Intel Cyclone V:** compression is optional. The Handbook says that preliminary data show a reduction of **30 to 55%**, depending on the design.
- **Intel Agilex 7 and Stratix 10:** compression is always on. The size table in the Agilex datasheet is the "worst case", and Intel itself writes that the real size is usually much smaller and depends on the design complexity.
- **Lattice ECP5:** on by default, but EBR is not compressed.

### One device, different designs (Martina et al., DATE 2006, XCV300)

| Design | Logic | Memory | Xilinx tool | ZIP |
|---|---|---|---|---|
| Mac1 | 3% | 0% | **57.9%** | 6.1% |
| Mac3 | 19% | 0% | 77.4% | 17.6% |
| Cordic | 24% | 0% | 95.5% | 27.3% |
| DCT | 51% | 12% | 96.0% | 42.3% |
| DivI | 82% | 0% | 95.6% | 39.3% |
| 8051 | 45% | 37% | **99.97%** | 44.3% |

(compressed size as a percentage of 219,052 bytes)

Note: on Cordic, with only 24% logic, the Xilinx tool gives almost no reduction. Multiple frame write removes only **completely identical** frames, so a design spread over many columns gains little. A general algorithm such as ZIP brings the same bitstream down to 27%.

Other examples on one device:
- **Liu et al. (Virtex-4):** two full designs of about the same size, one compressed 1.68× and the other 3.93×.
- **Stefan & Cotofana (XC4VLX25):** even after removing empty frames, the best method compressed the designs from **12.1%** (dataflow) to **50.5%** (OpenRISC). So the design content matters too, not only utilization.
- **Koch et al. (TRETS 2009):** on dense bitstreams (≥90% LUT), gzip reaches about 30 to 45% and the vendor configuration devices (EPC16, XCF16P) about 45 to 60% of the original size. These numbers were read from the chart in Fig. 10 and are approximate.

### One design, different devices (Sellers et al., FPL 2009, Virtex-4)

A small fixed design (2.4% of the slices on LX25) on 7 devices:

| Device | `-g compress` | Empty-frame removal |
|---|---|---|
| XC4VFX12 | 32.9% | 23.9% |
| XC4VLX25 | 21.5% | 10.3% |
| XC4VSX35 | 17.7% | 6.27% |
| XC4VLX60 | 17.5% | 5.94% |
| XC4VSX55 | 15.8% | 4.06% |
| XC4VLX200 | 14.2% | 2.37% |
| XC4VFX140 | 14.2% | 2.32% |

(percentage of the full uncompressed bitstream of the same device; "constrained base" columns)

Results:
- The larger the device, the better the compression **percentage**.
- **Absolute size** (computed with UG071): with empty-frame removal it is about constant (98 to 149 KB), but with Xilinx's own `-g compress` it **grows** from 191 KB (FX12) to 890 KB (LX200); i.e. the floor is about 14% of the die. Details: [`docs/analysis.md`](docs/analysis.md) section 5.
- A design that uses only 2.4% of the slices still needs about 10 to 21% of the bitstream, because each frame covers several slices and routing passes through more frames.
- The paper says explicitly that when the FPGA resources are fully used, there are not many similar frames and the gain of compression is minimal.

### Other measurements

| Study | Device | Result |
|---|---|---|
| Meyer et al., DATE 2011 | Spartan-6 LX45T | 1450 KB → 920 KB (36.6% smaller). The configuration time was 25 to 36% shorter. |
| Yan et al., TVLSI 2017 | Xilinx and Altera, 28 full bitstreams | 23.8 to 58.7% saving, depending on the algorithm |
| Yan et al., TVLSI 2017 | Zynq, 11 partial bitstreams | Xilinx's own compression: 30.2% of the original size |
| Hübner et al., IPDPS 2004 | XCV2000E, 8 partial bitstreams | LZSS 25.5% on average (8.9 to 81.4%); below 10% for small modules |
| Gao et al., ASICON 2015 | Virtex-4 | LZ77+BMC: 28.3%, LZSS: 37.6%, fdic: 41.2% (mean) |
| Li & Hauck 2001 | Virtex | factor of about 4 (simulation) |

The reduction of the configuration time is always smaller than the reduction of the size. Meyer et al. attribute this to a fixed *house-cleaning* time that does not shrink with a faster clock. Koch et al. also showed that when the memory delivers data at full speed, compression gives no time gain at all.

## 4. Configuration time

### Theoretical lower bound (without compression)

| Device | SPI x1 @50MHz | SPI x4 @50MHz | SPI x4 @100MHz | SelectMAP x32 @100MHz |
|---|---|---|---|---|
| 7S25 | 198.7 ms | 49.7 ms | 24.8 ms | 3.1 ms |
| 7A35T | 350.7 ms | 87.7 ms | 43.8 ms | 5.5 ms |
| 7A100T | 612.1 ms | 153.0 ms | 76.5 ms | 9.6 ms |
| 7A200T | 1556.9 ms | 389.2 ms | 194.6 ms | 24.3 ms |
| 7K325T | 1831.0 ms | 457.7 ms | 228.9 ms | 28.6 ms |

Table 66 of the Cyclone V datasheet ("Minimum Configuration Time Estimation") is exactly this formula: for example A9 in AS x4 @100MHz, table 257 ms and formula 257.2 ms (section 9 of the report).

### Agilex 7: one device, two files of different size

Table 15 of the Agilex 7 configuration guide (preliminary data):

| AGF008 | AS x4 | AVST x8 | AVST x16 | AVST x32 |
|---|---|---|---|---|
| RBF 10.7 MB | 300 ms | 250 ms | 200 ms | 180 ms |
| RBF 19.5 MB | 430 ms | 330 ms | 250 ms | 200 ms |

Intel explains: "Regardless of the configuration file size, the decompression block must decompress the bitstream and configure the same number of CRAM bits." For small files the bottleneck is decompression, so a faster interface gains little. For example AGF006 with a 2.6 MB RBF takes 180 ms in AS x4 and 170 ms in AVST x32. Full table: [`data/intel_config_time.csv`](data/intel_config_time.csv) (AS x4 and AVST x32 columns; all four columns for AGF008).

### In practice

- **Papadimitriou et al., TRETS 2011:** the real throughput of each step is far below the theoretical value; for example CF to PPC 0.33 MB/s against 64 MB/s. The paper's conclusion: the throughput cannot be computed only from the bandwidth of the configuration port.
- **Claus et al., FPL 2008:** Xilinx's own OPB HWICAP controller only 4.8 to 5.1 MB/s; their PLB ICAP controller 89.9 MB/s (Virtex-II Pro) and 295.4 MB/s (Virtex-4, against 400 MB/s theoretical).
- **Olivito et al., IET CDT (Virtex-5):** from 2.5 ms/MB (ICAP with on-chip memory) to 2900 ms/MB (XPS_HWICAP from Flash).
- **Liu et al., MSR-TR-2009-150:** a fully streaming DMA reached about 399 MB/s on ICAP. With compression, the effective transfer throughput reached 1203 MB/s, i.e. above the 400 MB/s ceiling of the port itself.
- **Vipin & Fahmy, CSUR 2018:** the throughput of ICAP controllers ranges from 8.48 MB/s (Xilinx's own PLB controller) to about 400 MB/s (DyRACT). PCAP on Zynq is 128 MB/s.
- **Duhem et al., IET CDT 2012:** a 97,676-byte partial bitstream on Virtex-5: 72.8 ms with xps_hwicap, 0.73 ms with FaRM, 0.54 ms with FaRM+O-RLE. **The same file, a factor of 100 in time.**
- **Ibrahim et al., TRETS 2025 (VERSATILE):** on XC7Z020, time against size is perfectly linear for three regions with an intercept of about zero: PCAP 124 MB/s, ICAP+DMA 400 MB/s, VERSATILE 1360 MB/s (ICAP at 350 MHz).
- **Agilex 5 (Intel 813773 Table 17):** on **one die group** (A5E043/052/065), only because of the design, the file varies from 3.1 to 15 MB and the AS x4 time from 220 to 350 ms. On A5E008 with AVST x16, the time for a 1, 2 and 4 MB file is **always 70 ms**.
- **Liu et al., FPL 2009 and Charaf et al., IPDPSW 2021 (RV-CAP):** the same linear relation without a fixed part; Liu's BRAM controller has a slope of exactly 400 MB/s (the ICAP ceiling). In RV-CAP a 650,892-byte file takes 156 ms with AXI_HWICAP and 1.65 ms with DMA.
- **Agilex 5 Data Sheet:** the worst-case compressed size for A5E043/052/065 is 193 Mb (24 MB); the real files of the time table are 3.1 to 15 MB, i.e. 13 to 62%, and depend only on the design.
- **AMD's official fixed part:** `TPL` (memory clearing) 4 to 5 ms on Spartan-6 and 7-series, 7.5 to 12 ms on UltraScale+; `TPOR` up to 40 to 65 ms. Meyer's fit (20 to 31 ms) is in this range.
- **UG909 (maximum port bandwidth):** 7-series: ICAP and SelectMAP 3.2 Gb/s, JTAG 66 Mb/s. UltraScale+: ICAP 6.4 Gb/s, QSPI 500 Mb/s.

## 5. Vivado experiments (studies S01 to S28)

To test all of the claims above on your own Vivado, 28 **independent** studies are defined in [`experiments/`](experiments/README.md). Each study has an explicit question, hypotheses, independent variable and controls; each point runs in a separate Vivado process; and after the run `results.csv` and a complete `report.md` are built. The published results are in [`results/`](results/) (S09 has not been run yet, because it needs a board).

| Study | Question |
|---|---|
| [S01](experiments/S01_same_device_different_rtl/README.md) | One FPGA, 8 different RTLs: size without/with compression |
| [S02](experiments/S02_same_rtl_different_devices/README.md) | One RTL on all installed devices: scaling with resources, shared die, package |
| [S03](experiments/S03_utilization_sweep/README.md) | Utilization sweep from 0 to 80%, homogeneous against heterogeneous |
| [S04](experiments/S04_bram_content/README.md) | Effect of the BRAM content (zero/constant/counter/sparse/random) |
| [S05](experiments/S05_bitstream_options/README.md) | `write_bitstream` options on one fixed design |
| [S06](experiments/S06_implementation_noise/README.md) | Implementation noise (placer directives) |
| [S07](experiments/S07_partial_reconfiguration/README.md) | DFX: partial size against RM and pblock size |
| [S08](experiments/S08_configuration_time/README.md) | Configuration time: datasheet model + `calc_config_time` |
| [S09](experiments/S09_hardware_programming_time/README.md) | (with a board, not run yet) real JTAG programming time |
| [S10](experiments/S10_floorplan_compaction/README.md) | Configuration-aware floorplan: pblock area, shape, alignment and location |
| [S11](experiments/S11_synthesis_options/README.md) | All synthesis options |
| [S12](experiments/S12_implementation_options/README.md) | All opt/power_opt/place/phys_opt/route options (+ ML-based `Auto_n`) |
| [S13](experiments/S13_timing_constraint/README.md) | Clock-constraint sweep |
| [S14](experiments/S14_real_designs/README.md) | Real IP (PicoRV32, SHA-256, AES): configuration, replication and combination |
| [S15](experiments/S15_implementation_style/README.md) | Implementation style: BRAM/LUTRAM/FF, DSP/LUT, SRL/FF |
| [S16](experiments/S16_io_clocking/README.md) | I/O, I/O standard, clocks and MMCM, UNUSEDPIN |
| [S17](experiments/S17_speed_temperature_grade/README.md) | Speed grade, temperature and voltage; xa/xq on one die |
| [S18](experiments/S18_random_doe/README.md) | Random DoE over all factors + noise floor (ML data) |
| [S19](experiments/S19_ai_guided_optimization/README.md) | **AI**: surrogate model against random search |
| [S20](experiments/S20_dfx_alignment/README.md) | Partial: pblock height and alignment, compression, reset |
| [S21](experiments/S21_all_bitstream_properties/README.md) | All bitstream properties with all allowed values |
| [S22](experiments/S22_ai_search_replicated/README.md) | Smart search against random, with 3 independent replicates |
| [S23](experiments/S23_floorplan_utilization/README.md) | Floorplan against utilization and device |
| [S24](experiments/S24_noise_under_floorplan/README.md) | Placement noise with and without a floorplan |
| [S25](experiments/S25_design_revisions/README.md) | Two versions of one design: how many frames change? |
| [S26](experiments/S26_io_placement/README.md) | Location of the I/O pins relative to the logic |
| [S27](results/S27_compressors/report.md) | Literature compressors on the generated bitstreams (`run.py compressors`, no Vivado) |
| [S28](results/S28_cafe_evaluation/README.md) | Evaluation of the cafe framework on 11 designs and 3 devices (`cafe/eval/evaluate.py`) |

Follow-up studies of the ideas (S29 to S38; offline ones published, Vivado ones waiting for the runner) are listed in [`docs/ideas_report.md`](docs/ideas_report.md).

Map of all factors and where AI helps: [`docs/factors_and_ai.md`](docs/factors_and_ai.md). ML analysis over all results: `python3 experiments/run.py ml`.

```bash
source /tools/Xilinx/Vivado/<version>/settings64.sh
python3 experiments/run.py preflight
python3 experiments/run.py run all -j 2
python3 experiments/run.py summary
# publish the results: experiments/SNN_*/results/ -> results/SNN_*/ (what was done for this repository)
python3 experiments/run.py publish all
```

## The cafe framework

[`cafe/`](cafe/README.md) turns the results of the studies into a tool. The tool starts from RTL or a synthesis checkpoint and ranks floorplans aligned with the clock regions with an analytic cost model. This model correlates strongly with the real size across designs and pblock sizes, but **within one design** it gives only an approximate ranking (median Spearman 0.58 over the 33 S28 pairs; the cheapest estimate was really the smallest in only 6 of 33 pairs). That is why cafe really implements several candidates in Vivado and chooses the smallest bitstream **without a timing violation** (WNS and WHS ≥ 0; with `--timing no-worse`, not worse than the baseline). The output includes a complete `best_pblock.xdc` (pblock, pins, IOSTANDARD and bitstream options), a confirmation run on that file, and an estimate of the configuration time.

**Evaluation (S28):** on 11 designs and 3 devices, the reduction of the compressed bitstream without a timing violation is **about 21%** (mean of 5 fresh replicates; the single selected run is 22.8%, but it is the minimum of 7 runs and slightly optimistic). Vivado's own best directive gives 4.1% on average. On the raw data of the fresh replicates, after Holm correction the difference is significant in 26 of 33 pairs (21 of 33 with Bonferroni), and the paired Wilcoxon test over all pairs gives p ≈ 6e-7. In 18 of 33 pairs the WNS of cafe's choice is lower than the baseline, but it is never negative. The gain comes from the aligned pblock, not from the pin location. The second campaign with the current code gave the same result (23.1%, difference from the first campaign p = 0.64), and the confirmation run on `best_pblock.xdc` produced the same bytes in all 33 pairs. With **fixed, scattered pins** (as on a real PCB) the saving is 24.1% too (32 pairs). The case of pins far from the logic is running. The configuration time is computed from the size, not measured on a board. Details: [`results/S28_cafe_evaluation`](results/S28_cafe_evaluation/README.md) and the [re-analysis](results/S28_cafe_evaluation/reanalysis.md).

```bash
python3 -m cafe optimize --rtl top.v --top top --part xc7a100tcsg324-1 --clock clk=10 -k 6 -j 6 -o cafe_runs/x
```

## Repository structure

```
README.md                       this file (summary of the results)
docs/
  analysis.md                   in-depth analysis of the literature, size and time model, inconsistencies, gaps
  references.md                 full list of sources, local file names, access status, code repositories
  factors_and_ai.md             map of all influencing factors -> study, and the role of AI
  slides/                       presentation slides
data/                           data extracted from documents and papers (CSV, each row with its source)
literature_analysis/            analysis of the literature data
  analyze.py                    analysis of the vendor tables -> results/analysis.txt
  benchmark_frames.py           frame analysis of the Yan/Koch benchmarks
  versatile_frames.py           frame analysis of the VERSATILE bitstreams
  review/                       literature search scripts and corpus
  results/                      outputs
tools/
  bitstream_frames.py           read-only parser of Xilinx bitstreams (FDRI, zero/unique frames, gzip/xz)
  cfgmem7.py                    7-series configuration-memory model, CRC and MFW re-packer
  simcfg.py                     configuration simulation with AMD's SIM_CONFIGE2 model in xsim
  netlist_cosim.py              co-simulation of two functional netlists (does a floorplan change the function?)
experiments/                    Vivado experiments
  README.md                     run guide
  run.py                        runner (preflight / run / report / summary / publish / ml / hw / compressors)
  summary.py                    cross-study summary -> SUMMARY.md
  common/                       build.tcl, dfx.tcl, preflight.tcl, hw_program.tcl, lib.py, studylib.py
  rtl/                          top.v, top2.v, lane.v, real_top.v, dfx_*.v, hw_top.v, third_party/ (PicoRV32, SHA-256, AES)
  ml/analyze.py                 machine-learning analysis over all results -> ml/results/
  analysis/                     offline studies and campaign reports (S27, S29, S31, S36, S37, S38)
  S01_…/ … S34_…/               each study: README.md (definition) and study.py
results/                        published results of each study and SUMMARY.md
cafe/                           configuration-aware floorplanning framework (cafe/README.md)
tests/, cafe/tests/             tests (pytest; a fake Vivado for end-to-end tests)
work/                           (not in git) raw Vivado output of each point
```

Running the literature analysis:

```bash
python3 literature_analysis/analyze.py
```

## Limitations

- The sizes of 7z007S and 7z035 come from u-boot (same die as 7z010 and 7z045 in UG585 Table 21-2); the rest of Zynq from UG585 v1.7.
- The numbers of Koch et al. (gzip and vendor devices) were read from a chart and are approximate.
- No paper was found that directly models the relation "resources ↔ full bitstream size". The definitive reference is the vendor tables and the frame structure.

## References

Full list, with DOI, local file name and access status: [`docs/references.md`](docs/references.md)

The PDF files are **not** included in this repository. Vendor documents and IEEE and ACM papers are copyrighted (several IEEE copies were also downloaded under a university license). The local file name of each source is given in `docs/references.md`.

## License

Code under [MIT](LICENSE), data and text under [CC BY 4.0](LICENSE-data). For citation: [`CITATION.cff`](CITATION.cff).
