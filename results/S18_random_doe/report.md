# S18 — Random design of experiments over all factors together (+ replicates for noise) — machine-learning data

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S18`). No data from other studies is read.

## 1. Study definition

**Question:** When all factors (RTL, synthesis, implementation, clock constraint, floorplan) change together, which have the largest share in the compressed size? How accurately does a machine-learning model predict it from data available before bitstream generation? What is the noise floor (same configuration, same-size RTL with another seed)?

**Hypotheses:**

- H1: The uncompressed size is constant at all points.
- H2: The noise floor (CV of twelve replicates with different SEED) is below 1%.
- H3: Resources (LUT/FF/BRAM/DSP) explain more than 80% of the variance of the compressed size (R² of a linear model).
- H4: Adding footprint features (column×CR) and implementation settings significantly reduces the prediction error (in `run.py ml`).

**Independent variable:** Random sample (fixed seed 2026) of: LANES, HETERO, MULT_LANES, NBRAM and its content, MEM_N/MEM_STYLE, SR_N, SEED, synthesis directive, opt, power_opt, place, phys_opt, route, clock period, pblock (fill, height, alignment).

**Fixed (controlled) variables:** Device (xc7a35t), Vivado, bitstream options.

**Measured outputs:** All columns: resources, WNS/TNS, power, placement/routing column×CR, non-zero frames, size without/with compression.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 953a4eb |
| Start / end | 2026-10-28T11:02:27 / 2026-10-28T16:46:55 |
| Points run (successful/total) | 170 / 172 |

## 3. Results

- Successful DoE points: 158 of 160; noise replicates: 12

- Compressed size: min 334,772, max 1,383,760, mean 836,033 B

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.749 | 158 |
| FF | 0.724 | 158 |
| BRAM | -0.065 | 158 |
| DSP | 0.131 | 158 |
| Non-zero frames | 0.999 | 158 |
| Placement column×CR | 0.976 | 158 |
| Routing column×CR | 0.971 | 158 |
| Total column×CR | 0.971 | 158 |
| WNS | -0.093 | 121 |
| Power | 0.214 | 158 |

## 4. Hypothesis checks

- **H1**: ✅ (2,192,012)
- **H2** noise floor: CV = 18.64%, range = 68.27% (n = 12) → ❌
- **H3** R² of the linear model (LUT, FF, BRAM, DSP) = 0.566 → ❌; coefficients (B per unit): LUT 55.4, FF 10.4, BRAM -853, DSP 556
- **H4**: checked with `python3 experiments/run.py ml` (`experiments/ml/results/report.md`).

## Appendix: errors and failed runs

These points are not included in the analysis above. Full log: `work/<study>/<point>/vivado.log`.

| Point | variant | Status | Message |
|---|---|---|---|
| doe_070 |  | FAILED | pblock: device too small for fill=0.5 rows_cr=2 x0_frac=0.0 |
| doe_111 |  | FAILED | pblock: device too small for fill=0.9 rows_cr=1 x0_frac=0.0 |
