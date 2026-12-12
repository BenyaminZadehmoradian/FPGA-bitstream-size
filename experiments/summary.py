"""Cross-study summary: reads every study's results.csv (read-only) and writes
results/SUMMARY.md. Studies stay independent; this file only juxtaposes them.

Each study is read from its local run folder (experiments/SNN_*/results/) when
that exists, otherwise from the published copy (results/SNN_*/)."""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "common"))
import lib  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


PUB = os.path.join(os.path.dirname(HERE), "results")


def res_dir(study):
    local = os.path.join(study.DIR, "results")
    if os.path.isfile(os.path.join(local, "results.csv")):
        return local
    return os.path.join(PUB, os.path.basename(study.DIR))


def rows_of(study):
    p = os.path.join(res_dir(study), "results.csv")
    return lib.read_csv(p) if os.path.isfile(p) else []


def _csv(path):
    if not os.path.isfile(path):
        return []
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def ok(rows, variant=None):
    return [r for r in rows if r.get("status") == "OK" and (variant is None or r.get("variant") == variant)
            and r.get("kind", "full") == "full"]


def main(studies):
    S = {s.META["id"]: s for s in studies}
    R = {k: rows_of(s) for k, s in S.items()}
    L = ["# Summary of all studies", "",
         "> This file is built with `python3 experiments/run.py summary` from the `results.csv` of each study. "
         "Each study was run and reported separately; here only the key numbers are placed side by side.", "",
         "## Status of the studies", ""]
    st = []
    for k, s in sorted(S.items()):
        rows = R[k]
        n = len({r.get("point") for r in rows}); n_ok = len({r.get("point") for r in rows if r.get("status") == "OK"})
        rp = os.path.join(res_dir(s), "report.md")
        rep = os.path.relpath(rp, PUB)
        st.append([k, s.META["title"], "%d/%d" % (n_ok, n) if rows else "not run",
                   "[report](%s)" % rep if os.path.isfile(rp) else "—"])
    # studies that are not run.py study modules
    if os.path.isfile(os.path.join(PUB, "S27_compressors", "report.md")):
        n27 = len(_csv(os.path.join(PUB, "S27_compressors", "compressors.csv")))
        st.append(["S27", "Compressors from the literature on the generated bitstreams (`run.py compressors`)",
                   "%d bitstreams" % n27, "[report](S27_compressors/report.md)"])
    ev = _csv(os.path.join(PUB, "S28_cafe_evaluation", "eval.csv"))
    if ev:
        st.append(["S28", "Evaluation of the cafe framework (`cafe/eval/evaluate.py`)", "%d pairs" % len(ev),
                   "[README](S28_cafe_evaluation/README.md)"])
    L += [lib.md_table(["Study", "Title", "Successful points", "Report"], st), ""]

    L += ["## Question 1: one FPGA, different RTL → do size and time change?", ""]
    u = ok(R.get("S01", []), "u"); c = ok(R.get("S01", []), "c")
    if u:
        sizes = sorted({lib.to_int(r["bin_bytes"]) for r in u})
        L.append("- S01, without compression: %d designs → %d distinct sizes (%s B)." % (
            len(u), len(sizes), ", ".join(lib.fnum(x) for x in sizes)))
    if c:
        cs = [lib.to_int(r["bin_bytes"]) for r in c]
        L.append("- S01, with compression: %s to %s B (%.2f×)." % (lib.fnum(min(cs)), lib.fnum(max(cs)), max(cs) / min(cs)))
    c6 = ok(R.get("S06", []), "c")
    if len(c6) > 1:
        cs6 = [lib.to_int(r["bin_bytes"]) for r in c6]
        L.append("- S06 (implementation noise floor, same RTL): CV = %s, range %s." % (
            lib.pct(lib.stdev(cs6) / lib.mean(cs6), 2), lib.pct((max(cs6) - min(cs6)) / min(cs6), 2)))
        if c:
            cs = [lib.to_int(r["bin_bytes"]) for r in c]
            L.append("  → difference caused by the RTL in S01 (%s) against noise (%s)." % (
                lib.pct((max(cs) - min(cs)) / min(cs), 1), lib.pct((max(cs6) - min(cs6)) / min(cs6), 2)))
    u3 = ok(R.get("S03", []), "u"); c3 = {r["point"]: r for r in ok(R.get("S03", []), "c")}
    for style in ("homo", "hetero"):
        s = [r for r in u3 if r.get("style") == style and r["point"] in c3]
        if len(s) >= 3:
            r_ = lib.pearson([lib.to_float(x.get("lut_pct")) for x in s],
                             [lib.to_int(c3[x["point"]]["bin_bytes"]) / lib.to_int(x["bin_bytes"]) for x in s])
            L.append("- S03 (%s): r(LUT%%, compression ratio) = %s" % (style, "%.3f" % r_ if r_ is not None else "—"))
    L.append("")

    L += ["## Question 2: half the resources → half the size?", ""]
    u2 = ok(R.get("S02", []), "u")
    if u2:
        groups = {}
        for r in u2:
            dev = r.get("device") or r["point"]
            g = groups.setdefault(r["bin_bytes"], [])
            if dev not in g:   # one device in two packages appears once (review D4)
                g.append(dev)
        multi = [", ".join(v) for v in groups.values() if len(v) > 1]
        L.append("- S02: %d parts (%d devices), %d distinct sizes; shared-die groups: %s" % (
            len(u2), len({r.get("device") for r in u2}), len(groups), "; ".join(multi) if multi else "—"))
        match = [r for r in u2 if r.get("match_doc") not in ("", None)]
        L.append("- Equal to the documentation: %d of %d" % (sum(1 for r in match if r["match_doc"] == "1"), len(match)))
    L.append("")

    L += ["## Question 3: configuration time", ""]
    if R.get("S08"):
        L.append("- S08: model time table and `calc_config_time` output in the S08 report.")
    if R.get("S09"):
        L.append("- S09: real measurement on a board in the S09 report.")
    o7 = [r for r in R.get("S07", []) if r.get("status") == "OK" and r.get("kind") == "partial"]
    if o7:
        byp = {}
        for r in o7:
            byp.setdefault(r["point"], set()).add(r["bin_bytes"])
        L.append("- S07 (DFX): partial size in each pblock: %s" % "; ".join(
            "%s: %s" % (k, ", ".join(lib.fnum(x) for x in sorted(v, key=int))) for k, v in sorted(byp.items())))
    L.append("")

    L += ["## Configuration-aware floorplanning (S10, S23, S24, S28)", ""]
    for sid, lbl in (("S10", "S10"), ("S23", "S23"), ("S24", "S24")):
        if R.get(sid):
            L.append("- %s: %d points; details in the report of that study." % (lbl, len({r.get("point") for r in R[sid]})))
    if ev:
        sv = [lib.to_float(r["cafe_saving_pct"]) for r in ev]
        bd = [lib.to_float(r["bestdir_saving_pct"]) for r in ev]
        L.append("- S28 (cafe): %d pairs; saving of the selected run %s%% (Vivado's own best directive %s%%)." % (
            len(ev), "%.1f" % lib.mean(sv), "%.1f" % lib.mean(bd)))
        rea = os.path.join(PUB, "S28_cafe_evaluation", "reanalysis.md")
        if os.path.isfile(rea):
            L.append("  Mean of the fresh replicates (without selection effect), multiple tests and the predictive power of the analytic model within each design: "
                     "[`S28_cafe_evaluation/reanalysis.md`](S28_cafe_evaluation/reanalysis.md).")
    L.append("")
    os.makedirs(PUB, exist_ok=True)
    with open(os.path.join(PUB, "SUMMARY.md"), "w") as f:
        f.write("\n".join(L))
    print("[summary] results/SUMMARY.md")
