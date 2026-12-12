# S01 — One fixed FPGA, different RTLs

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

If the device stays fixed and only the RTL changes, how much does the bitstream size (without and with compression) change?

## Hypotheses

- H1: The full bitstream size **without compression** is byte-for-byte identical for all designs and equal to the UG470 number.
- H2: The bitstream content (md5) is different for each design, i.e. a fixed size does not mean fixed content.
- H3: The bitstream size **with compression** (`BITSTREAM.GENERAL.COMPRESS`) changes between designs and grows with resource usage.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Design (8 circuits: empty, counter, three logic levels, DSP, BRAM, mixed), all from one parametric RTL file `experiments/rtl/top.v`. |
| Controlled variables | Device (xc7a35t or the first installed substitute), Vivado version, default directives, bitstream options; each design in a separate Vivado process. |
| Outputs | `.bin` size without/with compression, md5, number of zero and unique frames, gzip/xz ratio, LUT/FF/BRAM/DSP usage. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7s50`, `xc7z020` |

## Expectation from the literature

UG470 Table 1-1: xc7a35t = 17,536,096 bits for every design; Martina 2006, Koch, VERSATILE and ZyCAP show the same for other devices.

## Independence

- Each point is a separate Vivado process in `work/S01/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S01 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
