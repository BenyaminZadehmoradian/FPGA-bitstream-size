#!/usr/bin/env python3
"""Frame analysis of the Vivado bitstreams shipped with VERSATILE (Ibrahim et al., TRETS 2025).

Repository: https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller
Usage:
    unzip Lenet5_dynamic_versatile.xpr.zip '*.bin' -d <root>
    python3 literature_analysis/versatile_frames.py <root> literature_analysis/results/versatile_frames.csv
Read-only: nothing is written next to the bitstreams.
"""
import csv, glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import bitstream_frames as bf

if len(sys.argv) < 3 or not os.path.isdir(sys.argv[1]):
    sys.exit(__doc__)
root, out = sys.argv[1], sys.argv[2]
rows = []
for p in sorted(glob.glob(os.path.join(root, "**", "*.bin"), recursive=True)):
    r = bf.analyse(p, 101)                      # 7-series: 101 words per frame
    rows.append({"run": p.split(os.sep)[-2], "kind": "partial" if "partial" in p else "full",
                 **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}})
if not rows:
    sys.exit(f"no .bin files under {root}")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f"{len(rows)} bitstreams -> {out}")
