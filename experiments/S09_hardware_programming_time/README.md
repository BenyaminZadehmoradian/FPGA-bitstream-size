# S09 — Real measurement of the programming time on a board (optional)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

On real hardware, what is the programming time (JTAG) for two different designs, without and with compression?

## Hypotheses

- H1: Without compression, the programming time of two different designs (empty and 60% LUT) is equal (difference smaller than the measurement noise).
- H2: With compression, the empty design programs faster than the full design.
- H3: Time ≈ constant + size ÷ JTAG bandwidth.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Design (empty / 60% LUT) × compression; each bitstream is repeated several times. |
| Controlled variables | Board, JTAG cable and its frequency, Vivado hw_server. The designs have **no I/O ports** (clock from STARTUPE2.CFGMCLK), so they drive no pin of the board. |
| Outputs | `program_hw_devices` time (ms), DONE status, JTAG frequency, bitstream size. |
| flow | `build` (`experiments/common/build.tcl`) |

## Expectation from the literature

Meyer 2011 (Spartan-6, fixed time 20 to 30 ms); PG213 (time = bits/BW without TPOR).

## Independence

- Each point is a separate Vivado process in `work/S09/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py hw --part <part-of-your-board>   # e.g. xc7a35tcpg236-1
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
