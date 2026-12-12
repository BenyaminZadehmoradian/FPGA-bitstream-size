"""S27 (offline, no Vivado): the bitstreams already produced by S01-S26 compressed with
the schemes of the literature, compared with Xilinx's own MFW compression.

    python3 experiments/run.py compressors [--max 400]

Schemes (FDRI payload of the UNCOMPRESSED full bitstream v_u.bin):
  raw                 frame data as written (no compression)
  zero_frame_removal  only non-zero frames + one address header per run   (Sellers 2009, Tan & DeMara 2006)
  frame_dedup         unique non-zero frames + an address per frame        (what MFW can exploit)
  word_rle            run-length of identical 32-bit words                 (Hauck & Wilson 1999)
  zlib9 / lzma9 / bz2_9  general LZ / BWT compressors                      (Koch 2009, Yan 2017, Qin 2011)
  zfr_then_zlib       frame removal followed by LZ                          (Koch 2009 style)
  mfw_actual          Vivado BITSTREAM.GENERAL.COMPRESS (v_c.bin of the same run)

Writes experiments/analysis/results/{compressors.csv, report.md}.
Rebuild only the report from a published CSV:
    python3 -I experiments/analysis/compressors.py --report results/S27_compressors/compressors.csv results/S27_compressors
"""
import glob, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
import lib  # noqa: E402

OUT = os.path.join(HERE, "results")
SCHEMES = ["raw", "zero_frame_removal", "frame_dedup", "word_rle", "zlib9", "lzma9", "bz2_9", "zfr_then_zlib", "mfw_actual"]


def main(args):
    os.makedirs(OUT, exist_ok=True)
    bins = sorted(glob.glob(os.path.join(lib.WORK, "S*", "*", "v_u.bin")))
    if not bins:
        raise SystemExit("no v_u.bin found under %s" % lib.WORK)
    random.Random(1).shuffle(bins)
    bins = sorted(bins[:getattr(args, "max", 400)])
    rows = []
    for k, b in enumerate(bins):
        rundir = os.path.dirname(b)
        facts = lib.parse_facts(rundir)
        part = facts.get("part", "")
        fw = lib.frame_words(part)
        if not fw:
            continue
        try:
            sz = lib.bf.compressor_sizes(b, fw)
        except Exception as e:
            print("skip", b, e)
            continue
        c = os.path.join(rundir, "v_c.bin")
        full = os.path.getsize(b)
        sz["mfw_actual"] = os.path.getsize(c) - (full - sz["raw"]) if os.path.isfile(c) else None
        r = {"study": rundir.split(os.sep)[-2], "point": os.path.basename(rundir), "part": part,
             "full_bytes": full, "m_all_colcr": facts.get("m_all_colcr", ""), "lut_cells": facts.get("lut_cells", "")}
        for s in SCHEMES:
            r[s] = sz.get(s)
            r[s + "_ratio"] = (sz[s] / float(sz["raw"])) if sz.get(s) is not None else None
        rows.append(r)
        if k % 25 == 0:
            print("[compressors] %d/%d" % (k + 1, len(bins)), flush=True)
    lib.write_csv(os.path.join(OUT, "compressors.csv"), rows)
    report(rows, OUT)


def report_from_csv(path, out):
    """Rebuild report.md from a published compressors.csv (no bitstreams needed)."""
    rows = []
    for r in lib.read_csv(path):
        for s in SCHEMES:
            for k in (s, s + "_ratio"):
                r[k] = lib.to_float(r.get(k))
        rows.append(r)
    report(rows, out)


def report(rows, OUT):
    L = ["# S27 — Compressors from the literature on the real bitstreams of this project (no Vivado)", "",
         "> `python3 experiments/run.py compressors`. Input: `v_u.bin` (full uncompressed bitstream) of %d runs from studies %s. "
         "Ratio = size ÷ raw frame data (FDRI)." % (len(rows), ", ".join(sorted({r["study"] for r in rows}))), "",
         "## 1. Compression ratio", ""]
    tab = []
    for s in SCHEMES[1:]:
        v = sorted(r[s + "_ratio"] for r in rows if r.get(s + "_ratio") is not None)
        if not v:
            continue
        med = v[len(v) // 2]
        tab.append([s, len(v), lib.pct(v[0], 1), lib.pct(med, 1), lib.pct(lib.mean(v), 1), lib.pct(v[-1], 1)])
    L += [lib.md_table(["Method", "n", "Min", "Median", "Mean", "Max"], tab), ""]
    L += ["## 2. Each method relative to Xilinx's own compression (MFW)", ""]
    tab = []
    for s in SCHEMES[1:-1]:
        v = [r[s] / float(r["mfw_actual"]) for r in rows if r.get(s) and r.get("mfw_actual")]
        if v:
            better = sum(1 for x in v if x < 1) / float(len(v))
            tab.append([s, lib.pct(lib.mean(v) - 1, 1), lib.pct(better, 0)])
    L += [lib.md_table(["Method", "Size relative to MFW (mean)", "Share of runs where it is smaller than MFW"], tab), ""]
    cc = [(lib.to_float(r["m_all_colcr"]), r) for r in rows if lib.to_float(r.get("m_all_colcr"))]
    if len(cc) > 5:
        L += ["## 3. Correlation with the physical footprint (column×CR)", ""]
        tab = []
        for s in SCHEMES[1:]:
            pairs = [(x, r[s]) for x, r in cc if r.get(s)]
            if len(pairs) > 5:
                tab.append([s, "%.3f" % lib.pearson([p[0] for p in pairs], [p[1] for p in pairs])])
        L += [lib.md_table(["Method", "r with column×CR"], tab), "",
              "If all methods correlate strongly with the footprint, configuration-aware floorplanning is useful independently of the compressor.", ""]
    L += ["## 4. Interpretation", "",
          "- MFW only removes frames that are completely zero or completely repeated; LZ/BWT also see the entropy inside a frame, but need a hardware decompressor (on ICAP/PCAP) (Koch 2009, Qin 2011, Iša 2017).",
          "- The gap between `zero_frame_removal` and `mfw_actual` shows the share of repeated frames (dedup).", ""]
    open(os.path.join(OUT, "report.md"), "w").write("\n".join(L))
    print("[compressors] %d bitstreams -> %s" % (len(rows), os.path.relpath(os.path.join(OUT, "report.md"), lib.ROOT)))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--report":
        report_from_csv(sys.argv[2], sys.argv[3])
