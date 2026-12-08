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
