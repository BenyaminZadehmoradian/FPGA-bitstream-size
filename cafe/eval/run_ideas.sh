#!/usr/bin/env bash
# Vivado campaign for the idea studies (docs/ideas_report.md). Resumable: finished
# jobs are skipped. Choose stages with STAGES="A B ..." (default all, in this order).
#   VIVADO_SETTINGS=/path/to/settings64.sh  bash cafe/eval/run_ideas.sh > ideas.log 2>&1
#
#   A  S30  ideas 9/10 on other 7-series dies (u, c, debug bitstreams; then re-pack)   ~3 h
#   B  S32  ideas 1, 2, 4, 23, 29: place hooks and essential bits on the 33 campaign-2 pairs  ~8 h
#   C  S32  idea 14: 3 replicates of every floorplan of 6 pairs                          ~2 h
#   D  S32  idea 6: 18 floorplans for the same 6 pairs (cafe -k 18)                      ~3 h
#   E  S32  idea 13: fixed far pins with --io-weight 0 and 2 (xc7a100t, 11 pairs)        ~5 h
#   F  S35  other AMD families: cafe on 7 designs x 6 parts                              ~11 h
#   G  S35  replicates (5 + 5) for the families pairs                                    ~7 h
#   H  S33  idea 11: revision pairs (frames that differ)                                 ~6 h
#   I  S34  idea 12: DFX region shapes                                                   ~3 h
#   J  S32  idea 18: cafe::optimize inside Vivado on 3 pairs                             ~1.5 h
#   K  S37  configuration in simulation: SIM_CONFIGE2 in xsim on S30 files (needs A)     ~1-3 h
#   Z  reports into results/ (no Vivado)
set -uo pipefail
cd "$(dirname "$0")/../.."
if ! command -v vivado >/dev/null && [ -n "${VIVADO_SETTINGS:-}" ]; then set +u; source "$VIVADO_SETTINGS"; set -u; fi
PY=${PYTHON:-python3}; J=${JOBS:-6}; E=cafe/eval/evaluate.py; I=cafe/eval/ideas.py
STAGES=${STAGES:-"A K B C D E F G H I J Z"}
want() { [[ " $STAGES " == *" $1 "* ]]; }
need_vivado() { command -v vivado >/dev/null || { echo "vivado not found: set VIVADO_SETTINGS=/path/to/settings64.sh"; exit 1; }; }
SIX="pico4@a100t sha4@a200t aes2@zu3eg dsp@a100t bram@a200t logic_s@zu3eg"
FAM_DESIGNS=pico4,sha4,aes2,mix2,logic_s,dsp,bram

if want A; then need_vivado; echo "== A (S30): $(date)"
  $PY experiments/run.py run S30 -j $J
  $PY experiments/run.py publish S30
  $PY -I experiments/analysis/repack_study.py --dies work/S30 results/S30_config_memory_dies
fi
if want K; then need_vivado; echo "== K (S37 SIM_CONFIGE2): $(date)"
  $PY -I experiments/analysis/simcfg_study.py work/S30 work/S37 results/S37_config_sim
fi
if want B; then need_vivado; echo "== B (ideas 1, 2, 4): $(date)"; $PY $I hooks -j $J --src eval2; fi
if want C; then need_vivado; echo "== C (idea 14): $(date)"; $PY $I reps -j $J -n 3 --src eval2 --only $SIX; fi
if want D; then need_vivado; echo "== D (idea 6): $(date)"
  $PY $E --set k18 run -k 18 -j $J --no-directives --only $SIX
fi
if want E; then need_vivado; echo "== E (idea 13): $(date)"
  $PY $E --set pins_far_w0 --devices a100t run --pins far --io-weight 0 -j $J --no-directives
  $PY $E --set pins_far_w2 --devices a100t run --pins far --io-weight 2 -j $J --no-directives
fi
if want F; then need_vivado; echo "== F (families): $(date)"
  $PY $E --set families --devices families --designs $FAM_DESIGNS run -j $J
fi
if want G; then need_vivado; echo "== G (families replicates): $(date)"
  $PY $E --set families --devices families --designs $FAM_DESIGNS noise -j $J -n 5
fi
if want H; then need_vivado; echo "== H (S33): $(date)"; $PY experiments/run.py run S33 -j $J; $PY experiments/run.py publish S33; fi
if want I; then need_vivado; echo "== I (S34): $(date)"; $PY experiments/run.py run S34 -j $J; $PY experiments/run.py publish S34; fi
if want J; then need_vivado; echo "== J (idea 18): $(date)"
  $PY $I app -j $J --src eval2 --only aes2@a100t bram@a200t dsp@zu3eg
fi
if want Z; then echo "== Z (reports): $(date)"
  R=results/S32_ideas_vivado; mkdir -p $R
  $PY $I report --src eval2 --k18-set k18
  for s in k18 pins_far_w0 pins_far_w2; do
    [ -d cafe_runs/$s ] || continue
    $PY $E --set $s report > /dev/null
    mkdir -p $R/$s; cp cafe_runs/$s/eval.csv cafe_runs/$s/report.md $R/$s/ 2>/dev/null
  done
  [ -f cafe_runs/pins_far/eval.csv ] && mkdir -p $R/pins_far_w05 && cp cafe_runs/pins_far/eval.csv cafe_runs/pins_far/report.md $R/pins_far_w05/
  # per-pair results of the hook / replicate jobs (small text files only)
  for d in cafe_runs/eval2/*@*/; do
    p=$(basename "$d")
    for k in ideas reps; do
      [ -d "$d/$k" ] || continue
      for j in "$d/$k"/*/; do
        [ -f "$j/result.txt" ] || continue
        mkdir -p "$R/jobs/$p/$k/$(basename "$j")"
        cp "$j/result.txt" "$R/jobs/$p/$k/$(basename "$j")/"
        [ -f "$j/usage.csv" ] && cp "$j/usage.csv" "$R/jobs/$p/$k/$(basename "$j")/"
        [ -f "$j/FAILED" ] && head -c 2000 "$j/FAILED" > "$R/jobs/$p/$k/$(basename "$j")/FAILED.txt"
      done
    done
  done
  if [ -d cafe_runs/families ]; then
    F=results/S35_other_families; mkdir -p $F/runs
    $PY $E --set families --devices families --designs $FAM_DESIGNS report > /dev/null
    for x in eval.csv report.md noise.csv noise.md noise_runs.csv; do [ -f cafe_runs/families/$x ] && cp cafe_runs/families/$x $F/; done
    for d in cafe_runs/families/*@*/; do p=$(basename "$d"); [ -f "$d/cafe/results.csv" ] && cp "$d/cafe/results.csv" "$F/runs/${p/@/_}.csv"; done
  fi
fi
echo "== done: $(date)"
