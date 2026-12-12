# Runner task: Vivado campaign for the idea studies

Repository: `~/FPGA-bitstream-size` (branch `main`). Vivado: `/mnt/data/Apps/2025.2.1/Vivado/settings64.sh`.
Background: `docs/ideas_report.md` lists the 18 ideas. Ideas marked ⏳ there need the Vivado runs below.

**Order with other work:** if `RUNNER_TASK.md` (campaign 2, zu3eg rerun) is not finished yet, finish it first.
Only one Vivado campaign may run at a time.

**Machine rules take precedence.** If my-system rules forbid `nohup` or starting Vivado directly, run each
stage through the machine queue (`ms q add ...`) with the cores, memory and metric settings those rules
require. `-j 6` means 6 Vivado processes in parallel (about 12 cores, about 40 GB RAM). The commands inside
a job stay exactly as written here.

## Rules

- Start the session inside `~/FPGA-bitstream-size`.
- Only collect and publish data. Do not edit code (`cafe/`, `experiments/`, `tools/`) or analysis text
  (`docs/`, `README*`). If something fails, report it; do not fix it.
- Never `git add -A` / `git add .`. Never commit `.bit`, `.bin`, `.dcp`, `.pdf`, `cafe_runs/`, `work/`,
  `RUNNER_*.md` or logs in the repo root.
- If a step fails, write what happened (command, last 30 lines of its log, the `FAILED` file of the job)
  to `~/FPGA-bitstream-size/RUNNER_REPORT_IDEAS.md`, continue with the next stage if the failure is
  limited to some jobs, and stop only if a whole stage cannot start.

## 1. Update and check

```bash
cd ~/FPGA-bitstream-size
git status --short | head          # only untracked logs/PDFs/RUNNER files expected
git pull
git log --oneline -1               # must contain cafe/eval/run_ideas.sh
source /mnt/data/Apps/2025.2.1/Vivado/settings64.sh && which vivado
pgrep -fa "run_all2.sh|run_ideas.sh|evaluate.py|ideas.py|vivado" || echo "nothing running"
python3 -m pytest -q               # all tests must pass (40 or more)
ls cafe_runs/eval2 | wc -l         # 33 pair folders expected (campaign 2)
```

## 2. Smoke test (about 30 minutes)

One pair, the three hook types, so that a Tcl error shows up before the long run:

```bash
python3 cafe/eval/ideas.py hooks -j 6 --src eval2 --only "bram@a100t"
grep -h "idea_\|bytes_compressed\|error" cafe_runs/eval2/bram@a100t/ideas/*/result.txt | sort | uniq -c | head -40
ls cafe_runs/eval2/bram@a100t/ideas/*/FAILED 2>/dev/null
```

Expected: 12 job folders (ctrl, cl2, cl8, fcl2, fcl8, tr0, tr15, bp, fbp, combo, ebd, febd), each with
`bytes_compressed=` in `result.txt`, and `idea_cleanup_cells`, `idea_trim_cols` or `idea_brampack_cols` in the
matching jobs. `ebd` and `febd` must also contain a `cafe.ebd` file (essential bits; `ls cafe_runs/eval2/bram@a100t/ideas/ebd/`).
`ctrl` must have the same `bytes_compressed` as cafe's chosen floorplan in
`cafe_runs/eval2/bram@a100t/cafe/results.csv` (Vivado is deterministic); write both numbers into the report.
If a job FAILED, copy its `FAILED` file and the last 40 lines of its `impl.log` into the report.
Continue to step 3 even if a hook job failed, unless **every** job failed.

Second smoke test (about 10 minutes): the configuration-engine simulation (S37, `SIM_CONFIGE2` in xsim)
on one existing xc7a35t file, so that a port or library error shows up early:

```bash
source /mnt/data/Apps/2025.2.1/Vivado/settings64.sh
python3 -I tools/simcfg.py work/simcfg_smoke work/S17/a35t__xc7a35tcpg236-2/v_c.bin
cat work/simcfg_smoke/simcfg.csv
```

Expected: one row with `status=DONE` and `cycles_to_done` a little larger than `words`. If the status is
`tool_error:xelab` or `no_result`, copy the last 40 lines of `work/simcfg_smoke/000_swap/xsim.log` (and
`001_noswap/xsim.log` if present) into the report, plus the port list of the model:
`grep -n "input\|output\|inout\|parameter" $XILINX_VIVADO/data/verilog/src/unisims/SIM_CONFIGE2.v | head -40`.
Stage K is then skipped; the other stages do not depend on it.

## 3. The campaign (about 48 hours, resumable)

```bash
nohup env VIVADO_SETTINGS=/mnt/data/Apps/2025.2.1/Vivado/settings64.sh JOBS=6 \
  bash cafe/eval/run_ideas.sh > ideas_campaign.log 2>&1 &
```

Stages (see the header of `cafe/eval/run_ideas.sh`): A S30, K S37 (SIM_CONFIGE2), B hooks, C replicates, D k18, E io-weight,
F families, G families replicates, H S33, I S34, J Vivado app, Z reports. If the machine queue needs
smaller jobs, run them one at a time: `STAGES="A" bash cafe/eval/run_ideas.sh`, then `STAGES="B"`, and so
on. Always run `STAGES="Z"` last. Poll `ideas_campaign.log` every 15–30 minutes; do not kill Vivado.

## 4. Check completeness

```bash
grep -c "FAILED" ideas_campaign.log
ls results/S30_config_memory_dies results/S37_config_sim results/S32_ideas_vivado results/S33_revision_floorplans \
   results/S34_dfx_region_shape results/S35_other_families
head -30 results/S30_config_memory_dies/report.md
cat results/S37_config_sim/report.md
head -40 results/S32_ideas_vivado/report.md
```

For every FAILED job, add the pair, the job name and the first line of its `FAILED` file to the report.

## 5. Commit and push (only these paths)

```bash
python3 experiments/run.py summary
python3 -m pytest -q
git add results/S30_config_memory_dies results/S37_config_sim results/S32_ideas_vivado results/S33_revision_floorplans \
        results/S34_dfx_region_shape results/S35_other_families results/SUMMARY.md
git status --short                 # nothing outside results/ staged; no .bit/.bin/.dcp/.pdf
git commit -m "Idea studies: Vivado campaign results (S30, S32, S33, S34, S35)

Collected by the local runner; analysis follows separately."
git push
```

## 6. Report

Write `RUNNER_REPORT_IDEAS.md` (not committed) with:
- the commit hash
- start and end time of each stage
- the smoke-test numbers (`ctrl` against cafe's chosen floorplan; the S37 smoke row)
- the list of FAILED jobs with their first error line
- anything that did not go as written above

---

# Runner task 2: S38 (function check, ideas 19 and 25)

Start only when `run_ideas.sh` is not running (`pgrep -fa run_ideas.sh`). The script is separate, so a
`git pull` does not change a running `run_ideas.sh`; still do not pull while it runs.

```bash
cd ~/FPGA-bitstream-size && git pull && python3 -m pytest -q
STAGES="S" VIVADO_SETTINGS=/mnt/data/Apps/2025.2.1/Vivado/settings64.sh JOBS=6 bash cafe/eval/run_v3.sh > v3_smoke.log 2>&1
tail -40 v3_smoke.log
```

Smoke-test expectations (write them into `RUNNER_REPORT_IDEAS.md`): `summary.json` has `"routed"` with two
ids and a `"netlist"` block; the `grep` line prints 2; at least 4 `netlist_route.v`; the co-simulation line
shows `"ok": true` (or `"ok": null` with "no floorplan chosen"). If `xelab` fails, copy the last 40 lines of
`cafe_runs/v3smoke/pico4@a100t/cafe/cosim/sim.log` into the report and skip stage N.

Then the campaign (about 18 hours, resumable):

```bash
nohup env VIVADO_SETTINGS=/mnt/data/Apps/2025.2.1/Vivado/settings64.sh JOBS=6 STAGES="L M N Z" \
  bash cafe/eval/run_v3.sh > v3_campaign.log 2>&1 &
```

Completeness: `ls cafe_runs/v3 cafe_runs/v3rt | grep -c @` (66 expected), `grep -c FAILED v3_campaign.log`,
`cat results/S38_cafe_function_screening/report.md`. Commit only `results/S38_cafe_function_screening`
(message: "S38: function check, CONTAIN_ROUTING candidate and place-only screening (Vivado)") and push.
