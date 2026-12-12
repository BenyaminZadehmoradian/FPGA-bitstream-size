# Configuration time and energy without a board: what similar papers did and what we can do

> Question: we have no board. How did similar papers obtain configuration time and power/energy through simulation?
>
> Method: the full text of three local papers (Bonamy 2012, Liu 2010, Qian 2024) was read. For the others, the abstract and details came from OpenAlex and the publisher page. AMD UG900 (section "SelectMAP Simulation") was also read. The full list is at the end of this file.

## 1. Short answer

1. **No paper obtained the configuration power or energy of a commercial AMD FPGA from simulation alone.** Every power number comes from a measurement on a board: a shunt and an oscilloscope, or a current sensor on the board.
2. What the papers call "simulation" is one of three things:
   - **(a) Analytic time model:** the time is computed from the file size and the interface bandwidth. This is exact for time.
   - **(b) Calibrated power model:** for example `E = P × t` or Bonamy's model. Its coefficients were **measured on a board beforehand**.
   - **(c) Logic simulation of the configuration engine:** a VHDL/Verilog model of the configuration logic. It gives cycles and correctness, but no power.
3. So without a board we have these **exactly**:
   - time (the S08 model, which equals `calc_config_time`);
   - the number of CCLK cycles to DONE and whether the files are accepted by the configuration logic (the new study **S37** with AMD's `SIM_CONFIGE2` model).

   Energy can only be reported as a **model estimate**, labelled "estimate".

## 2. The papers, in detail

| Paper | Device / interface | Where the power comes from | What the "model" or "simulation" is | Reported accuracy |
|---|---|---|---|---|
| **Bonamy et al., ReConFig 2012** (full text read) | Virtex-5 XC5VLX50T, ML550 board, ICAP with `xps_hw_icap` and MicroBlaze at 100 MHz, partial file 227,700 B, time 422 ms | **Measurement:** 10 mΩ shunt on VCCINT, ×100 amplifier and oscilloscope. Resolution 0.1 mW | Three models whose coefficients come from that measurement:<br>• **Coarse:** `P = P_FPGA + P_before + P_controller`, with `P_FPGA = 402 mW` and `P_controller = 20 mW` (both measured).<br>• **Medium:** the same, plus linear interpolation between the idle power of the module before and after.<br>• **Fine:** the same, plus `steps(τ)·(P_after − P_before) + α·d_Hamming(τ)`. Here `d_Hamming` is the word-by-word Hamming distance between the old and the new file (sliding mean over 100 words), and `α = 0.003` was fitted by minimizing the error on the same measurement. | Energy error:<br>• coarse: mean −8.3%, but up to **77%** in one case.<br>• medium: up to 20%.<br>• fine: below 6%, mean 1.8%.<br>All on the **same** 4 cases that were used for calibration. |
| Bonamy et al., MICPRO 2014 | Same family | Measurement | Extended version of the same models | — |
| **Liu et al., ASAP 2010** (full text) | Virtex-4/5, ICAP, DMA controller (up to 395 MB/s) | Measurement | Condition for an energy gain:<br>• `P_pr · S_bf / T_icap < P_ext · t_inactive`<br>• result: a lower bound on the ICAP bandwidth for partial reconfiguration to reduce energy.<br>In their words: "the reconfiguration time is a pure function of the file size divided by the throughput." | Analytic model; measured parameters |
| **Qian et al., 2024 (arXiv 2407.12027)** (full text) | Spartan-7 XC7S15 and XC7S25, SPI x1/x2/x4, 3 to 66 MHz, with and without compression | **Measurement:** two PAC1934 sensors, 1024 samples per second, on 7 supply rails | A Python "simulator". This simulator is only an analytic model: for each phase it takes the power (mW) and time (ms) **measured on the board** (Table 2: configuration 327.9 mW × 36.145 ms) and computes the number of jobs within an energy budget. | Fixed setup 27 ms at ~288 mW. Compression reduced the time but **raised the power of the load phase** (more switching on the SPI line). |
| Nafkha & Louët, ISWCS 2016 (two papers) | Virtex-5; Zynq | Shunt and oscilloscope; and run-time measurement on Zynq | — | Measurement |
| Olivito et al., Energies 2018 / IET CDT | Virtex-5; ZedBoard | Measurement hardware and new energy metrics | — | Measurement |
| UPaRC (DATE 2012), VERSATILE (TRETS 2025) | Virtex-5; Zynq | Measurement on a board | Energy per KB (µJ/KB) | Measurement |
| Papadimitriou/Dollas/Hauck, TRETS 2011; Duhem, IET CDT 2012; Elektro 2014; IEEE LES 2020 | ICAP/PCAP/JTAG | — | **Time only**, from device parameters, controller throughput and file length; in LES 2020 a worst-case bound | Validated with times measured on a board |
| **"Cycle-accurate configuration layer model for Xilinx Virtex FPGAs", RADECS 2011** | Virtex-4 onwards | — | **Logic simulation** (VHDL) of the configuration layer, for SEU injection and scrubber design before building hardware | Cycles and behaviour; **no power** |
| **AMD `SIM_CONFIGE2` / `SIM_CONFIGE3`** (UG900) | 7-series / UltraScale | — | Official simulation model of the configuration engine for slave SelectMAP:<br>• continuous and non-continuous loading, ABORT, data ordering;<br>• CRC check during configuration;<br>• IDCODE and status registers, startup and DONE.<br>No master mode, MultiBoot or readback of configuration data. It does not store the data (it only computes the CRC). | Cycles and acceptance; **no power** |
| FPGA-SPICE (Tang et al., TVLSI 2018) / OpenFPGA | Academic architectures | SPICE simulation | Transistor-level netlist, only for an architecture whose netlist is available | grid/component error relative to full-chip 8 to 10%. **Not usable** for a commercial AMD die (no netlist). |
| Fritzsch et al., FPL 2022 (iCE40) | Lattice iCE40 HX8K | Time on a board | Compaction at bitstream level: removal of redundant data and commands | Up to 79% reduction of size and time. The closest work to our idea 9 (repack), on another family. |

**Literature summary:**
- Time is always a **function of size** (Liu, Bonamy with `T_word = T_reconf × 4 / BS_size`, Qian, PG213, our S08).
- Power is always a **measurement**. "Simulation" only multiplies measured coefficients by time.

## 3. An exact consequence of Bonamy's model for our project

Bonamy's fine model splits configuration power into three parts:
- (1) the base power of the chip and the controller;
- (2) steps, i.e. resources becoming active;
- (3) surges, proportional to **the number of bits that change in the configuration memory** (`α · d_Hamming`).

In a full configuration the memory starts from zero (UG470: cleared after power-up or PROG_B). The files u, c and the re-packed files keep and skip all build **exactly the same memory content**. This was checked bit for bit by replay in S29 on 49 and 206 files. So:
- the total number of bits that go from 0 to 1 is **the same** for all four files;
- the final state, which sets the steps, is the same too.

Therefore, **according to this model, the only energy difference between these files is the "base power × duration" term**, and the duration comes from the file size. This is an inference from the model, not a measurement. Two caveats:
- the order in which frames are written differs, so the time profile of the surges differs, but not their sum;
- Qian found that compression raises the load power on SPI. So the reduction of the load energy is **at most** equal to the reduction of the load time, and the reduction of the total energy is smaller still, because the setup is fixed.

## 4. What is done for this project without a board

| Layer | Method | Status | Label in reports |
|---|---|---|---|
| Time | `T = T_fixed + bits / (width × f)`. The S08 model equals `calc_config_time`. `T_fixed` from the datasheet (`TPL`, `TPOR`). | Done (S08) | **Exact computation from size**; with the internal CCLK tolerance (±50% on 7-series, ±15% on US+) |
| Cycles and acceptance | **S37:** AMD's `SIM_CONFIGE2` model in xsim, slave SelectMAP x32, one word per CCLK. Five files are run for each S30 die:<br>• u and c (Vivado);<br>• keep and skip (cfgmem7 re-packing);<br>• bad: c with **one bit flipped**, as a negative control; our CRC model also rejects it.<br>Output: CCLK cycles to DONE and CRC error (INIT_B going low). | Tool ready (`tools/simcfg.py`, `experiments/analysis/simcfg_study.py`, stage K in `run_ideas.sh`). Waiting for the runner. | **Official simulation of the configuration engine**. The first independent test that the re-packed file of idea 9 is accepted with respect to sync, IDCODE, CRC and startup. |
| Energy | `E ≈ P_setup · T_fixed + P_load · S / BW`. `P` must come from the literature (Qian for Spartan-7: setup ~288 mW, whole configuration ~328 mW); no number has been published for our devices. | Formula only; **no** absolute number | **Model estimate**, not a measurement. Reported as a ratio: reduction of the load energy ≤ reduction of the load time (section 3). |

The bit order in `S37` is not guessed. UG470 says that in SelectMAP the bits inside each byte are swapped; for example `AA995566` appears on the pins as `5599AA66`. The output of `tools/simcfg.py` on a real xc7a35t file gave exactly that. With `--order auto`, if DONE does not come, the other order is tried too, and the CSV says which one the model accepted. The test bench itself was tested with a dummy model in iverilog: 2000 words in exactly 2000 cycles. The real result only comes from running xsim on your machine.

**What S37 does not give:**
- **Power.** The model has no power.
- **Correctness of the frame content.** The model does not store the data; the content is verified by the cfgmem7 replay in S29 and S30.
- **Master SPI time.** The model has no master mode.

## 5. What still needs a board

- The absolute configuration energy on our devices, and the real power of the load phase with MFW and with the re-packed file.
- The real CCLK in master mode (internal tolerance).
- Confirmation that the re-packed file gives DONE on silicon. S37 only shows agreement with AMD's model.

The paper must say explicitly: "the time was computed from the size with the datasheet formula; acceptance and cycles were simulated with the official `SIM_CONFIGE2` model; energy was not measured."

## Sources

- R. Bonamy, D. Chillet, S. Bilavarn, O. Sentieys, *Power Consumption Model for Partial and Dynamic Reconfiguration*, ReConFig 2012 (P31). Extended version: MICPRO 2014, [doi:10.1016/j.micpro.2014.01.002](https://doi.org/10.1016/j.micpro.2014.01.002)
- S. Liu, R. N. Pittman, A. Forin, *On Energy Efficiency of Reconfigurable Systems with Run-Time Partial Reconfiguration*, ASAP 2010
- C. Qian et al., *Idle is the New Sleep*, 2024, [arXiv 2407.12027](https://arxiv.org/abs/2407.12027), [doi:10.1007/978-3-031-66146-4_11](https://doi.org/10.1007/978-3-031-66146-4_11)
- A. Nafkha, Y. Louët, ISWCS 2016: [doi:10.1109/iswcs.2016.7600972](https://doi.org/10.1109/iswcs.2016.7600972), [doi:10.1109/iswcs.2016.7600973](https://doi.org/10.1109/iswcs.2016.7600973)
- *Energy Efficiency Evaluation of DPR in FPGAs: An Experimental Case Study*, Energies 2018, [doi:10.3390/en11040739](https://doi.org/10.3390/en11040739)
- *UPaRC*, DATE 2012, [doi:10.1109/date.2012.6176705](https://doi.org/10.1109/date.2012.6176705); *VERSATILE*, [doi:10.1145/3748728](https://doi.org/10.1145/3748728)
- F. Duhem et al., IET CDT 2012, [doi:10.1049/iet-cdt.2011.0033](https://doi.org/10.1049/iet-cdt.2011.0033); Papadimitriou et al., TRETS 2011 (P1)
- *Time models of dynamic and static reconfiguration in FPGAs*, ELEKTRO 2014, [doi:10.1109/elektro.2014.6848936](https://doi.org/10.1109/elektro.2014.6848936)
- *Dynamic Partial Reconfiguration Profitability for Real-Time Systems*, IEEE LES 2020, [doi:10.1109/les.2020.3004302](https://doi.org/10.1109/les.2020.3004302)
- *Cycle-accurate configuration layer model for Xilinx Virtex FPGAs*, RADECS 2011, [doi:10.1109/radecs.2011.6131394](https://doi.org/10.1109/radecs.2011.6131394)
- X. Tang et al., *FPGA-SPICE*, TVLSI 2018, [doi:10.1109/tvlsi.2018.2883923](https://doi.org/10.1109/tvlsi.2018.2883923)
- C. Fritzsch et al., *Reduction of Bitstream Size for Low-Cost iCE40 FPGAs*, FPL 2022, [doi:10.1109/fpl57034.2022.00028](https://doi.org/10.1109/fpl57034.2022.00028) (P36)
- AMD UG900, [SelectMAP Simulation](https://docs.amd.com/r/2025.2-English/ug900-vivado-logic-simulation/SelectMAP-Simulation) (sample test bench: Answer Record 53632); AMD UG470 (bit order in SelectMAP, memory clearing)
