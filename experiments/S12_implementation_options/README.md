# S12 — Implementation options (opt, power_opt, place, phys_opt, route) one at a time

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

With fixed RTL and synthesis, which implementation step and which directive change the compressed size? Do Vivado's own machine-learning directives (`Auto_1..3`) have an effect?

## Hypotheses

- H1: The uncompressed size is constant.
- H2: Place directives have the largest effect (S06: up to +16% with AltSpreadLogic_high); route and phys_opt have a smaller effect.
- H3: power_opt_design changes the size (BRAM enable gating and clock gating add logic).
- H4: Directives that spread logic (SpreadLogic, ExtraNetDelay) increase column×CR and the compressed size.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | One option per point: opt_design (8 directives + no opt), power_opt before/after place, place_design (all directives + no_timing_driven), phys_opt_design (9 directives), route_design (9 directives + no_timing_driven), phys_opt after route; + Auto_1..3 on UltraScale+. |
| Controlled variables | Mixed RTL (20% LUT, DSP, BRAM, memory, SRL), default synthesis, device, 8 ns clock. |
| Outputs | LUT/FF, WNS, power, non-zero frames, column×CR, size without/with compression, run time. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

UG904 (opt/place/phys_opt/route directives and the ML-based Auto_n); S06: up to +16% with AltSpreadLogic_high.

## Independence

- Each point is a separate Vivado process in `work/S12/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S12 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
