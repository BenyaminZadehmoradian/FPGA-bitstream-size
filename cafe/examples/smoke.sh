#!/usr/bin/env bash
# First real run of cafe: two designs, two devices (7-series and UltraScale+).
# Needs Vivado on PATH, or VIVADO_SETTINGS=/path/to/Vivado/<ver>/settings64.sh
#   bash cafe/examples/smoke.sh            (from the repository root; ~20-40 min with -j 6)
set -euo pipefail
cd "$(dirname "$0")/../.."
if ! command -v vivado >/dev/null && [ -n "${VIVADO_SETTINGS:-}" ]; then set +u; source "$VIVADO_SETTINGS"; set -u; fi
command -v vivado >/dev/null || { echo "vivado not found: set VIVADO_SETTINGS=/path/to/settings64.sh or source it first"; exit 1; }
PY=${PYTHON:-python3}
J=${JOBS:-6}
R=experiments/rtl
TP=$R/third_party
REAL="$R/real_top.v $TP/picorv32/picorv32.v $TP/sha256/sha256_core.v $TP/sha256/sha256_k_constants.v \
      $TP/sha256/sha256_w_mem.v $TP/aes/aes_core.v $TP/aes/aes_encipher_block.v $TP/aes/aes_decipher_block.v \
      $TP/aes/aes_key_mem.v $TP/aes/aes_sbox.v $TP/aes/aes_inv_sbox.v"

# 1) PicoRV32 + SHA-256 + AES (x2) on Artix-7 100T at 100 MHz, pins next to the rectangle
$PY -m cafe optimize --rtl $REAL --top real_top --part xc7a100tcsg324-1 \
    --generic CORE=3 N=2 P_MUL=1 P_DIV=1 --clock clk=10 --io near --uncompressed \
    -k 6 -j $J -o cafe_runs/smoke_mix_a100t

# 2) the same design on Zynq UltraScale+ ZU3EG at 200 MHz, pins left to Vivado
$PY -m cafe optimize --rtl $REAL --top real_top --part xczu3eg-sbva484-1-e \
    --generic CORE=3 N=2 P_MUL=1 P_DIV=1 --clock clk=5 --uncompressed \
    -k 6 -j $J -o cafe_runs/smoke_mix_zu3eg

for d in cafe_runs/smoke_mix_a100t cafe_runs/smoke_mix_zu3eg; do echo "== $d"; cat $d/summary.json; done
