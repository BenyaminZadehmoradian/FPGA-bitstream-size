# S21 — All bitstream properties and all their allowed values (list from Vivado itself)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

Which `BITSTREAM.*` and `CONFIG_*` properties change the bitstream size (without and with compression)? Instead of a manual list (S05), Vivado itself gives all properties and allowed values.

## Hypotheses

- H1: Most properties do not change the size (only the value of a few registers in the header).
- H2: The properties that change the size are few: COMPRESS, PERFRAMECRC, DEBUGBITSTREAM, (on US+) a few others; all are explained by a change of the FDRI data or by a command added to each frame.
- H3: No allowed value makes the size smaller than COMPRESS=TRUE.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Each (property, non-default allowed value) is one variant, once without and once with COMPRESS. |
| Controlled variables | One fixed routed design per device (each variant from a fresh open_checkpoint). |
| Outputs | Size, md5, write_bitstream error for each variant. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t` |

## Expectation from the literature

UG908 Appendix C (list of bitstream properties); S05 (manual subset).

## Independence

- Each point is a separate Vivado process in `work/S21/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S21 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
