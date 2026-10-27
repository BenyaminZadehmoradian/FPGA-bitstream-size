#!/usr/bin/env python3
"""Analysis of FPGA full-bitstream size vs device resources.

Reads the vendor tables in ../data and writes a plain-text report to
results/analysis.txt (inside literature_analysis/) plus CSV summaries. Standard library only.

Usage:  python3 literature_analysis/analyze.py
"""
import csv
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "literature_analysis", "results")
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

p("\nECP5 official maximum configuration bits (TN-02039 Table 4.1, uncompressed):")
p("  NOTE: on ECP5 the uncompressed size depends on the design (pre-initialised EBR).")
for r in read("lattice_ecp5_config_bits.csv"):
    lo, hi = float(r["uncompressed_no_ebr_Mb"]), float(r["uncompressed_max_ebr_Mb"])
    p(f"  {r['device']:8} {r['luts_k']:>3}K LUT   no EBR {lo:6.2f} Mb   max EBR {hi:6.2f} Mb   (+{100*(hi/lo-1):.0f}%)")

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

# ---------------------------------------------------------------- 7. same device
p("\n" + "=" * 72)
p("7. SAME device, DIFFERENT designs (published data)")
p("=" * 72)
sd = read("same_device_designs.csv")
p("Martina et al. DATE 2006, XCV300 - uncompressed vs Xilinx tool vs ZIP (bytes):")
mar = [r for r in sd if r["study"].startswith("Martina")]
zipb = {r["design"]: int(r["compressed_size_or_ratio"]) for r in mar if r["method"].startswith("ZIP")}
for r in mar:
    if not r["method"].startswith("Xilinx"):
        continue
    u, x = int(r["uncompressed_size"]), int(r["compressed_size_or_ratio"])
    z = zipb[r["design"]]
    p(f"  {r['design']:7} logic {r['logic_util_pct']:>2}% mem {r['mem_util_pct']:>2}%  "
      f"uncompressed {u:,}  Xilinx {x:,} ({100*x/u:5.1f}%)  ZIP {z:,} ({100*z/u:4.1f}%)")
p("\nLiu et al. MSR-TR-2009-150, Virtex-4 - two FULL designs:")
for r in sd:
    if r["study"].startswith("Liu") and r["design"].endswith("_full"):
        p(f"  {r['design']:12} {int(r['uncompressed_size']):,} words  compression {r['compressed_size_or_ratio']}x")
p("\nDandalis & Prasanna FPGA 2001 - bitstream size per design (bits):")
for r in sd:
    if r["study"].startswith("Dandalis"):
        p(f"  {r['design']:12} {int(r['uncompressed_size']):>10,}  compressed to {float(r['compressed_size_or_ratio'])*100:.0f}%")
p("\nStefan & Cotofana FPL 2008, XC4VLX25 - best method (apc6x3), zero frames excluded:")
st = [r for r in sd if r["study"].startswith("Stefan") and "apc6x3" in r["method"]]
vals = [float(r["compressed_size_or_ratio"]) for r in st]
for r in st:
    p(f"  {r['design']:8} {100*float(r['compressed_size_or_ratio']):5.1f}%")
p(f"  range {100*min(vals):.1f}% .. {100*max(vals):.1f}%")

# ---------------------------------------------------------------- 8. same design
p("\n" + "=" * 72)
p("8. SAME design, DIFFERENT devices (Sellers et al. FPL 2009, Virtex-4)")
p("=" * 72)
p("   compressed size as % of that device's full uncompressed bitstream")
p(f"  {'device':10} {'-g compress':>12} {'frame removal':>14}   (constrained base)")
for r in read("same_design_devices.csv"):
    p(f"  {r['device']:10} {float(r['gcompress_constrained_pct']):11.1f}% {float(r['bcupr_constrained_pct']):13.2f}%")

# ---------------------------------------------------------------- 9. Intel times
p("\n" + "=" * 72)
p("9. Intel configuration time vs file size")
p("=" * 72)
it = read("intel_config_time.csv")
p("Cyclone V (Table 66): vendor minimum = bits / (width * clock)?")
for r in it:
    if r["family"] != "Cyclone V E" and r["family"] != "Cyclone V GX":
        continue
    calc = int(r["rbf_size"]) / (int(r["width_bits"]) * float(r["clock_MHz"]) * 1e6) * 1e3
    p(f"  {r['device']:3} {r['mode']:4} table {r['config_time_ms']:>4} ms   formula {calc:6.1f} ms")
p("\nAgilex 7 AGF008 (Table 15): SAME device, two .rbf files of different size")
p("  (Intel: file size depends on design complexity; compression cannot be disabled):")
for r in it:
    if r["device"] == "AGF008":
        p(f"  RBF {r['rbf_size']:>5} MB  {r['mode']:9} {r['config_time_ms']:>5} ms")

report = "\n".join(lines) + "\n"
with open(os.path.join(OUT, "analysis.txt"), "w") as f:
    f.write(report)
print(report)
