#!/usr/bin/env python3
"""Frame-level analysis of the public bitstream benchmark (read-only).

The bitstreams are not stored in this repository. Get them from
https://github.com/jian1/lossless-compression-decoders (benchmark/ folder,
unzip Bitstream/bitstream_benchmark.zip and Partial Bitstreams/Bitsreams.zip)
and pass the extraction root:

    python3 literature_analysis/benchmark_frames.py /path/to/extracted

Writes results/benchmark_full_frames.csv and results/benchmark_partial_frames.csv.
"""
import csv, glob, os, sys, zlib, lzma
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from bitstream_frames import analyse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
    sys.exit(__doc__)
base = sys.argv[1]

# Koch et al. ICFPT 2007, Table I (device, LUT %, RAM %).
# ReCoLink = "Net", ReCoNode = "SoC" (checked against device sizes).
KOCH = {
 "cyc2": {"des56": ("EP2C5", 97, 0), "rc5": ("EP2C15", 97, 44), "cfft4_95": ("EP2C5", 95, 0), "simplefir": ("EP2C20", 99, 0),
          "recolink": ("EP2C8", 96, 21), "crossbar": ("EP2C8", 95, 0), "reconode": ("EP2C15", 68, 22)},
 "s3": {"des56": ("XC3S1000", 97, 0), "rc5": ("XC3S1000", 99, 100), "fft": ("XC3S200", 91, 0), "simplefir": ("XC3S1000", 91, 0),
        "recolink": ("XC3S400", 90, 81), "crossbar": ("XC3S1000", 96, 0), "reconode": ("XC3S1000", 74, 87)},
 "v2": {"des56": ("XC2V1000", 95, 0), "rc5": ("XC2V1500", 92, 54), "fft": ("XC2V1000", 99, 0), "simplefir": ("XC2V1000", 91, 0),
        "recolink": ("XC2V1000", 92, 37), "crossbar": ("XC2V1000", 96, 0), "reconode": ("XC2V1500", 70, 43)},
 "v5": {"des56": ("XC5VLX30", 90, 0), "rc5": ("XC5VLX30", 93, 65), "fft": ("XC5VLX30", 98, 0), "simplefir": ("XC5VLX30", 83, 0),
        "recolink": ("XC5VLX30", 94, 81), "crossbar": ("XC5VLX30", 94, 0), "reconode": ("XC5VLX30", 55, 62)},
}
# Yan et al. TVLSI 2017, Table I (slice distribution %, LUT %).
YAN = {"loopback": (2.50, 0.16), "blank": (5.13, 2.19), "crc": (6.38, 4.53), "fifo": (7.00, 4.84), "des": (22.63, 12.47),
       "cordic": (27.63, 17.81), "addsub": (29.13, 14.50), "div": (34.25, 12.44), "dct": (63.13, 47.31),
       "aes": (66.75, 41.50), "aesi": (98.50, 61.56)}

os.makedirs(os.path.join(ROOT, "literature_analysis", "results"), exist_ok=True)
with open(os.path.join(ROOT, "literature_analysis", "results", "benchmark_full_frames.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["family", "design", "device", "lut_pct", "ram_pct", "file_bytes", "fdri_bytes", "frame_words",
                "frames", "zero_frame_pct", "unique_frame_pct", "zero_word_pct", "gzip_pct", "xz_pct"])
    for path in sorted(glob.glob(os.path.join(base, "**", "bitstream_benchmark", "*"), recursive=True)):
        fn = os.path.basename(path)
        fam, des = fn.lower().split("_", 1)
        des = des.rsplit(".", 1)[0]
        dev, lut, ram = KOCH[fam][des]
        if fn.endswith(".sof"):
            raw = open(path, "rb").read()
            w.writerow([fam, des, dev, lut, ram, len(raw), "", "", "", "", "", "",
                        round(100 * len(zlib.compress(raw, 9)) / len(raw), 1),
                        round(100 * len(lzma.compress(raw, preset=9)) / len(raw), 1)])
            continue
        # v2/s3/v4: the frame length is in register 11 (FLR) of these older families
        d = analyse(path, 41 if fam == "v5" else None, infer_flr=fam in ("v2", "s3", "v4"))
        w.writerow([fam, des, dev, lut, ram, d["bytes"], d["fdri_words"] * 4, d["frame_words"], d["frames"],
                    round(100 * d["zero_frames"] / d["frames"], 1), round(100 * d["unique_frac"], 1),
                    round(100 * d["zero_word_frac"], 1), round(100 * d["gzip"], 1), round(100 * d["xz"], 1)])

with open(os.path.join(ROOT, "literature_analysis", "results", "benchmark_partial_frames.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["module", "slice_distribution_pct", "lut_pct", "default_bytes", "frames", "zero_frames",
                "unique_frames", "unique_frame_pct", "xilinx_compressed_bytes", "xilinx_pct", "mfwr_commands",
                "crc_per_frame_bytes", "gzip_pct", "xz_pct"])
    found = glob.glob(os.path.join(base, "**", "Bitsreams"), recursive=True)
    if not found:
        sys.exit(f"no 'Bitsreams' folder (partial bitstreams) under {base}")
    part = found[0]
    for m, (sd, lut) in sorted(YAN.items(), key=lambda x: x[1][0]):
        d = analyse(os.path.join(part, "Default", "source_bin", m + ".bin"), 101)
        x = analyse(os.path.join(part, "Xilinx Compression", "source_bin", m + ".bin"), 101)
        c = os.path.getsize(os.path.join(part, "CRC_per_FRAME", "source_bin", m + ".bin"))
        w.writerow([m, sd, lut, d["bytes"], d["frames"], d["zero_frames"], d["unique_frames"],
                    round(100 * d["unique_frac"], 1), x["bytes"], round(100 * x["bytes"] / d["bytes"], 1), x["mfwr"], c,
                    round(100 * d["gzip"], 2), round(100 * d["xz"], 2)])
print("written literature_analysis/results/benchmark_full_frames.csv and results/benchmark_partial_frames.csv")
