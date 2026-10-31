# S12 — گزینه‌های پیاده‌سازی (opt، power_opt، place، phys_opt، route) یکی‌یکی

> این گزارش به‌طور خودکار از `results/results.csv` همین مطالعه ساخته شده است (`python3 experiments/run.py report S12`). هیچ داده‌ای از مطالعه‌های دیگر خوانده نشده است.

## ۱. تعریف مطالعه

**سؤال:** با RTL و سنتز ثابت، کدام مرحله و کدام directive پیاده‌سازی اندازه‌ی فشرده را عوض می‌کند؟ آیا directiveهای مبتنی بر یادگیری ماشینِ خود Vivado (`Auto_1..3`) هم اثری دارند؟

**فرضیه‌ها:**

- H1: اندازه‌ی غیرفشرده ثابت است.
- H2: directiveهای place بیشترین اثر را دارند (S06: تا +۱۶٪ با AltSpreadLogic_high)؛ route و phys_opt اثر کمتری دارند.
- H3: power_opt_design اندازه را تغییر می‌دهد (BRAM enable gating و clock gating منطق اضافه می‌کند).
- H4: directiveهایی که منطق را پخش می‌کنند (SpreadLogic، ExtraNetDelay) ستون×CR و اندازه‌ی فشرده را بالا می‌برند.

**متغیر مستقل:** یک گزینه در هر نقطه: opt_design (۸ directive + بدون opt)، power_opt قبل/بعد از place، place_design (همه‌ی directiveها + no_timing_driven)، phys_opt_design (۹ directive)، route_design (۹ directive + no_timing_driven)، phys_opt بعد از route؛ + Auto_1..3 روی UltraScale+.

**متغیرهای ثابت (کنترل):** RTL ترکیبی (۲۰٪ LUT، DSP، BRAM، حافظه، SRL)، سنتز پیش‌فرض، دیوایس، کلاک ۸ ns.

**خروجی‌های اندازه‌گیری‌شده:** LUT/FF، WNS، توان، frame غیرصفر، ستون×CR، اندازه‌ی بدون/با compression، زمان اجرا.

## ۲. محیط اجرا

| مورد | مقدار |
|---|---|
| نسخه‌ی Vivado | 2025.2.1 |
| سیستم‌عامل | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 هسته / 91.7 GB |
| commit مخزن | 10b8469 |
| شروع / پایان | 2026-10-28T16:46:55 / 2026-10-28T18:59:02 |
| نقاط اجراشده (موفق/کل) | 54 / 56 |

## ۳. نتایج

### `syn7`

| نقطه | option | LUT | FF | BRAM | DSP | WNS (ns) | توان (W) | frame غیرصفر | ستون×CR | با comp. (B) | Δ نسبت به مبنا | زمان (s) |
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
| place_AltSpreadLogic_low | place_AltSpreadLogic_low | 10,326 | 11,438 | 10.0 | 16 | 0.311 | 0.770 | 35.4% | 216 | 1,609,120 | 4.68% | 844 |
| place_ExtraNetDelay_low | place_ExtraNetDelay_low | 10,324 | 11,438 | 10.0 | 16 | 0.409 | 0.767 | 35.8% | 211 | 1,614,448 | 5.03% | 750 |
| place_Quick | place_Quick | 11,673 | 11,438 | 10.0 | 16 | -1.100 | 0.763 | 37.2% | 214 | 1,667,824 | 8.50% | 618 |
| place_ExtraNetDelay_high | place_ExtraNetDelay_high | 10,325 | 11,438 | 10.0 | 16 | 0.272 | 0.768 | 38.3% | 216 | 1,702,480 | 10.75% | 802 |
| opt_Explore | opt_Explore | 10,327 | 11,438 | 10.0 | 16 | 0.139 | 0.765 | 39.5% | 217 | 1,735,428 | 12.90% | 774 |
| opt_NoBramPowerOpt | opt_NoBramPowerOpt | 10,327 | 11,438 | 10.0 | 16 | 0.139 | 0.765 | 39.5% | 217 | 1,735,428 | 12.90% | 751 |
| opt_RuntimeOptimized | opt_RuntimeOptimized | 10,327 | 11,438 | 10.0 | 16 | 0.139 | 0.765 | 39.5% | 217 | 1,735,428 | 12.90% | 793 |
| power_opt_pre | power_opt_pre | 10,441 | 11,438 | 10.0 | 16 | 0.076 | 0.748 | 41.8% | 240 | 1,841,060 | 19.77% | 856 |

| پیش‌بین | r با اندازه‌ی فشرده | n |
|---|---|---|
| LUT | 0.106 | 46 |
| FF | 0.063 | 46 |
| frame غیرصفر | 0.998 | 46 |
| ستون×CR جایابی | 0.968 | 46 |
| ستون×CR مسیریابی | 0.944 | 46 |
| ستون×CR کل | 0.944 | 46 |
| WNS | 0.007 | 46 |
| توان | -0.284 | 46 |

**بررسی فرضیه‌ها (syn7):**

- **H1 – اندازه‌ی غیرفشرده ثابت:** ✅ تأیید شد (3,825,788)
- **H2 – عامل روی اندازه‌ی فشرده اثر دارد (بازه > 1.0%):** ✅ تأیید شد — بازه 25.16% (1,470,928 تا 1,841,060 B)
  - کوچک‌ترین: `place_AltSpreadLogic_medium`؛ بزرگ‌ترین: `power_opt_pre`.
  - کوچک‌ترین با timing برآورده (WNS ≥ 0): `place_AltSpreadLogic_medium` = 1,470,928 B.

بیشترین |Δ| در هر مرحله (H2): power = 19.77%، opt = 12.90%، place = 10.75%، route = 0.34%، base = 0.00%، phys = 0.00%، postroute = 0.00%
- H3 (power_opt): power_opt_pre 19.77%، power_opt_post 0.10%

### `synUS`

| نقطه | option | LUT | FF | BRAM | DSP | WNS (ns) | توان (W) | frame غیرصفر | ستون×CR | با comp. (B) | Δ نسبت به مبنا | زمان (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| us_base | base | 11,307 | 12,594 | 0.0 | 16 | 0.402 | 1.171 | 28.9% | 128 | 2,653,276 | 0.00% | 1,133 |
| us_place_Auto_2 | place_Auto_2 | 11,307 | 12,594 | 0.0 | 16 | 0.402 | 1.171 | 28.9% | 128 | 2,653,276 | 0.00% | 1,180 |
| us_place_Explore | place_Explore | 11,307 | 12,594 | 0.0 | 16 | 0.402 | 1.171 | 28.9% | 128 | 2,653,276 | 0.00% | 1,146 |
| us_route_Explore | route_Explore | 11,307 | 12,594 | 0.0 | 16 | 0.575 | 1.170 | 29.0% | 128 | 2,654,492 | 0.05% | 950 |
| us_route_AggressiveExplore | route_AggressiveExplore | 11,307 | 12,594 | 0.0 | 16 | 0.575 | 1.170 | 29.0% | 128 | 2,654,492 | 0.05% | 862 |
| us_place_Auto_3 | place_Auto_3 | 11,310 | 12,594 | 0.0 | 16 | 0.742 | 1.170 | 29.1% | 129 | 2,659,536 | 0.24% | 1,263 |
| us_place_Auto_1 | place_Auto_1 | 11,309 | 12,594 | 0.0 | 16 | 0.635 | 1.175 | 35.8% | 163 | 2,979,432 | 12.29% | 1,225 |
| us_place_AltSpreadLogic_high | place_AltSpreadLogic_high | 11,304 | 12,594 | 0.0 | 16 | 0.305 | 1.175 | 40.0% | 184 | 3,196,504 | 20.47% | 1,162 |

| پیش‌بین | r با اندازه‌ی فشرده | n |
|---|---|---|
| LUT | -0.460 | 8 |
| frame غیرصفر | 1.000 | 8 |
| ستون×CR جایابی | 0.995 | 8 |
| ستون×CR مسیریابی | 1.000 | 8 |
| ستون×CR کل | 1.000 | 8 |
| WNS | -0.296 | 8 |
| توان | 0.936 | 8 |

**بررسی فرضیه‌ها (synUS):**

- **H1 – اندازه‌ی غیرفشرده ثابت:** ✅ تأیید شد (5,568,668)
- **H2 – عامل روی اندازه‌ی فشرده اثر دارد (بازه > 1.0%):** ✅ تأیید شد — بازه 20.47% (2,653,276 تا 3,196,504 B)
  - کوچک‌ترین: `us_base`؛ بزرگ‌ترین: `us_place_AltSpreadLogic_high`.

بیشترین |Δ| در هر مرحله (H2): place = 20.47%، route = 0.05%، base = 0.00%

## ۵. جمع‌بندی

- این جدول «بودجه‌ی» هر مرحله‌ی پیاده‌سازی را روی اندازه‌ی فشرده نشان می‌دهد؛ با کف نویز S18 مقایسه کنید.
- directiveهای `Auto_n` از مدل یادگیری ماشینی خود Vivado برای انتخاب استراتژی استفاده می‌کنند و فقط روی UltraScale+ و جدیدتر وجود دارند.

## پیوست: خطاها و اجراهای ناموفق

این نقاط در تحلیل بالا شرکت داده نشده‌اند. لاگ کامل: `work/<study>/<point>/vivado.log`.

| نقطه | variant | وضعیت | پیام |
|---|---|---|---|
| place_no_timing_driven |  | FAILED | ERROR: [Common 17-39] 'place_design' failed due to earlier errors. |
| route_no_timing_driven |  | FAILED | ERROR: [Common 17-69] Command failed: "-directive" cannot be used with other options. |
