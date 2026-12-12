# S07 — Partial reconfiguration (DFX): partial bitstream size

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

What does the partial bitstream size depend on: the RM content or the region (pblock) size?

## Hypotheses

- H1: In a fixed pblock, all RMs (counter, 4 lanes, 8 lanes and blank) have partial bitstreams of the **same size** (VERSATILE 2025, Duhem 2012).
- H2: The partial size grows with the pblock size (number of frames).
- H3: The full bitstream of all configurations has the same size.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | pblock width (25%, 50%, 100% of the SLICE columns of one clock region) × RM. |
| Controlled variables | Device, static design (locked in each run), Vivado, default bitstream options. |
| Outputs | Partial and full size, number of partial frames, md5. |
| flow | `dfx` (`experiments/common/dfx.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

UG909; VERSATILE 2025 (5 RMs, all 1,238,308 B); Duhem 2012 (AES enc/dec/blackbox of the same size).

## Independence

- Each point is a separate Vivado process in `work/S07/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S07 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
