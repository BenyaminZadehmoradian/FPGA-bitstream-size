# S15 — Implementation style of one function: memory (BRAM/LUTRAM/FF), multiply (DSP/LUT), shift (SRL/FF)

> Study definition (this file is generated from `META` in `study.py`). Results are written to `results/` after the run.

## Question

If the function stays fixed and only the hardware resource that implements it changes, how does the compressed size change? Which resource is the "cheapest" in the bitstream?

## Hypotheses

- H1: The uncompressed size is constant.
- H2: Memory in BRAM has the smallest compressed size (BRAM frames are filled only with non-zero content); LUTRAM and FF more.
- H3: Multiplication in DSP is smaller than multiplication in LUTs (few DSP frames and simple settings).
- H4: SRL is smaller than an FF chain (one LUT instead of 32 FFs).
- H5: The effects are about additive (small interaction in the factorial design).

## Experiment design

| Item | Value |
|---|---|
| Independent variable | Full factorial design: MEM_STYLE (block/distributed/registers) × MULT_STYLE (DSP/LUT) × SR_STYLE (SRL/FF) = 12 points. |
| Controlled variables | Function (8 memories of 256×32, 16 multipliers, 64 chains of 64 bits, 5% lanes), device, 10 ns clock. |
| Outputs | LUT/FF/LUTRAM/SRL/BRAM/DSP, WNS, power, column×CR, size without/with compression. |
| flow | `build` (`experiments/common/build.tcl`) |
| Candidate devices (in order of preference) | `xc7a100t`, `xc7a75t`, `xc7a50t`, `xc7a35t`, `xc7z020` |

## Expectation from the literature

UG901 (ram_style, use_dsp, srl_style); UG473/UG474 (frame structure for BRAM/CLB).

## Independence

- Each point is a separate Vivado process in `work/S15/<point>/`; no checkpoint or file is shared between points.
- The bitstream variants of a point are each written from a fresh `open_checkpoint` of the same routed design.
- The report reads only `results/results.csv` of this study.

## Run

```bash
python3 experiments/run.py run S15 -j 2
```

## Output

- `results/results.csv` — one row per (point, variant)
- `results/report.md` — full report with hypothesis checks
- `results/environment.json` — Vivado version, OS, CPU/RAM, commit
