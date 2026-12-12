#!/usr/bin/env python3
"""netlist_cosim - does a floorplan change the function? Co-simulate two
functional netlists (Vivado `write_verilog -mode funcsim`) with the same random
stimulus and compare every output on every clock cycle.

cafe hashes the netlists after opt_design and after routing (cafe/flow.py
netlist_digest). Identical hashes already prove the same function. When the
post-route netlists differ - place_design and route_design may replicate or
re-map cells - this tool checks the function by simulation:

    python3 tools/netlist_cosim.py A.v B.v --clock clk=10 -n 20000 -o work/cosim
    python3 tools/netlist_cosim.py --cafe-out cafe_runs/v3/pico4@a100t/cafe -n 20000
        (baseline jobs/free vs the chosen floorplan; needs cafe --keep-netlists)

The second netlist's modules are renamed (prefix) so both can be elaborated in
one simulation. Inputs get new random values at every falling clock edge;
outputs are compared with !== just before that (X must match X). Comparison
starts after the global set/reset of glbl.v (200 ns). The simulator is xsim
(Vivado, unisims_ver) by default, or Icarus Verilog (--sim iverilog) for
netlists without Xilinx primitives (tests).

Simulation shows equality on the simulated stimulus, not for every input
sequence: it is evidence, not a proof. Equal netlist hashes are a proof.
"""
import argparse
import csv
import json
import os
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

MOD_RE = re.compile(r"^\s*module\s+(\\\S+|[A-Za-z_][\w$]*)", re.M)


def modules(text):
    return [m.group(1) for m in MOD_RE.finditer(text)]


def top_module(text):
    """The module that no other module of the file instantiates."""
    mods = modules(text)
    inst = set()
    for m in mods:
        for line in text.splitlines():
            t = line.strip()
            if t.split(" ", 1)[0] == m and not t.startswith("module"):
                inst.add(m)
    tops = [m for m in mods if m not in inst]
    if len(tops) != 1:
        raise SystemExit(f"netlist_cosim: cannot tell the top module ({', '.join(tops) or 'none'}); use --top")
    return tops[0]


def rename(text, prefix):
    """Prefix every module defined in the file: its definition and every line
    that instantiates it (a statement that starts with the module name)."""
    mods = set(modules(text))

    def pre(name):
        return "\\" + prefix + name[1:] if name.startswith("\\") else prefix + name
    out = []
    for line in text.splitlines(keepends=True):
        m = re.match(r"(\s*module\s+)(\\\S+|[A-Za-z_][\w$]*)(.*)", line, re.S)
        if m and m.group(2) in mods:
            line = m.group(1) + pre(m.group(2)) + m.group(3)
        else:
            s = line.lstrip()
            head = s.split(None, 1)[0] if s.strip() else ""
            if head in mods:
                line = line[:len(line) - len(s)] + pre(head) + s[len(head):]
        out.append(line)
    return "".join(out)


DECL_RE = re.compile(r"^\s*(input|output|inout)\s+(?:wire\s+|reg\s+)?(\[\s*(-?\d+)\s*:\s*(-?\d+)\s*\])?\s*(.+?);", re.M)


def ports(text, top):
    """[(direction, name, msb, lsb)] of the top module, from its declarations."""
    m = re.search(r"^\s*module\s+" + re.escape(top) + r"\b(.*?)^\s*endmodule", text, re.M | re.S)
    if not m:
        raise SystemExit(f"netlist_cosim: module {top} not found")
    body = m.group(1)
    out = []
    for d in DECL_RE.finditer(body):
        msb, lsb = (int(d.group(3)), int(d.group(4))) if d.group(2) else (0, 0)
        for n in d.group(5).split(","):
            n = n.strip()
            if n:
                out.append((d.group(1), n, msb, lsb, bool(d.group(2))))
    return out


def ident(n):
    return n if not n.startswith("\\") else n + " "


def sig(prefix, n):
    """a legal identifier for a testbench signal derived from port n"""
    return prefix + re.sub(r"\W", "_", n.lstrip("\\"))


def testbench(top_a, top_b, plist, clocks, ncycles, seed, gsr_ps=200_000):
    period = {c: p for c, p in clocks}
    ins = [p for p in plist if p[0] == "input"]
    outs = [p for p in plist if p[0] == "output"]
    if any(p[0] == "inout" for p in plist):
        raise SystemExit("netlist_cosim: inout ports are not supported")
    missing = [c for c in period if c not in {p[1] for p in ins}]
    if missing:
        raise SystemExit(f"netlist_cosim: clock port(s) {missing} are not inputs of {top_a}")
    w = lambda p: abs(p[2] - p[3]) + 1
    rng = lambda p: f"[{p[2]}:{p[3]}] " if p[4] else ""
    L = ["`timescale 1ps/1ps", "module cosim_tb;"]
    for p in ins:
        L.append(f"  reg {rng(p)}{sig('i_', p[1])} = 0;")
    for p in outs:
        L.append(f"  wire {rng(p)}{sig('a_', p[1])}, {sig('b_', p[1])};")
    conn = lambda side: ", ".join([f".{ident(p[1])}({sig('i_', p[1])})" for p in ins] +
                                  [f".{ident(p[1])}({sig(side, p[1])})" for p in outs])
    L.append(f"  {top_a} dut_a ({conn('a_')});")
    L.append(f"  {top_b} dut_b ({conn('b_')});")
    main = clocks[0][0]
    for c, per in clocks:
        half = int(round(per * 1000 / 2))
        L.append(f"  always #{half} {sig('i_', c)} = ~{sig('i_', c)};")
    L.append("  integer seed = %d, cyc = 0, mism = 0, first = -1, outbits = %d;" % (seed, sum(w(p) for p in outs)))
    L.append(f"  wire [{max(1, sum(w(p) for p in outs)) - 1}:0] va = {{{', '.join(sig('a_', p[1]) for p in outs) or "1'b0"}}};")
    L.append(f"  wire [{max(1, sum(w(p) for p in outs)) - 1}:0] vb = {{{', '.join(sig('b_', p[1]) for p in outs) or "1'b0"}}};")
    L.append("  initial begin")
    L.append(f"    #{gsr_ps};")
    L.append(f"    repeat ({ncycles}) begin")
    L.append(f"      @(negedge {sig('i_', main)});")
    L.append("      cyc = cyc + 1;")
    L.append("      if (va !== vb) begin mism = mism + 1; if (first < 0) first = cyc; end")
    for p in ins:
        if p[1] in period:
            continue
        n = w(p)
        words = ", ".join("$random(seed)" for _ in range((n + 31) // 32))
        L.append(f"      {sig('i_', p[1])} = {{{words}}};")
    L.append("    end")
    L.append('    $display("COSIM cycles=%0d mismatches=%0d first=%0d outbits=%0d", cyc, mism, first, outbits);')
    L.append("    $finish;")
    L.append("  end")
    L.append("endmodule")
    return "\n".join(L) + "\n"


def run(cmd, cwd, log):
    with open(cwd / log, "a") as fh:
        fh.write("$ " + " ".join(map(str, cmd)) + "\n")
        fh.flush()
        r = subprocess.run([str(c) for c in cmd], cwd=cwd, stdout=fh, stderr=subprocess.STDOUT)
    return r.returncode


def simulate(files, sim, work, lib_files=()):
    work.mkdir(parents=True, exist_ok=True)
    (work / "sim.log").write_text("")
    if sim == "iverilog":
        if run(["iverilog", "-g2005", "-o", "cosim.vvp", *files, *lib_files], work, "sim.log"):
            return None
        run(["vvp", "-n", "cosim.vvp"], work, "sim.log")
    else:
        xv = os.environ.get("XILINX_VIVADO")
        glbl = Path(xv) / "data" / "verilog" / "src" / "glbl.v" if xv else None
        if not (glbl and glbl.exists()) or not shutil.which("xvlog"):
            raise SystemExit("netlist_cosim: xsim not found - source Vivado's settings64.sh (or use --sim iverilog)")
        if run(["xvlog", *files, glbl, *lib_files], work, "sim.log") or \
                run(["xelab", "-L", "unisims_ver", "-L", "secureip", "cosim_tb", "glbl", "-s", "cosim", "-timescale", "1ps/1ps"],
                    work, "sim.log"):
            return None
        run(["xsim", "cosim", "-R"], work, "sim.log")
    m = re.search(r"COSIM cycles=(\d+) mismatches=(\d+) first=(-?\d+) outbits=(\d+)", (work / "sim.log").read_text(errors="replace"))
    if not m:
        return None
    return dict(zip(("cycles", "mismatches", "first_mismatch_cycle", "output_bits"), map(int, m.groups())))


def cosim(a_path, b_path, clocks, ncycles, work, sim="xsim", seed=1, top=None, lib_files=()):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    ta, tb_ = Path(a_path).read_text(errors="replace"), Path(b_path).read_text(errors="replace")
    top = top or top_module(ta)
    pa, pb = ports(ta, top), ports(tb_, top)
    if sorted(pa) != sorted(pb):
        return {"ok": False, "reason": "the two netlists have different ports"}
    if not clocks:
        guess = [p[1] for p in pa if p[0] == "input" and re.search(r"clk|clock", p[1], re.I)]
        if not guess:
            raise SystemExit("netlist_cosim: no clock given and none found by name; use --clock PORT=NS")
        clocks = [(guess[0], 10.0)]
    (work / "a.v").write_text(rename(ta, "cosimA_"))
    (work / "b.v").write_text(rename(tb_, "cosimB_"))
    (work / "tb.v").write_text(testbench("cosimA_" + top, "cosimB_" + top, pa, clocks, ncycles, seed))
    r = simulate(["a.v", "b.v", "tb.v"], sim, work, lib_files)
    if r is None:
        return {"ok": False, "reason": f"simulation failed, see {work / 'sim.log'}"}
    r.update(ok=r["cycles"] == ncycles and r["mismatches"] == 0, top=top, clocks=clocks, seed=seed, simulator=sim)
    return r


def from_cafe(out, n, sim, seed, work=None):
    """baseline (jobs/free) vs the chosen floorplan of a cafe output folder"""
    out = Path(out)
    s = json.loads((out / "summary.json").read_text())
    best = s.get("best")
    if best in (None, "free"):
        return {"ok": None, "reason": "no floorplan chosen"}
    a, b = out / "jobs" / "free" / "netlist_route.v", out / "jobs" / best / "netlist_route.v"
    if not (a.exists() and b.exists()):
        return {"ok": None, "reason": "netlists missing - run cafe with --keep-netlists"}
    clocks = []
    pc = out / "prepare" / "ports.csv"
    period = None
    cx = out / "prepare" / "cafe_clock.xdc"
    if cx.exists():
        for m in re.finditer(r"-period\s+([\d.]+)\s+-name\s+(\S+)", cx.read_text()):
            clocks.append((m.group(2), float(m.group(1))))
    if not clocks and pc.exists():
        clocks = [(r["port"], period or 10.0) for r in csv.DictReader(open(pc)) if r.get("is_clock") == "1"]
    r = cosim(a, b, clocks, n, work or out / "cosim", sim, seed)
    r.update(baseline="free", floorplan=best,
             netlist_route_same=(s.get("netlist") or {}).get("best_route_same"))
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("netlists", nargs="*", help="A.v B.v")
    p.add_argument("--cafe-out", nargs="+", help="cafe output folder(s): baseline vs chosen floorplan")
    p.add_argument("--clock", nargs="+", default=[], help="PORT=PERIOD_NS")
    p.add_argument("--top")
    p.add_argument("-n", "--cycles", type=int, default=20000)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--sim", choices=["xsim", "iverilog"], default="xsim")
    p.add_argument("-o", "--work", default="cosim_work")
    p.add_argument("--json", help="write the result(s) here")
    a = p.parse_args(argv)
    clocks = [(c.split("=")[0], float(c.split("=")[1]) if "=" in c else 10.0) for c in a.clock]
    res = []
    if a.cafe_out:
        for d in a.cafe_out:
            r = from_cafe(d, a.cycles, a.sim, a.seed)
            r["cafe_out"] = str(d)
            res.append(r)
            print(json.dumps(r), flush=True)
    else:
        if len(a.netlists) != 2:
            p.error("give two netlists or --cafe-out")
        r = cosim(*a.netlists, clocks, a.cycles, a.work, a.sim, a.seed, a.top)
        res.append(r)
        print(json.dumps(r))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=2))
    return 0 if all(r.get("ok") is not False for r in res) else 1


if __name__ == "__main__":
    sys.exit(main())
