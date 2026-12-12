# Map of all influencing factors and the role of AI

This document answers two questions:

1. Which factors may change the bitstream size and the configuration time, and which study measures each of them?
2. Where does AI help, and where not?

## 1. Mechanism: why can a factor have an effect?

S01 to S08 gave three rules:

- **The full bitstream without compression** depends only on the die: frames × words per frame + overhead.
  - No design or implementation factor changes it; only a few bitstream options (PERFRAMECRC and DEBUG) do.
- **The compressed bitstream (MFW)** has a fixed floor (about 9% on 7-series) plus a share for the non-zero, non-repeated frames (correlation r = 1.00 in S01).
  - So any factor that changes **the number of touched frames** affects the compressed size. This includes placement, routing, resources, I/O and clocks.
- **The configuration time** is `TPL + bits / (width × f)`.
  - `TPL` is fixed and the second term is proportional to the compressed size. The result of S08 confirms this.

So for the compressed size the right question is not "how big is the RTL" but "how many (column × clock-region row) does the configuration touch". That is why all new studies measure this footprint directly:

- `m_place_colcr`: column × CR touched by placement.
- `m_route_colcr`: column × CR touched by routing.
- `m_all_colcr`: the union of the two.

## 2. Map of the factors

| Group | Factor | Study |
|---|---|---|
| Device | Die, family, number of frames | S02 |
| Device | Package | S02 |
| Device | Speed grade, temperature, voltage (L), automotive (xa) and defense (xq) versions | **S17** |
| RTL | Amount of logic (LUT/FF) | S01, S03 |
| RTL | Content diversity (homogeneous/heterogeneous) | S03 |
| RTL | BRAM content | S04 |
| RTL | Real IP, its configuration, replication and combination | **S14** |
| RTL | Implementation style: BRAM or LUTRAM or FF; DSP or LUT; SRL or FF | **S15** |
| RTL | Number of I/O pins | **S16** |
| RTL | Number of clock domains, BUFG, MMCM | **S16** |
| Constraint | Clock period (timing pressure) | **S13** |
| Constraint | IOSTANDARD, DRIVE, SLEW, PULLTYPE, IOB | **S16** |
| Constraint | Floorplan: area, shape, alignment with the frame rows, location, CONTAIN_ROUTING | **S10** |
| Synthesis | All `synth_design` options (37 items) | **S11** |
| Implementation | opt_design (8 directives and no opt) | **S12** |
| Implementation | power_opt_design before and after place | **S12** |
| Implementation | place_design: all directives, `-no_timing_driven`, and `Auto_1..3` (Vivado's own ML) | S06, **S12** |
| Implementation | phys_opt_design (9 directives) and phys_opt after route | **S12** |
| Implementation | route_design: all directives and `-no_timing_driven` | **S12** |
| Implementation | Noise: the same configuration with a same-size RTL and another seed | S06, **S18** |
| Bitstream | Selected options | S05 |
| Bitstream | **All** `BITSTREAM.*` and `CONFIG_*` properties with all allowed values; the list comes from Vivado itself | **S21** |
| Bitstream | Configuration interface mode and width, CONFIGRATE | S08 |
| Bitstream | UNUSEDPIN | **S16** |
| Partial | pblock size against RM content | S07 |
| Partial | pblock height and alignment, compression, RESET_AFTER_RECONFIG | **S20** |
| All together | Random sample of 160 points over all factors (for ML) | **S18** |
| All together | Smart search against random | **S19** |
| Hardware | Real programming time on a board | S09 |

### Factors left out on purpose

- **Vivado version:**
  - S02 showed that the uncompressed size is the same in PlanAhead 2014 and Vivado 2025.
  - If you install another version (for example 2024.2), the same studies can be run separately with `BITSTREAM_WORK` and compared.
- **Versal (PDI file):**
  - Its flow (CIPS and NoC and `write_device_image`) is completely different, and a PL-only design without a block design cannot be built.
  - If needed, it requires a separate study.
- **Encryption with a real key and authentication:**
  - S21 tries every value that Vivado allows.
  - Key generation and management are not part of this project.
- **Energy and temperature during configuration:**
  - They need a board and current measurement (S09 measures time).
  - According to the literature (Qian 2026, Liu 2010), the power during configuration is about constant, so energy ≈ power × time. See also [`config_time_energy_simulation.md`](config_time_energy_simulation.md).

## 3. Does AI help?

### Where it **does** help

1. **Surrogate model for optimization (S19).**
   - Each Vivado run takes several minutes and the settings space has millions of combinations.
   - A random forest learns from previous results which combinations are likely to give a smaller bitstream with timing met.
   - Then only the most promising ones are run.
   - S19 compares this method with random search and the default configuration at the **same budget**. This is an empirical answer to the question, not a claim.
2. **Early prediction (`run.py ml`).**
   - It measures how accurately the compressed size (and therefore the configuration time) can be predicted before place & route from the synthesis netlist only.
   - This is useful in design-space exploration (DSE) and in systems that schedule reconfiguration time.
3. **Interpretation: which factor matters?**
   - Permutation importance on a model that sees all factors ranks the share of each factor.
   - The model is also tested leave-one-study-out to show its generalization to unseen designs.
4. **ML inside Vivado itself.**
   - The `Auto_1..3` directives of place_design (UltraScale+ and newer only) choose the strategy with an ML model.
   - S12 measures their effect on the bitstream size.

### Where it does **not** help

- **Predicting the size after route:**
  - `write_bitstream` takes a few seconds, so predicting it at this point has no practical value.
  - The value is in predicting **before** the expensive run.
- **Better compression with deep learning:**
  - The decompressor inside the FPGA configuration logic is fixed and understands only MFW.
  - A learned compressor can only be used for partials with a custom loader on ICAP. That is a different project with its own literature.
- **Language models (LLMs):**
  - They are useful for writing scripts and reviewing the literature.
  - Not for numeric prediction or optimization of this problem; numeric data and a statistical model do the job better.
- **Full placement with reinforcement learning (as in chip placement):**
  - It needs access to the placer, which Vivado does not give.
  - Its practical version is exactly the smart search over constraints (pblock) and directives, i.e. S19.

### Success criterion

We consider AI **useful** if three conditions hold:

1. In S19 the best AI result at an equal budget is smaller than random and is reached sooner.
2. The winning configuration is interpretable and agrees with S10 to S12.
3. In `run.py ml`, feature set **C** (with footprint) has a lower error than **B** (utilization only) on the same rows.

If none holds, a negative result is also reportable: "simple factors (utilization) are enough".
