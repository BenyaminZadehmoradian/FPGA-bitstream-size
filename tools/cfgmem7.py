"""7-series configuration-memory model, CRC and MFW re-packer (ideas 9 and 10).

Measures, does not estimate:
  * replay(path)      -> the frame contents a bitstream writes into configuration
                         memory (FAR / FDRI / CMD MFW / MFWR semantics, see below)
  * check_crc(path)   -> every CRC register write compared with the CRC32C that the
                         device computes (5-bit register + 32-bit data, LSB first)
  * repack(path, ...) -> a new bitstream with the same commands Vivado uses, whose
                         replay must equal the original's replay

Frame-address order is not guessed: it is read from a Vivado debug bitstream of the
same die (BITSTREAM.GENERAL.DEBUGBITSTREAM YES writes LOUT = FAR after every frame).

Observed write semantics (verified: replay(u) == replay(c) for every file in S29):
  * FDRI of k frames starting at FAR: frames 0..k-2 go to consecutive addresses;
    the last frame stays in the frame buffer (pipeline pad).
  * at the end of each row the device expects two pad frames, which are not written.
  * MFWR writes the frame buffer to the current FAR.

Usage:
  python3 -I tools/cfgmem7.py replay <debug.bin> <a.bin> [<b.bin>]   # compare memories
  python3 -I tools/cfgmem7.py crc <file.bin>
  python3 -I tools/cfgmem7.py repack <debug.bin> <in.bin> <out.bin> [--keep-zero]
"""
import collections
import struct
import sys

SYNC = b"\xaa\x99\x55\x66"
REG_CRC, REG_FAR, REG_FDRI, REG_CMD, REG_LOUT, REG_MFWR = 0, 1, 2, 4, 8, 10
CMD_WCFG, CMD_MFW, CMD_RCRC = 1, 2, 7
NOOP = 0x20000000
FW = 101                      # 7-series frame length in words
POLY = 0x82F63B78             # CRC32C, reflected


# ---------------------------------------------------------------- parsing
def split_file(path):
    d = open(path, "rb").read()
    i = d.find(SYNC)
    if i < 0:
        raise ValueError("no sync word in %s" % path)
    i += 4
    n = (len(d) - i) // 4
    return d[:i], list(struct.unpack(">%dI" % n, d[i:i + 4 * n])), d[i + 4 * n:]


def iter_packets(w):
    """yield (word_index, op, reg, count) for every type-1/type-2 header"""
    k = 0
    reg = None
    while k < len(w):
        x = w[k]
        t = x >> 29
        if t == 1:
            op = (x >> 27) & 3
            reg = (x >> 13) & 0x3FFF
            c = x & 0x7FF
        elif t == 2:
            op = (x >> 27) & 3
            c = x & 0x7FFFFFF
        else:
            k += 1
            continue
        yield k, op, reg, c
        k += 1 + c


def packets(path):
    _, w, _ = split_file(path)
    return [(op, reg, w[k + 1:k + 1 + c]) for k, op, reg, c in iter_packets(w)]


# ---------------------------------------------------------------- CRC
_T = []
for _b in range(256):
    _c = _b
    for _ in range(8):
        _c = (_c >> 1) ^ POLY if _c & 1 else _c >> 1
    _T.append(_c)


def crc_step(crc, reg, val):
    """one 37-bit word: 32 data bits then 5 register bits, LSB first"""
    for s in (0, 8, 16, 24):
        crc = (crc >> 8) ^ _T[(crc ^ (val >> s)) & 0xFF]
    for i in range(5):
        b = ((reg >> i) & 1) ^ (crc & 1)
        crc >>= 1
        if b:
            crc ^= POLY
    return crc


def check_crc(path):
    """list of (value written to CRC, value computed); equal pairs mean the CRC checks pass"""
    crc = 0
    res = []
    for op, reg, data in packets(path):
        if op != 2:
            continue
        if reg == REG_CRC:
            res.append((data[0], crc))
            crc = 0
            continue
        if reg == REG_CMD and data and data[0] == CMD_RCRC:
            crc = 0
            continue
        for v in data:
            crc = crc_step(crc, reg, v)
    return res


def fix_crc(w):
    crc = 0
    for k, op, reg, c in iter_packets(w):
        if op != 2:
            continue
        if reg == REG_CRC and c == 1:
            w[k + 1] = crc
            crc = 0
        elif reg == REG_CMD and c and w[k + 1] == CMD_RCRC:
            crc = 0
        else:
            for v in w[k + 1:k + 1 + c]:
                crc = crc_step(crc, reg, v)
    return w


# ---------------------------------------------------------------- memory model
def order_from_debug(path):
    L = [d[0] for op, reg, d in packets(path) if op == 2 and reg == REG_LOUT]
    return L[1:]              # the first LOUT repeats FAR before any increment


class Mem:
    def __init__(self, order):
        self.order = order
        self.pos = {a: i for i, a in enumerate(order)}
        n = len(order)
        self.rowend = set(i for i in range(n) if i == n - 1 or (
            (order[i] >> 7) != (order[i + 1] >> 7) and (order[i] >> 17) != (order[i + 1] >> 17)))

    def replay(self, path):
        mem = {}
        far = 0
        buf = None
        st = dict(fdri_frames=0, mfwr=0, far_writes=0, unknown_far=0)
        for op, reg, data in packets(path):
            if op != 2:
                continue
            if reg == REG_FAR:
                far = data[0]
                st["far_writes"] += 1
            elif reg == REG_FDRI:
                fr = [tuple(data[j:j + FW]) for j in range(0, len(data), FW)]
                st["fdri_frames"] += len(fr)
                if far not in self.pos:
                    st["unknown_far"] += 1
                    continue
                p = self.pos[far]
                skip = 0
                for j, f in enumerate(fr):
                    if skip:
                        skip -= 1
                        continue
                    if j == len(fr) - 1:
                        buf = f
                        break
                    mem[self.order[p]] = f
                    if p in self.rowend:
                        skip = 2
                    p += 1
                    if p < len(self.order):
                        far = self.order[p]
            elif reg == REG_MFWR:
                mem[far] = buf
                st["mfwr"] += 1
        return mem, st


def compare(a, b, order):
    z = (0,) * FW
    diff = [x for x in order if a.get(x, z) != b.get(x, z)]
    return diff


# ---------------------------------------------------------------- re-packer (idea 9)
def _t1(reg, n):
    return (1 << 29) | (2 << 27) | (reg << 13) | n


def encode(mem, M, skip_zero=True):
    """Frame-data section using Vivado's own commands.
    Unique frames: FDRI runs (one pad frame appended, rows split as the device expects).
    Repeated contents: FDRI 1 frame into the buffer, CMD MFW, then FAR+MFWR per copy.
    skip_zero: all-zero frames are not written (memory is cleared at power-up, UG470)."""
    z = (0,) * FW
    order = M.order
    cnt = collections.Counter(mem.get(a, z) for a in order)
    direct = [i for i, a in enumerate(order) if mem.get(a, z) != z and cnt[mem.get(a, z)] == 1]
    runs = []
    for i in direct:
        if runs and i == runs[-1][1] + 1 and runs[-1][1] not in M.rowend:
            runs[-1][1] = i
        elif runs and i == runs[-1][1] + 2 and runs[-1][1] not in M.rowend \
                and runs[-1][1] + 1 not in M.rowend:
            runs[-1][1] = i                       # bridge a one-frame gap
        else:
            runs.append([i, i])
    out = []
    for a, b in runs:
        fr = [w for p in range(a, b + 1) for w in mem.get(order[p], z)] + [0] * FW
        out += [_t1(REG_CMD, 1), CMD_WCFG, NOOP, _t1(REG_FAR, 1), order[a], NOOP]
        if len(fr) < 0x800:
            out += [_t1(REG_FDRI, len(fr))] + fr
        else:
            out += [_t1(REG_FDRI, 0), (2 << 29) | (2 << 27) | len(fr)] + fr
    inrun = set(p for a, b in runs for p in range(a, b + 1))
    groups = collections.OrderedDict()
    nskip = 0
    for i, a in enumerate(order):
        if i in inrun:
            continue
        c = mem.get(a, z)
        if c == z and skip_zero:
            nskip += 1
            continue
        groups.setdefault(c, []).append(a)
    ncopy = 0
    for c, addrs in groups.items():
        out += [_t1(REG_CMD, 1), CMD_WCFG, NOOP, _t1(REG_FAR, 1), addrs[0], NOOP, _t1(REG_FDRI, FW)] + list(c)
        out += [_t1(REG_CMD, 1), CMD_MFW] + [NOOP] * 12 + [_t1(REG_MFWR, 8)] + [0] * 8
        for a in addrs[1:]:
            out += [_t1(REG_FAR, 1), a, _t1(REG_MFWR, 4), 0, 0, 0, 0]
        ncopy += len(addrs)
    return out, dict(runs=len(runs), run_frames=len(inrun), mfw_groups=len(groups),
                     mfw_frames=ncopy, zero_skipped=nskip)


def _frame_section(w):
    first = last = None
    for k, op, reg, c in iter_packets(w):
        if op == 2 and reg == REG_FAR and first is None:
            first = k
        if op == 2 and reg in (REG_FDRI, REG_MFWR):
            last = k + 1 + c
    return first, last


def repack(path, M, skip_zero=True, out_path=None):
    head, w, tail = split_file(path)
    first, last = _frame_section(w)
    mem, _ = M.replay(path)
    body, st = encode(mem, M, skip_zero)
    nw = fix_crc(w[:first] + body + w[last:])
    data = head + struct.pack(">%dI" % len(nw), *nw) + tail
    if out_path:
        open(out_path, "wb").write(data)
    return data, mem, st


def main(argv):
    if len(argv) >= 3 and argv[0] == "replay":
        M = Mem(order_from_debug(argv[1]))
        A, sa = M.replay(argv[2])
        print(len(M.order), "addresses;", argv[2], sa)
        if len(argv) > 3:
            B, sb = M.replay(argv[3])
            d = compare(A, B, M.order)
            print(argv[3], sb, "| differing frames:", len(d))
            return 0 if not d else 1
        return 0
    if len(argv) == 2 and argv[0] == "crc":
        r = check_crc(argv[1])
        print(len(r), "CRC writes, all match:", all(a == b for a, b in r))
        return 0 if all(a == b for a, b in r) else 1
    if len(argv) >= 4 and argv[0] == "repack":
        M = Mem(order_from_debug(argv[1]))
        data, mem, st = repack(argv[2], M, "--keep-zero" not in argv, argv[3])
        B, _ = M.replay(argv[3])
        d = compare(mem, B, M.order)
        ok = all(a == b for a, b in check_crc(argv[3]))
        print(len(data), "bytes", st, "| replay differs in", len(d), "frames | CRC ok:", ok)
        return 0 if not d and ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
