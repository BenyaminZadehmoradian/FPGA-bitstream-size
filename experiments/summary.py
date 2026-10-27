"""Cross-study summary: reads every study's results.csv (read-only) and writes
experiments/SUMMARY.md. Studies stay independent; this file only juxtaposes them."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "common"))
import lib  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def rows_of(study):
    return lib.read_csv(os.path.join(study.DIR, "results", "results.csv"))


def ok(rows, variant=None):
    return [r for r in rows if r.get("status") == "OK" and (variant is None or r.get("variant") == variant)
            and r.get("kind", "full") == "full"]


def main(studies):
    S = {s.META["id"]: s for s in studies}
    R = {k: rows_of(s) for k, s in S.items()}
    L = ["# جمع‌بندی همه‌ی مطالعه‌ها", "",
         "> این فایل با `python3 experiments/run.py summary` از `results.csv` هر مطالعه ساخته می‌شود. "
         "هر مطالعه جدا اجرا و جدا گزارش شده است؛ این‌جا فقط اعداد کلیدی کنار هم قرار گرفته‌اند.", "",
         "## وضعیت مطالعه‌ها", ""]
    st = []
    for k, s in sorted(S.items()):
        rows = R[k]
        n = len({r.get("point") for r in rows}); n_ok = len({r.get("point") for r in rows if r.get("status") == "OK"})
        rep = os.path.relpath(os.path.join(s.DIR, "results", "report.md"), HERE)
        st.append([k, s.META["title"], "%d/%d" % (n_ok, n) if rows else "اجرا نشده",
                   "[report](%s)" % rep if os.path.isfile(os.path.join(s.DIR, "results", "report.md")) else "—"])
    L += [lib.md_table(["مطالعه", "عنوان", "نقاط موفق", "گزارش"], st), ""]

    L += ["## سؤال ۱: یک FPGA، RTL متفاوت → اندازه و زمان عوض می‌شود؟", ""]
    u = ok(R.get("S01", []), "u"); c = ok(R.get("S01", []), "c")
    if u:
        sizes = sorted({lib.to_int(r["bin_bytes"]) for r in u})
        L.append("- S01، بدون compression: %d طراحی → %d اندازه‌ی متمایز (%s B)." % (
            len(u), len(sizes), ", ".join(lib.fnum(x) for x in sizes)))
    if c:
        cs = [lib.to_int(r["bin_bytes"]) for r in c]
        L.append("- S01، با compression: %s تا %s B (%.2f×)." % (lib.fnum(min(cs)), lib.fnum(max(cs)), max(cs) / min(cs)))
    c6 = ok(R.get("S06", []), "c")
    if len(c6) > 1:
        cs6 = [lib.to_int(r["bin_bytes"]) for r in c6]
        L.append("- S06 (کف نویز پیاده‌سازی، همان RTL): CV = %s، بازه %s." % (
            lib.pct(lib.stdev(cs6) / lib.mean(cs6), 2), lib.pct((max(cs6) - min(cs6)) / min(cs6), 2)))
        if c:
            cs = [lib.to_int(r["bin_bytes"]) for r in c]
            L.append("  → اختلاف ناشی از RTL در S01 (%s) در برابر نویز (%s)." % (
                lib.pct((max(cs) - min(cs)) / min(cs), 1), lib.pct((max(cs6) - min(cs6)) / min(cs6), 2)))
    u3 = ok(R.get("S03", []), "u"); c3 = {r["point"]: r for r in ok(R.get("S03", []), "c")}
    for style in ("homo", "hetero"):
        s = [r for r in u3 if r.get("style") == style and r["point"] in c3]
        if len(s) >= 3:
            r_ = lib.pearson([lib.to_float(x.get("lut_pct")) for x in s],
                             [lib.to_int(c3[x["point"]]["bin_bytes"]) / lib.to_int(x["bin_bytes"]) for x in s])
            L.append("- S03 (%s): r(LUT٪، نسبت compression) = %s" % (style, "%.3f" % r_ if r_ is not None else "—"))
    L.append("")

    L += ["## سؤال ۲: نصف منابع → نصف اندازه؟", ""]
    u2 = ok(R.get("S02", []), "u")
    if u2:
        groups = {}
        for r in u2:
            groups.setdefault(r["bin_bytes"], []).append(r.get("device") or r["point"])
        multi = [", ".join(v) for v in groups.values() if len(v) > 1]
        L.append("- S02: %d دیوایس، %d اندازه‌ی متمایز؛ گروه‌های هم‌دای: %s" % (
            len(u2), len(groups), "؛ ".join(multi) if multi else "—"))
        match = [r for r in u2 if r.get("match_doc") not in ("", None)]
        L.append("- برابری با سند: %d از %d" % (sum(1 for r in match if r["match_doc"] == "1"), len(match)))
    L.append("")

    L += ["## سؤال ۳: زمان کانفیگ", ""]
    if R.get("S08"):
        L.append("- S08: جدول مدل زمان و خروجی `calc_config_time` در گزارش S08.")
    if R.get("S09"):
        L.append("- S09: اندازه‌گیری واقعی روی برد در گزارش S09.")
    o7 = [r for r in R.get("S07", []) if r.get("status") == "OK" and r.get("kind") == "partial"]
    if o7:
        byp = {}
        for r in o7:
            byp.setdefault(r["point"], set()).add(r["bin_bytes"])
        L.append("- S07 (DFX): اندازه‌ی partial در هر pblock: %s" % "؛ ".join(
            "%s: %s" % (k, ", ".join(lib.fnum(x) for x in sorted(v, key=int))) for k, v in sorted(byp.items())))
    L.append("")
    with open(os.path.join(HERE, "SUMMARY.md"), "w") as f:
        f.write("\n".join(L))
    print("[summary] experiments/SUMMARY.md")
