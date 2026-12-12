# In-depth analysis: bitstream size and configuration time

This document is the analytic summary of the whole study: mechanisms, quantitative models, and the places where the sources agree or disagree. The raw data are in `data/` and `results/`, and the sources in [`references.md`](references.md).

> **How to read it (review D9):** this document was written chronologically and is a lab notebook; numbers in older sections were sometimes replaced in later sections. **The final, valid results** are collected in [`findings.md`](findings.md). Sections that were replaced are marked "outdated" at their start.

There are two kinds of evidence in this document, and they are marked everywhere:
- **[documented]:** a number that comes directly from a vendor table or a paper.
- **[analysis]:** a result computed from the data. The script of each literature analysis is in `literature_analysis/`, and the Vivado experiments are in `experiments/`.

---

## 1. Short answer

| Question | Answer | Certainty |
|---|---|---|
| One FPGA, two RTLs, without compression: does the size change? | **No**, on AMD (7-series, UltraScale/US+) and Intel (Cyclone V, Cyclone 10 GX). **Yes** on Lattice ECP5 (up to 22–25%, depending on the initialized EBRs). | High |
| One FPGA, two RTLs, with compression? | **Yes.** The amount of change depends on the type of compression (section 4). | High |
| Configuration time for one FPGA and two RTLs? | The same without compression. With compression only the size-dependent part changes; the fixed part of each device (20 to more than 500 ms) stays the same. | High |
| Does halving the resources halve the size? | **No.** The size is a function of the **physical die**, not of the declared resources of the part. | High |

---

## 2. Model of the full bitstream size

### 2.1 Structure

[documented] Full bitstream = number of frames of the die × frame length + small overhead.

| Family | Frame length | Source |
|---|---|---|
| Virtex-4 / Virtex-5 | 41 words | Sellers 2009; confirmed [analysis] on XC5VLX30 bitstreams |
| 7-series | 101 words (100 for the tiles + 1 for the clock row) | Project X-Ray; confirmed [analysis] on Zynq bitstreams |
| UltraScale | 123 words | UG570 |
| UltraScale+ | 93 words | UG570 |
| Virtex-II / Spartan-3 | depends on the device height (53 to 126 words in the benchmark) | [analysis] from the FLR register |

On UltraScale/US+ the formula `(frames × words + overhead) × 32` is bit-exact for all 43 devices, and the overhead is between 0.003% and 0.07%.

### 2.2 The size is a function of the die, not the part

[documented] Parts that share a die have exactly the same size:

| Family | Parts of the same size | Logic resources, largest to smallest |
|---|---|---|
| Artix-7 / Spartan-7 | 7S50, 7A15T, 7A35T, 7A50T | 52,160 / 16,640 LC = **3.1×** |
| Cyclone 10 GX | GX085, GX105, GX150, GX220 | about **2.6×** (from the part names) |
| Kintex UltraScale | KU025, KU035, KU040 | — |
| UltraScale+ | AU20P, AU25P, KU3P, KU5P | — |
| Cyclone II | EP2C15, EP2C20 | [analysis] the .sof file of both is 475,715 bytes |
| ECP5 | LFE5-12, LFE5-25 | 24K / 12K LUT = **2×** |

[analysis] If the largest part of each die is taken as the reference, on 7-series (12 independent dies) the bits per slice are between **1,800 and 2,700** (mean about 2,100). So the bitstream is proportional to the "die silicon".

Multivariate models (slice + BRAM + DSP + IO) give meaningless (negative) coefficients because the resources are collinear, and cannot be used. The only reliable result is this approximate ratio per slice.

### 2.3 Exceptions and conditions

| Case | Effect | Source |
|---|---|---|
| ECP5: initialized EBR | +22 to 25% even without compression | TN-02039 Table 4.1 |
| Per-frame CRC (Xilinx) | +4.3% (418,496 → 436,444 bytes) | Yan 2017, confirmed [analysis] |
| Tool version (Intel) | The "fixed" size is fixed only for one Quartus version | Cyclone V and Cyclone 10 GX Datasheet |
| `.bit` file header | A few bytes of difference (design name, date) | [analysis] Virtex-5 benchmark: 1,046,822 to 1,046,828 bytes with the same payload |

[analysis] In Koch's public benchmark, the configuration payload (FDRI) is **exactly the same** for all designs of one device:
- XC5VLX30: seven designs, all 1,045,664 bytes
- XC3S1000: five designs, all 402,384 bytes
- XC2V1000: five designs, all 510,072 bytes

[analysis] **Direct evidence from modern Vivado** (the published VERSATILE project, Vivado, XC7Z020, [`results/versatile_frames.csv`](../literature_analysis/results/versatile_frames.csv)):
- Five full configurations with different modules (Layer4-1 to Layer4-5): **all five `.bin` files are exactly 4,045,564 bytes** = 32,364,512 bits, exactly the UG585 number for 7z020. The content of the five files differs (different md5).
- Five partial bitstreams of the same region: all 1,238,308 bytes (3064 frames), despite 2092 to 2170 used slices.
- But the **content** differs a little: non-zero frames of the full file 34.9 to 35.1%, gzip 10.5 to 10.7%; in the partials, unique frames 41.0 to 41.8% and gzip 23.3 to 24.2%. So with compression a difference of a few percent appears.
- Wang 2021 also says explicitly: "No matter what the circuit function to be configured is… the configuration data describes all resources… to the same type of FPGA devices, the size of configuration data is the same", and reports 6,627,180 words (212,069,760 bits) of FDRI data for XCZU9EG.

---

## 3. Why "half the resources, half the size" does not hold

1. **Shared die:** the smaller part has the same die, and only the tool limits its use. The size is the same, with 2 to 3 times fewer resources.
2. **Resource mix:** between independent dies, BRAM, DSP, IO and transceivers grow in different ratios. For example 7A100T → 7A200T: logic 2.12×, BRAM 2.7×, bitstream 2.54×.
3. **No constant number:** the bits per declared Logic Cell are between 280 and 1,050, and even per real die slice between 1,800 and 2,700.

On ECP5, where 25, 45 and 85 have independent dies, the relation is roughly linear: payload in the ratio 1 : 1.79 : 3.37 and LUTs in the ratio 1 : 1.83 : 3.50.

---

## 4. Compression mechanism: two completely different families

### 4.1 Removing repeated frames (Xilinx `BITSTREAM.GENERAL.COMPRESS`)

[documented] Xilinx uses multiple frame write: each unique frame is written once, and the repeated copies with the MFWR command.

[analysis] On the 11 partial bitstreams of Yan's benchmark (Zynq, one fixed region with 1,035 frames) this model holds exactly:

| Module | Slice Distribution | Unique frames | Compressed with Xilinx | gzip | xz |
|---|---|---|---|---|---|
| loopback | 2.5% | 11.5% | 19.8% | 0.84% | 0.57% |
| blank | 5.1% | 11.8% | 20.8% | 0.71% | 0.47% |
| crc | 6.4% | 21.2% | 28.0% | 1.57% | 1.24% |
| fifo | 7.0% | 20.6% | 27.9% | 1.67% | 1.32% |
| des | 22.6% | 24.8% | 31.6% | 4.00% | 3.37% |
| cordic | 27.6% | 27.8% | 34.1% | 3.84% | 3.16% |
| addsub | 29.1% | 27.3% | 33.7% | 4.20% | 3.51% |
| div | 34.3% | 27.1% | 33.6% | 4.15% | 3.42% |
| dct | 63.1% | 28.0% | 34.1% | 8.95% | 7.69% |
| aes | 66.8% | 28.0% | 34.1% | 10.94% | 9.59% |
| aesi | 98.5% | 28.0% | 34.1% | 16.50% | 14.49% |

Results:
- Size compressed by Xilinx = unique frames + about 6 to 8 percentage points of MFW command overhead. This holds for all 11 modules.
- The unique frames **saturate at 290 frames (28%)** after about 25% Slice Distribution. Beyond that, the output of Xilinx compression no longer depends on the design.
- The correlation of Xilinx compression with Slice Distribution is only r = 0.69 (because of the saturation).
- Even in the fully occupied region only 71 of 1,035 frames are zero, but 745 frames are repeated. So repetition does not come only from empty frames.

Similar results in other sources:
- **Martina 2006 (XCV300):** the Xilinx tool reaches 95.5% on Cordic with 24% logic, and 57.9% on Mac1 with 3% logic. On the old Virtex the saturation is at about 96 to 100%, not 34%.
- **Sellers 2009:** a design with 2.4% of the slices still needs 10 to 21% of the bitstream, because each frame covers several slices and routing passes through more frames. The paper itself writes that when the resources are fully used, there are few similar frames and the gain of compression is minimal.
- [analysis] **Koch's full benchmark, with ≥90% LUT:** the unique frames are 66 to 88% of the total. So on a full device, multiple frame write removes at most 12 to 34%.

### 4.2 Content compression (Intel, Lattice, Versal, ZIP, LZ and arithmetic)

[analysis] Unlike 4.1, this type **does not saturate** and is roughly proportional to the amount of information in the design:
- **Zynq partial region:** correlation of gzip with LUT% r = 0.98 and with Slice Distribution r = 0.99; roughly `gzip% ≈ 0.5 + 0.23 × LUT%`.
- **Full bitstream at high utilization (XC5VLX30, 55 to 98% LUT):** gzip from 25 to 47%; correlation with LUT only r = 0.62. In this range **the design content** matters more than the utilization percentage.
- [documented] **Stefan 2008 (XC4VLX25):** after removing empty frames, 8 designs were compressed from 12.1% to 50.5% (apc6x3 method).
- [documented] **Cyclone V Handbook:** reduction of 30 to 55%, depending on the design.

### 4.3 BRAM content

- [documented] Koch 2007: the preloaded RAM data are on average about 14% of the bitstream and often have high entropy.
- [analysis, from UG380 Table 5-22] On Spartan-6, the Type 1 (BRAM) frames are from **16% (LX150) to 22% (LX4)** of the whole bitstream ([`data/amd_spartan6_bitstream.csv`](../data/amd_spartan6_bitstream.csv)). UG380 also introduces the BitGen option `INIT_SKIP`, which removes the BRAM initialization; i.e. this part is the only large "content-dependent" part that the tool allows to be removed.
- [analysis] The effect of BRAM depends on the **content** of the initialization, not on the usage percentage:
  - Spartan-3 RC5 with 100% RAM: worst gzip ratio (53%)
  - Virtex-5 SoC with 62% RAM: best ratio (25%)
- [documented] On ECP5, EBR data are not compressed at all.

---

## 5. One design on different devices

[documented] Sellers 2009, a small design on 7 Virtex-4 devices (constrained base, `-g compress`):

| Device | FX12 | LX25 | SX35 | LX60 | SX55 | LX200 | FX140 |
|---|---|---|---|---|---|---|---|
| Percent of the full bitstream | 32.9% | 21.5% | 17.7% | 17.5% | 15.8% | 14.2% | 14.2% |

Result: when the design is fixed, the compression **percentage** gets better as the device gets larger.

**[analysis] Absolute size** (Sellers' percentages × full bitstream length from UG071 Table 7-1: `(config_frames × 41 + 1312) × 4` bytes). Data: [`data/sellers_absolute_sizes.csv`](../data/sellers_absolute_sizes.csv)

| Device | Full (KB) | `-g compress` (constrained) | BCuPR (constrained) |
|---|---|---|---|
| FX12 | 582 | 191 KB | 139 KB |
| LX25 | 955 | 205 KB | 98 KB |
| SX35 | 1672 | 296 KB | 105 KB |
| LX60 | 2163 | 379 KB | 129 KB |
| SX55 | 2776 | 439 KB | 113 KB |
| FX140 | 5842 | 830 KB | 136 KB |
| LX200 | 6270 | 890 KB | 149 KB |

- The claim "the absolute size is about constant" is true only for **BCuPR** (frame removal): 98 to 149 KB on devices that differ 11 times in size.
- For Xilinx's own `-g compress` (MFW) it is **not true**: the absolute size grows 4.7 times with the device (191 to 890 KB), and about 14% of a large die remains. Reason: in MFW each empty frame still needs an address and a command, so the overhead grows with the number of frames of the die.
- Practical consequence: with standard Vivado/ISE compression, a small design on a larger device **still** has a larger bitstream; only its floor is about 14% of the die.

---

## 6. Configuration time model

### 6.1 Model

```
T  ≈  T_fixed(die)  +  S_transfer / BW_link        (if the link is the bottleneck)
T  ≥  T_fixed(die)  +  S_uncompressed / BW_CRAM     (ceiling of internal writing or decompression)
```

- `S_transfer`: the size that is actually transferred (with compression, the compressed size).
- `T_fixed`: clearing the configuration memory (house-cleaning), loading firmware (on Agilex), and startup. This part depends on the **die**, not on the design.

### 6.2 Evidence

**[analysis] Meyer 2011 (Spartan-6 LX45T):** linear fit over three sizes (1450, 920 and 314 KB):

| Mode | T_fixed | Fitted bandwidth | Nominal bandwidth | Max error |
|---|---|---|---|---|
| SPI x1 CR40 | 28.0 ms | 5.49 MB/s | ~5 MB/s | 0.4 ms |
| SPI x2 CR40 | 29.5 ms | 11.0 MB/s | ~10 MB/s | 0.0 ms |
| SPI x4 CR40 | 30.7 ms | 21.8 MB/s | ~20 MB/s | 0.2 ms |
| SPI x4 CR2 | 26.7 ms | 1.10 MB/s | ~1 MB/s | 5.2 ms |

The model holds almost perfectly. The bandwidth is about 10% above the nominal value, which agrees with the tolerance of the internal oscillator. The fixed part is about 20 to 30 ms. This explains why the time reduction is smaller than the size reduction.

**[analysis] Agilex 7 (Table 15):** the fixed part is **large and grows with the die**:

| Device | Worst-case size | T_fixed (AS x4) | T_fixed (AVST x32) |
|---|---|---|---|
| AGF008 | 293 Mb | 142 ms | 156 ms |
| AGF012/014 | 511 Mb | 220 ms | 144 ms |
| AGF019/023 | 628 Mb | 368 ms | 348 ms |
| AGF022/027 | 928 Mb | 388 ms | 365 ms |
| AGI035/040 | 1436 Mb | 488 ms | 537 ms |

Roughly `T_fixed ≈ 84 ms + 0.31 ms × Mb` (r ≈ 0.93; limited data, because Intel puts several devices in one row). The fitted AS x4 bandwidth is between 68 and 84 MB/s, against 83 MB/s nominal. Result: on Agilex a large part of the configuration time **has nothing to do with the design**.

**[documented] Other evidence:**
- **Cyclone V Table 66:** Intel's "minimum time" is exactly `bits / (width × clock)` (for example A9: table 257 ms, formula 257.2 ms). So it does not include the fixed part.
- **Koch 2007:** if the memory is slow, `d_conf = min(d_FPGA, d_MEM / r)`. But poorly compressible parts (such as BRAM init) stall the port: in the paper's example, a ratio of 49% gave only a **15%** time reduction. With fast memory, compression gives no time gain at all.
- **Versal (UG909):** decompression limits the bandwidth to 2.56 to 3.2 GB/s, so on DDR or PCIe the uncompressed image is faster.
- **Agilex:** for small files the bottleneck is decompression, and a faster interface has almost no effect.
- **Agilex 5 (Intel 813773, Table 17, PDF version):** ⚠️ **Correction:** in the previous round I had assumed that the three rows 3.1, 12.1 and 15 MB were three different devices. The PDF version shows that they are **three file sizes (three designs) on one die group** (A5E043/052/065). This is even more useful for the main question: **on one device, only because of the design**, the AS x4 configuration time varies from 220 to 350 ms. Intel says explicitly "higher logic utilization with randomized logic patterns produces larger configuration file sizes". Fit (`[analysis]`):

  | Die group | Mode | Fixed part | Slope |
  |---|---|---|---|
  | A5E005B/007B (1 to 2.3 MB) | AS x4 | 36 ms | 23 ms/MB |
  | A5E008/013 (1 to 4 MB) | AS x4 | 110 ms | 10 ms/MB |
  | A5E008/013 | AVST x16 | 70 ms | **zero** (70 ms for 1, 2 and 4 MB) |
  | A5E043/052/065 (3.1 to 15 MB) | AS x4 | 186 ms | 11 ms/MB |
  | A5E043/052/065 | AVST x16 | 110 ms | 3.4 ms/MB |

  Two results: (1) the fixed part grows with the die (36 → 110 → 186 ms in AS x4); (2) with a fast interface (AVST x16) on A5E008, the time is **completely independent of the design**, because the bottleneck is decompression and writing the same number of CRAM bits.
- **PG213 (UltraScale+ PCIe Tandem):** the times of Table 1 are exactly `bits / (16 × 50 MHz)` (AU25P: 117.7 Mb → 147.2 ms; VU9P: 611.6 Mb → 764.5 ms) and explicitly **do not include TPOR**; so, as for Cyclone V, they are only the transfer part. The more important point: Tandem Stage 1 is about constant on three devices that differ 5.2 times in size (14.4 to 17.6 Mb), because the size of a **partial** bitstream is a function of the region, not the die. ([`data/amd_tandem_pg213.csv`](../data/amd_tandem_pg213.csv))
- **AMD's official fixed part (datasheets, [`data/amd_powerup_timing.csv`](../data/amd_powerup_timing.csv)):**

  | Family | `TPL` (memory clearing, max) | `TPOR` (min/max) | Internal CCLK tolerance |
  |---|---|---|---|
  | Spartan-6 (DS162) | 4 ms (-1L: 5) | 5 / 30 to 40 ms | ±50% |
  | Artix/Kintex/Virtex-7 (DS181–183) | 5 ms | 10 / 50 ms | ±50% |
  | Kintex UltraScale+ (DS922) | 7.5 ms (KU19P: 8.5) | 0 / 65 ms (with POR_OVERRIDE: 5 / 15) | ±15% |
  | Virtex UltraScale+ (DS923) | 8.5 ms (VU19P: **12**) | 0 / 65 ms | ±15% |

  - `TPL` (clearing the configuration memory) grows with the die (the largest dies have separate values) but is small. The larger part is `TPOR`, which depends on the supply ramp, not on the design.
  - Meyer's fit on Spartan-6 (20 to 31 ms fixed) is **inside the official range** `TPOR + TPL` (about 5 to 44 ms). ✅
  - Meyer's fitted bandwidth was about 10% above nominal; the ±50% tolerance of the internal CCLK of Spartan-6 fully explains this. On UltraScale+ the tolerance is ±15%, so the time prediction is more exact.

### 6.3 System path (partial reconfiguration)

| Study | Finding |
|---|---|
| Papadimitriou 2011 | CF to PPC: 0.33 MB/s, against 64 MB/s theoretical. "The throughput cannot be computed only from the port bandwidth." |
| Claus 2008 | Xilinx's own OPB HWICAP controller: 4.8 to 5.1 MB/s; PLB ICAP: 89.9 MB/s (V2P) and 295.4 MB/s (V4) |
| Olivito | 2.5 to 2900 ms/MB (about a factor of 1000) |
| Liu 2009 | Fully streaming DMA: about 399 MB/s; with compression, effective throughput up to 1203 MB/s |
| Beckhoff 2014 | 73 to 97 MB/s; the compression ratio correlates with logic and routing utilization |
| Duhem 2012 (IET CDT) | Virtex-5, partial 97,676 B: xps_hwicap 72.8 ms (1.3 MB/s) → FaRM 0.73 ms (128 MB/s) → FaRM+O-RLE 0.54 ms; with preload and ICAP at 200 MHz: 800 MB/s. So **one bitstream, a factor of 100 in time** only because of the controller. |
| Bonamy 2012 (UPaRC, DATE) | ICAP 362.5 MHz: 1.44 GB/s for 247 KB but 1.14 GB/s for 6.5 KB (78.8% of theoretical) → fixed overhead of about 1 µs per reconfiguration |
| **Ibrahim 2025 (VERSATILE, TRETS)** | XC7Z020, three regions (534, 799, 1238 KB). Fit `[analysis]`: PCAP 124 MB/s, ICAP+DMA 400 MB/s, VERSATILE 1360 MB/s; **intercept about zero in all three** (0 to 0.05 ms). So in partial reconfiguration the time is exactly proportional to the size, and the fixed part of a full configuration does not exist. |

---

## 7. Inconsistencies and subtleties

1. **"The size is constant"** is true only for a full bitstream, without compression, with one fixed set of options and one tool version. ECP5 is an exception even under these conditions.
2. **The Agilex size table** is worst-case. A real file can be several times smaller: AGF008 with a worst case of 293 Mb (about 36.6 MB) appears in the time table with files of 10.7 and 19.5 MB.
3. **The saturation of Xilinx's own compression** differs between generations: old Virtex about 96 to 100% (Martina), Zynq in a partial region about 34% (Yan). Hypothesis: on 7-series the BRAM content data are on a separate bus, and in a region without initialized BRAM they produce many identical frames. This is **not confirmed**.
4. **Utilization is a weak indicator** of compression in the high range (r = 0.62), but a strong indicator over the whole range (r ≈ 0.98). ⚠️ The Iša 2017 data (section 11.3) show that this correlation does not hold between **heterogeneous** designs.
5. **In Dandalis's table**, the size of FFT-256 is 30 bits less than the other designs on the same device, which is probably a typo.

---

## 8. Code and data published with papers

| Repository | Paper / use | Status |
|---|---|---|
| [jian1/lossless-compression-decoders](https://github.com/jian1/lossless-compression-decoders) | Yan et al., TVLSI 2017 (reference [45] of the paper). Contains 28 full bitstreams of Koch's benchmark (ReCoNets) and 33 partial bitstreams | ✅ available; used in this analysis |
| [FPGA-Research-Manchester/byteman](https://github.com/FPGA-Research-Manchester/byteman) | Manev, Powell, Mätas, Koch, *byteman: A Bitstream Manipulation Framework*, FPT 2022. Supports 7-series, UltraScale and UltraScale+ | ✅ available |
| [vipinkmenon/zycap](https://github.com/vipinkmenon/zycap) | ZyCAP (Vipin & Fahmy), PR controller for Zynq | ✅ available |
| [f4pga/prjxray](https://github.com/f4pga/prjxray) | Documentation of the 7-series frames | ✅ available |
| [f4pga/prjuray](https://github.com/f4pga/prjuray) | UltraScale+ documentation | ✅ available |
| [YosysHQ/prjtrellis](https://github.com/YosysHQ/prjtrellis) | ECP5 bitstream documentation | ✅ available |
| [Ravenslofty/mistral](https://github.com/Ravenslofty/mistral) | Cyclone V bitstream | ✅ available |
| [Xilinx/RapidWright](https://github.com/Xilinx/RapidWright) | AMD's official tool for working with designs and bitstreams | ✅ available |
| GoAhead (Beckhoff, Koch) | On the [University of Oslo site](https://mn.uio.no/ifi/english/research/projects/cosrecos/goahead), not GitHub | 🟡 |
| DyRACT (Vipin & Fahmy, FPL 2014), BitMan (Pham, Horta, Koch) | No public repository found | ❌ |
| reconets.de (Koch's benchmark) | The original site is not available; the files are in Yan's repository | 🟡 |

---

## 9. Gaps and the data needed to close them

| Gap | What is needed |
|---|---|
| ~~Absolute compressed size in Sellers~~ | ✅ closed with UG071 (section 5) |
| ~~Confirm 41 words for XC5VLX30~~ | ✅ closed with UG191 |
| ~~Official house-cleaning of Spartan-6~~ | ✅ closed with DS162 (section 6.2) |
| ~~Mapping of the Agilex 5 time table~~ | ✅ closed with 813773; the previous interpretation was corrected |
| ~~TPOR/TPL on 7-series and UltraScale+~~ | ✅ closed with DS181–183 and DS922/923 |
| `TPL` per device on 7-series (is it the same for 7A12T and 7V2000T?) | The datasheet gives only a maximum of 5 ms; a measurement is needed |
| The 34% saturation on Zynq: does it come from the BRAM content frames? | Study S04 in `experiments/` |
| The real configuration time of two RTLs on one modern device (not from a table) | Measurement on hardware, for example with the DONE pin and an oscilloscope |

---

## 10. Further literature (deeper search)

| Source | What it says | Access status |
|---|---|---|
| **PG213** – UltraScale+ PCIe Integrated Block, table *Example Bitstream Size and Configuration Times* | Full size of AU25P/KU15P/VU9P, and Tandem Stage 1 about constant (section 6.2) | ✅ web |
| **UG909 v2022.1**, section *Configuration Time* | "The speed of configuration is directly related to the size of the partial BIT file"; port bandwidths: ICAP/MCAP 6.4 Gb/s (SSI: 4.0), QSPI 500 Mb/s, JTAG 66 Mb/s (SSI: 20) | ✅ (version 2026.1 in the folder) |
| **Lai et al. 2025**, *An Improved LZO Compression Algorithm for FPGA Configuration Bitstream Files*, CMC 82(2), DOI 10.32604/cmc.2025.058688 | Improved LZO on XC7VX690T, XC7K325T, XC5VFX130T, XC4VX55; compression ratio below 50%; code not published | ✅ open access |
| **Iša & Matoušek**, DDECS 2017 | Section 11.3 | ✅ in the folder |
| **Ibrahim, Pillement, Pinna, Le Nours**, *VERSATILE*, ACM TRETS 18(3) 2025 | Section 11.1 | ✅ in the folder + GitLab repository |
| **PRCC** (Papadimitriou, TUC) | Web calculator of the P1 model; inputs: memory type, bus, cache, partial size | ✅ web |
| **Wang, Kang, Feng, Li, Wu, Xing**, *Lossless Compression of Bitstream Configuration Files: Towards FPGA Cloud*, IEEE ISPA/BDCloud 2021, DOI 10.1109/ISPA-BDCloud-SocialCom-SustainCom52081.2021.00192 | Section 11.2 | ✅ in the folder |
| **Duhem, Muller, Lorenzini**, IET CDT 6(2) 2012, DOI 10.1049/iet-cdt.2011.0033 | Section 11.4 | ✅ in the folder |
| **Bonamy et al.**, *UPaRC*, DATE 2012 | 1.433 GB/s without compression; X-MatchPRO 74.2% saving | ✅ web (DATE archive) |
| **Abdelhadi & Lemieux**, *Configuration Bitstream Reduction … by Enumerating LUT Input Permutations*, ReConFig 2011 | Removes ⌊log₂(k!)⌋ bits from each LUT (6-LUT: 14% of the LUT bits); says "the majority of the configuration bits are dedicated for routing" | ✅ web |

[analysis] None of the new sources contradicts the main result: the full uncompressed size is a function of the die; the partial size a function of the region; and every compression (MFW or LZ) depends on the design.

---

## 11. In-depth analysis of the new papers

### 11.1 VERSATILE (Ibrahim et al., TRETS 2025) + code repository

- [documented] Table 6: five LeNet modules with 2092 to 2170 slices in a region of 2400 slices: "Since all RMs are part of the same RR, the size of all partial bitstreams is identical, totaling 1,238,312 bytes, even if not all resources are used."
- [documented] Table 1: a region of the **same shape and location** (500 slices, 10 BRAM) is 382,172 bytes on Artix-7 100T and 564,988 bytes on Kintex-7 325T. So even a partial bitstream depends on the column layout and the clock-region height of the die, not only on the number of resources.
- [analysis] Time against size (Table 4) is perfectly linear with a zero intercept (section 6.3).
- [documented] Energy per KB: PCAP 0.748, ICAP+DMA 0.404, VERSATILE 0.366 µJ/KB. So the reconfiguration energy also scales with the bitstream size (i.e. the region).
- [documented] ICAP above 350 MHz hangs on some boards (PYNQ); the practical ceiling is 1.4 GB/s.
- **Repository:** [gitlab.univ-nantes.fr/…/versatile-very-fast-partial-reconfiguration-controller](https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller) (417 MB). The README is practically empty, but the Vivado project file contains **10 real bitstreams**, analysed in section 2.3.

### 11.2 Wang et al., ISPA 2021 (FPGA Cloud)

- [documented] 8 different designs (partitions of one CNN) on ZCU102: **all 25.2 MB**; after compression 5.53 to 5.92 MB (ratio of the data part 21.9 to 23.5%).
- [documented] 8 designs on Alveo U280: **all 44.3 MB**; compressed 10.27 to 11.14 MB (23.2 to 25.1%).
- [analysis] The spread of the compressed size between designs is about ±4%; but these designs are all partitions of one network and probably have similar utilization. So these data are a **lower bound** of the diversity, not a general sample.
- [documented] The `.bit` file has three parts: header (name, device, date), data, and tail (a few `0x20000000` for the startup clock). Header and tail are negligible.
- [documented] On a 10 Mbit/s network, sending 8 files goes from 201.6 s → 87.2 s (including compression and decompression time). In cloud use, the **network transfer** is the bottleneck, not the configuration port.
- [documented] On Spartan-3, Virtex-II and Virtex-5 it is up to 39.5% better than 7 algorithms (RLE, LZSS, Huffman, gzip, MH-RLE). The code is not published.

### 11.3 Iša & Matoušek, DDECS 2017

- [documented] 7 full Virtex-7 bitstreams (690T and 580HT). Best 16-bit LZSS ratio:

  | Design | Utilization | LZSS ratio |
  |---|---|---|
  | FIR | 96.7% DSP | **0.03** |
  | S100G1 | 34.9% LUT | 0.39 |
  | DES | 84.8% LUT | 0.41 |
  | S10G8 | 34.9% LUT | 0.46 |
  | H10G10 | 48.4% LUT | 0.47 |
  | JPEG | 85.7% LUT | 0.48 |
  | H100G2 | 53.6% LUT | 0.51 |

- [analysis] **These data look inconsistent with the r ≈ 0.98 correlation obtained from Yan's benchmark:** DES with 85% LUT compresses better than H100G2 with 54%, and FIR with 97% DSP becomes about 30 times smaller. Explanation: the utilization percentage counts only the number of resources, not the **diversity of the content**. DES and FIR are several **identical** copies of one IP (repetition → good compression); the H/S designs are real heterogeneous applications with PCIe and DMA. So the summary is corrected: utilization is a good predictor only when the designs are of one kind (like Yan's modules in one region).

### 11.4 Duhem, Muller, Lorenzini, IET CDT 2012

- [documented] Three modules in a 590-frame region on Virtex-5: AES encoder, AES decoder and a black box (empty), **all three 97,676 bytes**. [analysis] Confirmed: 590 × 41 × 4 = 96,760 bytes + overhead.
- [documented] O-RLE saving: decoder 23.4%, encoder 31%, black box **90.8%**. ZIP: 57, 67.6 and 97.3%. So with compression, an empty region is 8 to 10 times smaller than a full region.
- [documented] The BRAM content comes at a separate frame address and **at the end of the bitstream**; since it is often zero, compression is high at the end and ICAP becomes the bottleneck. This directly supports the guess in section 7 (item 3) about the role of BRAM in the saturation of compression.
- [documented] Cost model: `t = latency + t_burst × ⌈N/N_burst⌉ …`; with compression only a **lower and upper bound** can be computed, because the time depends on the **location** of the compressed data in the file, not only on the compression ratio.
- [documented] It criticizes Papadimitriou's model: a difference of 30 to 60% from measurement. Its own model is "excellent" without compression.
- The code is not published.

### 11.5 UG116 (Device Reliability Report)

- [documented] CRAM soft-error rate per Mb: from 263 FIT/Mb (Virtex-4) to 5 (UltraScale+) and 0.25 (Versal).
- [analysis] Side consequence: because the number of CRAM bits is a function of the die, the **raw upset rate** is also a function of the die and has nothing to do with the RTL; only the number of "essential bits" (whose upset really has an effect) depends on the design. This is the same duality of "fixed container, variable content".

### 11.6 Corrected summary

1. **Uncompressed size:** with one tool and one device, constant for every RTL. This time also confirmed with 10 real Vivado bitstreams.
2. **Partial size:** a function of the shape and location of the region on the same die; a region of the same size on another die has another size (VERSATILE: 382 against 565 KB).
3. **Compressed size:** depends on the design; from 3% (repeated design) to more than 50%. **Utilization alone is not a reliable predictor**; diversity and repetition of the content matter more.
4. **Full configuration time:** `TPOR + TPL + S/BW` (+ firmware and decompression on Intel). The fixed part grows with the die. With a fast interface on Intel, the time may be completely independent of the design.
5. **Partial time:** about pure `S/BW` with a zero intercept; BW depending on the controller from 1.3 MB/s to 1.4 GB/s (a factor of 1000).

---

## 12. Third round: ZyCAP, Liu 2009, RV-CAP, UG1085 and the Agilex 5 datasheet

### 12.1 UG1085 (Zynq UltraScale+ TRM, v2.5) – Table 11-10

- [documented] PL bitstream length for 29 ZU+ parts ([`data/amd_zynq_usplus_bitstream.csv`](../data/amd_zynq_usplus_bitstream.csv)). A US+ frame is 93 words and the overhead 515 words.
- [documented] AMD's official sentence: "compressed bitstreams can change in size between design iterations, adequate memory should be reserved for the full uncompressed bitstream". So AMD itself confirms that the compressed size is a function of the design and the uncompressed size is not.
- [analysis] **Shared die between FPGA and MPSoC:** ZU17/ZU19 and KU15P are all three 290,744,896 bits (97,691 frames); ZU6 and ZU9 are both 212,086,240 bits. So the PL of an MPSoC is the same die as a standalone FPGA.
- [analysis] **Cross-check:** Wang 2021 reports 6,627,180 words of FDRI data for ZCU102 (ZU9EG); UG1085 gives exactly this number for the Configuration Array Size.
- [analysis] **Internal inconsistency of the document** (as in UG071): for ZU4/ZU5, `frames × 93` is 1,948,908, not 1,948,939, and neither matches 61,269,888 bits. For ZU1 and ZU42/63–67, the bit count is exactly `array × 32`, i.e. the 515-word overhead is not counted. The other 21 rows are fully consistent. These columns are flagged in the CSV.
- [analysis] The PG213 numbers (Mb) are actually **Mibit**: KU15P: 290,744,896 / 2²⁰ = 277.3 and VU9P: 641,272,864 / 2²⁰ = 611.6.

### 12.2 ZyCAP (Vipin & Fahmy, IEEE ESL 2014) + repository

- [documented] "a full Zynq bitstream would be **4,045,564 Bytes**" (XC7Z020, PlanAhead 14.6, year 2014).
- [analysis] **The same number** in the 10 Vivado 2025 bitstreams of the VERSATILE repository (section 2.3) and in UG585. So the full uncompressed size **did not change** over 11 years and two different tools (ISE/PlanAhead and Vivado). So the tool-version effect seen on Intel is not seen on AMD 7-series.
- [documented] Partial for a PRR with 2300 CLB, 60 DSP and 50 BRAM: 1,018,080 bytes.
- [documented] Throughput on Zynq: AXI_HWICAP 19 MB/s, AXI_HWICAP+DMA 67, PCAP 128, ZyCAP 382 MB/s (95.5% of the ICAP ceiling).
- **Repository:** [archntu/zycap](https://github.com/archntu/zycap) (reference [9] of the paper; available) and [vipinkmenon/zycap](https://github.com/vipinkmenon/zycap).

### 12.3 Liu, Kuehn, Lu, Jantsch (FPL 2009)

- [documented] Virtex-4 FX20, 5 controllers, 4 partial sizes (7.7 to 82 KB). Mean throughput: OPB HWICAP without cache 0.61, XPS with cache 19.1, DMA 82.1, MST 234.5 and BRAM 332 to 371 MB/s.
- [analysis] Linear fit of time against size:

  | Controller | Slope (bandwidth) | Intercept |
  |---|---|---|
  | DMA HWICAP | 82.8 MB/s | 2 µs |
  | MST HWICAP | 235 MB/s | 0.3 µs |
  | BRAM HWICAP | **400 MB/s** (exactly the ICAP ceiling of 32 bits × 100 MHz) | 8.6 µs |

  The same result as VERSATILE: in partial reconfiguration the fixed part is negligible (microseconds) and the time is `S/BW`.
- [documented] **Important point in footnote 1:** "we fit the PR region in the same rectangular area… However the sizes of partial bitstreams vary a little due to the difference of design implementation". In the same region, the size varied from 74.6 to 81.9 KB (about 10%).
- [analysis] This differs from modern Vivado (VERSATILE: five modules, exactly the same size). Likely explanation: in the old ISE/EAPR flow for Virtex-4, the partial bitstream wrote only the **used** frames; in Vivado the whole pblock (all frames) is written. **This is not confirmed**, and the paper does not say the exact source of the difference.

### 12.4 RV-CAP (Charaf, Kamaleldin, Thümmler, Göhringer, IPDPSW 2021)

- [documented] Kintex-7 325T (Genesys2), Vivado 2019.1, a region of 3200 LUT, 6400 FF, 20 DSP, 30 BRAM: partial **650,892 bytes**.
- [documented] The same file: AXI_HWICAP with the Ariane processor 156.45 ms (4.16 MB/s; with loop unrolling 8.23 MB/s) against RV-CAP with DMA 1.65 ms (398 MB/s). **A factor of 95** for one bitstream.
- [documented] Decision time 18 µs; negligible against the reconfiguration time.
- No public code was found.

### 12.5 Agilex 5 Device Data Sheet (813918, 2026.10.28)

- [documented] Table 117: **worst-case compressed** size: A5E005/007 38 Mb, A5E008/013 62 Mb, A5E028 98 Mb, A5E043/052/065 193 Mb, A5D051/064 255 Mb, A5D110/130/160 598 Mb.
- [analysis] Comparison with the real files of Table 17 (813773):

  | Die group | Worst case | Files of the time table | Ratio |
  |---|---|---|---|
  | A5E005/007 | 4.75 MB | 1 to 2.3 MB | 21 to 48% |
  | A5E008/013 | 7.75 MB | 1 to 4 MB | 13 to 52% |
  | A5E043/052/065 | 24.1 MB | 3.1 to 15 MB | 13 to 62% |

  So on Agilex 5, where compression is always on, **the file size on one device depends on the design by up to 5 times**.
- [documented] Table 112, POR delay: normal mode 11.5 to 20.2 ms; AS Fast 1.5 to 7.6 ms. [analysis] The time of Table 17 is measured from the rise of nSTATUS (i.e. **after** POR); so the fitted fixed part of 36 to 186 ms is SDM firmware loading and CRAM initialization, and POR must be added to it.

### 12.6 Final picture of throughput (all papers)

| Path | Throughput | Source |
|---|---|---|
| OPB HWICAP, PowerPC without cache | 0.6 MB/s | Liu 2009 |
| xps_hwicap | 1.3 MB/s | Duhem 2012 |
| AXI_HWICAP on Ariane | 4 to 8 MB/s | RV-CAP 2021 |
| AXI_HWICAP on ARM | 19 MB/s | ZyCAP 2014, VERSATILE 2025 |
| PCAP (Zynq-7000) | 124 to 128 MB/s | ZyCAP, VERSATILE |
| ICAP + DMA at 100 MHz | 380 to 400 MB/s | ZyCAP, RV-CAP, Liu, VERSATILE |
| Overclocked ICAP (200 to 362 MHz) | 800 to 1433 MB/s | FaRM, UPaRC, VERSATILE |

[analysis] **A range of 2400 times** in throughput for one fixed bitstream. So in partial reconfiguration the controller affects the time much more than the RTL. The RTL acts only through the region size (and, with compression, the content).

---

## 13. Configuration energy (literature)

| Source | Device / mode | Time | Energy / power |
|---|---|---|---|
| Qian 2026 (arXiv 2407.12027) | XC7S15, full configuration, QSPI 66 MHz + compression | 36.15 ms (fixed setup 27 ms) | 11.85 mJ; ~328 mW mean; setup ~288 mW |
| Qian 2026 | XC7S15, SPI x1, 3 MHz, without compression | ~1.5 s | 475.6 mJ (40 times) |
| Qian 2026 | XC7S25, best setting | 38.09 ms | 13.75 mJ |
| Nafkha & Louet (arXiv 1701.08849) | XC5VLX50T, full with JTAG / partial with ICAP | 3.8 s / 324 µs | ~220 mW / ≤ 160 mW extra |
| Liu 2010 (ASAP) | Virtex-5, partial 190 KB, ICAP 318 KB/s | 0.5 s | 0.35 J; power during PR ≈ base power |
| Bonamy 2012 (ReConFig) | XC5VLX50T, partial 227,700 B | 422 ms | 7.97 to 10.41 mJ; ~20 mW controller |
| VERSATILE 2025 / UPaRC 2012 | Zynq / Virtex-5, partial | — | 0.37 to 0.75 / 0.66 to 30 µJ/KB |

[analysis]
1. **Energy ≈ power (about constant) × time.** The power during configuration is close to the base power of the chip (Liu: 0.607 against 0.604 W). So the energy behaves like the time: `E ≈ P_setup·T_fixed + P_load·S/BW`.
2. **The fixed part has a large share:** in Qian, the 27 ms setup (inside the `TPOR + TPL` range of DS181 and Meyer's fit of 20 to 31 ms) at ~288 mW is about **7.8 mJ of 11.85 mJ** and has nothing to do with the design. Compression only reduces the load share (~4 mJ).
3. **XC7S6 and XC7S15 share a die** (UG470: both 4,310,752 bits). So their configuration energy is the same, and the advantage of XC7S6 in Cichiwskyj 2020 comes from the operating power, not from configuration.
4. **Effect of the RTL on the power during partial reconfiguration:** Bonamy showed that at a fixed size the energy varies between 8 and 10.4 mJ (±13%). The cause is power surges when BRAM/logic become active and the power difference of the module before and after. This is the only RTL effect on energy that has been seen at a fixed size.
5. **Gap:** no source has measured the full configuration energy for several RTLs on one device or for several devices at once. This needs a measurement on a board (proposed study S09).
6. **Without a board:** in no paper does the configuration power come from simulation alone; "simulation" in these papers means models with measured coefficients. Details, and study S37 (AMD's `SIM_CONFIGE2` model in xsim for the cycles to DONE and the acceptance of the files): [`config_time_energy_simulation.md`](config_time_energy_simulation.md).


## 14. Experimental results of S01 to S08 (Vivado 2025.2.1)

All results and reports are published in [`results/`](../results/SUMMARY.md). Each study can be rebuilt with `python3 experiments/run.py run SNN`.

### 14.1 One FPGA, different RTL

- **Without compression, the size is completely constant.**
  - S01: 8 designs, 8 distinct md5, all 2,192,012 B; exactly the UG470 number for xc7a35t.
  - The same result was seen in S03 (22 points, xc7a100t, all 3,825,788 B), S04, S06 and the full bitstreams of S07.
- **With compression, the size varies by a factor of 6.7:**
  - from 205,668 B (empty design) to 1,381,216 B (65% LUT).
  - The correlation with the share of non-zero frames is r = 1.00, and with LUT% only r = 0.92.
- **Consequence:** the real variable is "the number of frames that the design touches", not the amount of logic.

### 14.2 Utilization sweep (S03, xc7a100t)

- **Compression floor:** the empty design is 363,508 B, i.e. 9.5% of the full bitstream.
- **Step-wise growth:**
  - Up to about 42% LUT, the size grows in steps (r = 0.95 and 0.94).
  - For example in the homogeneous design, from 16.8% to 25.2% LUT the size only goes from 44.7% to 46.0%. The placer fills the columns one by one.
- **Saturation:**
  - From about 42% LUT on, the MFW ratio stays at **72 to 73%**, although the logic doubles up to 67 to 72% LUT.
  - The non-zero frames stay at about 68%. The other frames (BRAM, IO, clock) are never touched.
- **gzip behaves differently:**
  - gzip on the FDRI data is perfectly linear: `0.004 + 0.0036 × LUT%`, with R² = 0.999.
  - gzip sees the entropy inside a frame, but MFW only whether the whole frame is zero or repeated.
- **Homogeneous against heterogeneous:**
  - The homogeneous design compresses 2.9 percentage points better on average (MFW), and 0.5 points with gzip.
  - The effect is real but smaller than Iša's claim.

### 14.3 Different devices (S02, 40 devices)

- **13 shared-die groups** with the same size despite different resources were found. Some examples:

  | Devices | Size | LUT ratio |
  |---|---|---|
  | 7S6 and 7S15 | 538,844 B | 2.1 times |
  | 7A15T, 7A35T and 7A50T, and 7S50 | 2,192,012 B | 3.1 times |
  | AU20P, AU25P, KU3P and KU5P | 15,431,132 B | — |

- **The package** has no effect.
- **The answer to "half the resources → half the size?" is no:**
  - the size depends on the die, not on the resources declared as active.
  - even between dies, the size ratio is not equal to the LUT ratio.
- **Three inconsistencies in UG1085** (ZU1EG, ZU4EV and ZU5EV):
  - Vivado agrees with the frame columns of the document, not with the length column.
- **The compression floor is much higher on UltraScale+:**
  - the same small design is between 27 and 45% on US+, and between 12 and 20% on 7-series.

### 14.4 BRAM content (S04, xc7a35t)

- The cost of each RAMB36 in the compressed bitstream has two parts:
  - **"use"** (column and routing): about 8 to 9 KB.
  - **"content"** (non-zero data): **8,277 B**, perfectly linear.
- Sparse content (1 word in 16) is exactly the same size as random, because MFW only sees whole frames.
- Random content in 32 banks takes 12.7% of the full bitstream (Spartan-6 in UG380: 16 to 22%).

### 14.5 Bitstream and implementation options

- **Bitstream options (S05):**
  - PERFRAMECRC makes the size 4.84% larger and DEBUGBITSTREAM 2.96%.
  - Encryption, USERID, CONFIGRATE, SPI and 32-bit addressing do not change the size.
- **Place directives (S06):**
  - Vivado is **deterministic**: 6 of 7 directives gave byte-for-byte identical bitstreams.
  - `AltSpreadLogic_high` made the compressed size **16%** larger.
  - So the "placement decision" alone is a large lever. This motivates S10 (configuration-aware floorplanning) and S19 (smart search).

### 14.6 Partial and configuration time

- **DFX (S07):**
  - In each pblock, all RMs (and the blank) have byte-for-byte identical partial sizes.
  - The size grows only with the number of frames of the region: 660, 804 and 1,766 frames.
- **`calc_config_time` (S08) is exactly the datasheet model:**
  - Model: `TPL + bits/(width·f)`.
  - Fit: `1.011 × model − 0.9 ms`, with R² = 1.000.
- **How much of the size reduction does compression carry over to time?** The faster the interface, the larger the share of the fixed `TPL`:

  | Interface | Share of the size reduction that becomes a time reduction |
  |---|---|
  | SPIx1 | 99% |
  | SPIx4 | 97% |
  | BPI16 | 89% |
  | SelectMAP32 | 74% |

  Example: xc7a35t with SPIx1 goes from 270.7 to 110.3 ms, and with SelectMAP32 from 10.5 to 7.2 ms.

### 14.7 Summary of the two main questions

1. **On a fixed FPGA:**
   - the bitstream size and the configuration time **without compression are independent of the RTL**.
   - with compression (or a partial with dependent content) they depend on **the number of touched frames**. This number grows with utilization up to about 40% and then saturates. The size is between 9.5% and about 73% of the full bitstream.
2. **Across FPGAs:** the size scales with the **die**, not with the resources. Parts that share a die, with 2 to 3 times different resources, have exactly the same size.

Studies S10 to S21 (list in [`factors_and_ai.md`](factors_and_ai.md)) measure the share of each implementation factor in this "number of frames".

## 15. Results of S10: configuration-aware placement (floorplan)

Data: [`results/S10_floorplan_compaction`](../results/S10_floorplan_compaction/report.md). On xc7a100t with three designs (5% and 12% LUT, and mixed with DSP and BRAM), and on xczu3eg. RTL, synthesis and all settings were fixed; only the pblock constraint changed.

### Compressed bitstream

| Design | Free (Vivado default) | Best pblock | Reduction | Misaligned pblock (shifted by half a CR) |
|---|---|---|---|---|
| l05 (5%) | 757,376 B | 574,652 B (full device height, 8 columns) | **−24.1%** | 798,396 B (+5.4%); shifted half height: 1,031,980 B (+36%) |
| l12 (12%) | 1,185,424 B | 748,972 B (fill 0.9, one CR) | **−36.8%** | 1,239,036 B (+4.5%) |
| mix (DSP and BRAM) | 988,084 B | 598,012 B (fill 0.9, one CR) | **−39.5%** | shifted half height: 1,179,096 B (+19%) |
| xczu3eg (5%) | 2,016,644 B | 1,783,568 B (full height) | **−11.6%** | 1,909,744 B (−5.3%) |

- **The mechanism was confirmed:**
  - The compressed size correlates with the number of (column × clock region) touched by placement with r = 0.995 to 0.998, and with the non-zero frames with r = 1.000.
  - It does not correlate with LUT (r between −0.52 and +0.72), because LUT is constant at all points.
- **Alignment is decisive:**
  - Equal area but misaligned: 37 to 54% larger than aligned, and even worse than free placement.
  - Short and wide (half a CR): 13 to 15% larger than one full CR.
- **The pblock location is not without effect** (H6 rejected):
  - The second CR row in l12 was 26% larger.
  - Cause: heterogeneous columns (IO, clock, BRAM) in that row, which make the pblock wider.
- **Timing cost:**
  - With fill up to 0.7 it is small or zero. In l05, WNS even improved (3.69 → 4.14 ns).
  - With fill 0.9 in l12, WNS dropped from 3.18 to 0.67 ns (still positive).
  - Power did not change (less than 2%).
- **UltraScale+:**
  - The same direction, but the effect is smaller (−12%).
  - Cause: the compression floor on US+ is large (about 27% for an empty device), so the share of the logic frames is smaller.
- **CONTAIN_ROUTING:**
  - In a pblock next to the edge of the device, it made the design unroutable (2 of 3 cases).
  - In l12 it gave only 2%.

**Result:** with one simple placement constraint aligned with the clock-region rows, the compressed bitstream and the configuration time of the same RTL drop by 12 to 40%, without a timing violation. Vivado's default placement touches 1.3 to 1.7 times more column×CR.

## 16. Results of S19 (version 1 of the AI search): an instructive negative result

Data: [`results/S19_ai_guided_optimization`](../results/S19_ai_guided_optimization/report.md). xc7a35t, design with 30% LUT, 8 rounds × (4 AI + 4 random).

**Result:**

| Method | Best compressed size | Relative to the default (717,532 B) |
|---|---|---|
| Random | 612,964 B | −14.6% (with a full-height pblock, fill 0.9) |
| AI | 702,708 B | −2.1% |

So AI was **worse** than random search.

**Causes:**

1. **Surrogate model:** scikit-learn was not visible from the virtualenv, so AI worked with kNN. There was also a bug in detecting the system Python; both were fixed.
2. **Search space:**
   - For a 30% design on xc7a35t, most random pblocks were geometrically impossible (12 points with "device too small").
   - Their penalty taught the model that "pblock is bad", and AI stopped trying floorplans. Yet according to S10 this is the main lever.
3. **Statistics:** one run is an anecdote, not statistics.

**Version 2 (S22):** random forest, a 12% design, a feasibility pre-check for both methods, and 3 independent replicates.

Methodological lesson: "AI helps" depends on the quality of the search space and on how infeasible points are handled. This negative result is itself reportable.

## 17. Results of S11 to S22 and the machine-learning analysis (886 more implementations)

All reports are in [`results/`](../results/). In all 11 7-series studies, the **uncompressed** size stayed constant at all points (H1 ✅ everywhere). So everything below is about the **compressed** size, and therefore the configuration time.

### 17.1 Central finding: placement noise is large, and the footprint explains it

- **S18, replicates with different seeds:**
  - 12 runs with exactly the same configuration, only a different seed (constants inside the RTL, with LUT constant at 5,140 to 5,220).
  - The compressed size spread from **733,452 to 1,234,152 B**: **CV = 18.6%, range 68%**.
  - **Caveat (review M5):** the `SEED` parameter in `lane.v` with `HETERO = 1` changes the constants `ROT`, `TAPS` and `CONST`, so each replicate is a different netlist. This 68% is "design + placement" noise, not only placement. With a fixed netlist (S28 replicates, by loosening the clock) the CV of the size without a floorplan is 4.2% on average and 14% at most.
  - The placement column×CR changed in step with it, from 33 to 60.
- **S17, speed and temperature grades of one die:**
  - The uncompressed bitstream was the same.
  - The compressed size differed by 11 to 65%, for the same reason.
- **Result:**
  - Vivado's default placer spreads the logic over the columns in an unpredictable way.
  - Small changes in the input move the compressed size by up to 70%.
  - An aligned floorplan (S10) both reduces the mean and controls this spread.
  - Any single-run comparison between settings (for example "directive X is better") is invalid without controlling this noise.

### 17.2 Tool options (S11, S12, S13)

**Range of effect:** all below or about the same as the 68% noise of S18:

| Group | Range of the compressed size |
|---|---|
| Synthesis (S11), synthetic design | 40% |
| Synthesis (S11), real design | 43% |
| Implementation (S12) | 25% |
| Clock (S13), two designs | 50% and 34% |

**Stable effects with a clear mechanism:**

- **`-max_dsp 0`: +29%.** The multiplications move into LUTs.
- **`-max_bram 0`: +14%.**
- **`power_opt_design` before place: +20%.** It adds gating logic.
- **Area directives (`AreaOptimized_high` and `_medium`): +14 to +20%.**
  - Despite fewer LUTs, the bitstream got larger. **"Less area" does not mean "smaller bitstream".**
- **route and phys_opt: effect of zero to 0.3%.**
  - So almost the whole effect of the implementation stage is in **placement**.

**Clock constraint (S13):**
- A tighter constraint has no monotonic relation with the size (Spearman −0.17 and −0.71).
- For example, 3.3 ns was sometimes 27% smaller than 20 ns. This is the same placement noise.

**Vivado's own ML directives on UltraScale+ (S12):**

| directive | Effect |
|---|---|
| `Auto_2`, `Auto_3` | zero to +0.2% |
| `Auto_1` | +12.3% |
| `AltSpreadLogic_high` | +20.5% |

### 17.3 Design and implementation style (S14, S15, S16)

- **Real IP (S14):** the cost of each extra instance:

  | IP | Cost per instance | R² | LUT per instance |
  |---|---|---|---|
  | PicoRV32 | 87 KB | 0.98 | 1,195 |
  | SHA-256 | 126 KB | 0.88 | 1,752 |
  | AES | 132 KB | 0.87 | 3,105 |

  - The mixed (heterogeneous) design is 8 to 14% above the homogeneous line. This confirms Iša's effect on real IP.
- **Memory style (S15), with the same function:**

  | Memory implementation | Change relative to BRAM |
  |---|---|
  | LUTRAM | +8% |
  | Registers | **+115%** |
  | Multiplication in LUTs instead of DSP | +4% |

  - The effects are almost additive: in version 1 the error of the additive model was 1.9%; in version 2, with the register × LUT-multiplication interaction, 8.9%.
  - Version 2 numbers: LUTRAM +2.7%, registers +124%, LUT multiplication +6.7%.
- **SRL shift register versus FF (S15, version 2 with corrected RTL):**
  - FF instead of SRL added about 4000 FFs (3,371 → 7,403), but raised the compressed size by only **+3.4%** (main effect).
  - The FFs fit into the slices of the existing logic and touch no new column.
  - In version 1 the chains had duplicate inputs and Vivado had removed them all.
- **I/O (S16):**
  - Standard, DRIVE, SLEW and PULLTYPE did not change the bitstream at all (**byte for byte**).
  - Only packing into the IOB (−14%) and LVCMOS18 had a small effect.
  - Number of pins: from 8 to 96 pins, +45%.
  - UNUSEDPIN: +3.5 KB (0.3%).
- **Clocks (S16):** 16 clock domains +35% (about 22 KB per clock).

### 17.4 Partial (S20) and all bitstream properties (S21)

**Partial (S20):**
- A pblock of **half a CR height** gives exactly the same partial (325,168 B) as a full-height pblock.
  - A height below one clock region gives **no saving**, because each frame covers the full height of the CR.
- Crossing a CR boundary: 1.34 times.
- `RESET_AFTER_RECONFIG`: +16.4%.
- With compression, the partial depends on the RM content: blank 49 KB, and 12 lanes 156 KB (3.2 times).

**All bitstream properties (S21):**

| Family | (property, value) pairs with no effect on the size |
|---|---|
| 7-series | 135 of 183 |
| UltraScale+ | 62 of 76 |

- **Only three properties change the uncompressed size:**
  - COMPRESS
  - PERFRAMECRC (+4.84% on 7-series and +5.33% on US+)
  - DEBUGBITSTREAM (+2.96%)
- **Two are incompatible with compression:** PERFRAMECRC and DEBUGBITSTREAM give a Bitgen error with COMPRESS.
- **The other effects on the compressed size are negligible** (0.05 to 0.4%): pin pulls, JTAG and XADC.
- **Setting CONFIG_MODE** **reduces** the compressed size by 1.7 to 2.5%.
- **Repeatability:** the design was byte-for-byte identical in 5 and 8 separate runs. Vivado is deterministic.

### 17.5 Machine learning (`run.py ml`, 762 points from 19 studies)

| Features | R² (5-fold) | MAE (fraction of the bitstream) | R² on an unseen study |
|---|---|---|---|
| A: synthesis netlist only (before place) | 0.76 | 0.039 | 0.61 |
| B: utilization (LUT/FF/BRAM/DSP%) | 0.78 | 0.035 | 0.46 to 0.50 |
| C: B + physical footprint (column×CR) | **0.96** | **0.012** | **0.87** |
| D: C + all tool settings | 0.96 | 0.012 | 0.87 |

- **The physical footprint is the key:**
  - Adding it reduces the error **3 times**.
  - It raises the accuracy on unseen designs from about 0.5 to 0.87.
- **Most important feature:** `m_place_colcr`, i.e. the column×CR touched by placement (R² drop = 0.48 when permuted). After it come FF% (0.17) and the routing column×CR.
- **Tool settings (D) add nothing:** their effect passes entirely through the footprint.
- **Caveat (review M6):** the features `m_place_colcr` and `m_route_colcr` are measured after route from the **same** implementation and directly describe the touched frames. So R² = 0.96 is an **explanation** of the mechanism, not a prediction before the run. Also, random k-fold puts the near-identical replicates of S18 and S24 on both sides. The new version of `run.py ml` has a "group-design" column that keeps all points of one design in one fold ([`results/ml/report.md`](../results/ml/report.md)).

### 17.6 Did AI help? (S19 and S22)

- **S22** (random forest, feasibility pre-check, 3 replicates × 6 rounds × 4+4 runs):
  - Both methods were better than the default (704,964 B) in all three replicates: **9 to 39%**.
  - But AI beat random in only **1 of 3** replicates (495,648 versus 509,544 B). In the other two replicates random was 15 and 19% better.
  - All winning configurations had a pblock, mostly full height or two CRs with fill 0.9.
- **Interpretation:**
  - Almost all the gain comes from **one** lever (pblock), and half of the random samples have it.
  - Placement noise (CV 19%) also hides the signal the surrogate model needs to learn within 48 runs.
  - So with this budget AI has no advantage. The large effect comes from a simple physical rule (an aligned, compact pblock).
- **Where ML is really useful:** prediction (17.5) and explaining the mechanism, not search.

### 17.7 Summary for the paper

1. **Uncompressed size:** constant on each FPGA and scales with the die (not with the resources). All 1,000 implementations confirmed this.
2. **Compressed size and configuration time:** determined by the number of touched column×clock regions (r ≈ 0.97 to 0.998). Utilization is only a weak proxy.
3. **Vivado's default behavior:** the default placement neither minimizes this footprint nor keeps it stable (S18: up to 68% with a change of SEED, which also changes the netlist; with a fixed netlist the mean CV is 4.2% and the maximum 14%).
4. **Aligned floorplan:**
   - 12 to 40% reduction, without a timing violation (S10).
   - It also makes up all the best points of the automatic search (S19, S22).
5. **Partial:** only the number of touched CRs matters. Half height gives no gain, and crossing a boundary costs 34%.

## 18. Comparison with similar work and the supplementary studies S23 to S27

The sources are in [`references.md`](references.md), section 8.

### 18.1 Similar work and the position of this project

| Work | Device and flow | What it did | Result | This project |
|---|---|---|---|---|
| **Stepien and Vasilko, FPL 2006 (P45)** | Virtex, academic P&R | P&R aimed at reducing the spread of configuration data | Compression up to 5 times without breaking timing, "for some designs" (only the abstract was read) | **The work closest to cafe in its goal**; we have unmodified commercial Vivado, MFW, 7-series and US+, noise and statistics |
| Bozzoli and Sterpone, IEEE Access 2020 (P47) | Academic routing | Routing that reduces the number of used frames | Reconfiguration time up to 40% lower | The routing counterpart; we measured it with `CONTAIN_ROUTING`: routed in 8 of 33 pairs (S28 ablation) |
| Kulkarni et al. (Ghent), ReConFig 2014 (P48) | Virtex-5 and Zynq, DCS | Placement constraint on parameter-dependent logic | Reconfiguration 14 times faster, with about 6% performance loss | The same mechanism (fewer frames through a location constraint), for DCS |
| Tan and DeMara 2006 (P32) | Virtex-II Pro, ISE 6.3, partial | Manual column alignment and pins on one edge | Partial 14 to 33% smaller, equal timing | S10: 12 to 40% on **full + MFW**, 7-series and US+, automatic pblock, measured mechanism (column×CR, r = 0.995); S26 measures the pin effect |
| Chen et al., ICESS 2008 (P33) | VPR + MCNC; Virtex XCV300 with JBits; difference-based PR | A `CLB_cost` term (LUT bits differing from the previous design) in VPR's placement annealing | 47.6% fewer differing LUT bits, but partial frames on hardware only 1.2 to 10.9% fewer; delay 6% worse | S25: with pblock + incremental in commercial Vivado, the difference frames went from 38% to 4.7% of the device (about 8 times fewer), without changing the placer. Our target is the **compressed full** size (S10, S23, S24), which P33 did not study at all. P33 itself says the full-height frame blocks the gain; our data (column×CR) measured this same mechanism on 7-series and US+ |
| Vipin and Fahmy 2012 (P34) | Virtex-5, PR | Floorplanner that reduces the wasted frames of the region | 7 to 9.5% less time | S20: below one CR gives no saving and crossing a boundary costs 1.34 times; we worked on the full bitstream and free placement |
| Sellers 2009 (P11), Fritzsch 2022 (P36), Huriaux 2015 (P35), Qin 2011 (P6) | Virtex, iCE40, VTR | Compressor or frame removal outside the tool | 2.4 to 5 times; iCE40 up to 79% | S27 measures these same methods on real Vivado 2025 bitstreams against MFW |
| Matte and Shah 2018 (P37) | ISE 14.7 | MAP settings and compression | 47.9% | S11, S12 and S21 separated all the options and showed that their effect is below the placement noise |
| Plunify (W1) | Vivado | Placement seed | WNS varies 43 to 53% | S18: the **bitstream size** varies up to 68%; this has not been reported in the literature |
| Nguyen and Hoe 2020 (P38), Liu 2009, ZyCAP | Zynq and US+ | PR time model | Time ∝ size, about 455 MB/s | Consistent with S07 and S08 |

**Update after the full literature review (2026-12-12, [`literature_review.md`](literature_review.md)):** Stepien and Vasilko (2006) and Bozzoli and Sterpone (2020) have steered placement or routing to reduce configuration data. So "first time" is not our claim. The claim is limited to the four items below, plus an open tool with a timing test.

**Summary after reading P33:** P32 and P33 both target the *difference* between two configurations (partial). P32 did this with a manual floorplan and P33 by changing the cost of an academic placer. P33 got only about 6% on hardware. Neither addressed the following:
- the size of the full bitstream with the built-in compressor (MFW);
- a modern commercial tool;
- seed noise;
- the column×CR footprint model.

So our novelty claim must rest on these four items. In the difference case (S25) the direct comparison with P33 also favors us: an 8-fold reduction versus 6%. The designs and devices are not the same, though.

**What appears to be new:**

1. **The mechanism at the full-bitstream level with the official compressor:** direct measurement of the column×CR footprint and its 0.97 to 0.998 correlation with the compressed size, on hundreds of Vivado 2025 implementations.
2. **Noise:** the large spread of the bitstream size under free placement (CV 19%).
3. **ML:** prediction with R² = 0.96 from the footprint, versus 0.78 from utilization.
4. **Negative AI result:** AI search with this budget was not better than random.

### 18.2 Remaining gaps and new studies

| Study | Gap | Source of motivation |
|---|---|---|
| **S23** | Does the floorplan gain remain at high utilization (up to 60%) and on other devices (xc7a200t, US+)? Where does it become zero? | S03 (saturation at 42%), S10 only up to 12% |
| **S24** | Does the floorplan control the 68% noise? Significance test (Welch) for the S10 claim with 10 seeds | S18, W1 |
| **S25** | Two versions of one design: how many frames change (cost of difference-based reconfiguration)? Effect of pblock and incremental | P33, configuration sharing, UG904 |
| **S26** | Location of the I/O pins relative to the logic (near, far, scattered) | P32 (pins on one edge) |
| **S27** | Compressors from the literature (zero-frame removal, dedup, RLE, LZ, xz, bz2) on this project's bitstreams, against MFW | P6, P11, P12, P36 |

A study that still needs hardware: **S09**, i.e. the real configuration time and energy on a board. If you have a board and a current meter, the "less time" claim can be measured directly.


## 19. Results of S24: the floorplan controls the placement noise and its gain is significant

Data: [`results/S24_noise_under_floorplan`](../results/S24_noise_under_floorplan/report.md). xc7a100t, 10 seeds for each case (same-size RTL with different constants), 10 ns clock.

| Design | Placement | Mean (B) | Standard deviation | CV | Range | column×CR | Minimum WNS (ns) |
|---|---|---|---|---|---|---|---|
| l12 (12%) | free | 1,228,080 | 94,595 | 7.7% | 32% | 155 | 0.56 |
| l12 | full-height pblock | **794,533** | 39,894 | 5.0% | 14% | 83 | 0.30 |
| l12 | one-CR pblock | 853,761 | 47,840 | 5.6% | 17% | 96 | 0.70 |
| mix | free | 965,749 | 123,514 | 12.8% | 53% | 105 | 0.61 |
| mix | full-height pblock | 698,216 | 51,779 | 7.4% | 23% | 63 | 1.49 |
| mix | one-CR pblock | **651,114** | 24,989 | 3.8% | 13% | 56 | 2.22 |

- **Mean:**
  - The pblock reduces the mean by **28 to 35%**.
  - This difference is highly significant in all four comparisons: Welch t between 6.3 and 13.4, p between 10⁻⁵ and 10⁻⁸.
  - The S10 claim was confirmed with 10 independent samples.
- **Spread:**
  - The absolute standard deviation dropped 2 to 5 times, and the range went from 32 to 53% down to 13 to 23%.
  - The relative CV fell below half in only one case (mix, one CR: 3.8% versus 12.8%), so H2 was not fully confirmed.
  - Even inside a pblock, placement has 4 to 7% noise.
- **Timing:** met at all 60 points. In mix, WNS improved with the pblock.
- **The worst pblock is better than the best free placement:**

  | Design | Worst seed with pblock | Best seed with free placement |
  |---|---|---|
  | l12 | 871 KB | 1,066 KB |
  | mix | 703 KB | 801 KB |

  So choosing the best seed (the common "seed sweep" method) does not replace the floorplan.

## 20. Results of S23, S25, S26, S27 and updated ML (900 points)

### 20.1 S23: the effectiveness window of the floorplan

Data: [`results/S23_floorplan_utilization`](../results/S23_floorplan_utilization/report.md).

| Device | 5% LUT | 10% | 20% | 30% | 40 to 45% | 60% |
|---|---|---|---|---|---|---|
| xc7a100t | −25.5% | −35.6% | **−35.9%** | −6.7% | −17.5% | −14.7% |
| xc7a200t | −25.6% | — | **−38.3%** | — | −7.0% | −8.8% |
| xczu3eg | −11.6% | — | −16.2% | — | −19.6% | −8.8% |

(numbers = best pblock relative to free placement)

- **H1 confirmed:** the pblock was smaller in **all 14 comparisons**.
- **Largest gain:**
  - On 7-series it is between 10 and 20% utilization (36 to 38%).
  - From 30 to 40% onward it drops to 7 to 18%, because free placement also gradually touches all columns (consistent with the S03 saturation).
  - At 60% there is still a 9 to 15% gain.
- **pblock height:** a **full-height** pblock (few columns, all rows) was in most cases slightly better than a pblock with the minimum number of rows.
  - Cause: frames are columnar, and reducing the number of columns matters more than reducing rows, provided each row is filled completely.
- **Timing:** met at all points (WNS ≥ 0.13 ns on 7-series, ≥ 5 ns on US+).
- **Two points that did not fit in the first run** were rebuilt with "grow the pblock by one CR row" (`pb_grown_to_rows`):
  - 20% LUT in 2 rows: 1,032,012 B (−35.9%, better than full height).
  - 60% LUT reached 4 rows (= full height).
  - The simple "required rows" estimate falls about one row short at medium utilization.

### 20.2 S25: two versions of one design (cost of difference-based reconfiguration)

Data: [`results/S25_design_revisions`](../results/S25_design_revisions/report.md). Numbers = frames that differ between two uncompressed bitstreams, out of the device's 9,464 frames in total.

| Change (12% design) | free, fresh | free, incremental | pblock, fresh | pblock, incremental |
|---|---|---|---|---|
| Add one lane | 3,016 (32%) | 2,381 | 1,491 | **1,221** |
| Add one multiplier | 3,550 (38%) | 487 | 1,490 | **448** (4.7%) |
| Another seed (all constants) | 2,928 | 2,928 | **1,574** | 1,574 |

- **With free placement**, a small change (one multiplier) changed **more than 100%** of the non-zero frames of the previous version.
  - The placement of the whole design moves, and the difference partial becomes almost as large as the full bitstream.
- **Incremental:** when the structural change is small, it reduces the difference 7 to 8 times (3,550 → 487).
  - For another seed (all LUTs change) Vivado discards the reference and incremental has no effect.
- **pblock:** roughly **halves** the difference in all cases, because the changes stay inside the region.
- **The pblock + incremental combination gave the smallest difference (H4 ✅):** 179 frames (1.9% of the device) for l05.

**Implication for systems that switch between versions:** floorplan and incremental together bring the update cost from "the whole bitstream" down to "a few percent".

### 20.3 S26: location of the I/O pins

Data: [`results/S26_io_placement`](../results/S26_io_placement/report.md).

| Pins | 16 pins, free | 16 pins, pblock | 48 pins, free | 48 pins, pblock |
|---|---|---|---|---|
| Vivado's choice | 960 KB | **821 KB** | 1,149 KB | 933 KB |
| Near (X0Y0) | **917 KB** | 938 KB | 1,203 KB | **922 KB** |
| Farthest clock region | 1,129 KB (+18%) | 1,085 KB (+32%) | 1,256 KB (+9%) | 983 KB (+5%) |
| Scattered over all clock regions | **1,621 KB (+69%)** | 981 KB (+20%) | **1,805 KB (+57%)** | 1,216 KB (+30%) |

- **Far pins are always the worst (+5 to +32%).** Long routes touch new columns (routing column×CR 141 to 164 versus 82 to 117).
- **"Near" is not always the best.** Vivado's own choice is sometimes better.
- **Result:** the suggestion of Tan and DeMara ("pins near the logic") is confirmed in direction, but its effect is smaller than the pblock effect.
- **Scattered pins have the largest I/O effect:**
  - With free placement: +57 to +69%, and column×CR goes from about 100 to 254 to 272.
  - The pblock halves this damage (+20 to +30%), because the logic stays in the region and only the I/O routes spread.
  - Running this case failed twice at first: once the clock-capable pins had been used up, and once the clock I/O standard was incompatible with the banks. Both were fixed.
  - **Practical rule:** put the pins in the fewest banks and close to each other.

### 20.4 S27: compressors from the literature on 400 real bitstreams (relative to the raw frame data)

Data: [`results/S27_compressors`](../results/S27_compressors/report.md).

| Method | Median | Relative to Xilinx MFW |
|---|---|---|
| **MFW (Vivado COMPRESS)** | 35.4% | — |
| Zero-frame removal (Sellers 2009) | 28.4% | −25% |
| Duplicate-frame removal | 28.0% | −25% |
| Word RLE (Hauck 1999) | 21.2% | −39% |
| zlib (LZ77) | 6.2% | −82% |
| lzma | **5.3%** | **−85%** |
| bz2 | 5.6% | −84% |

- **Xilinx's own MFW is 25% larger than even simple zero-frame removal.**
  - Its floor is 9.3%, while zero-frame removal goes down to 0.6%.
  - This constant floor is the structural overhead of MFW.
- **LZ and BWT compressors make the bitstream 6 to 7 times smaller than MFW.**
  - But they need a hardware decompressor on the ICAP/PCAP path (Koch 2009, Qin 2011, Iša 2017).
  - This means they are useful for partials or with a custom loader, not for initial configuration from flash.
- **With every method the size depends on the footprint** (r = 0.87 to 0.90 with column×CR).
  - So a configuration-aware floorplan is useful **independently of the compressor type**.

### 20.5 ML on 900 points

- **With the footprint (C):** R² = 0.964, and 0.873 on an unseen study.
- **Utilization only (B):** 0.797, and 0.47 on an unseen study.
- **Synthesis netlist only (A):** 0.788 and 0.68.
- **Most important feature:** still `m_place_colcr` (R² drop = 0.54 when permuted). After it come FF% and LUT%.
- **Result:** with more and more varied data, the result of section 17.5 stayed stable.
- **Grouped validation by design (review M6, 906 points and 284 to 335 designs):** when all points of one design stay in one fold, the R² of the footprint (C) goes from 0.967 to between 0.878 and 0.914, and the R² of the synthesis netlist (A) from 0.79 to 0.68. So part of the high R² of random k-fold came from near-identical replicates, but the ranking of the feature sets does not change. The old 9-fold DSP count on US+ was fixed in loading. Details: [`results/ml/report.md`](../results/ml/report.md).

## 21. The cafe framework: from observation to method

The results of S10 and S23 to S26 are collected in the [`cafe/`](../cafe/README.md) tool. What the tool does:

1. It generates all rectangles aligned with the CR rows in which the design fits.
2. It ranks them with an **analytical cost model**: the number of (tile column, CR) pairs inside the rectangle, plus a penalty for far pins.
3. It implements several diverse candidates in Vivado.
4. It selects the smallest bitstream that does not violate timing (WNS and WHS ≥ 0; with `--timing no-worse`, no worse than the baseline).

**The cost model correlates highly across designs, but is approximate within one design.** On the published points of S10, S23 and S24 we took only the pblock geometry (number of SLICE columns × number of CR rows, from `pb_x0..pb_x1` and `pb_y0..pb_y1`). Its correlation with the real compressed size:

| part | n | r |
|---|---|---|
| xc7a100t | 79 | 0.969 |
| xc7a200t | 8 | 0.986 |
| xczu3eg | 12 | 0.985 |

This correlation comes mostly from the differences between designs and pblock sizes (n is small for the last two parts). Within one design, over the 33 S28 pairs, it has a median Spearman of 0.58 and a median Pearson of 0.55 (5 pairs negative), and the cheapest estimate was really the smallest in only 6 of 33 pairs ([S28 reanalysis](../results/S28_cafe_evaluation/reanalysis.md)). That is why cafe runs several candidates in Vivado.

This model needs no post-route data. So it does not have the information-leak problem of the ML model (sections 17.5 and 20.5), and it is the "prediction before the expensive run" that `factors_and_ai.md` defined as the useful role of modeling.

Status: the core (version 0.1) is ready with offline tests and a mock mode. The first real run is `cafe/examples/smoke.sh`: a real design (PicoRV32, SHA-256 and AES, 2 instances each) on xc7a100t and ZU3EG. After that, the evaluation study with 10 to 15 designs and baselines is defined.

## 22. Results of S28: evaluation of cafe on 11 designs and 3 devices

> **Obsolete:** the numbers in this section are from the first run and have been replaced by section 24 and [`findings.md`](findings.md). This section is kept only for the record.

Details are in [`results/S28_cafe_evaluation`](../results/S28_cafe_evaluation/README.md). The clock of each pair is set so that the baseline meets timing with about 10% margin. Mean saving in the compressed bitstream over 32 valid pairs:

| Method | Mean (%) |
|---|---|
| Best of 5 placement directives | 4.3 |
| Cheapest floorplan of the analytical model (no Vivado) | 16.0 |
| **cafe** | **21.1** |
| oracle | 21.2 |

Per device: xc7a100t 27.4%, xc7a200t 19.1%, ZU3EG 16.5%.

1. **Configuration-aware floorplanning is a real tool:** its saving is about 5 times that of Vivado's own best settings, and cafe found the best possible run in 31 of 32 pairs.
2. **It has no timing cost:** all selections have positive WNS and 18 of 32 became better than the baseline. Power increased by only 0.01 W on average.
3. **The mechanism was confirmed:** over 357 independent implementations, the correlation of (column, CR) with the size is between 0.95 and 0.97, and this holds for both the 7-series and the UltraScale+ families.
4. **The analytical model alone gives three quarters of the gain:** 16% of 21%. But it was wrong in 3 pairs (up to 22% worse), and evaluating several candidates in Vivado compensates for exactly this.
5. **The gain depends on density and device:**
   - On a larger device or with taller columns (ZU3EG) it is relatively smaller.
   - In very dense single-module designs such as sha4@zu3eg and lutram@zu3eg it is only 2 to 5%.

**Remaining:** dsp@zu3eg is rerun because of the DSP counting bug on US+ (now fixed).

## 23. Review of S28 and the final campaign

> **Work log:** list of the problems of the first run and the plan of the final campaign. The results are in section 24.

The review of the S28 data (357 runs) showed the following. All are fixed by rerunning, not by estimation.

| # | Finding | Effect | Fix |
|---|---|---|---|
| 1 | The LUT demand came from a cell count and counted the subcells of LUTRAM macros twice. In the lutram design 17,023 LUTs were counted, while there were about 10,900. | The rectangles became up to 56% larger than needed. The saving of lutram (5 to 12%) and slightly of pico4 and mix was under-reported. | The demand is read from Vivado's own `report_utilization`. |
| 2 | The DSP count on UltraScale+ was 9 times too high. | dsp@zu3eg got no floorplan. | Fixed. |
| 3 | 10 xc7a100t pairs were run with version 1 of the device map (without RAMB36). | The candidate ranking is slightly different; no effect on the correctness of the measurements. | Rerun with version 2. |
| 4 | The floorplans put the pins next to the rectangle, but the baseline leaves the pins to Vivado. | The share of "pin location" and the share of "pblock" have not been separated. | Ablation: pins only, pblock only. |
| 5 | Each configuration was implemented only once. | No statistical significance (the baseline noise is up to 46%). | 5 more replicates for baseline and cafe, with a Welch test. |
| 6 | None of the 192 floorplans failed timing, even with fill = 0.85. | A 10% clock margin is not a hard test. | Repeat the whole evaluation with zero margin. |
| 7 | The Explore directive gave exactly the same result as Default in 25 of 33 pairs. | "Best of 5 directives" is in practice the best of about 4. | Only reported in the text. |
| 8 | A finished job was reused based only on the candidate name. | After regenerating the candidates, the result of another rectangle could be read. This did not happen in the current data. | Reuse only when `job.tcl` is identical. |

What was **computed** from existing data (without new runs):

- **Sensitivity to the number of candidates (from the first run, before the fixes):** the mean saving with 1, 2, 3, 4, 5 and 6 candidates is 16.9, 19.1, 20.7, 20.9, 21.1 and 21.1% respectively. So 3 candidates are almost enough.
- **Time overhead:** implementation with a floorplan takes as long as without it (389 versus 388 seconds). The only overhead of cafe is the number of runs.

What cannot be done without a board: measuring the real configuration time and energy. The paper must state explicitly that the time is computed from the size with the S08 formula.

Final campaign: `cafe/eval/run_all.sh` (four stages, resumable after an interruption).

## 24. Results of the final S28 campaign

All items of section 23 were run (about 1200 implementations with one version of the code). Details and tables are in [`results/S28_cafe_evaluation`](../results/S28_cafe_evaluation/README.md). This section replaces the numbers of section 22.

| Question | Measured answer |
|---|---|
| How much does cafe save? | **About 21%** (mean of 5 fresh replicates: 21.25%). The single selected run is 22.8% (range 7.1 to 43.7), but it is the minimum of 7 runs and slightly optimistic. Vivado's own best directive: 4.1% |
| Is it by chance? | No. On the raw data of the fresh replicates, significant in 26 of 33 pairs after Holm correction (21 of 33 with Bonferroni); paired Wilcoxon over 33 pairs p ≈ 6e-7. In aes2@a100t the saving of the fresh replicates is practically zero (−0.1%) |
| Timing? | No selection violated timing (WNS ≥ 0 everywhere), but in 18 of 33 pairs WNS became lower than the baseline (largest drop dsp@a200t, −1.26 ns). The correct claim is "without a timing violation", not "timing does not get worse" |
| Is the gain from the pblock or from the pin locations? | From the pblock: pblock only 21.6%, pins only −1.2% (each ablation case one run; "pins only" is scattered between −19.6 and +18.9%, i.e. within noise) |
| Does alignment with the clock region matter? | Yes. The same misaligned rectangle gives 11.5% over 30 pairs, versus 23.2% for cafe on the same 30 pairs |
| What happens with a tight clock? | 22.9%. 14 of 198 floorplans were rejected and the selection was the best in all 33 pairs. WNS improved in 24 pairs |
| Cost? | Power +0.001 W. The time of each run is the same. The only overhead is the number of runs, and 3 candidates are almost enough |
| `CONTAIN_ROUTING`? | Does not route in 25 of 33 pairs. On the 8 pairs that do route it gives 38.0%, versus 28.7% for cafe on the same 8 pairs |
| Analytical model without Vivado? | 19.3% of 22.8%. With a tight clock it broke timing in 2 pairs. Within each pair it gives only an approximate ranking (median Spearman 0.58) |
| Fixed PCB pins? | Second campaign: with fixed scattered pins (`--io keep --synthetic-pins scatter`) the saving is 24.1% over 32 pairs (best directive 3.8%). io_wide@zu3eg was not run because of a bug in detecting clock-capable pins on US+ (fixed). Far pins are running |
| Current cafe code? | Second campaign: 23.1% over 33 pairs, with no significant difference from the first campaign (Wilcoxon p = 0.64). The confirmation run on `best_pblock.xdc` gave exactly the same bytes in 33 of 33 pairs. WNS lower than the baseline in 15 pairs but ≥ 0.185 ns everywhere |

The fix of the LUT demand (reading from `report_utilization`) raised the results of the LUTRAM designs: lutram@a100t from 12.1 to 19.5% and lutram@zu3eg from 5.5 to 16.3%. dsp@zu3eg, which was zero before, is now 28%.

Open items: measuring the configuration time and energy on a board (all times are computed from the size and the S08 formula), and the evaluation with fixed pins (`run_all2.sh`).

## 25. Response to the independent review

An independent review checked the code and the claims item by item. The status of each item (fixed, rejected with a reason, or requiring a Vivado run) is in [`review_response.md`](review_response.md).
