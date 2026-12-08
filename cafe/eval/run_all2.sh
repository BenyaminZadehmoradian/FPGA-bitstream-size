#!/usr/bin/env bash
# Second S28 campaign: the Vivado runs the review (docs/review_response.md) asks for.
#   VIVADO_SETTINGS=/path/to/Vivado/<ver>/settings64.sh  (or vivado already on PATH)
#   nohup bash cafe/eval/run_all2.sh > campaign2.log 2>&1 &
# Resumable: finished jobs are skipped. Choose stages with STAGES="0 1 2 3" (default all).
#   0  no Vivado: rebuild the replicate statistics of the first campaign with the
#      new code (fresh replicates only, exact permutation test, Holm, raw data in
#      noise_runs.csv) - needs the job folders of cafe_runs/eval from campaign 1
#   1  cafe again on all 33 pairs with the current code (pblock read before
#      opt_design, complete deliverable XDC, verify run, WHS check)   -> cafe_runs/eval2
#   2  fixed, scattered pins (--io keep with a generated pin plan)     -> cafe_runs/pins_scatter
#   3  fixed pins far from the logic                                   -> cafe_runs/pins_far
#   4  replicates for campaign 2 (significance on the new code)       -> cafe_runs/eval2 noise
#   5  S10/S24: re-run the "mix" points with the fixed demand counts in build.tcl (review B11)
# Approximate cost with -j 6: stage 1 ~ 12 h, 2 and 3 ~ 12 h each, 4 ~ 10 h, 5 ~ 6 h.
set -uo pipefail
cd "$(dirname "$0")/../.."
if ! command -v vivado >/dev/null && [ -n "${VIVADO_SETTINGS:-}" ]; then set +u; source "$VIVADO_SETTINGS"; set -u; fi
PY=${PYTHON:-python3}; J=${JOBS:-6}; E=cafe/eval/evaluate.py
STAGES=${STAGES:-"0 1 2 3 4 5"}
want() { [[ " $STAGES " == *" $1 "* ]]; }
need_vivado() { command -v vivado >/dev/null || { echo "vivado not found: set VIVADO_SETTINGS=/path/to/settings64.sh"; exit 1; }; }

if want 0; then echo "== stage 0 (no Vivado): $(date)"
  if [ -d cafe_runs/eval ]; then $PY $E noise --report-only; else echo "   skip: cafe_runs/eval not found"; fi
  $PY -m cafe.eval.reanalyze results/S28_cafe_evaluation >/dev/null && echo "   reanalysis.md rebuilt"
fi
if want 1; then need_vivado; echo "== stage 1: $(date)"; $PY $E --set eval2 run -j $J; $PY $E --set eval2 report; fi
if want 2; then need_vivado; echo "== stage 2: $(date)"; $PY $E --set pins_scatter run -j $J --pins scatter; $PY $E --set pins_scatter report; fi
if want 3; then need_vivado; echo "== stage 3: $(date)"; $PY $E --set pins_far run -j $J --pins far; $PY $E --set pins_far report; fi
if want 4; then need_vivado; echo "== stage 4: $(date)"; $PY $E --set eval2 noise -j $J -n 5; fi
if want 5; then need_vivado; echo "== stage 5: $(date)"
  $PY experiments/run.py run S10 -j $J --force --only 'mix_*'
  $PY experiments/run.py run S24 -j $J --force --only 'mix_*'
  $PY experiments/run.py publish S10 S24
fi
echo "== done: $(date)"
echo "Send back: cafe_runs/{eval,eval2,pins_scatter,pins_far}/{eval.csv,report.md,noise.csv,noise.md,noise_runs.csv} and results/S10_*, results/S24_*"
