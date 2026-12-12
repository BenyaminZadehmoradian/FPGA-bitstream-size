# cafe: smaller bitstreams through configuration-aware floorplanning

**cafe** (Configuration-Aware Floorplanning Engine) is a framework that starts from RTL or a synthesis checkpoint and finds a floorplan that makes the **compressed bitstream** smaller, and so reduces the **configuration time**. The condition is that timing is not violated (WNS and WHS ≥ 0). With `--timing no-worse` the condition is stricter: WNS must not be worse than the baseline.

It is based on the results of S01 to S27 in this repository:

- The compressed size is set by the number of (tile column, clock region) pairs that placement and routing touch. The correlation is between 0.97 and 0.998 (S10, S23, S24), and it is also high within each design (median r = 0.94 over the 33 S28 pairs).
- A pblock aligned with the CR rows reduces the size by 12 to 40% and also contains the placement noise (S10, S23, S24).
- I/O pins far from the logic make the size 5 to 69% larger (S26).
- `CONFIG_MODE` has an effect of about 2%. The other bitstream options have no effect on the compressed size (S21).

## Method

```
RTL / synth.dcp
  │  cafe_prepare.tcl   synthesis (once), demand (LUT/FF/BRAM/DSP), fixed pins,
  │                     device model (all sites with tile column and CR; once per part, cached)
  ▼
candidates.py   all possible rectangles: height k CR rows × start row × start column × fill
  │             (0.85, 0.7, 0.55, 0.4). Every rectangle is guaranteed to fit by capacity.
  │             analytic cost = (column, CR) pairs inside the rectangle + routing penalty to the fixed pins
  ▼
pick            K diverse candidates: the cheapest at each fill level (timing margin), then the next cheapest
  ▼
cafe_impl.tcl   parallel implementation of each candidate and of the baseline without floorplan in Vivado
  │             (opt, pblock, place, route, WNS/TNS, power, real footprint, compressed bitstream,
  │             functional netlist after opt and after route)
  │             --route-top K: every candidate is placed, only the K with the smallest placed
  │             footprint are routed (from the placed checkpoint)
  ▼
analysis.py     choose the smallest bitstream with complete routing, WNS and WHS ≥ 0
                (with --timing no-worse: WNS ≥ baseline WNS); a run without route or timing data is rejected
  ▼
verify          re-implementation with only the delivered best_pblock.xdc (pblock, pins, IOSTANDARD,
                CONTAIN_ROUTING, bitstream options) and check of the same conditions; best.bit comes from this run
```

**Is the function the same?** A floorplan only constrains placement; it must not change the logic. Every run
writes its functional netlist (`write_verilog -mode funcsim`) after `opt_design` and after routing, and cafe
hashes it without comments, attributes and white space (`flow.netlist_digest`). The report and
`summary.json` (`netlist`) say whether the chosen floorplan's netlist is identical to the baseline's. Equal
hashes mean the same cells, connections and INIT values, i.e. the same function. After routing the text can
differ because `place_design`/`route_design` may replicate or re-map cells (physical optimization); then
[`tools/netlist_cosim.py`](../tools/netlist_cosim.py) co-simulates the two netlists in xsim with the same
random inputs and compares every output on every cycle (run cafe with `--keep-netlists`, then
`python3 tools/netlist_cosim.py --cafe-out <out>`). The bitstream itself is checked separately: the
re-packed files of `tools/cfgmem7.py` replay to exactly the same configuration memory.

**How well does the cost model work without Vivado?** On the published results of S10, S23 and S24, the pblock geometry (number of columns × number of CR rows) correlates strongly with the real compressed size:

| part | Number of points | r |
|---|---|---|
| xc7a100t | 79 | 0.969 |
| xc7a200t | 8 | 0.986 |
| xczu3eg | 12 | 0.985 |

But this correlation comes mostly from differences between designs and pblock sizes (for the last two parts n is small). cafe's real decision is the choice between floorplans of **one** design, and there the model gives only an approximate ranking. On the 33 S28 pairs ([re-analysis](../results/S28_cafe_evaluation/reanalysis.md)):

| Metric within each pair (6 floorplans) | Median | Min |
|---|---|---|
| Spearman ρ(estimated cost, size) | 0.58 | −0.39 |
| Pearson r(estimated cost, size) | 0.55 | −0.71 |
| Pearson r((column, CR) after route, size) | 0.94 | 0.41 |

The cheapest estimate was really the smallest in only 6 of 33 pairs. So the mechanism is right, but the estimate before the run is not exact. That is why cafe implements several candidates in Vivado. This model does not use post-route data, so it does not have the information leak of the ML model ([`docs/analysis.md`](../docs/analysis.md) sections 17.5 and 20.5).

The heuristic constants (fill levels, one-slice margin, the 4-column threshold for "near" in `pick`, and `--io-weight`) are not calibrated; the reason for each choice is at the top of [`candidates.py`](candidates.py), and all can be changed from the command line.

## Usage

Requirements: Python 3.8 or newer (standard library only) and Vivado in PATH.

```bash
source "$VIVADO_SETTINGS"     # e.g. /tools/Xilinx/Vivado/2025.2/settings64.sh
cd FPGA-bitstream-size        # or: pip install -e .  and then  cafe optimize ...

# from RTL
python3 -m cafe optimize --rtl top.v core.v --top top --part xc7a100tcsg324-1 \
        --xdc pins.xdc --clock clk=10 -k 6 -j 6 -o cafe_runs/mydesign

# from a synthesis checkpoint
python3 -m cafe optimize --dcp post_synth.dcp -k 6 -j 6 -o cafe_runs/mydesign

# inside Vivado (project or non-project), on the open synthesized design
source cafe/tcl/cafe.tcl
cafe::optimize -k 6 -j 6 -out ./cafe_out
cafe::apply ./cafe_out          ;# adds best_pblock.xdc to the constraints

# ranking only, without Vivado
python3 -m cafe candidates --sites cafe_runs/_devices/<part>/sites.csv --demand out/prepare/demand.txt

# offline test
python3 -m cafe optimize --mock -o /tmp/cafe_mock
python3 -m pytest -q cafe/tests tests      # includes end-to-end with a fake Vivado
```

Important options:

| Option | Use |
|---|---|
| `-k` | Number of floorplans that are implemented (default 6). The baseline is always added separately. |
| `-j` | Number of parallel Vivado runs |
| `--io near` | Places ports without a fixed pin next to the rectangle (S26). For experiments only, because the pins are set by the PCB; the result is marked `board_safe: false`. The default `keep` does not touch the pins and counts the fixed pins in the cost. |
| `--timing met` / `no-worse` | `met` (default): WNS and WHS ≥ 0 (if the baseline itself is negative, not worse than it). `no-worse`: WNS must not be lower than the baseline. |
| `--wns-tol` | Acceptable negative slack, in ns |
| `--allow-unplaced-io` | Turns the DRCs NSTD-1 and UCIO-1 into warnings so that a design without pin constraints still gets a bitstream. **For measurement only; this bitstream is not safe for a board.** In this mode `BOARD_SAFETY.txt` is written. |
| `--clock clk=10 [...]` | Adds one or more `create_clock` |
| `--no-verify` | Skips the confirmation run on `best_pblock.xdc` |
| `--synthetic-pins scatter\|far\|near` | Evaluation only: fixes all unconstrained ports with a synthetic pin map to test the "pins set by the PCB" case |
| `--timeout` | Maximum time of each Vivado run (default 6 hours; 0 = no limit). On timeout or Ctrl-C the whole Vivado process group is closed. |
| `--config-mode SPIx4` | Sets `CONFIG_MODE` and the bus width (S21) |
| `--fills`, `--max-rows` | Limit the search space |
| `--contain-routing` | `CONTAIN_ROUTING` on every pblock. Near the edge of the device it can make routing impossible (S10). |
| `--contain-top N` | Idea 25: the N cheapest floorplans are also implemented with `CONTAIN_ROUTING`, as extra candidates (`<id>_cr`). In S28 it routed in only 8 of 33 pairs, but saved more there (38.0 against 28.7 %), so it is never a replacement. |
| `--route-top K` | Idea 19: all floorplans are placed, only the K with the smallest placed footprint (column, CR) are routed and written; the others are marked `screened_out` in the report. Offline on S28 data (S31): K = 2 found the same winner in 60 of 66 sets with 33 % less Vivado time. Baselines and `_cr` candidates are always routed. |
| `--no-netlist-check` | Do not write and hash the functional netlists |
| `--keep-netlists` | Keep `netlist_opt.v` and `netlist_route.v` in each job folder (for `tools/netlist_cosim.py`) |

Outputs in `-o`:

| File | Content |
|---|---|
| `report.md` | Result, configuration-time table and the rest of the report |
| `results.csv` | All runs |
| `candidates.csv` | All candidates with the analytic cost |
| `best_pblock.xdc` | Complete constraints of the winner: pblock and its cells, pins and IOSTANDARD (if cafe set them), `CONTAIN_ROUTING`, `COMPRESS` and bitstream options |
| `best.bit` and `best.bin` | Bitstream of the confirmation run on the same `best_pblock.xdc` |
| `summary.json` | Machine-readable summary (including `verify`, `timing_mode`, `board_safe`, `warnings`, `netlist` and, with `--route-top`, `routed`) |
| `BOARD_SAFETY.txt` | Only when the pins are not fully constrained or `--io near` was used |

Outputs of a previous run in the same `-o` are removed before the selection, so a stale file never takes the place of a fresh result. A new run skips finished jobs only when the content (checkpoint, resources, XDC, part, Vivado version and scripts) is the same. With `--fresh` everything is run again. `cafe::apply` only acts when `summary.json` has a winning floorplan.

## Current limitations (version 0.1)

- The whole design is placed in one rectangle. Several pblocks for several modules are not implemented yet.
- URAM columns are not modelled and a warning is given. Versal is not supported.
- The "versions" mode (pblock lock + incremental, from S25) and the "DFX" mode (from S20) will be added in the next version.
- Each floorplan is implemented only once. With a floorplan the noise is small (S24), but for the baseline `-k` can be increased or several directives compared.
- The cost model within one design is approximate (above). Possible improvements: INT columns, the route to the pins and in-design calibration.
- The configuration time is computed from the size with the S08 formula; it was not measured on a board (S09).

## Evaluation (S28)

`cafe/eval/evaluate.py` runs the evaluation programme: 11 designs on 3 devices (xc7a100t, xc7a200t, ZU3EG).

**Designs:**
- PicoRV32, SHA-256, AES and their combination;
- small and large logic;
- DSP, BRAM, LUTRAM and SRL;
- wide I/O.

**Steps for each (design, device) pair:**
1. **Calibration:** the clock period is chosen so that the baseline meets timing with about 10% margin.
2. **cafe:** six floorplans are implemented.
3. **Comparison:** the default baseline and 4 other placement directives (Explore, ExtraNetDelay_high, AltSpreadLogic_high, ExtraTimingOpt).

**The report compares these methods:**
- best directive;
- analytic model alone (cheapest floorplan, no Vivado run for the choice);
- cafe;
- oracle (the smallest valid result of all runs).

```bash
python3 cafe/eval/evaluate.py list                       # pairs
nohup python3 cafe/eval/evaluate.py run -j 6 > eval.log 2>&1 &
python3 cafe/eval/evaluate.py run -j 6 --only '*@a100t'  # one device only
python3 cafe/eval/evaluate.py report                     # cafe_runs/eval/report.md and eval.csv
python3 -m cafe.eval.reanalyze                           # re-analysis of the published data, no Vivado
bash cafe/eval/run_all2.sh                               # second campaign (fixed pins, new code)
```

A run resumes where it stopped.

Result of the first campaign ([`results/S28_cafe_evaluation`](../results/S28_cafe_evaluation/README.md)): about 21% reduction of the compressed bitstream without a timing violation (mean of the fresh replicates). In this campaign cafe placed the pins next to the pblock itself (`--io near`); the fixed-pin case is tested in `run_all2.sh`.
