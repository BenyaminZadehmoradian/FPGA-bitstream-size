#!/usr/bin/env bash
# S28 final campaign: everything measured with ONE code version, nothing estimated.
#   VIVADO_SETTINGS=/path/to/Vivado/<ver>/settings64.sh  (or vivado already on PATH)
#   nohup bash cafe/eval/run_all.sh > campaign.log 2>&1 &
# Resumable: finished jobs are skipped. Stages (about 1.5-2 days with -j 6):
#   1  re-run cafe for all 33 pairs (re-synthesis -> measured demand; baselines reused)
#   2  replicates: baseline and cafe floorplan x5 more each (significance, noise)
#   3  ablation: pins only / pblock only / misaligned / CONTAIN_ROUTING
#   4  tight timing: the whole evaluation again with 0 % clock margin
set -uo pipefail
cd "$(dirname "$0")/../.."
if ! command -v vivado >/dev/null && [ -n "${VIVADO_SETTINGS:-}" ]; then set +u; source "$VIVADO_SETTINGS"; set -u; fi
command -v vivado >/dev/null || { echo "vivado not found: set VIVADO_SETTINGS=/path/to/settings64.sh or source it first"; exit 1; }
PY=${PYTHON:-python3}; J=${JOBS:-6}; E=cafe/eval/evaluate.py
echo "== stage 1: $(date)"; $PY $E run -j $J --redo --reprepare
echo "== stage 2: $(date)"; $PY $E noise -j $J -n 5
echo "== stage 3: $(date)"; $PY $E ablate -j $J
echo "== stage 4: $(date)"; $PY $E --set eval_tight run -j $J --margin 1.0
echo "== done: $(date)"
