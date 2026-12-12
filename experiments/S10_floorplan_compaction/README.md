# S10 — Configuration-aware placement: pblock area, shape, alignment and location

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

If the same design is gathered with a pblock into a compact region aligned with the frame rows, how much smaller does the compressed bitstream (and the configuration time) become, and what does it cost in timing?

## Hypotheses

- H1: The uncompressed size is constant at all points.
- H2: A compact, aligned pblock (height = one clock region) reduces the compressed size compared with free placement.
- H3: At equal area, a pblock that crosses a clock-region boundary (not aligned) is larger than an aligned pblock.
- H4: A shorter and wider pblock (0.25 or 0.5 of a CR height) touches more columns and is larger than an aligned pblock with the full height of one CR.
- H5: The compressed size is strongly correlated with the number of (column × clock region) touched by logic and routing (r > 0.9).
- H6: The pblock location (left/middle, CR row) has a small effect at equal area and shape (< 2%).
- H7: Compaction has a timing cost (WNS gets worse) that grows with the fill.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | pblock: fill (0.5/0.7/0.9), height in CRs (0.25/0.5/1/2/all), vertical offset (0 or 0.5 CR), horizontal location and CR row, CONTAIN_ROUTING; × 3 designs (5% and 12% LUT, and mixed with DSP/BRAM); + a subset on UltraScale+. |
| Controlled variables | RTL of each design, device, default directives, 10 ns clock, bitstream options. |
| Outputs | Size without/with compression, non-zero frames, touched column×CR (placement and routing), WNS, power, pblock range. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

"A New Placement Approach to Minimizing FPGA Reconfiguration Data" (IEEE 4595554) proposed placement to reduce reconfiguration data for partials; Fritzsch 2022 compresses at bitstream level (iCE40, up to 79%). No controlled measurement on Xilinx's own compression (MFW) with a pblock aligned to the frame rows was found.

## Independence

- Each point is a separate Vivado process in `work/S10/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S10 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
