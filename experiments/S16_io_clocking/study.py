"""S16 - I/O count, I/O standard, clocking resources and unused-pin settings."""
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations,
                      generic_checks, lanes_for, STD_VARIANTS, COMPRESS)

META = {
    "id": "S16",
    "title": "I/O، استاندارد I/O، منابع کلاک و پایه‌های استفاده‌نشده",
    "flow": "build",
    "question": "تعداد و تنظیم پایه‌های I/O، تعداد کلاک‌های سراسری و MMCM، و تنظیم پایه‌های استفاده‌نشده چقدر روی اندازه‌ی فشرده اثر دارند؟",
    "hypotheses": [
        "H1: اندازه‌ی غیرفشرده ثابت است.",
        "H2: هر پایه‌ی I/O استفاده‌شده frameهای ستون IOB را غیرصفر می‌کند؛ اندازه‌ی فشرده با تعداد پایه رشد می‌کند.",
        "H3: استاندارد I/O و DRIVE/SLEW اثر کوچکی دارند (همان frameها با مقدار دیگر).",
        "H4: هر کلاک سراسری (BUFG) و MMCM frameهای ستون کلاک و HCLK را لمس می‌کند و اندازه را بالا می‌برد.",
        "H5: UNUSEDPIN (Pulldown/Pullup/Pullnone) اندازه‌ی فشرده را تغییر می‌دهد چون تنظیم همه‌ی پایه‌های استفاده‌نشده در frameهای IOB نوشته می‌شود.",
    ],
    "independent": "IO_W (۱ تا ۹۶ پایه‌ی ورودی + همان تعداد خروجی)، IOSTANDARD، DRIVE، SLEW، PULLTYPE، IOB packing، NCLK (۱ تا ۱۶ دامنه)، MMCM، UNUSEDPIN.",
    "controls": "منطق (۱۰٪ LUT ناهمگن)، دیوایس با پکیج بزرگ، کلاک ۱۰ ns.",
    "measured": "تعداد پورت/IBUF/OBUF/BUFG/MMCM، ستون×CR، اندازه‌ی بدون/با compression.",
}
DEVICES = ["xc7a100t", "xc7a75t", "xc7a50t", "xc7a35t"]
PKG_PREF = ["fgg676", "fgg484", "csg324"]
IOW = [1, 8, 32, 64, 96]
PORTS = "[get_ports {din[*] dout[*]}]"
IOSTD = [("LVCMOS33", []), ("LVCMOS25", []), ("LVCMOS18", []), ("LVCMOS15", []), ("LVCMOS12", []),
         ("LVCMOS33_d4", ["set_property DRIVE 4 [get_ports {dout[*]}]"]),
         ("LVCMOS33_d16", ["set_property DRIVE 16 [get_ports {dout[*]}]"]),
         ("LVCMOS33_fast", ["set_property SLEW FAST [get_ports {dout[*]}]"]),
         ("LVCMOS33_pullup", ["set_property PULLTYPE PULLUP [get_ports {din[*]}]"]),
         ("LVCMOS33_iob", ["set_property IOB TRUE [get_ports {din[*] dout[*]}]"])]
NCLK = [1, 2, 4, 8, 16]


def points(ctx):
    part = dev = None
    for d in DEVICES:
        for pk in PKG_PREF:
            p = ctx.part(d, package=pk)
            if p:
                part, dev = p, d
                break
        if part:
            break
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    io_avail = lib.to_int(ctx.info(part).get("io_pin_count")) or 200
    lanes = lanes_for(0.10, luts)
    pts = []
    for w in IOW:
        if 2 * w + 1 > 0.9 * io_avail:
            continue
        var = list(STD_VARIANTS)
        if w == 32:
            var += [("c_unused_pullup", dict(COMPRESS, **{"BITSTREAM.CONFIG.UNUSEDPIN": "Pullup"})),
                    ("c_unused_pullnone", dict(COMPRESS, **{"BITSTREAM.CONFIG.UNUSEDPIN": "Pullnone"})),
                    ("u_unused_pullnone", {"BITSTREAM.GENERAL.COMPRESS": "FALSE", "BITSTREAM.CONFIG.UNUSEDPIN": "Pullnone"})]
        pts.append(point2("io_w%02d" % w, part, {"LANES": lanes, "HETERO": 1, "IO_W": w}, variants=var,
                          device=dev, clock_period=10, labels={"group": "io_count", "io_w": w},
                          xdc_lines=["set_property IOSTANDARD LVCMOS33 " + PORTS]))
    for sid, extra in IOSTD:
        std = sid.split("_")[0]
        pts.append(point2("iostd_%s" % sid, part, {"LANES": lanes, "HETERO": 1, "IO_W": 32}, device=dev,
                          clock_period=10, labels={"group": "iostandard", "io_w": 32, "iostd": sid},
                          xdc_lines=["set_property IOSTANDARD %s %s" % (std, PORTS)] + extra))
    for n in NCLK:
        pts.append(point2("nclk_%02d" % n, part, {"LANES": lanes, "HETERO": 1, "NCLK": n}, device=dev,
                          clock_period=10, labels={"group": "clocks", "nclk": n, "mmcm": 0}))
    for n in (2, 5):
        pts.append(point2("mmcm_nclk%02d" % n, part, {"LANES": lanes, "HETERO": 1, "NCLK": n, "MMCM": 1},
                          device=dev, clock_period=10, labels={"group": "clocks", "nclk": n, "mmcm": 1}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## ۳. نتایج", ""]
    for g, keys in (("io_count", ["io_w", "m_ports"]), ("iostandard", ["iostd"]), ("clocks", ["nclk", "mmcm", "m_bufg"])):
        xs = [x for x in recs if x["a"].get("group") == g]
        if not xs:
            continue
        base = min((x for x in xs if x["cb"]), key=lambda x: x["cb"], default=None)
        for x in xs:
            if base and x["cb"]:
                x["delta"] = x["cb"] / float(base["cb"]) - 1
        L += ["### %s" % g, "", ofat_table(xs, keys), ""] + correlations(xs) + generic_checks(xs) + [""]
    io = sorted((x for x in recs if x["a"].get("group") == "io_count" and x["cb"]), key=lambda x: lib.to_int(x["a"]["io_w"]))
    if len(io) >= 3:
        fit = lib.linfit([2 * lib.to_float(x["a"]["io_w"]) for x in io], [x["cb"] for x in io])
        if fit:
            L.append("- **H2**: اندازه‌ی فشرده ≈ %s + %s × (تعداد پایه) بایت (R² = %.3f)" % (lib.fnum(fit[0]), lib.fnum(fit[1]), fit[2]))
    ck = sorted((x for x in recs if x["a"].get("group") == "clocks" and x["a"].get("mmcm") in ("0", 0) and x["cb"]),
                key=lambda x: lib.to_int(x["a"]["nclk"]))
    if len(ck) >= 3:
        fit = lib.linfit([lib.to_float(x["a"]["nclk"]) for x in ck], [x["cb"] for x in ck])
        if fit:
            L.append("- **H4**: اندازه‌ی فشرده ≈ %s + %s × (تعداد کلاک) بایت (R² = %.3f)" % (lib.fnum(fit[0]), lib.fnum(fit[1]), fit[2]))
    w32 = [r for r in rows if r.get("point") == "io_w32" and r.get("status") == "OK"]
    if w32:
        L += ["", "**H5 – UNUSEDPIN (همان طراحی مسیریابی‌شده):**", "",
              lib.md_table(["variant", "خواص", "اندازه (B)", "md5"],
                           [[r["variant"], r.get("variant_props", "")[:70], lib.fnum(r.get("bin_bytes")), r.get("bin_md5", "")[:8]] for r in w32]), ""]
    return "\n".join(L + failures(rows))
