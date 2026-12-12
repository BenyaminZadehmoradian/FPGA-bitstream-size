# S14 — Real designs: PicoRV32, SHA-256, AES — configuration, replication and combination

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

On real IPs (not a synthetic circuit), how does the compressed size grow with resources? Does replicating one IP (homogeneous) compress better than combining different IPs (heterogeneous) (finding of Iša 2017)?

## Hypotheses

- H1: The uncompressed size is constant for all designs.
- H2: With N copies of one IP, the compressed size grows about linearly with N (each copy touches new frames); the cost of each copy can be measured.
- H3: At equal LUT, a homogeneous design (N copies of one IP) and a heterogeneous one (a combination) differ only a little, because MFW only merges completely identical frames.
- H4: The PicoRV32 configuration options (MUL, DIV, BARREL_SHIFTER, COMPRESSED_ISA) change resources and compressed size in proportion to the added LUTs.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | IP (PicoRV32/SHA-256/AES/combination) × number of copies (1, 2, 4, 8, 16) × PicoRV32 configuration. |
| Controlled variables | Device, Vivado, 10 ns clock, default options. |
| Outputs | LUT/FF/BRAM/DSP, WNS, non-zero frames, column×CR, size without/with compression. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

Iša 2017 (repeated FIR compresses very well); VERSATILE 2025; Koch (real IP).

## Independence

- Each point is a separate Vivado process in `work/S14/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S14 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
