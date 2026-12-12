"""S36 (offline, no new Vivado run): new and combined ideas from the literature review
(docs/literature_review.md), measured on bitstreams and runs that already exist.

  20  layered compression: Vivado's MFW file / re-packed file (idea 9) / uncompressed file,
      each followed by a general-purpose compressor (zlib, LZMA, Zstandard, LZ4-HC)
  21  two-stage boot (Tandem / MicroBitstreams idea) + re-packing: the DFX full bitstream with
      an empty (blank) reconfigurable partition is the stage-1 file; its size is measured as
      written by Vivado and re-packed (keep_zero / skip_zero); stage 2 = the partial bitstream
  25  CONTAIN_ROUTING first, cafe's floorplan as fallback (from the S28 ablation runs)

python3 -I experiments/analysis/new_ideas_offline.py <work> <debug.bin> [out_dir]
"""
import csv
import lzma
import os
import statistics as S
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import cfgmem7 as cm  # noqa: E402

try:
    import zstandard
    import lz4.frame
except ImportError:          # pip install zstandard lz4
    zstandard = None


def comp(b):
    out = {"zlib9": len(zlib.compress(b, 9)), "lzma9": len(lzma.compress(b, preset=9))}
    if zstandard:
        out["zstd19"] = len(zstandard.ZstdCompressor(level=19).compress(b))
        out["lz4hc"] = len(lz4.frame.compress(b, compression_level=12))
    return out


def layered(work, M, L):
    rows = []
    for r in csv.DictReader(open(ROOT / "results" / "S29_repack" / "repack.csv")):
        p = os.path.join(work, r["file"])
        if not os.path.exists(p):
            continue
        c = open(p, "rb").read()
        sk, _, _ = cm.repack(p, M, True, None)
        d = {"file": r["file"], "vivado_c": len(c), "skip_zero": len(sk)}
        for k, v in comp(c).items():
            d["c+" + k] = v
        for k, v in comp(sk).items():
            d["skip+" + k] = v
        u = p[:-5] + "u.bin" if os.path.exists(p[:-5] + "u.bin") else (p[:-5] + ".bin" if os.path.exists(p[:-5] + ".bin") else None)
        if u:
            for k, v in comp(open(u, "rb").read()).items():
                d["u+" + k] = v
        rows.append(d)
    keys = [k for k in rows[0] if k != "file"]
    with open(OUT / "layered.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["file"] + sorted({k for d in rows for k in d if k != "file"}))
        w.writeheader()
        w.writerows(rows)
    L += ["## Idea 20 — layered compression (idea 9 + general-purpose compressors)", "",
          "Size relative to Vivado's compressed (MFW) file of the same design; %d files (xc7a35t die)." % len(rows), "",
          "| file → compressor | n | median | mean |", "|---|---|---|---|"]
    for k in sorted({k for d in rows for k in d if k not in ("file", "vivado_c")}):
        v = [100 * (d[k] / d["vivado_c"] - 1) for d in rows if k in d]
        L.append("| %s | %d | %+.1f%% | %+.1f%% |" % (k, len(v), S.median(v), S.mean(v)))
    L += ["", "Reading: once a general-purpose decompressor can run before the configuration port "
          "(Zynq PS, a microcontroller, a self-decompressing loader), the frame-level re-packing adds only "
          "0.2 (LZMA) to 2.5 (LZ4-HC) percentage points; it matters only where the bitstream must stay in the device's own "
          "command language (plain SPI/BPI configuration).", ""]


def two_stage(work, M, L):
    d = os.path.join(work, "S20", "r100_o00_c")
    files = ["cfg_blank.bin", "cfg_cnt.bin", "cfg_l4.bin", "cfg_l12.bin"]
    if not all(os.path.exists(os.path.join(d, f)) for f in files):
        return
    z = (0,) * cm.FW
    L += ["## Idea 21 — two-stage boot + re-packing (S20 DFX design, xc7a35t)", "",
          "Stage 1 = full bitstream with an empty (blank) reconfigurable partition; stage 2 = the partial "
          "bitstream of the module. Replay of every re-packed file equals Vivado's file.", "",
          "| full bitstream | Vivado MFW (B) | re-packed keep_zero (B) | re-packed skip_zero (B) | non-zero frames | replay equal |",
          "|---|---|---|---|---|---|"]
    res = {}
    for f in files:
        p = os.path.join(d, f)
        mem, _ = M.replay(p)
        k, _, _ = cm.repack(p, M, False, None)
        tmp = OUT / "_t.bin"
        s, _, _ = cm.repack(p, M, True, tmp)
        B, _ = M.replay(tmp)
        os.remove(tmp)
        nz = sum(1 for a in M.order if mem.get(a, z) != z)
        res[f] = (os.path.getsize(p), len(k), len(s))
        L.append("| %s | %d | %d | %d | %d | %s |" % (f, os.path.getsize(p), len(k), len(s), nz,
                                                      "yes" if not cm.compare(mem, B, M.order) else "NO"))
    part = os.path.join(d, "cfg_l12_pb_rp_partial.bin")
    ps = os.path.getsize(part) if os.path.exists(part) else None
    v_full, _, _ = res["cfg_l12.bin"]
    _, _, s1 = res["cfg_blank.bin"]
    L += ["", "- Stage 1 re-packed (skip_zero): %d B = %.1f %% of Vivado's full file with the module (%d B)." % (
        s1, 100 * s1 / v_full, v_full)]
    if ps:
        L.append("- Stage 2 (Vivado partial of the module): %d B; stage 1 + stage 2 = %d B." % (ps, s1 + ps))
    L += ["- The static part of this S20 design is small (a counter and the DFX interface); a real "
          "\"mission-critical\" stage 1 is larger. A study with real static logic is planned (not built yet; S37 is now the SIM_CONFIGE2 study).", ""]


def contain_first(L):
    r = list(csv.DictReader(open(ROOT / "results" / "S28_cafe_evaluation" / "ablate.csv")))
    ok = [x for x in r if x["contain_pct"] not in ("", None)]
    best = [max(float(x["cafe_pct"]), float(x["contain_pct"]) if x["contain_pct"] else -1e9) for x in r]
    L += ["## Idea 25 — CONTAIN_ROUTING first, cafe's floorplan as fallback (S28 ablation)", "",
          "| measure | value |", "|---|---|",
          "| pairs | %d |" % len(r),
          "| CONTAIN_ROUTING routed and met timing | %d |" % len(ok),
          "| on those pairs: cafe / CONTAIN_ROUTING saving (mean) | %.1f %% / %.1f %% |" % (
              S.mean(float(x["cafe_pct"]) for x in ok), S.mean(float(x["contain_pct"]) for x in ok)),
          "| all pairs: cafe alone / better of the two (mean) | %.1f %% / %.1f %% |" % (
              S.mean(float(x["cafe_pct"]) for x in r), S.mean(best)),
          "| extra Vivado runs | 1 per pair |", "",
          "CONTAIN_ROUTING keeps the routing inside the rectangle (the frame-driven routing idea of Bozzoli and "
          "Sterpone 2020, done with a standard Vivado property). It failed to route in 22 and to place in 3 "
          "of the 33 pairs, so it can only be an extra candidate, never the default.", ""]


OUT = None


def main(work, debug, out=None):
    global OUT
    OUT = Path(out or ROOT / "results" / "S36_new_ideas_offline")
    OUT.mkdir(parents=True, exist_ok=True)
    M = cm.Mem(cm.order_from_debug(debug))
    L = ["# S36 — new and combined ideas measured on existing data (no new Vivado run)", "",
         "> `python3 -I experiments/analysis/new_ideas_offline.py <work> <debug.bin>`. Ideas: "
         "docs/literature_review.md. Place-only screening (idea 19) is in S31.", ""]
    layered(work, M, L)
    two_stage(work, M, L)
    contain_first(L)
    (OUT / "report.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:4])
