# S11 — Synthesis options (synth_design) one at a time

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S11`). No data from other studies is read.

## 1. Study definition

**Question:** Which synthesis options change the compressed bitstream size (and therefore the configuration time), by how much, and at what cost in resources and timing?

**Hypotheses:**

- H1: The uncompressed size is constant for all options.
- H2: At least one option changes the compressed size by more than 1%.
- H3: Options that reduce resources (AreaOptimized_*, resource_sharing) reduce the compressed size; options that move logic into LUTs (max_dsp 0, max_bram 0, no_srlextract) increase it.
- H4: The effect of each option is explained by the number of touched column×CR (high r).

**Independent variable:** One synth_design option per point (directive, flatten_hierarchy, fsm_extraction, resource_sharing, shreg_min_size, max_bram/dsp, no_lc, control_set_opt_threshold, keep_equivalent_registers, retiming, cascade_dsp, bufg, fanout_limit, no_srlextract).

**Fixed (controlled) variables:** RTL (two designs: a synthetic mix and a real combination PicoRV32+SHA-256+AES), device, 10 ns clock, default implementation directives.

**Measured outputs:** LUT/FF/BRAM/DSP, WNS, power, non-zero frames, column×CR, size without/with compression.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-28T18:59:02 / 2026-10-28T21:18:10 |
| Points run (successful/total) | 76 / 76 |

## 3. Results

### Design `real`

| Point | option | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real_dir_PowerOptimized_high | dir_PowerOptimized_high | 11,947 | 10,020 | 0.0 | 0 | -2.404 | 0.279 | 30.4% | 177 | 1,430,960 | -16.39% | 661 |
| real_fsm_sequential | fsm_sequential | 12,778 | 10,020 | 0.0 | 0 | -2.766 | 0.302 | 32.0% | 194 | 1,489,176 | -12.98% | 609 |
| real_no_timing_driven | no_timing_driven | 12,468 | 10,021 | 0.0 | 0 | -2.086 | 0.260 | 32.0% | 196 | 1,492,512 | -12.79% | 486 |
| real_fsm_gray | fsm_gray | 12,299 | 10,029 | 0.0 | 0 | -2.541 | 0.362 | 33.5% | 210 | 1,549,980 | -9.43% | 643 |
| real_dir_RuntimeOptimized | dir_RuntimeOptimized | 12,799 | 9,975 | 0.0 | 0 | -1.915 | 0.283 | 35.3% | 208 | 1,613,248 | -5.73% | 594 |
| real_flat_none | flat_none | 12,361 | 10,992 | 0.0 | 0 | -2.053 | 0.242 | 36.8% | 228 | 1,672,824 | -2.25% | 614 |
| real_fsm_one_hot | fsm_one_hot | 12,065 | 10,035 | 0.0 | 0 | -1.715 | 0.242 | 38.0% | 228 | 1,703,756 | -0.45% | 683 |
| real_base | base | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 671 |
| real_dir_AreaMapLargeShiftRegToBRAM | dir_AreaMapLargeShiftRegToBR | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 674 |
| real_dir_AreaMultThresholdDSP | dir_AreaMultThresholdDSP | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 671 |
| real_dir_FewerCarryChains | dir_FewerCarryChains | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 676 |
| real_dir_PerformanceOptimized | dir_PerformanceOptimized | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 683 |
| real_dir_LogicCompaction | dir_LogicCompaction | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 677 |
| real_dir_PowerOptimized_medium | dir_PowerOptimized_medium | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 682 |
| real_share_on | share_on | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 692 |
| real_shreg_min_5 | shreg_min_5 | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 678 |
| real_shreg_min_33 | shreg_min_33 | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 668 |
| real_no_srlextract | no_srlextract | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 692 |
| real_max_bram_0 | max_bram_0 | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 688 |
| real_max_dsp_0 | max_dsp_0 | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 699 |
| real_cascade_dsp_tree | cascade_dsp_tree | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 686 |
| real_cascade_dsp_force | cascade_dsp_force | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 687 |
| real_fanout_64 | fanout_64 | 12,423 | 10,021 | 0.0 | 0 | -1.975 | 0.268 | 38.1% | 230 | 1,711,388 | 0.00% | 585 |
| real_no_lc | no_lc | 13,111 | 10,021 | 0.0 | 0 | -1.901 | 0.270 | 39.6% | 235 | 1,758,976 | 2.78% | 700 |
| real_cso_0 | cso_0 | 12,465 | 10,018 | 0.0 | 0 | -2.102 | 0.203 | 39.6% | 238 | 1,764,616 | 3.11% | 630 |
| real_cso_1 | cso_1 | 12,465 | 10,018 | 0.0 | 0 | -2.102 | 0.203 | 39.6% | 238 | 1,764,616 | 3.11% | 625 |
| real_share_off | share_off | 13,062 | 10,028 | 0.0 | 0 | -2.111 | 0.301 | 39.7% | 229 | 1,768,652 | 3.35% | 629 |
| real_bufg_0 | bufg_0 | 12,446 | 10,021 | 0.0 | 0 | -2.026 | 0.268 | 41.3% | 253 | 1,828,300 | 6.83% | 657 |
| real_dir_AlternateRoutability | dir_AlternateRoutability | 12,503 | 10,011 | 0.0 | 0 | -2.026 | 0.302 | 41.0% | 248 | 1,831,276 | 7.01% | 657 |
| real_cso_16 | cso_16 | 12,479 | 10,021 | 0.0 | 0 | -2.561 | 0.315 | 41.1% | 262 | 1,837,128 | 7.35% | 622 |
| real_fsm_off | fsm_off | 12,732 | 10,009 | 0.0 | 0 | -3.329 | 0.282 | 42.8% | 250 | 1,874,324 | 9.52% | 679 |
| real_flat_full | flat_full | 12,444 | 10,021 | 0.0 | 0 | -1.918 | 0.266 | 42.2% | 267 | 1,878,944 | 9.79% | 632 |
| real_fsm_johnson | fsm_johnson | 12,872 | 10,025 | 0.0 | 0 | -2.265 | 0.269 | 43.0% | 257 | 1,886,868 | 10.25% | 627 |
| real_dir_AreaOptimized_medium | dir_AreaOptimized_medium | 12,032 | 10,039 | 0.0 | 0 | -2.343 | 0.255 | 44.5% | 263 | 1,952,352 | 14.08% | 711 |
| real_retiming | retiming | 12,326 | 11,274 | 0.0 | 0 | 0.193 | 0.292 | 44.5% | 268 | 1,952,840 | 14.11% | 684 |
| real_global_retiming_on | global_retiming_on | 12,326 | 11,274 | 0.0 | 0 | 0.193 | 0.292 | 44.5% | 268 | 1,952,840 | 14.11% | 701 |
| real_keep_equiv | keep_equiv | 12,809 | 11,194 | 0.0 | 0 | -2.434 | 0.313 | 46.2% | 270 | 2,005,156 | 17.17% | 663 |
| real_dir_AreaOptimized_high | dir_AreaOptimized_high | 11,991 | 10,025 | 0.0 | 0 | -1.768 | 0.261 | 47.4% | 287 | 2,049,076 | 19.73% | 808 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.025 | 38 |
| FF | 0.411 | 38 |
| Non-zero frames | 0.999 | 38 |
| Placement column×CR | 0.994 | 38 |
| Routing column×CR | 0.982 | 38 |
| Total column×CR | 0.982 | 38 |
| WNS | 0.318 | 38 |
| Power | -0.029 | 38 |

**Hypothesis checks (real):**

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 43.20% (1,430,960 to 2,049,076 B)
  - Smallest: `real_dir_PowerOptimized_high`; largest: `real_dir_AreaOptimized_high`.
  - Smallest with timing met (WNS ≥ 0): `real_retiming` = 1,952,840 B.

Largest effects: `dir_AreaOptimized_high` 19.73%, `keep_equiv` 17.17%, `dir_PowerOptimized_high` -16.39%, `retiming` 14.11%, `global_retiming_on` 14.11%, `dir_AreaOptimized_medium` 14.08%, `fsm_sequential` -12.98%, `no_timing_driven` -12.79%

### Design `syn`

| Point | option | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| syn_flat_none | flat_none | 10,917 | 11,436 | 10.0 | 16 | 0.516 | 0.647 | 32.9% | 193 | 1,513,532 | -7.47% | 584 |
| syn_dir_PowerOptimized_medium | dir_PowerOptimized_medium | 10,393 | 11,440 | 10.0 | 16 | 0.471 | 0.613 | 33.2% | 186 | 1,521,000 | -7.01% | 662 |
| syn_flat_full | flat_full | 10,328 | 11,438 | 10.0 | 16 | 1.244 | 0.628 | 33.8% | 190 | 1,535,880 | -6.10% | 572 |
| syn_dir_AreaOptimized_high | dir_AreaOptimized_high | 10,335 | 11,428 | 10.5 | 16 | 1.011 | 0.631 | 33.7% | 192 | 1,539,820 | -5.86% | 692 |
| syn_dir_PowerOptimized_high | dir_PowerOptimized_high | 10,392 | 11,440 | 10.0 | 16 | 0.449 | 0.610 | 33.8% | 194 | 1,543,336 | -5.64% | 649 |
| syn_no_srlextract | no_srlextract | 10,301 | 12,445 | 10.0 | 16 | 0.325 | 0.632 | 34.7% | 198 | 1,574,440 | -3.74% | 588 |
| syn_keep_equiv | keep_equiv | 10,350 | 11,501 | 10.0 | 16 | 1.072 | 0.631 | 36.0% | 207 | 1,623,584 | -0.74% | 501 |
| syn_base | base | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 644 |
| syn_dir_AreaMultThresholdDSP | dir_AreaMultThresholdDSP | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 612 |
| syn_dir_PerformanceOptimized | dir_PerformanceOptimized | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 603 |
| syn_dir_LogicCompaction | dir_LogicCompaction | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 602 |
| syn_fsm_one_hot | fsm_one_hot | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 607 |
| syn_fsm_sequential | fsm_sequential | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 609 |
| syn_fsm_johnson | fsm_johnson | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 596 |
| syn_fsm_gray | fsm_gray | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 595 |
| syn_share_on | share_on | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 591 |
| syn_shreg_min_5 | shreg_min_5 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 606 |
| syn_shreg_min_33 | shreg_min_33 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 614 |
| syn_cso_0 | cso_0 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 594 |
| syn_cso_1 | cso_1 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 586 |
| syn_cso_16 | cso_16 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 585 |
| syn_retiming | retiming | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 559 |
| syn_global_retiming_on | global_retiming_on | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 555 |
| syn_cascade_dsp_tree | cascade_dsp_tree | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 553 |
| syn_cascade_dsp_force | cascade_dsp_force | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 496 |
| syn_bufg_0 | bufg_0 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 506 |
| syn_fanout_64 | fanout_64 | 10,328 | 11,438 | 10.0 | 16 | 0.944 | 0.629 | 36.3% | 205 | 1,635,668 | 0.00% | 487 |
| syn_dir_AreaMapLargeShiftRegToBRAM | dir_AreaMapLargeShiftRegToBR | 10,299 | 11,428 | 10.5 | 16 | 1.282 | 0.630 | 36.7% | 205 | 1,648,392 | 0.78% | 637 |
| syn_dir_AlternateRoutability | dir_AlternateRoutability | 10,932 | 11,438 | 10.0 | 16 | 0.505 | 0.649 | 38.4% | 207 | 1,698,532 | 3.84% | 634 |
| syn_dir_FewerCarryChains | dir_FewerCarryChains | 10,331 | 11,438 | 10.0 | 16 | 0.829 | 0.629 | 37.8% | 222 | 1,700,956 | 3.99% | 589 |
| syn_no_lc | no_lc | 11,686 | 11,438 | 10.0 | 16 | 0.958 | 0.636 | 38.5% | 210 | 1,710,200 | 4.56% | 535 |
| syn_fsm_off | fsm_off | 10,291 | 11,437 | 10.0 | 16 | 0.250 | 0.629 | 38.4% | 241 | 1,732,240 | 5.90% | 730 |
| syn_no_timing_driven | no_timing_driven | 10,307 | 11,438 | 10.0 | 16 | 1.137 | 0.629 | 39.1% | 243 | 1,752,916 | 7.17% | 428 |
| syn_share_off | share_off | 10,348 | 11,465 | 10.0 | 16 | 1.382 | 0.628 | 40.8% | 233 | 1,803,364 | 10.25% | 590 |
| syn_dir_RuntimeOptimized | dir_RuntimeOptimized | 11,425 | 11,949 | 10.0 | 32 | -0.612 | 0.675 | 41.7% | 247 | 1,834,124 | 12.13% | 666 |
| syn_max_bram_0 | max_bram_0 | 17,462 | 11,701 | 0.0 | 16 | 0.795 | 0.730 | 42.5% | 253 | 1,866,256 | 14.10% | 880 |
| syn_dir_AreaOptimized_medium | dir_AreaOptimized_medium | 10,370 | 11,438 | 10.0 | 16 | 0.252 | 0.631 | 45.2% | 256 | 1,963,608 | 20.05% | 654 |
| syn_max_dsp_0 | max_dsp_0 | 15,522 | 11,949 | 10.0 | 0 | -0.632 | 0.782 | 49.4% | 286 | 2,117,120 | 29.43% | 854 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.628 | 38 |
| FF | 0.315 | 38 |
| BRAM | -0.288 | 38 |
| DSP | -0.278 | 38 |
| Non-zero frames | 0.999 | 38 |
| Placement column×CR | 0.985 | 38 |
| Routing column×CR | 0.966 | 38 |
| Total column×CR | 0.966 | 38 |
| WNS | -0.532 | 38 |
| Power | 0.743 | 38 |

**Hypothesis checks (syn):**

- **H1 – constant uncompressed size:** ✅ confirmed (3,825,788)
- **H2 – the factor affects the compressed size (range > 1.0%):** ✅ confirmed — range 39.88% (1,513,532 to 2,117,120 B)
  - Smallest: `syn_flat_none`; largest: `syn_max_dsp_0`.
  - Smallest with timing met (WNS ≥ 0): `syn_flat_none` = 1,513,532 B.

Largest effects: `max_dsp_0` 29.43%, `dir_AreaOptimized_medium` 20.05%, `max_bram_0` 14.10%, `dir_RuntimeOptimized` 12.13%, `share_off` 10.25%, `flat_none` -7.47%, `no_timing_driven` 7.17%, `dir_PowerOptimized_medium` -7.01%

## 5. Summary

- Each option affects the compressed size only through the resources it uses; the correlation table shows which mediating variable (LUT, column×CR, …) carries the effect.
- Options that failed (for example, not supported in this version/family) are listed in the appendix.

## Appendix: errors

No errors were recorded.
