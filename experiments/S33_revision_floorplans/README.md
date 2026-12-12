# S33 — A fence for version updates (idea 11): frames that differ between two versions

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

Do a pblock and incremental implementation also reduce the number of frames that differ between version 1 and 2 for more kinds of change, two pblock fills and two devices (extension of S25)?

## Hypotheses

- H1: pblock + incremental has the fewest differing frames for all changes and both devices.
- H2: A fuller pblock (fill 0.85) gives fewer differing frames than a less full pblock (fill 0.5).
- H3: Without incremental, a pblock alone does not reduce the differing frames (S25: free and fresh pblock are both large).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Change (5 kinds) × placement (free, pblock fill 0.85, pblock fill 0.5) × implementation (fresh, incremental) × design (5% and 12% LUT) × device (xc7a100t, xc7a200t). |
| Controlled variables | 10 ns clock, default options, fixed RTL top2. |
| Outputs | Frames that differ between the two uncompressed bitstreams (tools/bitstream_frames.py frame_diff), compressed size of both versions. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a200t` |

## Expectation from the literature

—

## Independence

- Each point is a separate Vivado process in `work/S33/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S33 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
