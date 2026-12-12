"""S29 (offline, no Vivado): ideas 9 and 10 on real Vivado bitstreams.

For every compressed bitstream (v_c.bin / *c.bin) of the xc7a35t die found under
<work>, this script measures exactly:
  1. replay of Vivado's file in the configuration-memory model (tools/cfgmem7.py);
     when the uncompressed twin (v_u.bin) exists, replay(u) must equal replay(c);
  2. Vivado's own CRC values must equal the model's CRC (checks the parser);
  3. re-packed file, two modes:
       keep_zero  - every frame is still written (same memory, no assumption)
       skip_zero  - all-zero frames are not written (relies on the cleared
                    configuration memory after power-up / PROG_B, UG470)
     each re-packed file is replayed again and must give the same memory as
     Vivado's file, with all CRC checks passing.
Sizes are byte counts of the files; nothing is estimated.

python3 -I experiments/analysis/repack_study.py <work> <debug.bin> <out_dir>
python3 -I experiments/analysis/repack_study.py --dies work/S30 <out_dir>     (one frame order per die)
"""
import csv
import os
import statistics as S
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import cfgmem7 as cm  # noqa: E402


def files(work):
    for root, _, fs in os.walk(work):
        for f in sorted(fs):
            if f == "v_c.bin" or (f.endswith("c.bin") and f.startswith("v_")):
                yield os.path.join(root, f)


def main(work, debug, out):
    os.makedirs(out, exist_ok=True)
    rows = measure(work, debug, list(files(work)), out)
    write(rows, out)


def main_dies(work, out):
    """S30 layout: <work>/<device>__<design>/v_{u,c,dbg}.bin; one frame order per device"""
    os.makedirs(out, exist_ok=True)
    by = {}
    for d in sorted(os.listdir(work)):
        if "__" in d and os.path.exists(os.path.join(work, d, "v_c.bin")):
            by.setdefault(d.split("__")[0], []).append(os.path.join(work, d))
    rows = []
    for dev, dirs in by.items():
        dbg = next((os.path.join(x, "v_dbg.bin") for x in dirs if os.path.exists(os.path.join(x, "v_dbg.bin"))), None)
        if not dbg:
            print("no debug bitstream for", dev)
            continue
        for r in measure(work, dbg, [os.path.join(x, "v_c.bin") for x in dirs], out):
            r["device"] = dev
            rows.append(r)
    write(rows, out)


def measure(work, debug, paths, out):
    M = cm.Mem(cm.order_from_debug(debug))
    rows = []
    for p in paths:
        rel = os.path.relpath(p, work)
        mem, st = M.replay(p)
        if st["unknown_far"]:
            print("skip (other die):", rel)
            continue
        r = dict(file=rel, vivado_c_bytes=os.path.getsize(p))
        crc = cm.check_crc(p)
        r["vivado_crc_ok"] = int(bool(crc) and all(a == b for a, b in crc))
        u = p[:-5] + "u.bin" if p.endswith("c.bin") else None
        if u and not os.path.exists(u):
            u = p[:-5] + ".bin"          # S21 naming: v_ap097c.bin / v_ap097.bin
        if u and os.path.exists(u):
            U, _ = M.replay(u)
            r["u_bytes"] = os.path.getsize(u)
            r["replay_u_eq_c"] = int(not cm.compare(U, mem, M.order))
        else:
            r["u_bytes"] = ""
            r["replay_u_eq_c"] = ""
        z = (0,) * cm.FW
        r["frames_nonzero"] = sum(1 for a in M.order if mem.get(a, z) != z)
        for mode, skip in (("keep_zero", False), ("skip_zero", True)):
            tmp = os.path.join(out, "_tmp.bin")
            data, _, est = cm.repack(p, M, skip, tmp)
            B, _ = M.replay(tmp)
            c2 = cm.check_crc(tmp)
            r[mode + "_bytes"] = len(data)
            r[mode + "_vs_vivado"] = round(len(data) / r["vivado_c_bytes"] - 1, 6)
            r[mode + "_replay_eq"] = int(not cm.compare(mem, B, M.order))
            r[mode + "_crc_ok"] = int(all(a == b for a, b in c2))
            os.remove(tmp)
        rows.append(r)
        print(rel, r["vivado_c_bytes"], r["keep_zero_bytes"], r["skip_zero_bytes"],
              r["replay_u_eq_c"], r["keep_zero_replay_eq"], r["skip_zero_replay_eq"], flush=True)
    return rows


def write(rows, out):
    keys = list(rows[0].keys())
    with open(os.path.join(out, "repack.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    report(rows, out)


def q(v, p):
    v = sorted(v)
    k = (len(v) - 1) * p
    i = int(k)
    return v[i] if i + 1 >= len(v) else v[i] + (v[i + 1] - v[i]) * (k - i)


def report(rows, out):
    n = len(rows)
    L = ["# S29 — ideas 9 and 10: re-packing Vivado's compressed bitstreams (no Vivado, no board)", "",
         "> `python3 -I experiments/analysis/repack_study.py <work> <debug.bin> <out>`; "
         "frame-address order of each die from a Vivado debug bitstream of that die. "
         "All numbers are file byte counts and exact replay comparisons.", "",
         "## 1. Idea 10 — the configuration-memory model", "",
         "| check | passed / files |", "|---|---|"]
    uc = [r for r in rows if r["replay_u_eq_c"] != ""]
    L.append("| Vivado CRC values reproduced by the model | %d / %d |" % (sum(r["vivado_crc_ok"] for r in rows), n))
    L.append("| replay(uncompressed) == replay(Vivado compressed) | %d / %d |" % (sum(r["replay_u_eq_c"] for r in uc), len(uc)))
    for m in ("keep_zero", "skip_zero"):
        L.append("| %s: replay(re-packed) == replay(Vivado) | %d / %d |" % (m, sum(r[m + "_replay_eq"] for r in rows), n))
        L.append("| %s: CRC of re-packed file correct | %d / %d |" % (m, sum(r[m + "_crc_ok"] for r in rows), n))
    L += ["", "## 2. Idea 9 — size of the re-packed file relative to Vivado's compressed file", "",
          "| mode | n | min | median | mean | max | files smaller than Vivado |", "|---|---|---|---|---|---|---|"]
    for m in ("keep_zero", "skip_zero"):
        v = [100 * r[m + "_vs_vivado"] for r in rows]
        L.append("| %s | %d | %+.1f%% | %+.1f%% | %+.1f%% | %+.1f%% | %d / %d |" % (
            m, n, min(v), q(v, .5), S.mean(v), max(v), sum(x < 0 for x in v), n))
    L += ["", "## 3. By study / die", "", "| group | n | median keep_zero | median skip_zero |", "|---|---|---|---|"]
    by = {}
    for r in rows:
        by.setdefault(r.get("device") or r["file"].split(os.sep)[0], []).append(r)
    for s, rs in sorted(by.items()):
        L.append("| %s | %d | %+.1f%% | %+.1f%% |" % (s, len(rs), 100 * q([r["keep_zero_vs_vivado"] for r in rs], .5),
                                                     100 * q([r["skip_zero_vs_vivado"] for r in rs], .5)))
    L += ["", "## Limits", "",
          "- keep_zero writes every frame, so it makes no assumption about the device state.",
          "- skip_zero relies on configuration memory being cleared before configuration "
          "(power-up or PROG_B, UG470). It is not valid for a bitstream loaded on top of "
          "another design without a full reset, and it was not tried on a board.",
          "- The model reproduces what Vivado's own files write; acceptance of a re-packed file by a "
          "real device is not measured here (no board in this project).",
          "- Frame order is die-specific; a file whose FAR values are not in the die's order is skipped.", ""]
    open(os.path.join(out, "report.md"), "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "--report":          # rebuild report.md from repack.csv
        rs = list(csv.DictReader(open(os.path.join(sys.argv[2], "repack.csv"))))
        for r in rs:
            for k, v in r.items():
                if k.endswith(("_ok", "_eq", "_eq_c")) and v != "":
                    r[k] = int(v)
                elif k.endswith("_vs_vivado"):
                    r[k] = float(v)
        report(rs, sys.argv[2])
    elif sys.argv[1] == "--dies":
        main_dies(*sys.argv[2:4])
    else:
        main(*sys.argv[1:4])
