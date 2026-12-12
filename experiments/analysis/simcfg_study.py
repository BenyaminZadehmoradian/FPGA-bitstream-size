"""S37 - configuration time and acceptance in simulation (no board): SIM_CONFIGE2 in xsim.

For every S30 point selected (default designs D0_empty and D7_mixed of each die):
  u      Vivado, uncompressed          (v_u.bin)
  c      Vivado, compressed (MFW)      (v_c.bin)
  keep   re-packed, every frame written (tools/cfgmem7.py repack --keep-zero)
  skip   re-packed, zero frames skipped (tools/cfgmem7.py repack)
  bad    v_c.bin with one bit flipped in the middle of the FDRI data (negative control:
         the model must reject it through CRC, otherwise "DONE" means nothing)
are fed to AMD's SIM_CONFIGE2 model over slave SelectMAP x32 (tools/simcfg.py), and
the simulator reports the CCLK cycle of DONE. All numbers are simulator counts and
file sizes; no power or energy is computed here (the model has no power model).

python3 -I experiments/analysis/simcfg_study.py work/S30 work/S37 results/S37_config_sim [--designs D0_empty,D7_mixed] [--mhz 100]
"""
import csv
import struct
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import cfgmem7 as cm  # noqa: E402
import simcfg  # noqa: E402


def flip_one_bit(src, dst):
    head, w, tail = cm.split_file(src)
    fd = [(k, c) for k, op, reg, c in cm.iter_packets(w) if reg == cm.REG_FDRI and op == 2 and c > 1000]
    k, c = max(fd, key=lambda t: t[1])
    j = k + 1 + c // 2
    w[j] ^= 1 << 7
    open(dst, "wb").write(head + struct.pack(">%dI" % len(w), *w) + tail)
    return j


def main(argv):
    s30, work, out = Path(argv[0]), Path(argv[1]), Path(argv[2])
    designs, mhz = ["D0_empty", "D7_mixed"], "100"
    it = iter(argv[3:])
    for a in it:
        if a == "--designs":
            designs = next(it).split(",")
        elif a == "--mhz":
            mhz = next(it)
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    files, meta = [], {}
    for p in sorted(s30.iterdir()):
        if not p.is_dir() or p.name.split("__")[-1] not in designs:
            continue
        u, c, dbg = p / "v_u.bin", p / "v_c.bin", p / "v_dbg.bin"
        if not (u.exists() and c.exists() and dbg.exists()):
            print("skip (missing files):", p)
            continue
        M = cm.Mem(cm.order_from_debug(str(dbg)))
        wd = work / p.name
        wd.mkdir(parents=True, exist_ok=True)
        keep, skip, bad = wd / "keep.bin", wd / "skip.bin", wd / "bad.bin"
        cm.repack(str(c), M, False, str(keep))
        cm.repack(str(c), M, True, str(skip))
        flip_one_bit(str(c), str(bad))
        for kind, f in (("u", u), ("c", c), ("keep", keep), ("skip", skip), ("bad", bad)):
            files.append(str(f))
            meta[str(f)] = (p.name, kind)
    if not files:
        print("no S30 points found under", s30)
        return 2
    rc = simcfg.main([str(work / "sim")] + files + ["--mhz", mhz, "--order", "auto"])
    rows = list(csv.DictReader(open(work / "sim" / "simcfg.csv")))
    for r in rows:
        r["point"], r["kind"] = meta[r["file"]]
        r["file"] = os.path.relpath(r["file"], ROOT)
    fields = ["point", "kind"] + simcfg.FIELDS
    with open(out / "simcfg.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fields)
        wr.writeheader()
        wr.writerows(rows)
    report(rows, out, mhz)
    return rc


def report(rows, out, mhz):
    final = {}
    for r in rows:                      # last try per file (auto order) is the one kept
        final[(r["point"], r["kind"])] = r
    L = ["# S37 — زمان و پذیرش کانفیگ در شبیه‌سازی (SIM_CONFIGE2، بدون برد)", "",
         "> تولیدشده با `experiments/analysis/simcfg_study.py`. مدل AMD `SIM_CONFIGE2` در xsim، "
         "slave SelectMAP x32، یک word در هر CCLK، CCLK = %s MHz. همه‌ی اعداد شمارش سیکل شبیه‌ساز و اندازه‌ی فایل‌اند؛ "
         "این مدل توان ندارد و داده‌ی frameها را ذخیره نمی‌کند." % mhz, "",
         "| نقطه | فایل | بایت | word | ترتیب بیت | وضعیت | سیکل تا DONE | سیکل بعد از آخرین word | زمان (ms) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for (p, k), r in sorted(final.items()):
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            p, k, r["bytes"], r["words"], r["order"], r["status"], r["cycles_to_done"],
            r["cycles_after_data"], r["time_ms_at_mhz"]))
    ok = [r for r in final.values() if r["kind"] != "bad"]
    bad = [r for r in final.values() if r["kind"] == "bad"]
    L += ["", "## بررسی‌ها", ""]
    L.append("- فایل‌های سالم با DONE: %d از %d" % (sum(r["status"] == "DONE" for r in ok), len(ok)))
    L.append("- کنترل منفی (یک بیت عوض‌شده) رد شد (DONE نیامد): %d از %d" % (
        sum(r["status"] != "DONE" for r in bad), len(bad)))
    lin = [int(r["cycles_to_done"]) - int(r["words"]) for r in ok if r["status"] == "DONE"]
    if lin:
        L.append("- `سیکل تا DONE − تعداد word`: کمینه %d، بیشینه %d (اگر ثابت باشد، زمان کانفیگ دقیقاً خطی در اندازه است)."
                 % (min(lin), max(lin)))
    open(out / "report.md", "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
