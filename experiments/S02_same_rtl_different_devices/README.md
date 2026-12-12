# S02 — One fixed RTL on different devices (scaling with resources)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

If one fixed design is implemented on different FPGAs, how does the bitstream size relate to the device resources? Does half the resources mean half the size?

## Hypotheses

- H1: The uncompressed size of each device is exactly the documented number (UG470 / UG570 / UG1085) and does not depend on the design.
- H2: Parts that share a die (such as 7A15T/35T/50T) have the **same** size despite different resources.
- H3: The size is **not proportional** to the resources (LUT): the size ratio of two devices is not equal to their LUT ratio.
- H4: The package does not change the size.
- H5: The **compressed** size of this small design grows with the device (unlike empty-frame removal), because the MFW overhead grows with the number of frames of the die (Sellers + UG071).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Device (all installed parts from the list below; two packages for xc7a35t). |
| Controlled variables | RTL and parameters (20 heterogeneous lanes + counter; fits even the smallest device), Vivado version, directives, bitstream options. |
| Outputs | `.bin` size without/with compression, number of frames, device resources from Vivado (`LUT_ELEMENTS`, `BLOCK_RAMS`, `DSP`). |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7s6`, `xc7s15`, `xc7s25`, `xc7s50`, `xc7s75`, `xc7s100`, `xc7a12t`, `xc7a15t`, `xc7a25t`, `xc7a35t`, `xc7a50t`, `xc7a75t`, `xc7a100t`, `xc7a200t`, `xc7z007s`, `xc7z010`, `xc7z012s`, `xc7z014s`, `xc7z015`, `xc7z020`, `xc7z030`, `xc7k70t`, `xc7k160t`, `xc7k325t`, `xcku025`, `xcku035`, `xcau10p`, `xcau15p`, `xcau20p`, `xcau25p`, `xcku3p`, `xcku5p`, `xczu1eg`, `xczu2eg`, `xczu3eg`, `xczu4ev`, `xczu5ev`, `xczu2cg`, `xczu3cg` |

## Expectation from the literature

UG470/UG570/UG1085; documented shared-die groups: 7A15T/35T/50T, 7A75T/100T, 7S6/7S15, 7Z010/7Z007S, KU3P/KU5P.

## Independence

- Each point is a separate Vivado process in `work/S02/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S02 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
