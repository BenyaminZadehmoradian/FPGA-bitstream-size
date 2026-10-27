"""S08 - configuration time: Vivado calc_config_time + datasheet model from measured sizes."""
import lib
from studylib import build_point, header, failures, ok_rows, verdict, lanes_for, resources

META = {
    "id": "S08",
    "title": "زمان کانفیگ: مدل datasheet و `calc_config_time`",
    "flow": "build",
    "question": "با اندازه‌های واقعی همین طراحی، زمان کانفیگ کامل برای رابط‌های مختلف چقدر است، و compression چه سهمی از آن را کم می‌کند وقتی بخش ثابت (`TPL`) را هم حساب کنیم؟",
    "hypotheses": [
        "H1: بدون compression، زمان کانفیگ برای همه‌ی طراحی‌های یک دیوایس یکسان است (چون اندازه یکسان است) — از S01 نتیجه می‌شود و این‌جا با `calc_config_time` چک می‌شود.",
        "H2: سود زمانی compression از سود اندازه‌ای کمتر است، چون `TPL` ثابت است؛ و هر چه رابط سریع‌تر باشد، این اختلاف بیشتر می‌شود.",
        "H3: `calc_config_time` (اگر در این نسخه‌ی Vivado موجود باشد) با مدل `TPL + bits/(width × f)` سازگار است.",
    ],
    "independent": "دیوایس × variant (بدون/با compression، SPI x1/x4).",
    "controls": "RTL (۳۰٪ LUT ناهمگن + شمارنده)، Vivado، directiveها.",
    "measured": "اندازه‌ی بیت‌استریم، خروجی خام `calc_config_time` در vivado.log، زمان مدل‌شده برای رابط‌ها.",
}
DEVICES = ["xc7a35t", "xc7a100t", "xc7a200t", "xc7z020", "xc7k160t", "xcau25p", "xcku3p", "xczu3eg"]
VARIANTS = [("u", {"BITSTREAM.GENERAL.COMPRESS": "FALSE"}),
            ("c", {"BITSTREAM.GENERAL.COMPRESS": "TRUE"}),
            ("u_spi4", {"BITSTREAM.GENERAL.COMPRESS": "FALSE", "BITSTREAM.CONFIG.SPI_BUSWIDTH": "4"}),
            ("c_spi4", {"BITSTREAM.GENERAL.COMPRESS": "TRUE", "BITSTREAM.CONFIG.SPI_BUSWIDTH": "4"})]
CCT_ARGS = [[], ["-verbose"]]
MISSING = []

# interface name, bus width, clock (Hz) - maximum documented clocks (DS181/DS922/UG470/UG570)
IFACES = {
    "7": [("JTAG @30MHz", 1, 30e6), ("SPI x1 @66MHz", 1, 66e6), ("SPI x4 @66MHz", 4, 66e6),
          ("BPI x16 @66MHz", 16, 66e6), ("SelectMAP x32 @100MHz", 32, 100e6)],
    "Z7": [("JTAG @30MHz", 1, 30e6), ("PCAP @128MB/s (ZyCAP)", 8, 128e6), ("PCAP x32 @100MHz", 32, 100e6)],
    "US+": [("JTAG @30MHz", 1, 30e6), ("SPI x4 @125MHz", 4, 125e6), ("SPI x8 @125MHz", 8, 125e6),
            ("SelectMAP x32 @125MHz", 32, 125e6)],
}
TPL_MS = {"7": 5.0, "Z7": 5.0, "US+": 7.5}   # DS181-183, DS922/923/925


def fam(part):
    p = part.lower()
    if p.startswith("xc7z"):
        return "Z7"
    if p.startswith("xc7"):
        return "7"
    return "US+"


def points(ctx):
    MISSING[:] = []
    pts = []
    for dev in DEVICES:
        part = ctx.part(dev)
        if not part:
            MISSING.append(dev)
            continue
        luts, _, _ = resources(ctx, part)
        gen = {"LANES": min(lanes_for(0.3, luts), 400), "HETERO": 1, "COUNTER": 1}
        pts.append(build_point(dev, part, gen, labels={"family": fam(part)}, variants=VARIANTS,
                               cct=True, cct_args=CCT_ARGS, device=dev))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    ok = ok_rows(rows)
    byp = {}
    for r in ok:
        byp.setdefault(r["point"], {})[r["variant"]] = r
    L += ["## ۳. اندازه‌ها و خروجی `calc_config_time`", ""]
    tab = []
    for p, vs in byp.items():
        for v in ("u", "c", "u_spi4", "c_spi4"):
            r = vs.get(v)
            if not r:
                continue
            raw = r.get("cct0_raw") or r.get("cct1_raw") or ""
            tab.append([p, v, lib.fnum(r["bin_bytes"]), lib.fnum(r.get("cct0_ms") or r.get("cct1_ms"), 1),
                        raw[:120].replace("|", "/")])
    L += [lib.md_table(["دیوایس", "variant", "اندازه (B)", "calc_config_time (ms)", "خروجی خام (کوتاه‌شده)"], tab), "",
          "> اگر ستون `calc_config_time` خالی است، در vivado.log بخش `@@CCT_HELP` راهنمای دستور در این نسخه را دارد؛ آن را بفرستید تا آرگومان‌ها تنظیم شوند.", ""]

    L += ["## ۴. مدل زمان: `T = TPL + bits / (width × f)`", "",
          "`TPOR` (تا ۵۰ ms در 7-series و ۶۵ ms در UltraScale+، با ramp تغذیه) جدا است و به آن اضافه می‌شود؛ مستقل از طراحی است.", ""]
    mt = []
    gains = []
    for p, vs in byp.items():
        if "u" not in vs or "c" not in vs:
            continue
        f = vs["u"].get("family") or fam(vs["u"]["part"])
        ub, cb = lib.to_int(vs["u"]["bin_bytes"]) * 8, lib.to_int(vs["c"]["bin_bytes"]) * 8
        tpl = TPL_MS.get(f, 5.0)
        for name, w, hz in IFACES.get(f, IFACES["7"]):
            tu = tpl + ub / (w * hz) * 1e3
            tc = tpl + cb / (w * hz) * 1e3
            mt.append([p, name, lib.fnum(tu, 1), lib.fnum(tc, 1), lib.pct(1 - cb / ub), lib.pct(1 - tc / tu)])
            gains.append((w * hz, 1 - cb / ub, 1 - tc / tu))
    L += [lib.md_table(["دیوایس", "رابط", "بدون comp. (ms)", "با comp. (ms)", "کاهش اندازه", "کاهش زمان"], mt), ""]
    L += ["## ۵. بررسی فرضیه‌ها", ""]
    if gains:
        h2 = all(g[2] <= g[1] + 1e-9 for g in gains)
        fast = [g for g in gains if g[0] >= 1e9]; slow = [g for g in gains if g[0] < 1e8]
        L.append("- **H2** (سود زمانی ≤ سود اندازه): %s" % verdict(h2))
        if fast and slow:
            L.append("  - میانگین «کاهش زمان ÷ کاهش اندازه» در رابط‌های کند: %s، در رابط‌های سریع: %s" % (
                lib.pct(lib.mean([g[2] / g[1] for g in slow if g[1]])), lib.pct(lib.mean([g[2] / g[1] for g in fast if g[1]]))))
    cct = [(lib.to_float(vs[v].get("cct0_ms") or vs[v].get("cct1_ms")), vs[v]) for vs in byp.values() for v in vs
           if (vs[v].get("cct0_ms") or vs[v].get("cct1_ms"))]
    L.append("- **H3** (`calc_config_time` موجود و سازگار): %s" % (
        verdict(None) + " — خروجی قابل‌خواندن به دست نیامد" if not cct else "%d مقدار خوانده شد؛ با جدول ۴ مقایسه کنید." % len(cct)))
    L += ["", "## ۶. جمع‌بندی", "",
          "- این مطالعه زمان را **مدل** می‌کند؛ اندازه‌گیری واقعی روی برد در S09 (اختیاری) انجام می‌شود.", ""]
    return "\n".join(L + failures(rows))
