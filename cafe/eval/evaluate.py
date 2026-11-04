"""S28 - evaluation of cafe on 11 designs x 3 devices.

For every (design, device):
  1. calibration: one unconstrained implementation at a relaxed clock; the
     target period is (relaxed period - WNS) x 1.10, i.e. the design meets
     timing with ~10 % margin without a floorplan (the realistic case);
  2. cafe at that period: 6 floorplans + the default baseline, plus 4
     unconstrained runs with other place directives (best-of-N baseline).
Afterwards `report` builds eval.csv and report.md with:
  default baseline, best-of-directives, cafe, analytic-only (cheapest
  floorplan, no Vivado selection), oracle (smallest feasible of all runs).

    python3 cafe/eval/evaluate.py run -j 6 [--only 'mix2@*'] [--mock]
    python3 cafe/eval/evaluate.py report
Results: cafe_runs/eval/<design>@<device>/..., cafe_runs/eval/report.md
"""
import argparse
import csv
import fnmatch
import json
import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cafe import analysis  # noqa: E402

R = ROOT / "experiments" / "rtl"
TP = R / "third_party"
REAL = [R / "real_top.v", TP / "picorv32/picorv32.v", TP / "sha256/sha256_core.v",
        TP / "sha256/sha256_k_constants.v", TP / "sha256/sha256_w_mem.v", TP / "aes/aes_core.v",
        TP / "aes/aes_encipher_block.v", TP / "aes/aes_decipher_block.v", TP / "aes/aes_key_mem.v",
        TP / "aes/aes_sbox.v", TP / "aes/aes_inv_sbox.v"]
TOP2 = [R / "top2.v", R / "lane.v"]

# name: (top, sources, generics, needs a BRAM init file)
DESIGNS = {
    "pico4":   ("real_top", REAL, {"CORE": 0, "N": 4, "P_MUL": 1, "P_DIV": 1}, False),
    "sha4":    ("real_top", REAL, {"CORE": 1, "N": 4}, False),
    "aes2":    ("real_top", REAL, {"CORE": 2, "N": 2}, False),
    "mix1":    ("real_top", REAL, {"CORE": 3, "N": 1, "P_MUL": 1}, False),
    "mix2":    ("real_top", REAL, {"CORE": 3, "N": 2, "P_MUL": 1, "P_DIV": 1}, False),
    "logic_s": ("top2", TOP2, {"LANES": 150, "HETERO": 1}, False),
    "logic_l": ("top2", TOP2, {"LANES": 450, "HETERO": 1}, False),
    "dsp":     ("top2", TOP2, {"LANES": 60, "MULT_LANES": 48}, False),
    "bram":    ("top2", TOP2, {"LANES": 60, "NBRAM": 32, "MEM_N": 8, "MEM_DEPTH": 1024, "MEM_STYLE": 0}, True),
    "lutram":  ("top2", TOP2, {"LANES": 60, "MEM_N": 24, "MEM_DEPTH": 256, "MEM_STYLE": 1, "SR_N": 96}, False),
    "io_wide": ("top2", TOP2, {"LANES": 150, "IO_W": 32}, False),
}
DEVICES = {
    "a100t": ("xc7a100tcsg324-1", 10.0),
    "a200t": ("xc7a200tfbg484-1", 10.0),
    "zu3eg": ("xczu3eg-sbva484-1-e", 5.0),
}
DIRECTIVES = ["Explore", "ExtraNetDelay_high", "AltSpreadLogic_high", "ExtraTimingOpt"]
OUT = ROOT / "cafe_runs" / "eval"


def write_mem(path, words=32 * 1024, seed=1):
    rnd = random.Random(seed)
    path.write_text("".join(f"{rnd.getrandbits(32):08x}\n" for _ in range(words)))


def cafe(args, log):
    cmd = [sys.executable, "-m", "cafe", "optimize"] + [str(x) for x in args]
    with open(log, "a") as fh:
        fh.write(" ".join(cmd) + "\n")
        fh.flush()
        rc = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT).returncode
    return rc


def run_pair(name, dev, a):
    top, srcs, gen, mem = DESIGNS[name]
    part, relaxed = DEVICES[dev]
    d = OUT / f"{name}@{dev}"
    d.mkdir(parents=True, exist_ok=True)
    srcs = [str(s) for s in srcs]
    if mem:
        mf = d / "bram_init.mem"
        if not mf.exists():
            write_mem(mf)
        srcs.append(str(mf))
    common = ["--rtl", *srcs, "--top", top, "--part", part, "--generic", *[f"{k}={v}" for k, v in gen.items()],
              "--io", "near", "-j", a.jobs]
    if a.vivado:
        common += ["--vivado", a.vivado]
    if a.mock:
        common = ["--mock", "-j", a.jobs, "--seed", abs(hash((name, dev))) % 1000]
    log = d / "eval.log"
    # 1. calibration
    cal = d / "calib"
    if not (cal / "summary.json").exists():
        print(f"[eval] {name}@{dev}: calibration at {relaxed} ns", flush=True)
        cafe(common + ["--clock", f"clk={relaxed}", "-k", 0, "-o", cal], log)
    s = json.loads((cal / "summary.json").read_text()) if (cal / "summary.json").exists() else {}
    wns = s.get("baseline_wns")
    if wns is None:
        print(f"[eval] {name}@{dev}: calibration FAILED, see {log}", flush=True)
        return
    period = round(max(1.0, (relaxed - wns) * 1.10), 2)
    (d / "period.txt").write_text(f"{period}\n")
    # 2. cafe + directive baselines (--redo: re-run the selection; finished jobs are reused)
    if a.redo and (d / "cafe" / "summary.json").exists():
        (d / "cafe" / "summary.json").unlink()
    if not (d / "cafe" / "summary.json").exists():
        print(f"[eval] {name}@{dev}: cafe at {period} ns (calibration WNS {wns} at {relaxed} ns)", flush=True)
        cafe(common + ["--clock", f"clk={period}", "-k", a.k, "--baseline-directives", *DIRECTIVES,
                       "--uncompressed", "-o", d / "cafe"], log)
    s2 = d / "cafe" / "summary.json"
    print(f"[eval] {name}@{dev}: {'done' if s2.exists() else 'FAILED'}", flush=True)


def f(x):
    return analysis.fnum(x)


def collect():
    recs = []
    for d in sorted(OUT.glob("*@*")):
        res = d / "cafe" / "results.csv"
        if not res.exists():
            continue
        name, dev = d.name.split("@")
        rows = list(csv.DictReader(open(res)))
        for r in rows:
            r["done"] = r.get("done") == "True"
        own = [r for r in rows if not r["cid"].startswith("free_")]
        best, floor = analysis.select(own, 0.0)
        feas = lambda r: analysis.ok(r) and f(r.get("wns")) is not None and f(r["wns"]) >= floor
        base = next((r for r in rows if r["cid"] == "free"), None)
        dirs = [r for r in rows if r["cid"].startswith("free") and feas(r)]
        bdir = min(dirs, key=lambda r: f(r["bytes_compressed"])) if dirs else None
        cands = [r for r in rows if not r["cid"].startswith("free")]
        cheap = min(cands, key=lambda r: (f(r.get("est_cost")) or 1e9, r["cid"])) if cands else None
        allf = [r for r in rows if feas(r)]
        orc = min(allf, key=lambda r: f(r["bytes_compressed"])) if allf else None
        b0 = f(base["bytes_compressed"]) if base and analysis.ok(base) else None
        pct = lambda r: round(100 * (1 - f(r["bytes_compressed"]) / b0), 2) if (r and b0) else None
        fit_ = analysis.fit(rows)
        rec = {"design": name, "device": dev, "period_ns": (d / "period.txt").read_text().strip() if (d / "period.txt").exists() else "",
               "lut_util": "", "baseline_bytes": b0, "baseline_wns": f(base.get("wns")) if base else None,
               "baseline_all_colcr": base.get("all_colcr") if base else None,
               "uncompressed_bytes": base.get("bytes_uncompressed") if base else None,
               "bestdir_cid": bdir["cid"] if bdir else None, "bestdir_saving_pct": pct(bdir),
               "cafe_cid": best["cid"] if best else None, "cafe_saving_pct": pct(best),
               "cafe_wns": f(best.get("wns")) if best else None,
               "cafe_power_w": f(best.get("power_w")) if best else None, "baseline_power_w": f(base.get("power_w")) if base else None,
               "analytic_cid": cheap["cid"] if cheap else None,
               "analytic_saving_pct": pct(cheap) if cheap and feas(cheap) else None,
               "analytic_feasible": bool(cheap and feas(cheap)),
               "oracle_cid": orc["cid"] if orc else None, "oracle_saving_pct": pct(orc),
               "n_feasible_floorplans": sum(1 for r in cands if feas(r)), "n_floorplans": len(cands),
               "fit_r": round(fit_["r"], 3) if fit_ else None,
               "dir_spread_pct": None}
        fr = [f(r["bytes_compressed"]) for r in rows if r["cid"].startswith("free") and analysis.ok(r)]
        if len(fr) > 1:
            rec["dir_spread_pct"] = round(100 * (max(fr) - min(fr)) / min(fr), 1)
        # uncompressed share
        if rec["uncompressed_bytes"] and best:
            rec["cafe_vs_uncompressed_pct"] = round(100 * f(best["bytes_compressed"]) / f(rec["uncompressed_bytes"]), 1)
        recs.append(rec)
    return recs


def mean(v):
    v = [x for x in v if x is not None]
    return (sum(v) / len(v), len(v)) if v else (None, 0)


def report():
    recs = collect()
    if not recs:
        print("no results yet")
        return
    analysis.write_csv(OUT / "eval.csv", recs)
    L = ["# S28: ارزیابی cafe", "",
         f"{len(recs)} جفت (طراحی، دیوایس). دوره‌ی کلاک هر جفت طوری تنظیم شده که baseline بدون floorplan با حدود ۱۰٪ حاشیه timing را برآورده کند.",
         "صرفه‌جویی‌ها نسبت به baseline پیش‌فرض (بدون floorplan، directive پیش‌فرض) و فقط برای اجراهایی است که timing را بدتر نکرده‌اند.", "",
         "| روش | میانگین صرفه‌جویی (٪) | کمینه | بیشینه | n |", "|---|---|---|---|---|"]
    for k, lab in (("bestdir_saving_pct", "بهترین از ۵ directive (بدون floorplan)"),
                   ("analytic_saving_pct", "فقط مدل تحلیلی (ارزان‌ترین floorplan، بدون انتخاب)"),
                   ("cafe_saving_pct", "**cafe**"), ("oracle_saving_pct", "oracle (کوچک‌ترین مجاز از همه‌ی اجراها)")):
        v = [r[k] for r in recs if r.get(k) is not None]
        m, n = mean(v)
        L.append(f"| {lab} | {m:.1f} | {min(v):.1f} | {max(v):.1f} | {n} |" if v else f"| {lab} | - | - | - | 0 |")
    an = [r for r in recs if r["analytic_cid"]]
    L += ["", f"floorplan ارزان‌ترین (بدون Vivado) در {sum(r['analytic_feasible'] for r in an)} از {len(an)} جفت timing را حفظ کرد.", "",
          "| طراحی | دیوایس | دوره (ns) | baseline (B) | WNS | بهترین directive (٪) | cafe (٪) | WNS cafe | oracle (٪) | r مدل | پراکندگی directiveها (٪) | floorplan مجاز/کل |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        g = lambda k: "" if r.get(k) is None else r[k]
        L.append(f"| {r['design']} | {r['device']} | {r['period_ns']} | {int(r['baseline_bytes']) if r['baseline_bytes'] else ''} | {g('baseline_wns')} | "
                 f"{g('bestdir_saving_pct')} | **{g('cafe_saving_pct')}** | {g('cafe_wns')} | {g('oracle_saving_pct')} | {g('fit_r')} | {g('dir_spread_pct')} | {r['n_feasible_floorplans']}/{r['n_floorplans']} |")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    print((OUT / "report.md").read_text())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("-j", "--jobs", type=int, default=6)
    r.add_argument("-k", type=int, default=6)
    r.add_argument("--only", nargs="+", default=["*"], help="fnmatch on design@device")
    r.add_argument("--vivado")
    r.add_argument("--mock", action="store_true")
    r.add_argument("--redo", action="store_true", help="re-run cafe for the selected pairs (finished jobs are reused)")
    sub.add_parser("report")
    sub.add_parser("list")
    a = p.parse_args()
    pairs = [(n, d) for d in DEVICES for n in DESIGNS]
    if a.cmd == "list":
        for n, d in pairs:
            print(f"{n}@{d}")
        return
    if a.cmd == "report":
        return report()
    global OUT
    if a.mock:
        OUT = OUT.parent / "eval_mock"
    for n, d in pairs:
        if any(fnmatch.fnmatch(f"{n}@{d}", pat) for pat in a.only):
            run_pair(n, d, a)
    report()


if __name__ == "__main__":
    main()
