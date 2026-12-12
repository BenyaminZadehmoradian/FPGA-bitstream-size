# S06 — Implementation noise: one RTL, different placer directives

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S06`). No data from other studies is read.

## 1. Study definition

**Question:** If the RTL and the device are fixed and only the place strategy changes, how much does the bitstream size (without/with compression) change? This "noise floor" is needed to interpret S01 and S03.

**Hypotheses:**

- H1: The uncompressed size is the same in all runs.
- H2: The bitstream content (md5) differs between runs.
- H3: The compressed size changes only a little (coefficient of variation below 5%); so larger differences in S01 come from the RTL, not from noise.

**Independent variable:** `place_design -directive` (7 values).

**Fixed (controlled) variables:** RTL and parameters (50% heterogeneous LUT), device, default route directive, bitstream options.

**Measured outputs:** Size without/with compression, md5, unique frames, gzip, run time.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | e1d57d8 |
| Start / end | 2026-10-27T14:54:07 / 2026-10-27T15:09:58 |
| Points run (successful/total) | 7 / 7 |

## 3. Results

| directive | LUT | Uncompressed (B) | md5 | Compressed (B) | Ratio | Unique frames | gzip | Run time (s) |
|---|---|---|---|---|---|---|---|---|
| Default | 44.6% | 2,192,012 | 6f001432 | 1,225,036 | 55.9% | 48.3% | 10.2% | 442 |
| Explore | 44.6% | 2,192,012 | 6f001432 | 1,225,036 | 55.9% | 48.3% | 10.2% | 442 |
| ExtraNetDelay_high | 44.6% | 2,192,012 | 6f001432 | 1,225,036 | 55.9% | 48.3% | 10.2% | 443 |
| SpreadLogic_high | 44.6% | 2,192,012 | 6f001432 | 1,225,036 | 55.9% | 48.3% | 10.2% | 429 |
| AltSpreadLogic_high | 44.6% | 2,192,012 | 5919cc28 | 1,421,796 | 64.9% | 57.6% | 10.5% | 479 |
| ExtraPostPlacementOpt | 44.6% | 2,192,012 | 6f001432 | 1,225,036 | 55.9% | 48.3% | 10.2% | 473 |
| WLDrivenBlockPlacement | 44.6% | 2,192,012 | 6f001432 | 1,225,036 | 55.9% | 48.3% | 10.2% | 472 |

## 4. Hypothesis checks

- **H1** (uncompressed identical): ✅ confirmed
- **H2** (content differs): ✅ confirmed (2 distinct md5 out of 7 runs)
- **H3** (small noise): ❌ rejected — mean 1,253,145 B, std. dev. 74,368 B, **CV = 5.93%**, range 1,225,036 to 1,421,796 B (16.06%)
- gzip noise: CV = 1.36%

**Groups of identical bitstreams (md5):**

- `6f001432`: Default, Explore, ExtraNetDelay_high, SpreadLogic_high, ExtraPostPlacementOpt, WLDrivenBlockPlacement → compressed 1,225,036 B
- `5919cc28`: AltSpreadLogic_high → compressed 1,421,796 B

> Vivado is **deterministic**: directives that did not make a different decision on this design without a timing constraint produced byte-for-byte identical bitstreams. So "random noise" is zero, and every change comes from a **placement decision** (such as spreading the logic).

## 5. Summary

- The CV of this study is the "noise floor": any compressed-size difference in S01/S03 that is much larger than this is attributed to the RTL.

## Appendix: errors

No errors were recorded.
