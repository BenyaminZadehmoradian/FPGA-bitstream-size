# S17 — Speed grade, temperature, low voltage and automotive/defense versions of one die

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

Do parts that share a die but differ in speed grade, temperature or voltage have bitstreams of the same size? How much does the compressed size of the same RTL differ on them (only through the timing-driven path)?

## Hypotheses

- H1: The uncompressed size is the same for all parts of one die (xc/xa/xq, -1/-2/-3/-2L, i/l).
- H2: The compressed size differs a little (< 2%) between speed grades, because timing-driven placement uses a different delay model.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Part (all installed grades and versions of the 7A100T and 7A35T/50T dies, and ZU3EG if possible). |
| Controlled variables | RTL (30% heterogeneous LUT), package as identical as possible, 5 ns clock (so that timing-driven decisions have an effect). |
| Outputs | Size without/with compression, WNS, non-zero frames. |
| flow | `build` (`experiments/common/build.tcl`) |

## Expectation from the literature

UG470 Table 1-1 (the size depends only on the die); DS181/DS925 (grades).

## Independence

- Each point is a separate Vivado process in `work/S17/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S17 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
