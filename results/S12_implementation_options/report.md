# S12 — Implementation options (opt, power_opt, place, phys_opt, route) one at a time

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S12`). No data from other studies is read.

## 1. Study definition

**Question:** With fixed RTL and synthesis, which implementation step and which directive change the compressed size? Do Vivado's own machine-learning directives (`Auto_1..3`) have an effect?

**Hypotheses:**

- H1: The uncompressed size is constant.
- H2: Place directives have the largest effect (S06: up to +16% with AltSpreadLogic_high); route and phys_opt have a smaller effect.
- H3: power_opt_design changes the size (BRAM enable gating and clock gating add logic).
- H4: Directives that spread logic (SpreadLogic, ExtraNetDelay) increase column×CR and the compressed size.

**Independent variable:** One option per point: opt_design (8 directives + no opt), power_opt before/after place, place_design (all directives + no_timing_driven), phys_opt_design (9 directives), route_design (9 directives + no_timing_driven), phys_opt after route; + Auto_1..3 on UltraScale+.

**Fixed (controlled) variables:** Mixed RTL (20% LUT, DSP, BRAM, memory, SRL), default synthesis, device, 8 ns clock.

**Measured outputs:** LUT/FF, WNS, power, non-zero frames, column×CR, size without/with compression, run time.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-42-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | b22bf84 |
| Start / end | 2026-10-31T11:48:57 / 2026-10-31T11:57:35 |
| Points run (successful/total) | 56 / 56 |

## 3. Results

### `syn7`

| Point | option | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| place_AltSpreadLogic_medium | place_AltSpreadLogic_medium | 10,325 | 11,438 | 10.0 | 16 | 0.251 | 0.766 | 31.7% | 187 | 1,470,928 | -4.31% | 702 |
| opt_skip | opt_skip | 10,330 | 11,438 | 10.0 | 16 | 0.398 | 0.772 | 32.6% | 178 | 1,497,860 | -2.56% | 755 |
| place_RuntimeOptimized | place_RuntimeOptimized | 11,669 | 11,438 | 10.0 | 16 | 0.214 | 0.767 | 33.2% | 189 | 1,513,932 | -1.51% | 641 |
| place_EarlyBlockPlacement | place_EarlyBlockPlacement | 10,329 | 11,438 | 10.0 | 16 | 0.208 | 0.765 | 33.5% | 198 | 1,530,968 | -0.40% | 857 |
| route_Quick | route_Quick | 10,325 | 11,438 | 10.0 | 16 | -8.664 | 0.757 | 33.5% | 188 | 1,531,872 | -0.34% | 604 |
| route_MoreGlobalIterations | route_MoreGlobalIterations | 10,325 | 11,438 | 10.0 | 16 | 0.435 | 0.763 | 33.8% | 188 | 1,533,928 | -0.21% | 690 |
| opt_ExploreSequentialArea | opt_ExploreSequentialArea | 10,328 | 11,422 | 10.0 | 16 | 0.197 | 0.766 | 33.5% | 195 | 1,536,312 | -0.06% | 836 |
| route_AdvancedSkewModeling | route_AdvancedSkewModeling | 10,325 | 11,438 | 10.0 | 16 | 0.304 | 0.763 | 33.7% | 192 | 1,536,376 | -0.05% | 690 |
| place_Explore | place_Explore | 10,325 | 11,438 | 10.0 | 16 | 0.173 | 0.764 | 33.7% | 194 | 1,536,932 | -0.02% | 717 |
| place_WLDrivenBlockPlacement | place_WLDrivenBlockPlacement | 10,325 | 11,438 | 10.0 | 16 | 0.173 | 0.764 | 33.7% | 194 | 1,536,932 | -0.02% | 733 |
| place_ExtraPostPlacementOpt | place_ExtraPostPlacementOpt | 10,325 | 11,438 | 10.0 | 16 | 0.173 | 0.764 | 33.7% | 194 | 1,536,932 | -0.02% | 702 |
| place_SpreadLogic_high | place_SpreadLogic_high | 10,325 | 11,438 | 10.0 | 16 | 0.173 | 0.764 | 33.7% | 194 | 1,536,932 | -0.02% | 706 |
| place_SpreadLogic_low | place_SpreadLogic_low | 10,325 | 11,438 | 10.0 | 16 | 0.173 | 0.764 | 33.7% | 194 | 1,536,932 | -0.02% | 705 |
| base | base | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 813 |
| opt_AddRemap | opt_AddRemap | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 815 |
| opt_Default | opt_Default | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 812 |
| phys_Explore | phys_Explore | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 700 |
| phys_ExploreWithHoldFix | phys_ExploreWithHoldFix | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 702 |
| phys_ExploreWithAggressiveHoldFix | phys_ExploreWithAggressiveHo | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 705 |
| phys_AggressiveExplore | phys_AggressiveExplore | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 699 |
| phys_AlternateReplication | phys_AlternateReplication | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 698 |
| phys_AggressiveFanoutOpt | phys_AggressiveFanoutOpt | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 712 |
| phys_AddRetime | phys_AddRetime | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 721 |
| phys_AlternateFlowWithRetiming | phys_AlternateFlowWithRetimi | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 727 |
| phys_Default | phys_Default | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 724 |
| route_Explore | route_Explore | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 698 |
| route_AggressiveExplore | route_AggressiveExplore | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 675 |
| route_AlternateCLBRouting | route_AlternateCLBRouting | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 723 |
| route_RuntimeOptimized | route_RuntimeOptimized | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 739 |
| postroute_phys_Explore | postroute_phys_Explore | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 710 |
| postroute_phys_AggressiveExplore | postroute_phys_AggressiveExp | 10,325 | 11,438 | 10.0 | 16 | 0.339 | 0.763 | 33.8% | 191 | 1,537,164 | 0.00% | 700 |
| power_opt_post | power_opt_post | 10,329 | 11,438 | 10.0 | 16 | 0.339 | 0.764 | 33.8% | 192 | 1,538,716 | 0.10% | 819 |
| route_NoTimingRelaxation | route_NoTimingRelaxation | 10,325 | 11,438 | 10.0 | 16 | 0.462 | 0.766 | 33.8% | 193 | 1,539,896 | 0.18% | 740 |
| route_HigherDelayCost | route_HigherDelayCost | 10,325 | 11,438 | 10.0 | 16 | 0.428 | 0.760 | 33.8% | 194 | 1,540,992 | 0.25% | 737 |
| opt_ExploreWithRemap | opt_ExploreWithRemap | 10,277 | 11,438 | 10.0 | 16 | 0.227 | 0.766 | 34.5% | 201 | 1,568,016 | 2.01% | 862 |
| place_ExtraTimingOpt | place_ExtraTimingOpt | 10,326 | 11,438 | 10.0 | 16 | 0.273 | 0.766 | 34.6% | 203 | 1,577,820 | 2.64% | 800 |
| place_AltSpreadLogic_high | place_AltSpreadLogic_high | 10,326 | 11,438 | 10.0 | 16 | 0.354 | 0.764 | 34.7% | 202 | 1,578,984 | 2.72% | 813 |
| opt_ExploreArea | opt_ExploreArea | 10,325 | 11,438 | 10.0 | 16 | 0.496 | 0.765 | 35.1% | 209 | 1,589,540 | 3.41% | 842 |
| place_no_timing_driven | place_no_timing_driven | 11,702 | 11,438 | 10.0 | 16 | -1.084 | 0.766 | 35.6% | 201 | 1,604,360 | 4.37% | 383 |
| place_AltSpreadLogic_low | place_AltSpreadLogic_low | 10,326 | 11,438 | 10.0 | 16 | 0.311 | 0.770 | 35.4% | 216 | 1,609,120 | 4.68% | 844 |
| place_ExtraNetDelay_low | place_ExtraNetDelay_low | 10,324 | 11,438 | 10.0 | 16 | 0.409 | 0.767 | 35.8% | 211 | 1,614,448 | 5.03% | 750 |
| place_Quick | place_Quick | 11,673 | 11,438 | 10.0 | 16 | -1.100 | 0.763 | 37.2% | 214 | 1,667,824 | 8.50% | 618 |
| route_no_timing_driven | route_no_timing_driven | 10,358 | 11,438 | 10.0 | 16 | -1.683 | 0.762 | 38.5% | 206 | 1,700,716 | 10.64% | 332 |
| place_ExtraNetDelay_high | place_ExtraNetDelay_high | 10,325 | 11,438 | 10.0 | 16 | 0.272 | 0.768 | 38.3% | 216 | 1,702,480 | 10.75% | 802 |
| opt_Explore | opt_Explore | 10,327 | 11,438 | 10.0 | 16 | 0.139 | 0.765 | 39.5% | 217 | 1,735,428 | 12.90% | 774 |
| opt_NoBramPowerOpt | opt_NoBramPowerOpt | 10,327 | 11,438 | 10.0 | 16 | 0.139 | 0.765 | 39.5% | 217 | 1,735,428 | 12.90% | 751 |
| opt_RuntimeOptimized | opt_RuntimeOptimized | 10,327 | 11,438 | 10.0 | 16 | 0.139 | 0.765 | 39.5% | 217 | 1,735,428 | 12.90% | 793 |
| power_opt_pre | power_opt_pre | 10,441 | 11,438 | 10.0 | 16 | 0.076 | 0.748 | 41.8% | 240 | 1,841,060 | 19.77% | 856 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.119 | 48 |
| FF | 0.068 | 48 |
| Non-zero frames | 0.998 | 48 |
| Placement column×CR | 0.963 | 48 |
| Routing column×CR | 0.935 | 48 |
| Total column×CR | 0.935 | 48 |
| WNS | -0.051 | 48 |
| Power | -0.286 | 48 |

**Hypothesis checks (syn7):**

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 25.16% (1,470,928 to 1,841,060 B)
  - Smallest: `place_AltSpreadLogic_medium`; largest: `power_opt_pre`.
  - Smallest with timing met (WNS ≥ 0): `place_AltSpreadLogic_medium` = 1,470,928 B.

Largest |Δ| per step (H2): power = 19.77%, opt = 12.90%, place = 10.75%, route = 10.64%, base = 0.00%, phys = 0.00%, postroute = 0.00%
- H3 (power_opt): power_opt_pre 19.77%, power_opt_post 0.10%

### `synUS`

| Point | option | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| us_base | base | 11,307 | 12,594 | 0.0 | 16 | 0.402 | 1.171 | 28.9% | 128 | 2,653,276 | 0.00% | 1,133 |
| us_place_Auto_2 | place_Auto_2 | 11,307 | 12,594 | 0.0 | 16 | 0.402 | 1.171 | 28.9% | 128 | 2,653,276 | 0.00% | 1,180 |
| us_place_Explore | place_Explore | 11,307 | 12,594 | 0.0 | 16 | 0.402 | 1.171 | 28.9% | 128 | 2,653,276 | 0.00% | 1,146 |
| us_route_Explore | route_Explore | 11,307 | 12,594 | 0.0 | 16 | 0.575 | 1.170 | 29.0% | 128 | 2,654,492 | 0.05% | 950 |
| us_route_AggressiveExplore | route_AggressiveExplore | 11,307 | 12,594 | 0.0 | 16 | 0.575 | 1.170 | 29.0% | 128 | 2,654,492 | 0.05% | 862 |
| us_place_Auto_3 | place_Auto_3 | 11,310 | 12,594 | 0.0 | 16 | 0.742 | 1.170 | 29.1% | 129 | 2,659,536 | 0.24% | 1,263 |
| us_place_Auto_1 | place_Auto_1 | 11,309 | 12,594 | 0.0 | 16 | 0.635 | 1.175 | 35.8% | 163 | 2,979,432 | 12.29% | 1,225 |
| us_place_AltSpreadLogic_high | place_AltSpreadLogic_high | 11,304 | 12,594 | 0.0 | 16 | 0.305 | 1.175 | 40.0% | 184 | 3,196,504 | 20.47% | 1,162 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | -0.460 | 8 |
| Non-zero frames | 1.000 | 8 |
| Placement column×CR | 0.995 | 8 |
| Routing column×CR | 1.000 | 8 |
| Total column×CR | 1.000 | 8 |
| WNS | -0.296 | 8 |
| Power | 0.936 | 8 |

**Hypothesis checks (synUS):**

- **H1 – constant uncompressed size:** ✅ confirmed (5,568,668)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 20.47% (2,653,276 to 3,196,504 B)
  - Smallest: `us_base`; largest: `us_place_AltSpreadLogic_high`.

Largest |Δ| per step (H2): place = 20.47%, route = 0.05%, base = 0.00%

## 5. Summary

- This table shows the "budget" of each implementation step on the compressed size; compare with the S18 noise floor.
- The `Auto_n` directives use Vivado's own machine-learning model to choose the strategy and exist only on UltraScale+ and newer.

## Appendix: errors

No errors were recorded.
