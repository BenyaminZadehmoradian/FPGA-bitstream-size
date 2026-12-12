# FPGA bitstream size: does it depend on the RTL design or on the device?

This repository is a documented study of FPGA bitstream size and configuration time. It has three parts:

- a review of AMD/Xilinx, Intel and Lattice documentation and published papers;
- 28 Vivado studies (S01–S28) run with Vivado 2025.2.1;
- **cafe**, a configuration-aware floorplanning tool that turns the findings into a method.

The main documentation is in Persian ([`README.md`](README.md), [`docs/analysis.md`](docs/analysis.md)). This page summarises it in English.

## Main findings

**Uncompressed bitstreams**
- On one FPGA, the uncompressed bitstream has **exactly the same size for every design** (UG470/UG570).
- Across FPGAs, the size follows the **physical die**, not the resources of the part. Parts that share a die have identical bitstreams, even when their resources differ by up to 3×.
- Lattice ECP5 is the exception: initialised EBR content changes the size by about 22–25 %.

**Compressed bitstreams (Xilinx multi-frame write)**
- The size depends on the design: from 9.5 % to about 73 % of the full size on one device (S01, S03).
- It is driven by the number of (tile column × clock region) pairs that placement and routing touch, not by utilisation. The correlation is r ≈ 0.97–0.998 across designs, and the median r is 0.94 within one design (S28).
- Vivado's default placement does not control this number.
  - In S18, replicates that change only an RTL `SEED` parameter vary by up to 68 % (CV 18.6 %). Those replicates also change the netlist, so this mixes design noise with placement noise.
  - With a fixed netlist (S28 replicates), the CV is 4.2 % on average and 14 % at most.
- A pblock aligned to clock-region rows cuts the compressed bitstream by 12–40 % without timing violations (S10).

**Configuration time**
- Configuration time is computed from the size with the datasheet formula. `calc_config_time` equals `TPL + bits/(width·f)` exactly (S08).
- It has **not** been measured on a board: S09 needs hardware and has not been run.

**Machine learning (explanation, not prediction)**
- Footprint features measured after place and route explain the compressed size with R² = 0.96. Utilisation alone gives R² = 0.78.
- Because those features come from the same implementation, this R² describes the mechanism. It is not a prediction made before implementation.
- A surrogate-model search did not beat random search with 48 runs (S19, S22).

## cafe

[`cafe/`](cafe/README.md) works on RTL or a post-synthesis checkpoint:

1. It enumerates pblocks aligned to clock regions and ranks them with an analytic cost (the number of column×CR pairs).
2. It implements the K best candidates in parallel in Vivado.
3. It selects the smallest compressed bitstream with complete routing, WNS ≥ 0 and WHS ≥ 0. With `--timing no-worse`, the WNS must also be no worse than the baseline.
4. It re-implements the delivered `best_pblock.xdc` on its own as a verification run.

Within one design, the analytic cost gives only an approximate ranking. Over 33 pairs, the median Spearman correlation is 0.58, and the cheapest estimate was the truly smallest floorplan in only 6 pairs. That is why cafe evaluates several candidates in Vivado.

```bash
pip install -e .            # or: python3 -m cafe ...
cafe optimize --rtl top.v --top top --part xc7a100tcsg324-1 --xdc pins.xdc --clock clk=10 -k 6 -j 6 -o cafe_runs/x
cafe optimize --mock -o /tmp/cafe_mock        # offline self-test, no Vivado
python -m pytest -q                           # tests, including an end-to-end run with a fake Vivado
```

**Board safety.** Two options produce results that are not safe to load on a board:
- `--allow-unplaced-io` downgrades the DRCs that check for unconstrained pins (size measurement only).
- `--io near` lets cafe choose the pins.

Both mark the result `board_safe: false` and write `BOARD_SAFETY.txt`.

### Evaluation (S28): 11 designs × 3 devices (xc7a100t, xc7a200t, ZU3EG)

| Metric | Value |
|---|---|
| Saving, mean of 5 fresh replicates | **≈ 21 %** (single selected run: 22.8 %, which is optimistic because it is the minimum of 7 runs) |
| Best of 5 Vivado placer directives | 4.1 % |
| Significant pairs (Welch test on the raw fresh replicates) | 26 of 33 after Holm correction; 21 of 33 after Bonferroni |
| Paired Wilcoxon test over pairs | p ≈ 6·10⁻⁷ |
| Timing | WNS ≥ 0 in every pair. WNS is lower than the baseline in 18 of 33 pairs (largest drop −1.26 ns), so the claim is "no timing violation", not "timing not worse". |
| Ablation | The saving comes from the aligned pblock (21.6 %), not from pin placement (−1.2 %). A misaligned pblock gives 11.5 %. |

In the first campaign cafe placed the pins next to the pblock. A second campaign with the current code gave the same result (23.1 %, p = 0.64 against campaign 1), and the verification run on the delivered `best_pblock.xdc` reproduced the selected bytes exactly in all 33 pairs. With **fixed, scattered pins** (as on a real PCB) the saving is 24.1 % over 32 pairs. Pins far from the logic are being run.

See [`results/S28_cafe_evaluation/`](results/S28_cafe_evaluation/README.md) and the [re-analysis](results/S28_cafe_evaluation/reanalysis.md), which is reproduced by `python -m cafe.eval.reanalyze`.

## Layout

| Path | Contents |
|---|---|
| `docs/` | Analysis (`analysis.md`), references (`references.md`), factor map, the follow-up ideas tested one by one (`ideas_report.md`), full literature review with new and combined ideas (`literature_review.md`), configuration time and energy without a board (`config_time_energy_simulation.md`) |
| `data/` | Numbers extracted from vendor documents and papers (CSV, each row with its source) |
| `literature_analysis/` | Analysis of the literature data |
| `tools/bitstream_frames.py` | Read-only Xilinx bitstream parser |
| `experiments/` | Study definitions and the runner (`run.py`) |
| `results/` | Published results of every study and [`SUMMARY.md`](results/SUMMARY.md) |
| `cafe/` | The framework, its tests and the evaluation |

Running the studies:

```bash
export VIVADO_SETTINGS=/path/to/Vivado/<version>/settings64.sh; source "$VIVADO_SETTINGS"
python3 experiments/run.py preflight
python3 experiments/run.py run all -j 2
python3 experiments/run.py publish all && python3 experiments/run.py summary
```

## Licence

- Code: [MIT](LICENSE).
- Data and text: [CC BY 4.0](LICENSE-data).
- Third-party RTL keeps its own licence.
- Citation: [`CITATION.cff`](CITATION.cff).
- No vendor documents or paper PDFs are included.
