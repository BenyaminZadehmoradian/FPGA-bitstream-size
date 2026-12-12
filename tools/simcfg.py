"""Cycle-level configuration simulation with AMD's SIM_CONFIGE2 model (7-series).

No board is needed. Vivado's simulator (xsim) runs the configuration-engine model
SIM_CONFIGE2 (UG900, "SelectMAP Simulation") in slave SelectMAP x32 mode, and a
test bench feeds it a .bin file one 32-bit word per CCLK. The script records, per
file, measured simulator facts only:

  * the CCLK cycle when the first and the last word were written,
  * the CCLK cycle when DONE went high (or that it never did),
  * whether INIT_B went low after loading (CRC error in the model).

What the model does (UG900 Table "SelectMAP Simulation"): SelectMAP data loading,
ABORT, data ordering, CRC checking during configuration, IDCODE and status
registers, start-up and DONE. What it does not do: it does not store the
configuration data and has no power model. So this measures cycles and acceptance
(sync, IDCODE, CRC, start-up) of a file, not the frame contents and not energy.

Data ordering: in SelectMAP the bits inside each byte are swapped (UG470). The
order is not assumed: --order auto tries "swap" first and, if DONE does not go
high, "noswap", and the CSV says which order the model accepted.

Usage (after `source <Vivado>/settings64.sh`):
  python3 -I tools/simcfg.py <out_dir> <a.bin> [<b.bin> ...] [--mhz 100] [--order auto|swap|noswap]
Writes <out_dir>/simcfg.csv and one folder per run with tb.v, words.hex and xsim.log.
"""
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cfgmem7 as cm  # noqa: E402

REG_IDCODE = 12
REV = bytes(int("{:08b}".format(b)[::-1], 2) for b in range(256))

TB = r"""`timescale 1ns/1ps
module tb;
  localparam integer NW = {nw};
  localparam real HALF = {half};
  reg cclk = 1'b0;
  always #(HALF) cclk = ~cclk;
  reg csb = 1'b1, rdwrb = 1'b1, progb = 1'b0, drive = 1'b0;
  reg [31:0] dout = 32'h0;
  wire [31:0] D = drive ? dout : 32'hzzzzzzzz;
  wire DONE, INITB, CSOB;
  pullup (DONE);
  pullup (INITB);
  reg [31:0] mem [0:NW-1];
  SIM_CONFIGE2 #(.DEVICE_ID(32'h{idcode:08X}), .ICAP_SUPPORT("FALSE"))
    dut (.CSOB(CSOB), .DONE(DONE), .CCLK(cclk), .CSB(csb), .D(D), .INITB(INITB),
         .M(3'b110), .PROGB(progb), .RDWRB(rdwrb));
  integer i;
  integer cyc = 0, c_init = -1, c_first = -1, c_last = -1, c_done = -1, c_err = -1;
  always @(posedge cclk) cyc <= cyc + 1;
  always @(posedge DONE) if (c_done < 0 && c_first >= 0) c_done = cyc;
  always @(negedge INITB) if (c_err < 0 && c_first >= 0) c_err = cyc;
  initial begin
    $readmemh("words.hex", mem);
    #(20*HALF) progb = 1'b1;
    wait (INITB === 1'b1);
    c_init = cyc;
    @(negedge cclk) rdwrb = 1'b0;
    @(negedge cclk) begin csb = 1'b0; drive = 1'b1; dout = mem[0]; end
    c_first = cyc;
    for (i = 1; i < NW; i = i + 1) @(negedge cclk) dout = mem[i];
    @(negedge cclk) begin csb = 1'b1; drive = 1'b0; end
    c_last = cyc;
    i = 0;
    while (DONE !== 1'b1 && i < {tail}) begin @(negedge cclk); i = i + 1; end
    repeat (16) @(negedge cclk);
    $display("SIMCFG init=%0d first=%0d last=%0d done=%0d initb_low=%0d DONE=%b INITB=%b",
             c_init, c_first, c_last, c_done, c_err, DONE, INITB);
    $finish;
  end
  initial begin
    #({timeout_ns}.0);
    $display("SIMCFG TIMEOUT init=%0d first=%0d last=%0d done=%0d initb_low=%0d DONE=%b INITB=%b",
             c_init, c_first, c_last, c_done, c_err, DONE, INITB);
    $finish;
  end
endmodule
"""


def idcode(path):
    _, w, _ = cm.split_file(path)
    for k, op, reg, c in cm.iter_packets(w):
        if reg == REG_IDCODE and op == 2 and c == 1:
            return w[k + 1]
    raise ValueError("no IDCODE write in %s" % path)


def words(path, swap):
    d = open(path, "rb").read()
    if d.find(cm.SYNC) < 0:
        raise ValueError("no sync word")
    i = d.find(b"\xff\xff\xff\xff")          # .bit header ends where dummy words begin
    d = d[i:]
    d = d[:len(d) - len(d) % 4]
    if swap:
        d = d.translate(REV)
    return [d[k:k + 4].hex() for k in range(0, len(d), 4)]


def run_one(path, rdir, mhz, swap, tail=200000):
    rdir.mkdir(parents=True, exist_ok=True)
    w = words(path, swap)
    (rdir / "words.hex").write_text("\n".join(w) + "\n")
    half = 1000.0 / mhz / 2
    timeout = int((len(w) + tail + 10000) * 2 * half * 1.5) + 20000000   # + 20 ms for INIT_B
    (rdir / "tb.v").write_text(TB.format(nw=len(w), half=half, idcode=idcode(path),
                                         tail=tail, timeout_ns=timeout))
    viv = os.environ.get("XILINX_VIVADO")
    if not viv:
        raise SystemExit("XILINX_VIVADO is not set: source <Vivado>/settings64.sh first")
    glbl = os.path.join(viv, "data", "verilog", "src", "glbl.v")
    log = open(rdir / "xsim.log", "w")
    for cmd in (["xvlog", "tb.v", glbl],
                ["xelab", "-L", "unisims_ver", "tb", "glbl", "-s", "simcfg"],
                ["xsim", "simcfg", "-R"]):
        log.write("$ " + " ".join(cmd) + "\n")
        log.flush()
        r = subprocess.run(cmd, cwd=rdir, stdout=log, stderr=subprocess.STDOUT)
        if r.returncode:
            log.close()
            return dict(status="tool_error:" + cmd[0], words=len(w))
    log.close()
    txt = (rdir / "xsim.log").read_text(errors="replace")
    m = re.search(r"SIMCFG( TIMEOUT)? init=(-?\d+) first=(-?\d+) last=(-?\d+) done=(-?\d+) "
                  r"initb_low=(-?\d+) DONE=(\S+) INITB=(\S+)", txt)
    if not m:
        return dict(status="no_result", words=len(w))
    to, ini, fst, lst, dn, err, dval, ival = m.groups()
    fst, lst, dn, err = int(fst), int(lst), int(dn), int(err)
    ok = dn >= 0 and err < 0
    return dict(status=("timeout" if to else ("DONE" if ok else "no_DONE")), words=len(w),
                init_cycle=int(ini), first_cycle=fst, last_cycle=lst, done_cycle=dn,
                initb_low_cycle=err, cycles_load=lst - fst,
                cycles_to_done=(dn - fst) if dn >= 0 else "",
                cycles_after_data=(dn - lst) if dn >= 0 else "",
                time_ms_at_mhz=round((dn - fst) / (mhz * 1e3), 6) if dn >= 0 else "")


FIELDS = ["file", "bytes", "idcode", "mhz", "order", "status", "words", "init_cycle",
          "first_cycle", "last_cycle", "done_cycle", "initb_low_cycle", "cycles_load",
          "cycles_to_done", "cycles_after_data", "time_ms_at_mhz"]


def main(argv):
    mhz, order, files = 100.0, "auto", []
    it = iter(argv)
    out = Path(next(it))
    for a in it:
        if a == "--mhz":
            mhz = float(next(it))
        elif a == "--order":
            order = next(it)
        else:
            files.append(a)
    if not files:
        print(__doc__)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for n, f in enumerate(files):
        tries = {"auto": ["swap", "noswap"], "swap": ["swap"], "noswap": ["noswap"]}[order]
        for o in tries:
            r = run_one(f, out / ("%03d_%s" % (n, o)), mhz, o == "swap")
            r.update(file=f, bytes=os.path.getsize(f), idcode="%08X" % idcode(f), mhz=mhz, order=o)
            rows.append(r)
            print(f, o, r["status"], r.get("cycles_to_done", ""), flush=True)
            if r["status"] == "DONE":
                break
    with open(out / "simcfg.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, FIELDS)
        wr.writeheader()
        for r in rows:
            wr.writerow({k: r.get(k, "") for k in FIELDS})
    done = {r["file"] for r in rows if r["status"] == "DONE"}
    return 0 if done == set(files) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
