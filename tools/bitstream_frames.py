"""Read-only analysis of Xilinx bitstreams: split FDRI payload into frames,
count zero / duplicate frames, and compare with general-purpose compressors.
Usage: python3 -I tools/bitstream_frames.py <file> [frame_words]

frame_words must be given (101 for 7-series, 93 for UltraScale+, 123 for
UltraScale): the frame length is not stored in 7-series/UltraScale bitstreams.
"""
import bz2
import lzma
import os
import struct
import sys
import zlib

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


def analyse(path, frame_words=None, infer_flr=False):
    data = open(path, "rb").read()
    words = words_after_sync(data)
    if words is None:
        return None
    fdri, writes, mfwr = parse(words)
    out = {"file": os.path.basename(path), "bytes": len(data), "fdri_words": len(fdri), "mfwr": mfwr}
    # Register 11 is FLR (frame length - 1) on Virtex-II/Spartan-3/Virtex-4/5 only;
    # on 7-series and UltraScale it is CBC. So it is read only when the caller
    # says the bitstream is of an older family (review B16).
    flr = [v for r, v in writes if r == 11 and v is not None]
    if frame_words is None and infer_flr and flr:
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
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    fw = int(sys.argv[2]) if len(sys.argv) > 2 else None
    print(analyse(sys.argv[1], fw))


# --------------------------------------------------------------------------- frame-level helpers
def frames_of(path, frame_words):
    """List of frames (tuples of words) of the FDRI payload of a bitstream, in write order."""
    words = words_after_sync(open(path, "rb").read())
    if words is None:
        return []
    fdri, _, _ = parse(words)
    n = len(fdri) // frame_words
    return [tuple(fdri[k * frame_words:(k + 1) * frame_words]) for k in range(n)]


def frame_diff(path_a, path_b, frame_words):
    """Frames that differ between two UNCOMPRESSED full bitstreams of the same device.
    This is the payload of a difference-based partial bitstream from A to B."""
    a, b = frames_of(path_a, frame_words), frames_of(path_b, frame_words)
    n = min(len(a), len(b))
    diff = [k for k in range(n) if a[k] != b[k]]
    runs = sum(1 for i, k in enumerate(diff) if i == 0 or diff[i - 1] != k - 1)
    return {"frames_a": len(a), "frames_b": len(b), "diff_frames": len(diff),
            "diff_frac": len(diff) / n if n else None, "diff_runs": runs,
            # partial bitstream estimate: frame data + one FAR/command header (~8 words)
            # per run + ~30 words of start/end commands; nothing to load if nothing differs
            "diff_bytes_est": 4 * (len(diff) * frame_words + 8 * runs + 30) if diff else 0}


def compressor_sizes(path, frame_words):
    """Bytes of the FDRI payload under several compression schemes from the literature."""
    frames = frames_of(path, frame_words)
    if not frames:
        return {}
    fb = 4 * frame_words
    raw = b"".join(struct.pack(">%dI" % frame_words, *f) for f in frames)
    nz = [k for k, f in enumerate(frames) if any(f)]
    runs = sum(1 for i, k in enumerate(nz) if i == 0 or nz[i - 1] != k - 1)
    uniq = {}
    for f in frames:
        if any(f):
            uniq[f] = uniq.get(f, 0) + 1
    # word-level run-length (value, count) pairs, 2 words per run
    rle_runs, prev = 0, None
    for w in struct.unpack(">%dI" % (len(raw) // 4), raw):
        if w != prev:
            rle_runs += 1
            prev = w
    nzraw = b"".join(struct.pack(">%dI" % frame_words, *frames[k]) for k in nz)
    return {
        "raw": len(raw),
        "zero_frame_removal": len(nz) * fb + runs * 32,            # Sellers 2009 / Tan & DeMara 2006
        "frame_dedup": len(uniq) * fb + len(nz) * 8 + runs * 32,    # MFW-like: unique frames + address list
        "word_rle": rle_runs * 8,                                   # Hauck & Wilson 1999 style
        "zlib9": len(zlib.compress(raw, 9)),
        "lzma9": len(lzma.compress(raw, preset=9)),
        "bz2_9": len(bz2.compress(raw, 9)),
        "zfr_then_zlib": len(zlib.compress(nzraw, 9)) + runs * 32,  # frame removal + LZ (Koch 2009-like)
    }
