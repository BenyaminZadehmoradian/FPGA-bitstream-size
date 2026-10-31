"""S25 - two revisions of a design: how many frames change? (difference-based reconfiguration cost)"""
import lib
from studylib import (point2, header, failures, pick, resources, lanes_for, DEV7)

META = {
    "id": "S25",
    "title": "دو نسخه‌ی یک طراحی: چند frame عوض می‌شود؟ (هزینه‌ی بازپیکربندی مبتنی بر تفاوت)",
    "flow": "build",
    "question": "وقتی طراحی کمی تغییر می‌کند (یک lane بیشتر، یک ضرب‌کننده، یا seed دیگر)، بیت‌استریم جدید در چند frame با قبلی فرق دارد؟ جایابی آزاد، pblock هم‌تراز و پیاده‌سازی incremental (`read_checkpoint -incremental`) چه اثری روی این تعداد دارند؟ این تعداد همان اندازه‌ی partial مبتنی بر تفاوت (difference-based) است.",
    "hypotheses": [
        "H1: با جایابی آزاد و پیاده‌سازی تازه، حتی یک تغییر کوچک بخش بزرگی از frameهای استفاده‌شده را عوض می‌کند (جایابی کل طراحی جابه‌جا می‌شود).",
        "H2: پیاده‌سازی incremental تعداد frameهای متفاوت را به‌شدت کم می‌کند.",
        "H3: pblock هم‌تراز frameهای متفاوت را به داخل ناحیه‌ی pblock محدود می‌کند (کمتر از حالت آزاد).",
        "H4: کمترین تفاوت با pblock + incremental است.",
    ],
    "independent": "نوع تغییر (افزودن یک lane، افزودن یک ضرب‌کننده، seed دیگر) × جایابی (آزاد، pblock) × پیاده‌سازی (تازه، incremental) × طراحی (۵٪ و ۱۲٪ LUT).",
    "controls": "دیوایس xc7a100t، کلاک ۱۰ ns، گزینه‌های پیش‌فرض.",
    "measured": "frameهای متفاوت بین دو بیت‌استریم غیرفشرده، تعداد run، اندازه‌ی تخمینی partial تفاوت، اندازه‌ی فشرده‌ی هر دو نسخه.",
}
DEVICES = DEV7


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for dn, frac in (("l05", 0.05), ("l12", 0.12)):
        g1 = {"LANES": lanes_for(frac, luts), "HETERO": 1, "SEED": 1}
        changes = [("add_lane", dict(g1, LANES=g1["LANES"] + 1)),
                   ("add_mult", dict(g1, MULT_LANES=1)),
                   ("new_seed", dict(g1, SEED=2))]
        for cid, g2 in changes:
            for pm, pb in (("free", None), ("pb", {"mode": "slices", "fill": 0.7, "rows_cr": 1})):
                for inc in (0, 1):
                    pid = "%s_%s_%s_%s" % (dn, cid, pm, "incr" if inc else "fresh")
                    pts.append(point2(pid, part, g1, device=dev, clock_period=10, pblock=pb,
                                      pair_generics=g2, pair_incremental=inc,
                                      labels={"design": dn, "change": cid, "placement": pm, "impl": "incr" if inc else "fresh"}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    pts = {}
    for r in rows:
        if r.get("status") == "OK" and r.get("variant") == "u":
            pts[r["point"]] = r
    c2 = {r["point"]: r for r in rows if r.get("status") == "OK" and r.get("variant") == "p2c"}
    c1 = {r["point"]: r for r in rows if r.get("status") == "OK" and r.get("variant") == "c"}
    tab = []
    for p, r in sorted(pts.items()):
        nz = lib.to_float(r.get("nonzero_frac"))
        frames = lib.to_float(r.get("pair_frames_a"))
        df = lib.to_int(r.get("pair_diff_frames"))
        tab.append([r.get("design"), r.get("change"), r.get("placement"), r.get("impl"),
                    lib.fnum(df), lib.pct(lib.to_float(r.get("pair_diff_frac")), 2),
                    lib.pct(df / (nz * frames), 1) if df is not None and nz and frames else "—",
                    lib.fnum(r.get("pair_diff_runs")), lib.fnum(r.get("pair_diff_bytes_est")),
                    lib.fnum(c1.get(p, {}).get("bin_bytes")), lib.fnum(c2.get(p, {}).get("bin_bytes"))])
    L += ["## ۳. نتایج", "",
          lib.md_table(["طراحی", "تغییر", "جایابی", "پیاده‌سازی", "frame متفاوت", "سهم از کل", "سهم از frameهای غیرصفر نسخه‌ی ۱",
                        "run", "partial تفاوت (B، تخمین)", "فشرده‌ی نسخه‌ی ۱", "فشرده‌ی نسخه‌ی ۲"], tab), ""]
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    def get(d, c, pm, im):
        return lib.to_int(pts.get("%s_%s_%s_%s" % (d, c, pm, im), {}).get("pair_diff_frames"))
    for d in ("l05", "l12"):
        for c in ("add_lane", "add_mult", "new_seed"):
            v = {(pm, im): get(d, c, pm, im) for pm in ("free", "pb") for im in ("fresh", "incr")}
            if None in v.values():
                continue
            L.append("- %s / %s: آزاد-تازه %s، آزاد-incremental %s، pblock-تازه %s، pblock-incremental %s frame" % (
                d, c, lib.fnum(v[("free", "fresh")]), lib.fnum(v[("free", "incr")]), lib.fnum(v[("pb", "fresh")]), lib.fnum(v[("pb", "incr")])))
    L += ["", "- H2: ستون incremental در برابر تازه؛ H3: pblock در برابر آزاد؛ H4: کمینه در pblock-incremental.", ""]
    return "\n".join(L + failures(rows))
