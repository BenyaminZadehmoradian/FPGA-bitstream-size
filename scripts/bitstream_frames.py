"""Read-only analysis of Xilinx bitstreams: split FDRI payload into frames,
count zero / duplicate frames, and compare with general-purpose compressors.
Usage: python3 -I frames.py <file> [frame_words]
"""
import sys, struct, zlib, lzma, bz2, os

SYNC = b"\xaa\x99\x55\x66"


_REV = bytes(int(f"{b:08b}"[::-1], 2) for b in range(256))


def normalise(data):
    """Return data with the canonical AA995566 sync byte order."""
    if data.find(SYNC) >= 0:
        return data
    k = data.find(b"\x66\xaa\x99\x55")       # whole 32-bit word bit-reversed
    if k >= 0:
        start = k % 4
        body = data[start:]
        n = len(body) // 4
        out = bytearray()
        for j in range(n):
            out += body[4 * j:4 * j + 4][::-1].translate(_REV)
        return bytes(out)
    k = data.find(b"\x55\x99\xaa\x66")       # bits reversed inside each byte
    if k >= 0:
        return data.translate(_REV)
    return data


def words_after_sync(data):
    data = normalise(data)
    i = data.find(SYNC)
    if i < 0:
        return None
    body = data[i + 4:]
    n = len(body) // 4
    return list(struct.unpack(">%dI" % n, body[: n * 4]))


def parse(words):
    """Return (fdri_words list, list of (reg,value) type1 writes, mfwr_count)."""
    fdri = []
    writes = []
    mfwr = 0
    i = 0
    last_reg = None
    while i < len(words):
        w = words[i]
        typ = w >> 29
        if typ == 1:
            op = (w >> 27) & 3
            reg = (w >> 13) & 0x3FFF
            cnt = w & 0x7FF
            last_reg = reg
            payload = words[i + 1: i + 1 + cnt]
            if op == 2:
                if reg == 2:
                    fdri.extend(payload)
                elif reg == 10:
                    mfwr += 1
                else:
                    writes.append((reg, payload[0] if payload else None))
            i += 1 + cnt
        elif typ == 2:
            op = (w >> 27) & 3
            cnt = w & 0x7FFFFFF
            payload = words[i + 1: i + 1 + cnt]
            if op == 2 and last_reg == 2:
                fdri.extend(payload)
            i += 1 + cnt
        else:
            i += 1
    return fdri, writes, mfwr


def ratio(raw, fn):
    return len(fn(raw)) / len(raw)


def analyse(path, frame_words=None):
    data = open(path, "rb").read()
    words = words_after_sync(data)
    if words is None:
        return None
    fdri, writes, mfwr = parse(words)
    out = {"file": os.path.basename(path), "bytes": len(data), "fdri_words": len(fdri), "mfwr": mfwr}
    flr = [v for r, v in writes if r == 11]
    if frame_words is None and flr:
        frame_words = flr[0] + 1
    out["frame_words"] = frame_words
    raw = b"".join(struct.pack(">I", w) for w in fdri)
    if fdri:
        out["zero_word_frac"] = sum(1 for w in fdri if w == 0) / len(fdri)
        out["gzip"] = ratio(raw, lambda b: zlib.compress(b, 9))
        out["xz"] = ratio(raw, lambda b: lzma.compress(b, preset=9))
    if frame_words and fdri:
        nf = len(fdri) // frame_words
        frames = [tuple(fdri[k * frame_words:(k + 1) * frame_words]) for k in range(nf)]
        zero = sum(1 for f in frames if not any(f))
        uniq = len(set(frames))
        out.update(frames=nf, zero_frames=zero, unique_frames=uniq,
                   nonzero_frac=(nf - zero) / nf, unique_frac=uniq / nf)
    return out


if __name__ == "__main__":
    fw = int(sys.argv[2]) if len(sys.argv) > 2 else None
    print(analyse(sys.argv[1], fw))
