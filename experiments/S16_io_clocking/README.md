# S16 — I/O, I/O standard, clock resources and unused pins

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

How much do the number and settings of I/O pins, the number of global clocks and MMCMs, and the setting of unused pins affect the compressed size?

## Hypotheses

- H1: The uncompressed size is constant.
- H2: Each used I/O pin makes frames of the IOB column non-zero; the compressed size grows with the number of pins.
- H3: The I/O standard and DRIVE/SLEW have a small effect (the same frames with another value).
- H4: Each global clock (BUFG) and MMCM touches frames of the clock and HCLK columns and increases the size.
- H5: UNUSEDPIN (Pulldown/Pullup/Pullnone) changes the compressed size because the setting of all unused pins is written into the IOB frames.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | IO_W (1 to 96 input pins + the same number of outputs), IOSTANDARD, DRIVE, SLEW, PULLTYPE, IOB packing, NCLK (1 to 16 domains), MMCM, UNUSEDPIN. |
| Controlled variables | Logic (10% heterogeneous LUT), device with a large package, 10 ns clock. |
| Outputs | Number of ports/IBUF/OBUF/BUFG/MMCM, column×CR, size without/with compression. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t` |

## Expectation from the literature

UG470 (UNUSEDPIN, IOB/clock frames); UG472 (clock resources).

## Independence

- Each point is a separate Vivado process in `work/S16/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S16 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
