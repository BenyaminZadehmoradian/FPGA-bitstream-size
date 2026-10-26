#!/usr/bin/env python3
"""Analysis of FPGA full-bitstream size vs device resources.

Reads the vendor tables in ../data and writes a plain-text report to
../results/analysis.txt plus CSV summaries. Standard library only.

Usage:  python3 scripts/analyze.py
"""
import csv
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "results")
os.makedirs(OUT, exist_ok=True)

lines = []


def p(s=""):
    lines.append(s)


def read(name):
    with open(os.path.join(DATA, name), newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- 1. UltraScale
p("=" * 72)
p("1. UltraScale / UltraScale+ : bitstream = (frames * words/frame + overhead) * 32")
p("=" * 72)
us = read("amd_ultrascale_bitstream.csv")
ok = 0
p(f"{'device':8} {'table bits':>14} {'computed bits':>14} {'match':>6} {'overhead %':>11}")
for r in us:
    frames, fw, ov = int(r["config_frames"]), int(r["frame_words"]), int(r["overhead_words"])
    calc = (frames * fw + ov) * 32
    tbl = int(r["bitstream_bits"])
    match = calc == tbl
    ok += match
    p(f"{r['device']:8} {tbl:14,} {calc:14,} {str(match):>6} {100*ov/(frames*fw+ov):10.4f}%")
p(f"\n{ok}/{len(us)} devices match the formula exactly.")

# ---------------------------------------------------------------- 2. identical dies
p("\n" + "=" * 72)
p("2. Different part numbers with IDENTICAL full-bitstream length (same die)")
p("=" * 72)


def groups(rows, key_bits, name):
    g = defaultdict(list)
    for r in rows:
        g[r[key_bits]].append(r[name])
    return {k: v for k, v in g.items() if len(v) > 1}


s7 = read("amd_7series_bitstream.csv")
for bits, devs in groups(s7, "bitstream_bits", "device").items():
    p(f"  AMD 7-series   {int(bits):>13,} bits : {', '.join(devs)}")
for bits, devs in groups(us, "bitstream_bits", "device").items():
    p(f"  AMD US/US+     {int(bits):>13,} bits : {', '.join(devs)}")
intel = read("intel_bitstream.csv")
ig = defaultdict(list)
for r in intel:
    ig[(r["size_value"], r["size_unit"])].append(f"{r['family']} {r['device']}")
for (v, u), devs in ig.items():
    if len(devs) > 1:
        p(f"  Intel          {v:>13} {u:5}: {', '.join(devs)}")

# ---------------------------------------------------------------- 3. ratios
p("\n" + "=" * 72)
p("3. Resource ratio vs bitstream ratio (AMD 7-series, uncompressed)")
p("=" * 72)
dev = {r["device"]: r for r in s7 if r["logic_cells"]}
pairs = [("7A35T", "7A50T"), ("7A12T", "7A25T"), ("7A50T", "7A100T"),
         ("7A100T", "7A200T"), ("7A35T", "7A100T"), ("7K70T", "7K160T"),
         ("7K160T", "7K325T"), ("7K325T", "7K410T"), ("7S25", "7S50"),
         ("7S50", "7S100")]
p(f"{'pair':18} {'LC ratio':>9} {'BRAM ratio':>11} {'bitstream ratio':>16}")
rows_out = []
for a, b in pairs:
    A, B = dev[a], dev[b]
    lc = int(B["logic_cells"]) / int(A["logic_cells"])
    br = int(B["bram_kb"]) / int(A["bram_kb"])
    bs = int(B["bitstream_bits"]) / int(A["bitstream_bits"])
    p(f"{a+' -> '+b:18} {lc:9.2f} {br:11.2f} {bs:16.2f}")
    rows_out.append([a, b, round(lc, 3), round(br, 3), round(bs, 3)])
with open(os.path.join(OUT, "ratios_7series.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["from", "to", "logic_cell_ratio", "bram_ratio", "bitstream_ratio"])
    w.writerows(rows_out)

p("\nBits per logic cell (shows there is no single constant):")
for d, r in dev.items():
    p(f"  {d:7} {int(r['bitstream_bits'])/int(r['logic_cells']):7.0f} bits/LC")

# ---------------------------------------------------------------- 4. ECP5
p("\n" + "=" * 72)
p("4. Lattice ECP5 configuration payload (frames * (bits + dummy))")
p("=" * 72)
ecp = read("lattice_ecp5_frames.csv")
base = None
for r in ecp:
    payload = int(r["frames"]) * (int(r["config_bits_per_frame"]) + int(r["dummy_bits_per_frame"]))
    if base is None:
        base = (payload, int(r["luts_k"]))
    p(f"  {r['device']:9} {payload:12,} bits  payload ratio {payload/base[0]:.2f}  LUT ratio {int(r['luts_k'])/base[1]:.2f}")
p("  (payload only: commands, headers and per-frame CRC are not included)")

# ---------------------------------------------------------------- 5. config time
p("\n" + "=" * 72)
p("5. Ideal configuration time = bits / (CCLK * bus width)  [lower bound]")
p("=" * 72)
modes = [("SPI x1 @50MHz", 50e6), ("SPI x4 @50MHz", 200e6),
         ("SPI x4 @100MHz", 400e6), ("SelectMAP x32 @100MHz", 3.2e9)]
p(f"{'device':8} " + " ".join(f"{m:>22}" for m, _ in modes))
for d in ["7S25", "7A35T", "7A100T", "7A200T", "7K325T"]:
    bits = int(next(r for r in s7 if r["device"] == d)["bitstream_bits"])
    p(f"{d:8} " + " ".join(f"{bits/rate*1e3:19.1f} ms" for _, rate in modes))

# ---------------------------------------------------------------- 6. measured
p("\n" + "=" * 72)
p("6. Measured effect of compression (Meyer et al., DATE 2011, Spartan-6 LX45T)")
p("=" * 72)
meas = read("measurements.csv")
mt = {r["scenario"]: float(r["value"]) for r in meas
      if r["study"].startswith("Meyer") and r["metric"] == "config_time"}
p(f"  size: 1450 KB -> 920 KB compressed ({100*(1-920/1450):.1f}% smaller)")
for mode in ["SPI x1 CR2", "SPI x1 CR40", "SPI x2 CR2", "SPI x2 CR40", "SPI x4 CR2", "SPI x4 CR40"]:
    full, comp = mt[f"{mode} full"], mt[f"{mode} compressed"]
    p(f"  {mode:12} {full:6.0f} ms -> {comp:6.0f} ms  ({100*(1-comp/full):4.1f}% faster)")

report = "\n".join(lines) + "\n"
with open(os.path.join(OUT, "analysis.txt"), "w") as f:
    f.write(report)
print(report)
