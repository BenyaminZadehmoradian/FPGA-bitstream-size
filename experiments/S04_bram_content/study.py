"""S04 - effect of block-RAM initial content."""
import lib
from studylib import build_point, header, failures, by_point, verdict, pick, resources, lanes_for

META = {
    "id": "S04",
    "title": "اثر محتوای اولیه‌ی BRAM",
    "flow": "build",
    "question": "محتوای مقداردهی BRAM (صفر، ثابت، شمارنده، پراکنده، تصادفی) چه اثری روی اندازه‌ی بیت‌استریم بدون و با compression دارد؟ BRAM چه سهمی از بیت‌استریم دارد؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده مستقل از تعداد و محتوای BRAM است (frameهای محتوای BRAM همیشه نوشته می‌شوند).",
        "H2: با compression، BRAM با محتوای صفر تقریباً هیچ هزینه‌ای ندارد و BRAM تصادفی بیشترین هزینه را دارد (Duhem 2012؛ Koch 2007).",
        "H3: هزینه‌ی هر BRAM36 تصادفی در بیت‌استریم فشرده تقریباً برابر داده‌ای است که در آن نوشته‌ایم (۱۰۲۴ × ۳۲ بیت = ۴,۰۹۶ بایت؛ بیت‌های parity صفر می‌مانند).",
    ],
    "independent": "حالت محتوای BRAM (zero / const / counter / sparse / random) و تعداد BRAM (۰، ۳۲٪، ۶۴٪).",
    "controls": "دیوایس (xc7a35t یا جایگزین)، منطق ثابت (۱۰ lane)، Vivado، گزینه‌ها.",
    "measured": "اندازه‌ی بدون/با compression، frame غیرصفر، gzip، تعداد BRAM استفاده‌شده.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
MODES = ["zero", "const", "counter", "sparse", "random"]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, brams, _ = resources(ctx, part)
    nb = max(1, int(brams * 0.64))
    # Note: a 0.96*BRAM point (48 banks on xc7a35t) does not fit: Vivado maps a
    # non-power-of-two depth (48K x 32) onto 64 RAMB36. A half-size point is used
    # instead to check whether the content cost scales with the number of BRAMs.
    nb_lo = max(1, nb // 2)
    base = {"LANES": 10, "HETERO": 1, "COUNTER": 1}
    pts = [build_point("nobram", part, dict(base, NBRAM=0), labels={"mode": "none", "nbram": 0}, device=dev)]
    for m in MODES:
        pts.append(build_point("b%d_%s" % (nb, m), part, dict(base, NBRAM=nb),
                               labels={"mode": m, "nbram": nb},
                               mem={"mode": m, "words": nb * 1024, "seed": 40}, device=dev))
    for m in ("zero", "random"):
        pts.append(build_point("b%d_%s" % (nb_lo, m), part, dict(base, NBRAM=nb_lo),
                               labels={"mode": m, "nbram": nb_lo},
                               mem={"mode": m, "words": nb_lo * 1024, "seed": 41}, device=dev))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u, c = by_point(rows, "u"), by_point(rows, "c")
    recs = []
    for p, a in u.items():
        recs.append({"p": p, "mode": a.get("mode"), "nb": lib.to_int(a.get("nbram")),
                     "bram_used": lib.to_float(a.get("bram_used")), "ub": lib.to_int(a["bin_bytes"]),
                     "cb": lib.to_int(c[p]["bin_bytes"]) if p in c else None,
                     "nz": lib.to_float(a.get("nonzero_frac")), "gz": lib.to_float(a.get("gzip"))})
    recs.sort(key=lambda x: (x["nb"] or 0, x["cb"] or 0))
    base = next((x for x in recs if x["mode"] == "none"), None)
    tab = []
    for x in recs:
        d = (x["cb"] - base["cb"]) if (base and x["cb"] and base["cb"]) else None
        tab.append([x["p"], x["mode"], x["nb"], lib.fnum(x["bram_used"], 1), lib.fnum(x["ub"]), lib.fnum(x["cb"]),
                    lib.pct(x["cb"] / x["ub"]) if x["cb"] else "—", lib.fnum(d),
                    lib.fnum(d / x["nb"]) if d is not None and x["nb"] else "—", lib.pct(x["nz"]), lib.pct(x["gz"])])
    L += ["## ۳. نتایج", "",
          lib.md_table(["نقطه", "محتوا", "BRAM (پارامتر)", "BRAM (Vivado)", "بدون comp. (B)", "با comp. (B)",
                        "نسبت", "Δ نسبت به بدون BRAM (B)", "Δ به‌ازای هر BRAM (B)", "frame غیرصفر", "gzip"], tab), ""]
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    h1 = len({x["ub"] for x in recs}) == 1 if len(recs) > 1 else None
    L += ["**H1 – غیرفشرده مستقل از BRAM:** %s" % verdict(h1), ""]
    z = next((x for x in recs if x["mode"] == "zero"), None)
    rnd = [x for x in recs if x["mode"] == "random"]
    if z and rnd and base and z["cb"] and base["cb"]:
        r0 = min(rnd, key=lambda x: x["nb"])
        h2 = (z["cb"] - base["cb"]) < 0.2 * (r0["cb"] - base["cb"])
        L.append("**H2 – صفر ارزان، تصادفی گران:** %s (Δ صفر = %s B، Δ تصادفی = %s B)" % (
            verdict(h2), lib.fnum(z["cb"] - base["cb"]), lib.fnum(r0["cb"] - base["cb"])))
        per = (r0["cb"] - base["cb"]) / r0["nb"]
        h3 = 0.6 * 4096 <= per <= 1.6 * 4096
        L += ["", "**H3 – هزینه‌ی هر BRAM36 تصادفی ≈ ظرفیت آن:** %s (%s B به‌ازای هر BRAM؛ داده‌ی نوشته‌شده در هر بانک = ۴,۰۹۶ B)" % (
            verdict(h3), lib.fnum(per)), ""]
        if r0["ub"]:
            L.append("- سهم محتوای BRAM تصادفی از کل بیت‌استریم غیرفشرده: %s از %s B = %s (مقایسه: Spartan-6 UG380 ۱۶ تا ۲۲٪، Koch ۱۴٪)." % (
                lib.fnum(r0["cb"] - base["cb"]), lib.fnum(r0["ub"]), lib.pct((r0["cb"] - base["cb"]) / r0["ub"])))
            L.append("")
    # ---- usage cost vs content cost
    L += ["## ۵. تحلیل: هزینه‌ی «استفاده» در برابر هزینه‌ی «محتوا»", "",
          "اختلاف اندازه‌ی فشرده دو بخش دارد: (۱) **استفاده** از BRAM (frameهای interconnect ستون BRAM و routing تا آن‌ها) = BRAM صفر − بدون BRAM؛ "
          "(۲) **محتوا** = BRAM تصادفی − BRAM صفر با همان تعداد.", ""]
    ut = []
    for nbv in sorted({x["nb"] for x in recs if x["nb"]}):
        zz = next((x for x in recs if x["nb"] == nbv and x["mode"] == "zero"), None)
        rr = next((x for x in recs if x["nb"] == nbv and x["mode"] == "random"), None)
        if zz and rr and base and zz["cb"] and rr["cb"]:
            use = zz["cb"] - base["cb"]; cont = rr["cb"] - zz["cb"]
            ut.append([nbv, lib.fnum(use), lib.fnum(use / nbv), lib.fnum(cont), lib.fnum(cont / nbv),
                       lib.fnum(cont / 404, 0)])
    if ut:
        L += [lib.md_table(["BRAM", "هزینه‌ی استفاده (B)", "به‌ازای هر BRAM", "هزینه‌ی محتوا (B)", "به‌ازای هر BRAM",
                            "معادل frame (۴۰۴ B)"], ut), "",
              "- اگر هزینه‌ی محتوا به‌ازای هر BRAM با دو برابر شدن تعداد BRAM **کم شود**، یعنی هزینه به **frameهای ستون BRAM** بسته است، نه به خود BRAM: "
              "هر frame محتوای BRAM بین چند بلوک مشترک است و با اولین بیت غیرصفر کل frame (۴۰۴ بایت) باید نوشته شود.",
              "- حالت‌های `sparse` و `random` اگر اندازه‌ی فشرده‌ی یکسان دارند، یعنی MFW فقط «صفر یا تکراری بودن کل frame» را می‌بیند و آنتروپی داخل frame برایش مهم نیست (gzip تفاوت را نشان می‌دهد).", ""]
    L += ["## ۶. جمع‌بندی", "",
          "- این مطالعه جدا می‌کند که چه مقدار از تغییر اندازه‌ی فشرده فقط از **داده‌ی** حافظه می‌آید، نه از منطق.", ""]
    return "\n".join(L + failures(rows))
