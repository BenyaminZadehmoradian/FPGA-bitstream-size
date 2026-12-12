"""Run the real Tcl scripts in plain tclsh with stubbed Vivado commands.
This catches Tcl errors (syntax, wrong proc arguments, bad regexps) without Vivado."""
import shutil
import subprocess
from pathlib import Path

import pytest

TCL = Path(__file__).resolve().parents[1] / "tcl"
pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")

STUBS = r'''
proc open_checkpoint {args} {}
proc version {args} {return 2025.2}
proc get_drc_checks {args} {return x}
proc set_property {args} { lappend ::SETPROP $args }
proc opt_design {args} {}
proc read_xdc {f} { lappend ::XDC $f }
proc get_pblocks {args} {return {cafe_pb}}
proc place_design {args} {}
proc phys_opt_design {args} {}
proc route_design {args} {}
proc create_clock {args} {}
proc report_route_status {args} {return "# of nets with routing errors.......... :           0 :\n# of unrouted nets.................... :           0 :"}
proc get_timing_paths {args} {return p}
proc report_timing_summary {args} {
    set f [lindex $args end]
    set fh [open $f w]
    puts $fh "| Design Timing Summary"
    puts $fh "    WNS(ns)      TNS(ns)  TNS Failing Endpoints  TNS Total Endpoints      WHS(ns)      THS(ns)  THS Failing Endpoints  THS Total Endpoints     WPWS(ns)     TPWS(ns)"
    puts $fh "    -------      -------  ---------------------  -------------------      -------      -------  ---------------------  -------------------     --------     --------"
    puts $fh "      0.512        0.000                      0                 1234        0.031        0.000                      0                 1234        4.500        0.000"
    close $fh
}
proc report_power {args} {return "| Total On-Chip Power (W)  | 0.123 |"}
proc report_utilization {args} {return "| Slice LUTs    | 6246 |\n| Slice Registers | 4334 |\n|   LUT as Memory | 408 |"}
proc get_cells {args} {return {c1 c2}}
proc get_sites {args} {return {IOB_X0Y0 IOB_X0Y1}}
proc get_tiles {args} {return {T1 T2}}
proc get_nets {args} {return {}}
proc get_pips {args} {return {}}
proc get_clocks {args} {return {clk}}
proc get_ports {args} {
    if {[lsearch $args -filter] >= 0} {
        if {[string match *NAME* [lindex $args end]]} { return {clk} }
        return {din dout}
    }
    return [lindex $args end]
}
proc get_package_pins {args} {return P1}
proc get_parts {p} {return $p}
proc get_clock_regions {args} {return X0Y0}
proc write_checkpoint {args} { set fh [open [lindex $args end] w]; puts $fh dcp; close $fh }
proc write_verilog {args} { set fh [open [lindex $args end] w]; puts $fh "module top(); endmodule"; close $fh }
proc write_bitstream {args} { set fh [open [file rootname [lindex $args end]].bin w]; puts $fh xx; close $fh }
proc current_design {} {return d}
proc get_property {p obj} {
    switch $p {
        PART {return xc7a100t} SLACK {return 0.5} COLUMN {return [lrepeat [llength $obj] 3]}
        CLOCK_REGION {return [lrepeat [llength $obj] X0Y0]} SOURCE_PINS {return clk} IS_CLK_CAPABLE {return 0}
        DIRECTION {return IN} PACKAGE_PIN {return ""} PERIOD {return 10} BANK {return 14} default {return 1}
    }
}
proc synth_design {args} {}
proc read_verilog {args} {}
proc read_vhdl {args} {}
proc read_mem {args} {}
proc exit {c} { set ::EXIT $c; return -code return }
'''


def run(tmp, script, job):
    (tmp / "job.tcl").write_text(job)
    code = STUBS + f'set argv [list {tmp / "job.tcl"}]\nsource {TCL / script}\nputs "EXIT=$::EXIT"\n'
    p = subprocess.run(["tclsh"], input=code, capture_output=True, text=True, cwd=tmp)
    return p.stdout + p.stderr


def test_impl_script_runs(tmp_path):
    (tmp_path / "pblock.xdc").write_text("create_pblock cafe_pb\n")
    out = run(tmp_path, "cafe_impl.tcl",
              f"set JOB {{dcp synth.dcp xdc_files {{{tmp_path / 'pblock.xdc'}}} io_near_cr X0Y0 "
              "bit_props {CONFIG_MODE SPIx4} uncompressed 1 allow_unplaced_io 1}\n")
    assert "EXIT=0" in out, out
    res = dict(line.split("=", 1) for line in (tmp_path / "result.txt").read_text().splitlines())
    assert res["wns"] == "0.5" and res["ths"] == "0.000" and res["tns"] == "0.000"
    assert res["route_errors"] == "0" and res["route_bad_nets"] == "0"
    assert "measure_error" not in res, res
    assert (tmp_path / "pins.xdc").exists() and "PACKAGE_PIN" in (tmp_path / "pins.xdc").read_text()
    assert (tmp_path / "DONE").exists()


def test_impl_without_floorplan_keeps_drc(tmp_path):
    out = run(tmp_path, "cafe_impl.tcl", "set JOB {dcp synth.dcp}\n")
    assert "EXIT=0" in out, out


def test_prepare_script_runs(tmp_path):
    out = run(tmp_path, "cafe_prepare.tcl",
              f"set JOB {{part xc7a100t top top sources {{a.v}} device_csv {tmp_path / 'dev' / 'sites.csv'}}}\n")
    assert "EXIT=0" in out, out
    d = dict(line.split("=", 1) for line in (tmp_path / "demand.txt").read_text().splitlines())
    assert d["lut_util"] == "6246" and d["lut_mem"] == "408"
    assert (tmp_path / "dev" / "iopins_v2.csv").exists()
    assert "is_clock" in (tmp_path / "ports.csv").read_text()


def kv(tmp):
    return dict(line.split("=", 1) for line in (tmp / "result.txt").read_text().splitlines())


def test_impl_place_then_route(tmp_path):
    """cafe --route-top: stop after placement, then continue from placed.dcp"""
    out = run(tmp_path, "cafe_impl.tcl", "set JOB {dcp synth.dcp stop_after place netlist_check 1}\n")
    assert "EXIT=0" in out, out
    assert (tmp_path / "PLACED").exists() and (tmp_path / "placed.dcp").exists()
    assert not (tmp_path / "DONE").exists() and not (tmp_path / "FAILED").exists()
    r = kv(tmp_path)
    assert r["place_colcr"] == "1" and "t_place" in r and "bytes_compressed" not in r
    assert (tmp_path / "netlist_opt.v").exists() and not (tmp_path / "netlist_route.v").exists()
    out = run(tmp_path, "cafe_impl.tcl",
              f"set JOB {{placed_dcp {tmp_path / 'placed.dcp'} netlist_check 1 uncompressed 0}}\n")
    assert "EXIT=0" in out, out
    r = kv(tmp_path)
    assert "t_place" in r and r["routed_from"] == "placed.dcp" and "bytes_compressed" in r and "t_load" in r
    assert r["netlist_route_cells"] == "2"
    assert (tmp_path / "DONE").exists() and (tmp_path / "netlist_route.v").exists()
    assert not (tmp_path / "placed.dcp").exists()
