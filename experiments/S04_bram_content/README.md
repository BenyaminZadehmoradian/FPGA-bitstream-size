# S04 — Effect of the initial BRAM content

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

What effect does the BRAM initialization content (zero, constant, counter, sparse, random) have on the bitstream size without and with compression? What share of the bitstream is BRAM?

## Hypotheses

- H1: The uncompressed size is independent of the number and content of BRAMs (BRAM content frames are always written).
- H2: With compression, a BRAM with zero content costs almost nothing and a random BRAM costs the most (Duhem 2012; Koch 2007).
- H3: The cost of each random BRAM36 in the compressed bitstream is about the data written into it (1024 × 32 bits = 4,096 bytes; the parity bits stay zero).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | BRAM content mode (zero / const / counter / sparse / random) and number of BRAMs (0, 32%, 64%). |
| Controlled variables | Device (xc7a35t or substitute), fixed logic (10 lanes), Vivado, options. |
| Outputs | Size without/with compression, non-zero frames, gzip, number of BRAMs used. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

Koch 2007: preloaded RAM about 14% of the bitstream; UG380 (Spartan-6): BRAM 16 to 22%; Duhem 2012: zero BRAM compresses the most.

## Independence

- Each point is a separate Vivado process in `work/S04/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S04 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
