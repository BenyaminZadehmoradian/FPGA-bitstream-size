# S11 — Synthesis options (synth_design) one at a time

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

Which synthesis options change the compressed bitstream size (and therefore the configuration time), by how much, and at what cost in resources and timing?

## Hypotheses

- H1: The uncompressed size is constant for all options.
- H2: At least one option changes the compressed size by more than 1%.
- H3: Options that reduce resources (AreaOptimized_*, resource_sharing) reduce the compressed size; options that move logic into LUTs (max_dsp 0, max_bram 0, no_srlextract) increase it.
- H4: The effect of each option is explained by the number of touched column×CR (high r).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | One synth_design option per point (directive, flatten_hierarchy, fsm_extraction, resource_sharing, shreg_min_size, max_bram/dsp, no_lc, control_set_opt_threshold, keep_equivalent_registers, retiming, cascade_dsp, bufg, fanout_limit, no_srlextract). |
| Controlled variables | RTL (two designs: a synthetic mix and a real combination PicoRV32+SHA-256+AES), device, 10 ns clock, default implementation directives. |
| Outputs | LUT/FF/BRAM/DSP, WNS, power, non-zero frames, column×CR, size without/with compression. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

UG901 (synth_design options); the effect on bitstream size has not been measured in the literature.

## Independence

- Each point is a separate Vivado process in `work/S11/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S11 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
