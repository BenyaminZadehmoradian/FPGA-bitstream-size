# S05 — Bitstream generation options (non-RTL factors)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

On **one** fixed routed design, which `write_bitstream` options change the size, and by how much?

## Hypotheses

- H1: `USERID` and `CONFIGRATE` change only the content, not the size.
- H2: `PERFRAMECRC` makes the size about 4% larger (Yan 2017: +4.3%).
- H3: `DEBUGBITSTREAM` makes the size much larger (frame-by-frame writing).
- H4: `SPI_BUSWIDTH`, `SPI_32BIT_ADDR` and `CRC=Disable` only add or remove a few command words.
- H5: Encryption (AES) keeps the size nearly constant.

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Bitstream option (each variant one option relative to the base). |
| Controlled variables | One fixed design (50% LUT + 16 random BRAMs) routed **once**; each variant is written from a fresh open_checkpoint so that options do not leak into each other. |
| Outputs | `.bin` size, difference from the base (bytes and percent), md5. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a35t`, `xc7a50t`, `xc7a100t`, `xc7z020` |

## Expectation from the literature

UG908 Appendix C; Yan 2017: per-frame CRC +4.3%.

## Independence

- Each point is a separate Vivado process in `work/S05/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S05 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
