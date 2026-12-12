"""S33 - idea 11: floorplans for version updates. How many frames differ between two
revisions, on more revision pairs, pblock fills and two devices than S25?"""
import lib
from studylib import point2, header, failures, resources, lanes_for

META = {
    "id": "S33",
    "title": "حصار برای به‌روزرسانی نسخه‌ها (ایده‌ی ۱۱): frameهای متفاوت بین دو نسخه",
    "flow": "build",
    "question": "آیا pblock و پیاده‌سازی incremental تعداد frameهای متفاوت بین نسخه‌ی ۱ و ۲ را روی تغییرهای بیشتر، دو پرشدگی pblock و دو دیوایس هم کم می‌کنند (گسترش S25)؟",
    "hypotheses": [
        "H1: pblock + incremental کمترین frame متفاوت را در همه‌ی تغییرها و هر دو دیوایس دارد.",
        "H2: pblock پرتر (fill 0.85) frame متفاوت کمتری از pblock کم‌پرتر (fill 0.5) می‌دهد.",
        "H3: بدون incremental، pblock به‌تنهایی frame متفاوت را کم نمی‌کند (S25: آزاد و pblock تازه هر دو بزرگ‌اند).",
    ],
    "independent": "تغییر (۵ نوع) × جایابی (آزاد، pblock fill 0.85، pblock fill 0.5) × پیاده‌سازی (تازه، incremental) × طراحی (۵٪ و ۱۲٪ LUT) × دیوایس (xc7a100t، xc7a200t).",
    "controls": "کلاک ۱۰ ns، گزینه‌های پیش‌فرض، RTL ثابت top2.",
    "measured": "frameهای متفاوت بین دو بیت‌استریم غیرفشرده (tools/bitstream_frames.py frame_diff)، اندازه‌ی فشرده‌ی هر دو نسخه.",
}
DEVICES = ["xc7a100t", "xc7a200t"]
PLACE = [("free", None), ("pb85", {"mode": "slices", "fill": 0.85, "rows_cr": 1}),
         ("pb50", {"mode": "slices", "fill": 0.5, "rows_cr": 1})]


def points(ctx):
    pts = []
    for dev in DEVICES:
        part = ctx.part(dev)
        if not part:
            continue
        luts, _, _ = resources(ctx, part)
        for dn, frac in (("l05", 0.05), ("l12", 0.12)):
            g1 = {"LANES": lanes_for(frac, luts), "HETERO": 1, "SEED": 1}
            changes = [("add_lane", dict(g1, LANES=g1["LANES"] + 1)),
                       ("remove_lane", dict(g1, LANES=g1["LANES"] - 1)),
                       ("add_mult", dict(g1, MULT_LANES=1)),
                       ("add_counter", dict(g1, COUNTER=1)),
                       ("new_seed", dict(g1, SEED=2))]
            for cid, g2 in changes:
                for pm, pb in PLACE:
                    for inc in (0, 1):
                        pid = "%s_%s_%s_%s_%s" % (dev, dn, cid, pm, "incr" if inc else "fresh")
                        pts.append(point2(pid, part, g1, device=dev, clock_period=10, pblock=pb,
                                          pair_generics=g2, pair_incremental=inc,
                                          labels={"device": dev, "design": dn, "change": cid, "placement": pm,
                                                  "impl": "incr" if inc else "fresh"}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u = {r["point"]: r for r in rows if r.get("status") == "OK" and r.get("variant") == "u"}
    tab = []
    for p, r in sorted(u.items()):
        tab.append([r.get("device"), r.get("design"), r.get("change"), r.get("placement"), r.get("impl"),
                    lib.fnum(lib.to_int(r.get("pair_diff_frames"))), lib.pct(lib.to_float(r.get("pair_diff_frac")), 2)])
    L += ["## نتایج", "", lib.md_table(["دیوایس", "طراحی", "تغییر", "جایابی", "پیاده‌سازی", "frame متفاوت", "سهم از کل"], tab), ""]
    # H1: per (device, design, change) the minimum
    L += ["## بررسی فرضیه‌ها", ""]
    groups = {}
    for p, r in u.items():
        groups.setdefault((r.get("device"), r.get("design"), r.get("change")), {})[(r.get("placement"), r.get("impl"))] = \
            lib.to_int(r.get("pair_diff_frames"))
    wins = 0
    n = 0
    for k, v in sorted(groups.items()):
        v = {kk: vv for kk, vv in v.items() if vv is not None}
        if len(v) < 6:
            continue
        n += 1
        best = min(v, key=v.get)
        wins += best[0].startswith("pb") and best[1] == "incr"
        L.append("- %s / %s / %s: کمترین %s frame با %s-%s" % (k[0], k[1], k[2], lib.fnum(v[best]), best[0], best[1]))
    L += ["", "H1: pblock + incremental کمترین بود در %d از %d گروه." % (wins, n), ""]
    return "\n".join(L + failures(rows))
