"""End-to-end tests of `python3 -m cafe optimize` with a fake Vivado (needs tclsh).

Each test is a bug from the code review (docs/review_response.md) turned into a
regression test.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FAKE = Path(__file__).resolve().parent / "fake_vivado.py"
pytestmark = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")


def run_cafe(tmp, *args, env_extra=None, check=True):
    fake = tmp / "vivado"
    if not fake.exists():
        fake.write_text(f"#!/bin/sh\nexec {sys.executable} {FAKE} \"$@\"\n")
        fake.chmod(0o755)
    env = dict(os.environ, CAFE_CACHE=str(tmp / "cache"), FAKE_LOG=str(tmp / "fake.log"), PYTHONPATH=str(ROOT))
    env.update(env_extra or {})
    rtl = tmp / "top.v"
    if not rtl.exists():
        rtl.write_text("module top(input clk); endmodule\n")
    cmd = [sys.executable, "-m", "cafe", "optimize", "--rtl", str(rtl), "--top", "top", "--part", "xc7a35tcpg236-1",
           "--vivado", str(fake), "-o", str(tmp / "out"), "-j", "2", "-k", "3", "--allow-unplaced-io", *args]
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=ROOT)
    if check and p.returncode != 0:
        raise AssertionError(p.stdout + p.stderr)
    return p


def summary(tmp):
    return json.loads((tmp / "out" / "summary.json").read_text())


def prepares(tmp):
    return sum(1 for line in (tmp / "fake.log").read_text().splitlines() if line.startswith("cafe_prepare"))


def test_floorplan_wins_and_is_verified(tmp_path):
    run_cafe(tmp_path, "--io", "near", "--config-mode", "SPIx4")
    s = summary(tmp_path)
    assert s["best"] not in (None, "free")
    assert s["verify"]["ok"] is True
    x = (tmp_path / "out" / "best_pblock.xdc").read_text()
    # B3/B6: the deliverable holds pins, floorplan and bitstream properties
    assert "PACKAGE_PIN" in x and "create_pblock" in x
    assert "BITSTREAM.GENERAL.COMPRESS TRUE" in x and "CONFIG_MODE SPIx4" in x
    assert s["board_safe"] is False                      # --io near chose the pins


def test_contain_routing_is_in_the_deliverable(tmp_path):
    run_cafe(tmp_path, "--contain-routing")
    x = (tmp_path / "out" / "best_pblock.xdc").read_text()
    assert "CONTAIN_ROUTING 1" in x
    res = (tmp_path / "out" / "jobs" / "verify" / "result.txt").read_text()
    assert "contain_routing_seen=1" in res


def test_changed_rtl_resynthesises(tmp_path):
    run_cafe(tmp_path)
    run_cafe(tmp_path)
    assert prepares(tmp_path) == 1                        # unchanged: reused
    (tmp_path / "top.v").write_text("module top(input clk, input d); endmodule\n")
    run_cafe(tmp_path)
    assert prepares(tmp_path) == 2                        # B1: content changed -> new synthesis


def test_stale_outputs_are_removed(tmp_path):
    run_cafe(tmp_path)
    assert (tmp_path / "out" / "best_pblock.xdc").exists()
    run_cafe(tmp_path, "--fresh", env_extra={"FAKE_FREE_SMALL": "1"})
    assert summary(tmp_path)["best"] == "free"
    assert not (tmp_path / "out" / "best_pblock.xdc").exists()   # B2


def test_hold_violation_is_rejected(tmp_path):
    run_cafe(tmp_path, env_extra={"FAKE_WHS": "-0.3"})
    assert summary(tmp_path)["best"] == "free"           # B7


def test_unknown_routing_is_rejected(tmp_path):
    run_cafe(tmp_path, env_extra={"FAKE_NO_ROUTE": "1"})
    assert summary(tmp_path)["best"] is None             # B8: fail-closed


def test_synthetic_pins(tmp_path):
    run_cafe(tmp_path, "--synthetic-pins", "scatter")
    pins = (tmp_path / "out" / "prepare" / "synthetic_pins.xdc").read_text()
    assert "din[0]" in pins and "clk" in pins
    job = (tmp_path / "out" / "jobs" / "free" / "job.tcl").read_text()
    assert "synthetic_pins.xdc" in job                    # the baseline gets the same pins


def test_bad_inputs_are_refused(tmp_path):
    for args in (["--fills", "1.5"], ["--clock", "clk"], ["--synthetic-pins", "far", "--io", "near"]):
        p = run_cafe(tmp_path, *args, check=False)
        assert p.returncode != 0


# ----------------------------------------------------------------------------- ideas 19 and 25, netlist check
def log_lines(tmp):
    return (tmp / "fake.log").read_text().splitlines()


def test_route_top_places_all_routes_k(tmp_path):
    run_cafe(tmp_path, "-k", "4", "--route-top", "2")
    s = summary(tmp_path)
    assert s["route_top"] == 2 and len(s["routed"]) == 2
    rows = list(__import__("csv").DictReader(open(tmp_path / "out" / "results.csv")))
    fp = [r for r in rows if r["cid"] not in ("free",)]
    assert sum(r.get("screened_out") == "1" for r in fp) == 2
    # the routed ones are those with the smallest placed footprint
    placed = sorted(fp, key=lambda r: (int(r["place_colcr"]), float(r["est_cost"])))
    assert {r["cid"] for r in placed[:2]} == set(s["routed"])
    assert s["best"] in s["routed"]
    jobs = tmp_path / "out" / "jobs"
    for cid in s["routed"]:
        res = (jobs / cid / "result.txt").read_text()
        assert "t_place=" in res and "routed_from=placed.dcp" in res   # place numbers kept, route appended
        assert not (jobs / cid / "placed.dcp").exists()                  # removed after routing
    n = len(log_lines(tmp_path))
    run_cafe(tmp_path, "-k", "4", "--route-top", "2")                    # nothing to do again
    assert len(log_lines(tmp_path)) == n


def test_route_top_failed_route_numbers_do_not_survive(tmp_path):
    run_cafe(tmp_path, "-k", "3", "--route-top", "1", "--contain-routing", env_extra={"FAKE_CONTAIN": "fail"})
    s = summary(tmp_path)
    cid = s["routed"][0]
    res = (tmp_path / "out" / "jobs" / cid / "result.txt").read_text()
    assert "route_errors=7" in res and s["best"] == "free"
    run_cafe(tmp_path, "-k", "3", "--route-top", "1")                    # floorplan text changes: placed again
    res = (tmp_path / "out" / "jobs" / summary(tmp_path)["routed"][0] / "result.txt").read_text()
    assert "route_errors=7" not in res


def test_contain_top_adds_candidates(tmp_path):
    run_cafe(tmp_path, "-k", "3", "--contain-top", "1", env_extra={"FAKE_CONTAIN": "better"})
    s = summary(tmp_path)
    assert s["best"].endswith("_cr")
    x = (tmp_path / "out" / "best_pblock.xdc").read_text()
    assert "CONTAIN_ROUTING 1" in x
    assert "contain_routing_seen=1" in (tmp_path / "out" / "jobs" / "verify" / "result.txt").read_text()


def test_contain_top_failing_is_only_an_extra(tmp_path):
    run_cafe(tmp_path, "-k", "3", "--contain-top", "2", env_extra={"FAKE_CONTAIN": "fail"})
    s = summary(tmp_path)
    assert s["best"] not in (None, "free") and not s["best"].endswith("_cr")
    assert "CONTAIN_ROUTING" not in (tmp_path / "out" / "best_pblock.xdc").read_text()


def test_netlist_check_same_and_different(tmp_path):
    run_cafe(tmp_path, "-k", "3")
    n = summary(tmp_path)["netlist"]
    assert n["best_opt_same"] is True and n["best_route_same"] is True
    assert n["route_same_as_baseline"] == n["route_with_hash"] == 3
    assert not list((tmp_path / "out" / "jobs").glob("*/netlist_*.v"))   # deleted without --keep-netlists
    assert "Function check" in (tmp_path / "out" / "report.md").read_text()
    run_cafe(tmp_path, "-k", "3", "--fresh", "--keep-netlists", env_extra={"FAKE_NETLIST_DIFF": "1"})
    n = summary(tmp_path)["netlist"]
    assert n["best_opt_same"] is True and n["best_route_same"] is False
    assert list((tmp_path / "out" / "jobs").glob("*/netlist_route.v"))
