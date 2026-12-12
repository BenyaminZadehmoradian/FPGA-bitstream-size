# Response to the independent review of the repository

Each review item was checked separately: first it was confirmed in the code or data that it is correct, then it was fixed. Items that were not correct are rejected with a reason. Items that need a Vivado run are in `cafe/eval/run_all2.sh`.

Status:
- ✅ fixed
- 🟡 partly correct, and that part was fixed
- ❌ not correct
- ⏳ needs a Vivado run or a board

## Bugs (B)

| # | Item | Status | What was done |
|---|---|---|---|
| B1 | A stale synthesis was reused | ✅ | The prepare key is a content hash: sources, XDC, generics, part, Vivado version and script (`flow.content_key`, `vivado_identity`). |
| B2 | Outputs of a previous run stayed and were applied | ✅ | Outputs are removed before the selection. `cafe::apply` only acts when `summary.json` has a winner. Has an end-to-end test. |
| B3 | The delivered XDC was not the configuration that was measured | ✅ | The pblock is read with `read_xdc` before `opt_design`. `best_pblock.xdc` is complete: pblock, cell filter, pins, IOSTANDARD, `CONTAIN_ROUTING` and bitstream options. A confirmation run is made on this same file. |
| B4 | Argument parsing in `cafe::optimize` | ✅ | `cafe::split_args` separates the options `-out`, `--out` and `-o` and passes the rest unchanged. Tested with tclsh. |
| B5 | Board-safety risk | ✅ | The DRC downgrade happens only with `--allow-unplaced-io`. In that mode, or with `--io near`, `board_safe: false` and `BOARD_SAFETY.txt` are written, and `cafe::apply` warns. |
| B6 | `COMPRESS` did not persist | ✅ | `set_property BITSTREAM.GENERAL.COMPRESS TRUE` is in `best_pblock.xdc`. |
| B7 | Hold and TNS were not considered in the selection | ✅ | The condition WHS ≥ 0 (or not worse than the baseline) was added. TNS and THS are read from `timing.rpt` and reported. Has a test with a negative WHS. |
| B8 | Missing data meant acceptance (fail-open) | ✅ | `ok()` is now fail-closed: a run without route or WNS, or with routing errors, is rejected. |
| B9 | BRAM and LUTRAM demand was incomplete | ✅ | FIFOs are counted as BRAM, and the SLICEM capacity is checked for memory LUTs. |
| B10 | 7-series paired-CLB assumption on US+ | ✅ | The tile edge is read from the device model (`tile_first` and `tile_last`), not from whether X is even or odd. Has a US+ test. |
| B11 | Bugs fixed in cafe had stayed in `build.tcl` | ✅ code, ⏳ data | `build.tcl` reads the demand from `report_utilization`. FIFO and DSP do not count the INTERNAL sub-cell, BRAM is selected by NAME, and the CR height on UltraScale is 60. The mix points in S10 and S24 must be run again (`run_all2.sh` stage 5). |
| B12 | Resuming did not notice a changed definition | ✅ | `run.py` runs a point again if `point.json` has changed. cafe jobs are compared by hash (`prepare_key`, `impl_sha`, `xdc_sha`). |
| B13 | The mock with a fixed seed was not deterministic | ✅ | Each job has an RNG seeded from (seed, job name). A test gives the same result with -j 1 and -j 6. |
| B14 | `match_doc = 0` for compressed variants | ✅ | `match_doc` is filled only for uncompressed rows. A `compressed` column was added, and 1175 rows in 23 published files were corrected. |
| B15 | Incomplete Tcl quoting | ✅ | There is one shared implementation (`cafe.flow.tcl`) with complete escaping. Has a round-trip test with tclsh on hard strings. |
| B16 | Small parser bugs | 🟡 | `frame_diff` gives zero for two identical files, and imports and the docstring were fixed. But the claim "register 11 is always wrong" is true only for 7-series and UltraScale. In Virtex-II, Spartan-3 and Virtex-4/5 that register is the FLR, and the `frame_words` of the published s3 and v2 benchmarks come from it. So reading it was not removed but made optional (`infer_flr=True`). The default does not read it. |
| B17 | Text of the cafe report | ✅ | "N implemented" counts only the floorplans, and the WNS-loss column was named correctly. |
| B18 | Robustness errors | ✅ | An empty `FAILED` file does not raise an error. The literature scripts print a help message without arguments or with an empty folder. |
| B19 | Validation by family | ✅ | `--config-mode SPIx8` is rejected on 7-series, and `frame_words` has a value for `xcu5*`. |

## Claims and method (M)

The re-analysis of the published data is reproduced with `python3 -m cafe.eval.reanalyze`: [`results/S28_cafe_evaluation/reanalysis.md`](../results/S28_cafe_evaluation/reanalysis.md). All numbers of the review came out the same.

| # | Item | Status | What was done |
|---|---|---|---|
| M1 | The predictive power of the analytic model was exaggerated | ✅ text, ⏳ better model | Within each pair the median Pearson is 0.55 and the median Spearman 0.58. The cheapest estimate was the smallest in only 6 of 33 pairs. The text of the README, `cafe/README.md` and `analysis.md` was corrected. The post-route mechanism has a median r = 0.94 within pairs. Improving the model (INT columns, route to the pins) is future work. |
| M2 | "Timing does not get worse" was wrong | ✅ | In 18 of 33 pairs WNS went down (by up to −1.26 ns). The text was changed to "without a timing violation" and the option `--timing no-worse` was added. |
| M3 | Selection bias in the replicates | ✅ | The main number is now the mean of 5 fresh replicates: **21.25%** (instead of 22.8 or 21.5). `evaluate.py noise` tests only fresh replicates. |
| M4 | Multiple tests | ✅ | On the raw data of the fresh replicates (`noise_runs.csv`, published): Holm 26 of 33 and Bonferroni 21 of 33 significant. Paired Wilcoxon over 33 pairs p ≈ 6e-7. The exact permutation test cannot be significant per pair after Holm, because with 5 against 5 the smallest possible p is 0.0079. The previous estimate (Holm 32 of 33) included the selected run and was optimistic. |
| M5 | "68% noise" is not only placement noise | ✅ | Correct: `SEED` in `lane.v` changes the RTL constants. The text was corrected, and the CV with a fixed netlist (mean 4.2%, max 14%) was placed next to it. |
| M6 | R² = 0.96 in ML is almost a tautology | ✅ | The text now says "explanation, not prediction". Grouped validation by design was added and run: footprint R² 0.88 to 0.91 (against 0.967 random) and synthesis netlist 0.68. The old US+ DSP count (9 times) was fixed at loading. The section reference was fixed (D8). |
| M7 | S28 does not test the real case | ✅ scattered, ⏳ far | The ablation comparison on the same subset was added: misaligned 11.5 against cafe 23.2 on the same 30 pairs, and `CONTAIN_ROUTING` 38.0 against 28.7 on the same 8 pairs. Fixed scattered and far pins were implemented with `--pins scatter|far` (`cafe/pins.py`, `--synthetic-pins`) and run: with fixed scattered pins the saving is 24.1% on 32 pairs. The "far" case is running. |
| M8 | Configuration time not measured | ✅ text, ⏳ board | The caveat "computed from the size with the S08 formula; S09 was not run" is in the README, `cafe/README.md` and `analysis.md`. Measuring on a board needs a board. |

## Code quality (Q)

| # | Item | Status | What was done |
|---|---|---|---|
| Q1 | Duplicated code between cafe and the experiments | 🟡 | Quoting was shared (`lib.tcl_quote` → `cafe.flow.tcl`) and statistics are in `cafe/stats.py`. The two separate Tcl paths (`build.tcl` and `cafe_impl.tcl`) remained, because the experiments must be reproducible with the same code that produced the published data. The demand logic was made the same in both. |
| Q2 | Cache by name, not content | ✅ | B1 and B12. |
| Q3 | Efficiency of candidate generation | ✅ | `cr_xy` is computed once, and the cost of each candidate is built from precomputed (column, CR row) sets. The output is bit-for-bit the same. On a synthetic device with 180 thousand slices, 3.1 seconds against 24.7 (about 8 times faster). |
| Q4 | Vivado process management | ✅ | `start_new_session=True` and killing the whole group (SIGTERM, then SIGKILL) on timeout and Ctrl-C. The default timeout is 6 hours. |
| Q5 | Silently swallowed errors in Tcl | ✅ | Measurement errors are recorded in `measure_error`, and the selection is fail-closed (B8). |
| Q6 | Portability and side effects | 🟡 | The PYTHONPATH separator depends on the OS, and the previous value is restored. The `/proc/meminfo` part was not correct: it is already inside `try/except OSError` and does not fail on a system without that file. |
| Q7 | Uncalibrated constants | ✅ | The reason for each constant is written at the top of `candidates.py` (`DEFAULT_FILLS`, `SLICE_MARGIN`, `NEAR_COLS`, `io_weight`). All can be changed from the command line. |
| Q8 | Inputs are not validated | ✅ | `--clock` accepts several clocks and checks the format. `--fills`, `-k`, `-j`, `--bit-prop` and `--generic` are checked, and `--config-mode` against the part family. |
| Q9 | Lint | ✅ | pyflakes without warnings. The H4 verdict in S03 is now based on MFW, with gzip next to it (the result did not change). |
| Q10 | Security | — | No risk was found. The only risk was a hardware one (B5). |

## Packaging (P)

| # | Item | Status | What was done |
|---|---|---|---|
| P1 | No LICENSE | ✅ | MIT for the code (`LICENSE`) and CC BY 4.0 for data and text (`LICENSE-data`). **The final choice is the repository owner's.** |
| P2 | No installation and entry point | ✅ | `pyproject.toml`; `pip install -e .` and the `cafe` command. |
| P3 | CITATION and DOI | ✅ CITATION, ⏳ DOI | `CITATION.cff` was added. A DOI is created by connecting the repository to Zenodo and making a release. |
| P4 | Raw Vivado output not archived | ⏳ | The `runs/` files are in S28. The logs and complete bins (several gigabytes) should be archived on Zenodo, not in git. |
| P5 | External data without checksum | ⏳ | Proposal: record the sha256 of the Yan/Koch benchmark files and the VERSATILE commit when archiving. |
| P6 | Tests and CI | ✅ | 34 tests: end-to-end with a fake Vivado, Tcl scripts with tclsh, parser, `run.py`/lib, S28 re-analysis and ML. CI in `.github/workflows/ci.yml` includes pytest, pyflakes, tclsh, mock and the re-analysis. |

## Documentation (D)

| # | Item | Status | What was done |
|---|---|---|---|
| D1 | Broken link `results/analysis.txt` | ✅ | → `literature_analysis/results/analysis.txt` |
| D2 | Inconsistent number of studies | ✅ | Full table of S01 to S28 in the README; `experiments/README.md` was fixed too. |
| D3 | Results path and publishing | ✅ | The `run.py publish` command was added, and the paths in the README and `experiments/README.md` were fixed. |
| D4 | SUMMARY only S01 to S09 and xc7a35t repeated | ✅ | `summary.py` reads all studies (including S27 and S28) from `results/`, and the repeated device was removed. |
| D5 | Contradiction about Duhem | ✅ | The stale sentence "was not available" was removed from the README and `references.md`. |
| D6 | O-RLE sizes swapped | ✅ | encoder 67 and decoder 75 KB (according to `data/same_device_designs.csv`). |
| D7 | Personal paths | ✅ | The variable `VIVADO_SETTINGS` in `smoke.sh` and `run_all.sh`; the personal folder was removed from the text. |
| D8 | Wrong reference "ML section 14" | ✅ | → sections 17.5 and 20.5. |
| D9 | `analysis.md` is a chronological log | ✅ | [`findings.md`](findings.md) collects the final results separately. Outdated sections in `analysis.md` are marked. The S28 README says which number comes from the first run. |
| D10 | Stale details of third_party and LUTs per lane | ✅ | S28 was added to the list of users. A lane is about 63 LUTs in Vivado and about 75 in Yosys. |
| D11 | Start and end time in `environment.json` | ✅ | New runs record `first_point_finished` and `last_point_finished` from the `facts.txt` of each point. Published files got a `span_note`. |
| D12 | English README | ✅ | The whole repository is now in English. |

## What must be run on Vivado

```bash
export VIVADO_SETTINGS=/path/to/Vivado/<ver>/settings64.sh
nohup bash cafe/eval/run_all2.sh > campaign2.log 2>&1 &
```

| Stage | Task | Needs |
|---|---|---|
| 0 | Statistics of the first-campaign replicates with the new code (`noise_runs.csv`) | The `cafe_runs/eval` folder of the first campaign; no Vivado |
| 1 | cafe on 33 pairs with the current code (pblock before opt, complete XDC, confirmation run, WHS condition) | Vivado, about 12 hours |
| 2 and 3 | Fixed scattered and far pins (M7) | Vivado, about 12 hours each |
| 4 | Replicates of the second campaign | Vivado, about 10 hours |
| 5 | mix points in S10 and S24 with the corrected demand (B11) | Vivado, about 6 hours |

With `STAGES="0 1"` and similar, only some stages can be run. Measuring the configuration time (M8, S09) needs a board.
