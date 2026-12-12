"""S09 (optional, needs a board) - measured JTAG programming time vs bitstream size."""
import json, os, time
import lib
from studylib import build_point, header, failures, verdict, lanes_for, resources

META = {
    "id": "S09",
    "title": "Real measurement of the programming time on a board (optional)",
    "flow": "build",
    "manual": "needs a board: python3 experiments/run.py hw --part <your part>",
    "keep_bit": True,
    "question": "On real hardware, what is the programming time (JTAG) for two different designs, without and with compression?",
    "hypotheses": [
        "H1: Without compression, the programming time of two different designs (empty and 60% LUT) is equal (difference smaller than the measurement noise).",
        "H2: With compression, the empty design programs faster than the full design.",
        "H3: Time ≈ constant + size ÷ JTAG bandwidth.",
    ],
    "independent": "Design (empty / 60% LUT) × compression; each bitstream is repeated several times.",
    "controls": "Board, JTAG cable and its frequency, Vivado hw_server. The designs have **no I/O ports** (clock from STARTUPE2.CFGMCLK), so they drive no pin of the board.",
    "measured": "`program_hw_devices` time (ms), DONE status, JTAG frequency, bitstream size.",
}


def points(ctx, part=None):
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    rtl = [os.path.join(lib.RTL, "lane.v"), os.path.join(lib.RTL, "hw_top.v")]
    out = []
    for pid, gen in (("hw_empty", {"LANES": 0}), ("hw_full60", {"LANES": lanes_for(0.6, luts), "HETERO": 1})):
        out.append(build_point(pid, part, gen, labels={"design": pid}, top="hw_top", rtl=rtl, device=""))
    return out


def run_hw(args, ctx, vivado, runner, study):
    if not vivado:
        raise SystemExit("vivado not found")
    if not args.part.lower().startswith("xc7"):
        raise SystemExit("S09 uses STARTUPE2 and supports 7-series parts only")
    pts = points(ctx, args.part)
    rows = []
    for pt in pts:
        rows += runner.run_point(study, pt, args, vivado)
    bits = []
    for pt in pts:
        rd = os.path.join(lib.WORK, "S09", pt["id"])
        for v in ("u", "c"):
            b = os.path.join(rd, "v_%s.bit" % v)
            if os.path.isfile(b):
                bits.append(["%s_%s" % (pt["id"], v), b])
    if len(bits) < 4:
        raise SystemExit("bitstreams missing, see work/S09/*/vivado.log")
    print("\nAbout to program the FPGA on your board over JTAG (volatile; power-cycle restores the flash design).")
    print("The designs have NO I/O ports. Bitstreams:", ", ".join(b[0] for b in bits))
    if not getattr(args, "yes", False) and input("Continue? [y/N] ").strip().lower() != "y":
        raise SystemExit("aborted")
    prd = os.path.join(lib.WORK, "S09", "program")
    os.makedirs(prd, exist_ok=True)
    for f in ("DONE", "FAILED", "program_times.csv"):
        if os.path.exists(os.path.join(prd, f)):
            os.remove(os.path.join(prd, f))
    dev = ctx.info(args.part).get("device", args.part[:7])
    lib.write_point_tcl(os.path.join(prd, "point.tcl"),
                        {"bits": bits, "repeats": args.repeats, "device_filter": dev + "*", "hw_server": args.hw_server})
    lib.run_vivado(vivado, os.path.join(lib.HERE, "hw_program.tcl"), "point.tcl", prd, 3600)
    sizes = {r["point"] + "_" + r["variant"]: r for r in rows if r.get("status") == "OK"}
    res = []
    for r in lib.read_csv(os.path.join(prd, "program_times.csv")):
        s = sizes.get(r["label"], {})
        res.append({"study": "S09", "point": r["label"], "variant": r["label"][-1], "status": "OK",
                    "part": args.part, "repeat": r["repeat"], "program_ms": r["ms"], "done": r["done"],
                    "jtag_hz": r["jtag_hz"], "bin_bytes": s.get("bin_bytes", ""), "lut_pct": s.get("lut_pct", ""),
                    "vivado_version": s.get("vivado_version", "")})
    if os.path.isfile(os.path.join(prd, "FAILED")):
        res.append({"study": "S09", "point": "program", "status": "FAILED",
                    "error": open(os.path.join(prd, "FAILED")).read()[:300]})
    rd = os.path.join(study.DIR, "results")
    os.makedirs(rd, exist_ok=True)
    lib.write_csv(os.path.join(rd, "results.csv"), res)
    env = lib.environment(); env["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    json.dump(env, open(os.path.join(rd, "environment.json"), "w"), indent=1)
    open(os.path.join(rd, "report.md"), "w").write(report(res, env))
    print("[report] experiments/S09_hardware_programming_time/results/report.md")


def report(rows, env):
    L = header(META, env, rows)
    ok = [r for r in rows if r.get("status") == "OK" and r.get("program_ms")]
    agg = {}
    for r in ok:
        agg.setdefault(r["point"], {"b": lib.to_int(r.get("bin_bytes")), "t": [], "hz": r.get("jtag_hz")})["t"].append(lib.to_float(r["program_ms"]))
    tab = [[k, lib.fnum(v["b"]), len(v["t"]), lib.fnum(lib.mean(v["t"]), 1), lib.fnum(lib.stdev(v["t"]), 1), v["hz"]]
           for k, v in sorted(agg.items())]
    L += ["## 3. Results", "", lib.md_table(["Bitstream", "Size (B)", "Repeats", "Mean (ms)", "Std. dev. (ms)", "JTAG Hz"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    g = lambda k: agg.get(k)
    eu, fu, ec, fc = g("hw_empty_u"), g("hw_full60_u"), g("hw_empty_c"), g("hw_full60_c")
    if eu and fu:
        noise = max(lib.stdev(eu["t"]), lib.stdev(fu["t"]), 1.0)
        d = abs(lib.mean(eu["t"]) - lib.mean(fu["t"]))
        L.append("- **H1**: %s (difference %.1f ms, noise ~%.1f ms)" % (verdict(d <= 3 * noise), d, noise))
    if ec and fc:
        L.append("- **H2**: %s (empty %.1f ms, full %.1f ms)" % (verdict(lib.mean(ec["t"]) < lib.mean(fc["t"])),
                                                        lib.mean(ec["t"]), lib.mean(fc["t"])))
    pts = [(v["b"], lib.mean(v["t"])) for v in agg.values() if v["b"]]
    fit = lib.linfit([p[0] for p in pts], [p[1] for p in pts]) if len(pts) >= 3 else None
    if fit:
        a, b, r2 = fit
        L.append("- **H3**: fit `t = %.1f ms + bytes × %.3g ms/B` → effective bandwidth %s MB/s, R² = %.3f" % (
            a, b, lib.fnum(1 / b / 1000 if b > 0 else None, 2), r2))
    L.append("")
    return "\n".join(L + failures(rows))
