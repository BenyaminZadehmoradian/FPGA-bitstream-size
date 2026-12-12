"""tools/simcfg.py: word stream and IDCODE parsing (no Vivado needed)."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import simcfg  # noqa: E402


def _bin(tmp_path):
    w = [0xFFFFFFFF] * 8 + [0x000000BB, 0x11220044, 0xFFFFFFFF, 0xFFFFFFFF, 0xAA995566,
                            0x20000000, 0x30018001, 0x0362D093, 0x20000000]
    p = tmp_path / "x.bin"
    p.write_bytes(struct.pack(">%dI" % len(w), *w))
    return p


def test_idcode(tmp_path):
    assert simcfg.idcode(str(_bin(tmp_path))) == 0x0362D093


def test_selectmap_bit_swap(tmp_path):
    w = simcfg.words(str(_bin(tmp_path)), True)
    assert w[12] == "5599aa66"          # UG470 example: AA995566 -> 5599AA66
    assert w[8] == "000000dd"
    assert simcfg.words(str(_bin(tmp_path)), False)[12] == "aa995566"
    assert len(w) == 17


def test_testbench_renders():
    tb = simcfg.TB.format(nw=10, half=5.0, idcode=0x0362D093, tail=100, timeout_ns=1000)
    assert "32'h0362D093" in tb and "SIM_CONFIGE2" in tb
