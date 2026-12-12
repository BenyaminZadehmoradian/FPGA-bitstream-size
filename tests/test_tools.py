"""Tests of the bitstream parser and the experiments library (no Vivado)."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments" / "common"))

import bitstream_frames as bf  # noqa: E402
import lib  # noqa: E402

FW = 101


def type1(op, reg, cnt):
    return (1 << 29) | (op << 27) | (reg << 13) | cnt


def type2(op, cnt):
    return (2 << 29) | (op << 27) | cnt


def make_bitstream(frames, mfwr=0):
    """Dummy words + sync + Type-1 FDRI header (count 0) + Type-2 payload."""
    words = [0xFFFFFFFF] * 4
    body = [type1(2, 4, 1), 0x7]                       # CMD write
    for _ in range(mfwr):
        body += [type1(2, 10, 2), 0, 0]                 # MFWR
    payload = [w for f in frames for w in f]
    body += [type1(2, 2, 0), type2(2, len(payload))] + payload
    raw = struct.pack(">%dI" % len(words), *words) + bf.SYNC + struct.pack(">%dI" % len(body), *body)
    return raw


def frames20():
    z = (0,) * FW
    a = tuple(range(1, FW + 1))
    b = tuple(range(1000, 1000 + FW))
    c = tuple([7] * FW)
    # 10 zero frames, unique non-zero: a, b, c and 4 more distinct, with repeats
    extra = [tuple([k] * (FW - 1) + [k + 1]) for k in range(20, 24)]
    return [z] * 10 + [a, a, b, b, c, c] + extra


def test_parse_counts(tmp_path):
    p = tmp_path / "x.bin"
    p.write_bytes(make_bitstream(frames20(), mfwr=3))
    r = bf.analyse(p, FW)
    assert r["frames"] == 20 and r["zero_frames"] == 10
    assert r["unique_frames"] == 1 + 3 + 4          # zero frame + a,b,c + 4 extra
    assert r["mfwr"] == 3


def test_bit_swapped_input(tmp_path):
    raw = make_bitstream(frames20())
    swapped = raw.translate(bf._REV)
    p = tmp_path / "s.bin"
    p.write_bytes(swapped)
    assert bf.analyse(p, FW)["frames"] == 20


def test_frame_length_not_guessed_from_cbc(tmp_path):
    # register 11 is CBC on 7-series: never use it unless asked (B16)
    raw = make_bitstream(frames20())
    p = tmp_path / "x.bin"
    p.write_bytes(raw)
    assert bf.analyse(p)["frame_words"] is None


def test_frame_diff(tmp_path):
    fa, fb = frames20(), frames20()
    fb[3] = tuple([9] * FW)
    pa, pb = tmp_path / "a.bin", tmp_path / "b.bin"
    pa.write_bytes(make_bitstream(fa))
    pb.write_bytes(make_bitstream(fb))
    d = bf.frame_diff(pa, pb, FW)
    assert d["diff_frames"] == 1 and d["diff_runs"] == 1
    same = bf.frame_diff(pa, pa, FW)
    assert same["diff_frames"] == 0 and same["diff_bytes_est"] == 0       # B16


def test_frame_words_families():
    assert lib.frame_words("xc7a100tcsg324-1") == 101
    assert lib.frame_words("xa7a50t") == 101
    assert lib.frame_words("xczu3eg-sbva484-1-e") == 93
    assert lib.frame_words("xcu55c-fsvh2892-2L-e") == 93            # B19
    assert lib.frame_words("xcku040") == 123


def test_tcl_quote_is_cafes():
    assert lib.tcl_quote(3) == "3"
    assert lib.tcl_quote("}{") == "\\}\\{"
    assert lib.tcl_quote({"a": [1, "x y"]}) == "{a {1 {x y}}}"


def test_literature_analysis_reproduces(tmp_path):
    """analyze.py regenerates results/analysis.txt byte for byte from data/."""
    import shutil
    import subprocess
    ref = (ROOT / "literature_analysis" / "results" / "analysis.txt").read_bytes()
    work = tmp_path / "repo"
    shutil.copytree(ROOT / "data", work / "data")
    shutil.copytree(ROOT / "literature_analysis", work / "literature_analysis")
    subprocess.run([sys.executable, str(work / "literature_analysis" / "analyze.py")], cwd=work,
                   capture_output=True, check=True)
    assert (work / "literature_analysis" / "results" / "analysis.txt").read_bytes() == ref


# ---------------------------------------------------------------- review re-analysis (M1-M4, M7)
def test_reanalysis_reproduces_review_numbers(tmp_path):
    """The published S28 data must give the numbers quoted in the docs."""
    import shutil
    sys.path.insert(0, str(ROOT))
    from cafe.eval import reanalyze
    src = ROOT / "results" / "S28_cafe_evaluation"
    dst = tmp_path / "s28"
    dst.mkdir()
    for name in ("eval.csv", "noise_runs.csv", "noise_v1.csv", "ablate.csv"):
        shutil.copy(src / name, dst / name)
    shutil.copytree(src / "runs", dst / "runs")
    reanalyze.main(str(dst))
    text = (dst / "reanalysis.md").read_text()
    assert "**6 of 33**" in text            # cheapest estimate = smallest result
    assert "**18 of 33**" in text           # WNS below baseline
    assert "**26 of 33**" in text and "**21 of 33**" in text   # Holm, Bonferroni on raw replicates
    assert "**21.25%**" in text             # fresh replicates only


def test_group_kfold_keeps_designs_together():
    sys.path.insert(0, str(ROOT / "experiments" / "ml"))
    import analyze
    groups = ["a"] * 5 + ["b"] * 3 + ["c"] * 4 + ["d"] * 2 + ["e"] * 6
    folds = analyze.folds_group_k(groups, 3)
    assert sorted(i for f in folds for i in f) == list(range(len(groups)))
    for f in folds:
        for g in set(groups[i] for i in f):
            assert all(groups[i] != g for o in folds if o is not f for i in o)


def test_us_dsp_fix():
    sys.path.insert(0, str(ROOT / "experiments" / "ml"))
    import analyze
    row = {"part": "xczu3eg-sbva484-1-e", "dsp_used": "16", "s_dsp": "144", "m_dsp": "144"}
    assert analyze.fix_us_dsp(row) == {"s_dsp": 16.0, "m_dsp": 16.0}
    assert analyze.fix_us_dsp({"part": "xc7a100tcsg324-1", "dsp_used": "16", "s_dsp": "16"}) == {}
