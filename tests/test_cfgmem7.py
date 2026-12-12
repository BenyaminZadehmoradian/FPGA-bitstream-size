"""Tests of the 7-series configuration-memory model and re-packer (tools/cfgmem7.py)."""
import random
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import cfgmem7 as cm  # noqa: E402

FW = cm.FW


def t1(reg, n):
    return (1 << 29) | (2 << 27) | (reg << 13) | n


def order():
    """two rows (bit 17) x two columns (bit 7) x 3 minors"""
    return [(r << 17) | (c << 7) | m for r in (0, 1) for c in (0, 1) for m in range(3)]


def frames(seed=1, zero_every=4, dup=True):
    rnd = random.Random(seed)
    out = []
    for i, _ in enumerate(order()):
        if zero_every and i % zero_every == 0:
            out.append((0,) * FW)
        else:
            out.append(tuple(rnd.getrandbits(32) for _ in range(FW)))
    if dup:
        out[5] = out[2]          # one repeated non-zero frame
        out[9] = out[2]
    return out


def write_u(path, fr):
    """uncompressed file as Vivado writes it: one FDRI, two pad frames after every row"""
    o = order()
    data = []
    for i, f in enumerate(fr):
        data += list(f)
        last_of_row = i == len(o) - 1 or (o[i] >> 17) != (o[i + 1] >> 17)
        if last_of_row:
            data += [0] * (2 * FW)
    w = [t1(cm.REG_CMD, 1), cm.CMD_RCRC, t1(cm.REG_CMD, 1), cm.CMD_WCFG, t1(cm.REG_FAR, 1), o[0],
         t1(cm.REG_FDRI, 0), (2 << 29) | (2 << 27) | len(data)] + data + [t1(cm.REG_CRC, 1), 0]
    w = cm.fix_crc(w)
    path.write_bytes(b"\xff" * 16 + cm.SYNC + struct.pack(">%dI" % len(w), *w))


def test_crc_table_matches_bitwise():
    def slow(crc, reg, val):
        x = (reg << 32) | val
        for i in range(37):
            b = ((x >> i) & 1) ^ (crc & 1)
            crc >>= 1
            if b:
                crc ^= cm.POLY
        return crc
    rnd = random.Random(3)
    c1 = c2 = 0
    for _ in range(500):
        reg, val = rnd.randrange(32), rnd.getrandbits(32)
        c1, c2 = cm.crc_step(c1, reg, val), slow(c2, reg, val)
        assert c1 == c2


def test_replay_uncompressed(tmp_path):
    fr = frames()
    p = tmp_path / "u.bin"
    write_u(p, fr)
    M = cm.Mem(order())
    mem, st = M.replay(p)
    assert all(mem[a] == f for a, f in zip(order(), fr))
    assert all(a == b for a, b in cm.check_crc(p))


def test_repack_roundtrip(tmp_path):
    fr = frames()
    p = tmp_path / "u.bin"
    write_u(p, fr)
    M = cm.Mem(order())
    mem, _ = M.replay(p)
    sizes = {}
    for skip in (False, True):
        q = tmp_path / ("r%d.bin" % skip)
        data, _, st = cm.repack(p, M, skip, q)
        B, _ = M.replay(q)
        assert not cm.compare(mem, B, M.order)            # same memory
        assert all(a == b for a, b in cm.check_crc(q))    # CRC recomputed
        sizes[skip] = len(data)
        if skip:
            assert st["zero_skipped"] == sum(1 for f in fr if f == (0,) * FW)
            z = (0,) * FW
            assert all(B.get(a, z) == z for a, f in zip(order(), fr) if f == z)
    assert sizes[True] < sizes[False]


def test_compare_detects_one_word(tmp_path):
    fr = frames()
    p, q = tmp_path / "a.bin", tmp_path / "b.bin"
    write_u(p, fr)
    fr2 = list(fr)
    f = list(fr2[7])
    f[50] ^= 1
    fr2[7] = tuple(f)
    write_u(q, fr2)
    M = cm.Mem(order())
    assert cm.compare(M.replay(p)[0], M.replay(q)[0], M.order) == [order()[7]]
