# S15 — Implementation style of one function: memory (BRAM/LUTRAM/FF), multiply (DSP/LUT), shift (SRL/FF)

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S15`). No data from other studies is read.

## 1. Study definition

**Question:** If the function stays fixed and only the hardware resource that implements it changes, how does the compressed size change? Which resource is the "cheapest" in the bitstream?

**Hypotheses:**

- H1: The uncompressed size is constant.
- H2: Memory in BRAM has the smallest compressed size (BRAM frames are filled only with non-zero content); LUTRAM and FF more.
- H3: Multiplication in DSP is smaller than multiplication in LUTs (few DSP frames and simple settings).
- H4: SRL is smaller than an FF chain (one LUT instead of 32 FFs).
- H5: The effects are about additive (small interaction in the factorial design).

**Independent variable:** Full factorial design: MEM_STYLE (block/distributed/registers) × MULT_STYLE (DSP/LUT) × SR_STYLE (SRL/FF) = 12 points.

**Fixed (controlled) variables:** Function (8 memories of 256×32, 16 multipliers, 64 chains of 64 bits, 5% lanes), device, 10 ns clock.

**Measured outputs:** LUT/FF/LUTRAM/SRL/BRAM/DSP, WNS, power, column×CR, size without/with compression.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-42-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | b22bf84 |
| Start / end | 2026-10-31T11:20:06 / 2026-10-31T11:48:56 |
| Points run (successful/total) | 12 / 12 |

## 3. Results

| Point | mem_style | mult_style | sr_style | m_lutram | m_srl | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mem_block__mul_lut__sr_srl | block | lut | srl | 0 | 128 | 3,518 | 3,883 | 4.0 | 16 | 1.484 | 0.286 | 16.7% | 111 | 934,732 | -18.36% | 453 |
| mem_dist__mul_lut__sr_ff | dist | lut | ff | 1760 | 0 | 5,077 | 8,189 | 0.0 | 16 | 1.737 | 0.334 | 20.1% | 130 | 1,056,012 | -7.77% | 600 |
| mem_dist__mul_lut__sr_srl | dist | lut | srl | 1760 | 128 | 5,203 | 4,157 | 0.0 | 16 | 1.689 | 0.298 | 21.5% | 148 | 1,116,808 | -2.46% | 565 |
| mem_block__mul_dsp__sr_srl | block | dsp | srl | 0 | 128 | 3,029 | 3,371 | 4.0 | 16 | 1.549 | 0.276 | 22.1% | 144 | 1,144,988 | 0.00% | 446 |
| mem_dist__mul_dsp__sr_srl | dist | dsp | srl | 1760 | 128 | 4,711 | 3,645 | 0.0 | 16 | 1.162 | 0.287 | 22.5% | 145 | 1,160,632 | 1.37% | 430 |
| mem_block__mul_lut__sr_ff | block | lut | ff | 0 | 0 | 3,390 | 7,915 | 4.0 | 16 | 1.360 | 0.324 | 24.0% | 157 | 1,200,608 | 4.86% | 486 |
| mem_block__mul_dsp__sr_ff | block | dsp | ff | 0 | 0 | 2,904 | 7,403 | 4.0 | 16 | 2.133 | 0.312 | 24.2% | 174 | 1,226,636 | 7.13% | 465 |
| mem_dist__mul_dsp__sr_ff | dist | dsp | ff | 1760 | 0 | 4,586 | 7,677 | 0.0 | 16 | 1.603 | 0.325 | 27.0% | 175 | 1,295,608 | 13.15% | 440 |
| mem_regs__mul_dsp__sr_ff | regs | dsp | ff | 0 | 0 | 21,359 | 20,528 | 0.0 | 16 | 1.319 | 0.738 | 51.4% | 310 | 2,176,276 | 90.07% | 1,150 |
| mem_regs__mul_dsp__sr_srl | regs | dsp | srl | 0 | 128 | 21,495 | 16,495 | 0.0 | 16 | 1.286 | 0.705 | 53.9% | 348 | 2,288,588 | 99.88% | 1,070 |
| mem_regs__mul_lut__sr_srl | regs | lut | srl | 0 | 128 | 21,973 | 24,347 | 0.0 | 16 | 0.828 | 0.758 | 68.6% | 404 | 2,801,052 | 144.64% | 1,236 |
| mem_regs__mul_lut__sr_ff | regs | lut | ff | 0 | 0 | 21,843 | 28,379 | 0.0 | 16 | 1.071 | 0.789 | 68.8% | 411 | 2,808,028 | 145.25% | 1,142 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.961 | 12 |
| FF | 0.969 | 12 |
| BRAM | -0.496 | 12 |
| Non-zero frames | 1.000 | 12 |
| Placement column×CR | 1.000 | 12 |
| Routing column×CR | 0.998 | 12 |
| Total column×CR | 0.998 | 12 |
| WNS | -0.701 | 12 |
| Power | 0.975 | 12 |

## 4. Hypothesis checks

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 200.41% (934,732 to 2,808,028 B)
  - Smallest: `mem_block__mul_lut__sr_srl`; largest: `mem_regs__mul_lut__sr_ff`.
- **H2**: ✅ — dist against block: 2.71%, regs against block: 123.52%
- **H3**: ✅ — lut against dsp: 6.72%
- **H4**: ✅ — ff against srl: 3.35%
- **H5** (additivity): mean error of the main-effects model = 8.92%, max = 23.50%

## Appendix: errors

No errors were recorded.
