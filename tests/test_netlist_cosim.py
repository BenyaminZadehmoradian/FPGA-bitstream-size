"""tools/netlist_cosim.py on small funcsim-style netlists with Icarus Verilog."""
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import netlist_cosim as nc  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("iverilog") is None, reason="iverilog not installed")

# the same style as write_verilog -mode funcsim: port list, then declarations
A = """// Date: today
(* STRUCTURAL_NETLIST = "yes" *)
module top
   (clk,
    din,
    dout);
  input clk;
  input [7:0]din;
  output [7:0]dout;
  wire [7:0]q;
  acc u_acc
       (.clk(clk),
        .d(din),
        .q(q));
  assign dout = q ^ 8'h5a;
endmodule

module acc
   (clk,
    d,
    q);
  input clk;
  input [7:0]d;
  output reg [7:0]q;
  initial q = 0;
  always @(posedge clk) q <= q + d;
endmodule
"""

# same function, restructured: the register is replicated (as physical
# optimization does) and the XOR is moved into the sub-module
B = """// Date: tomorrow
module top
   (clk,
    din,
    dout);
  input clk;
  input [7:0]din;
  output [7:0]dout;
  acc u_acc
       (.clk(clk),
        .d(din),
        .y(dout));
endmodule

module acc
   (clk,
    d,
    y);
  input clk;
  input [7:0]d;
  output [7:0]y;
  reg [7:0]q, q_rep;
  initial begin q = 0; q_rep = 0; end
  always @(posedge clk) begin q <= q + d; q_rep <= q_rep + d; end
  assign y = {q[7:4], q_rep[3:0]} ^ 8'h5a;
endmodule
"""

C = B.replace("8'h5a", "8'h5b")          # one output bit inverted


def test_same_function_passes(tmp_path):
    (tmp_path / "a.v").write_text(A)
    (tmp_path / "b.v").write_text(B)
    r = nc.cosim(tmp_path / "a.v", tmp_path / "b.v", [("clk", 10.0)], 2000, tmp_path / "w", sim="iverilog")
    assert r["ok"] is True and r["cycles"] == 2000 and r["mismatches"] == 0 and r["output_bits"] == 8, r


def test_changed_function_fails(tmp_path):
    (tmp_path / "a.v").write_text(A)
    (tmp_path / "c.v").write_text(C)
    r = nc.cosim(tmp_path / "a.v", tmp_path / "c.v", [("clk", 10.0)], 500, tmp_path / "w", sim="iverilog")
    assert r["ok"] is False and r["mismatches"] == 500 and r["first_mismatch_cycle"] == 1, r


def test_top_detection_and_rename():
    assert nc.top_module(A) == "top"
    t = nc.rename(A, "p_")
    assert "module p_top" in t and "module p_acc" in t and "  p_acc u_acc" in t
    assert [p[1] for p in nc.ports(A, "top")] == ["clk", "din", "dout"]


def test_clock_guess_and_port_mismatch(tmp_path):
    (tmp_path / "a.v").write_text(A)
    (tmp_path / "d.v").write_text(A.replace("dout", "dout2"))
    r = nc.cosim(tmp_path / "a.v", tmp_path / "d.v", [], 10, tmp_path / "w", sim="iverilog")
    assert r["ok"] is False and "ports" in r["reason"]


def test_from_cafe_output_folder(tmp_path):
    import json
    out = tmp_path / "cafe"
    (out / "jobs" / "free").mkdir(parents=True)
    (out / "jobs" / "c007").mkdir()
    (out / "prepare").mkdir()
    (out / "jobs" / "free" / "netlist_route.v").write_text(A)
    (out / "jobs" / "c007" / "netlist_route.v").write_text(B)
    (out / "prepare" / "cafe_clock.xdc").write_text("create_clock -period 4.5 -name clk [get_ports {clk}]\n")
    (out / "summary.json").write_text(json.dumps({"best": "c007", "netlist": {"best_route_same": False}}))
    rc = nc.main(["--cafe-out", str(out), "-n", "300", "--sim", "iverilog", "--json", str(tmp_path / "r.json")])
    r = json.loads((tmp_path / "r.json").read_text())[0]
    assert rc == 0 and r["ok"] is True and r["floorplan"] == "c007" and r["clocks"] == [["clk", 4.5]]
