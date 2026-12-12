#!/usr/bin/env bash
# S38 Vivado campaign: cafe's function check (netlist hashes + co-simulation),
# idea 25 (CONTAIN_ROUTING as an extra candidate) and idea 19 (place-only
# screening, --route-top) on the 33 S28 pairs. Resumable: finished jobs are
# skipped. Separate from run_ideas.sh so that a running run_ideas.sh is never
# edited underneath. Choose stages with STAGES="S L M N Z" (default, this order).
#   VIVADO_SETTINGS=/path/to/settings64.sh  bash cafe/eval/run_v3.sh > v3.log 2>&1
#
#   S  smoke test: one pair, -k 3, all three features                       ~15 min
#   L  full set  cafe_runs/v3   : -k 6 --contain-top 1 --keep-netlists       ~10 h
#   M  screening cafe_runs/v3rt : -k 6 --route-top 2                          ~6 h
#   N  co-simulation (xsim) baseline vs chosen floorplan, every pair of L    ~1-2 h
#   Z  report results/S38_cafe_function_screening (no Vivado)
set -uo pipefail
cd "$(dirname "$0")/../.."
if ! command -v vivado >/dev/null && [ -n "${VIVADO_SETTINGS:-}" ]; then set +u; source "$VIVADO_SETTINGS"; set -u; fi
PY=${PYTHON:-python3}; J=${JOBS:-6}; E=cafe/eval/evaluate.py
STAGES=${STAGES:-"S L M N Z"}
want() { [[ " $STAGES " == *" $1 "* ]]; }
need_vivado() { command -v vivado >/dev/null || { echo "vivado not found: set VIVADO_SETTINGS=/path/to/settings64.sh"; exit 1; }; }
R=results/S38_cafe_function_screening

if want S; then need_vivado; echo "== S (smoke): $(date)"
  $PY $E --set v3smoke --designs pico4 --devices a100t run -k 3 -j $J --no-directives \
      --cafe-args="--route-top 2 --contain-top 1 --keep-netlists"
  s=cafe_runs/v3smoke/pico4@a100t/cafe
  cat $s/summary.json
  ls $s/jobs/*/FAILED 2>/dev/null && echo "SMOKE: some jobs FAILED"
  grep -l "routed_from=placed.dcp" $s/jobs/*/result.txt | wc -l      # expected: 2
  ls $s/jobs/*/netlist_route.v | wc -l                                 # expected: >= 4
  $PY -I tools/netlist_cosim.py --cafe-out $s -n 2000 --json cafe_runs/v3smoke/cosim.json || echo "SMOKE: cosim mismatch or error"
fi
if want L; then need_vivado; echo "== L (full set v3): $(date)"
  $PY $E --set v3 run -j $J --no-directives --cafe-args="--contain-top 1 --keep-netlists"
fi
if want M; then need_vivado; echo "== M (screening set v3rt): $(date)"
  $PY $E --set v3rt run -j $J --no-directives --cafe-args="--route-top 2"
fi
if want N; then need_vivado; echo "== N (co-simulation): $(date)"
  $PY -I tools/netlist_cosim.py --cafe-out cafe_runs/v3/*@*/cafe -n 20000 --json cafe_runs/v3/cosim.json \
      || echo "co-simulation: at least one mismatch or error (see cafe_runs/v3/cosim.json)"
fi
if want Z; then echo "== Z (report): $(date)"
  mkdir -p $R/runs
  $PY -I experiments/analysis/cafe_v3_study.py cafe_runs/v3 cafe_runs/v3rt cafe_runs/v3/cosim.json $R > /dev/null
  [ -f cafe_runs/v3/cosim.json ] && cp cafe_runs/v3/cosim.json $R/
  for s in v3 v3rt; do
    for d in cafe_runs/$s/*@*/; do p=$(basename "$d")
      [ -f "$d/cafe/results.csv" ] && cp "$d/cafe/results.csv" "$R/runs/${s}_${p/@/_}.csv"
      [ -f "$d/cafe/summary.json" ] && cp "$d/cafe/summary.json" "$R/runs/${s}_${p/@/_}.json"
    done
  done
fi
echo "== done: $(date)"
