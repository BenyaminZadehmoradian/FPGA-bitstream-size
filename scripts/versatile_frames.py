#!/usr/bin/env python3
"""Frame analysis of the Vivado bitstreams shipped with VERSATILE (Ibrahim et al., TRETS 2025).

Repository: https://gitlab.univ-nantes.fr/ibrahim-m-2/versatile-very-fast-partial-reconfiguration-controller
Usage:
    unzip Lenet5_dynamic_versatile.xpr.zip '*.bin' -d <root>
    python3 scripts/versatile_frames.py <root> results/versatile_frames.csv
Read-only: nothing is written next to the bitstreams.
"""
import csv, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bitstream_frames as bf

root, out = sys.argv[1], sys.argv[2]
rows = []
for p in sorted(glob.glob(os.path.join(root, "**", "*.bin"), recursive=True)):
    r = bf.analyse(p, 101)                      # 7-series: 101 words per frame
    rows.append({"run": p.split(os.sep)[-2], "kind": "partial" if "partial" in p else "full",
                 **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}})
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f"{len(rows)} bitstreams -> {out}")
