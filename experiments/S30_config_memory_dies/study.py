"""S30 - ideas 9 and 10 on other 7-series dies: u, c and debug bitstreams per die.

The configuration-memory model (tools/cfgmem7.py) needs the frame-address order of
each die; Vivado writes it into a debug bitstream (LOUT after every frame). This
study builds the S01 designs on one part of every installed 7-series family and
writes three files per design: v_u.bin, v_c.bin and v_dbg.bin. Afterwards

    python3 -I experiments/analysis/repack_study.py --dies work/S30 results/S30_config_memory_dies

replays every file, checks replay(u) == replay(c), re-packs v_c.bin and checks the
re-packed file again (exact byte counts, no estimate).
"""
import lib
from studylib import build_point, header, by_point, resources, lanes_for, COMPRESS, UNCOMPRESSED

META = {
    "id": "S30",
    "title": "Configuration-memory model and re-packing of the compressed file on other 7-series dies (ideas 9 and 10)",
    "flow": "build",
    "question": "Is the software model of the configuration memory and the re-packing of the compressed file, which was exact on xc7a35t, also exact on other 7-series dies (Spartan-7, larger Artix-7, Zynq-7000, Kintex-7), and does it give the same size reduction?",
    "hypotheses": [
        "H1: For each die, replaying the uncompressed file and Vivado's compressed file gives exactly the same memory content.",
        "H2: The re-packed file (keep_zero) gives the same memory and is smaller than Vivado's compressed file.",
        "H3: Skipping zero frames (skip_zero) gives a larger reduction that grows with the share of empty frames.",
    ],
    "independent": "Die (xc7s50, xc7a100t, xc7a200t, xc7z020, xc7k70t; whichever is installed) × 6 S01 designs.",
    "controls": "RTL and parameters of S01 (relative to the resources of each device), Vivado version, default directives.",
    "measured": "Size of v_u.bin, v_c.bin and v_dbg.bin; replay and re-packing with tools/cfgmem7.py after the run.",
}

DEVICES = ["xc7s50", "xc7a100t", "xc7a200t", "xc7z020", "xc7k70t"]
DEBUG = {"BITSTREAM.GENERAL.DEBUGBITSTREAM": "YES", "BITSTREAM.GENERAL.COMPRESS": "FALSE"}
VARIANTS = [("u", UNCOMPRESSED), ("c", COMPRESS), ("dbg", DEBUG)]


def points(ctx):
    pts = []
    for dev in DEVICES:
        part = ctx.part(dev)
        if not part:
            continue
        luts, brams, dsps = resources(ctx, part)
        nb = max(1, int(brams * 0.64))
        designs = [
            ("D0_empty", {}, None),
            ("D2_logic25", {"LANES": lanes_for(0.25, luts), "HETERO": 1}, None),
            ("D4_logic75", {"LANES": lanes_for(0.72, luts), "HETERO": 1}, None),
            ("D5_dsp", {"MULT_LANES": max(1, int(dsps * 0.85))}, None),
            ("D6_bram_random", {"NBRAM": nb}, {"mode": "random", "words": nb * 1024, "seed": 6}),
            ("D7_mixed", {"LANES": lanes_for(0.35, luts), "HETERO": 1, "MULT_LANES": max(1, int(dsps * 0.4)),
                          "NBRAM": max(1, int(brams * 0.48)), "COUNTER": 1},
             {"mode": "random", "words": max(1, int(brams * 0.48)) * 1024, "seed": 7}),
        ]
        for name, gen, mem in designs:
            pts.append(build_point(dev + "__" + name, part, gen, labels={"design": name, "generics": str(gen)},
                                   variants=VARIANTS, mem=mem, device=dev))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u, c, d = by_point(rows, "u"), by_point(rows, "c"), by_point(rows, "dbg")
    tab = []
    for p in sorted(u):
        tab.append([p, u[p].get("part", ""), lib.fnum(lib.to_int(u[p]["bin_bytes"])),
                    lib.fnum(lib.to_int(c[p]["bin_bytes"])) if p in c else "—",
                    lib.fnum(lib.to_int(d[p]["bin_bytes"])) if p in d else "—"])
    L += ["## Vivado results", "", lib.md_table(["Point", "Part", "u (B)", "c (B)", "debug (B)"], tab), "",
          "Replay and re-packing: `python3 -I experiments/analysis/repack_study.py --dies work/S30 "
          "results/S30_config_memory_dies` (results in `repack.csv` and `repack.md` in this folder).", ""]
    return "\n".join(L)
