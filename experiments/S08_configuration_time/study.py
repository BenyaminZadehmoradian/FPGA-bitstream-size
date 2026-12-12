"""S08 - configuration time: Vivado calc_config_time + datasheet model from measured sizes."""
import lib
from studylib import build_point, header, failures, ok_rows, verdict, lanes_for, resources

META = {
    "id": "S08",
    "title": "Configuration time: datasheet model and `calc_config_time`",
    "flow": "build",
    "question": "With the real sizes of this design, what is the full configuration time for different interfaces, and how much of it does compression remove when the fixed part (`TPL`) is included?",
    "hypotheses": [
        "H1: Without compression, the configuration time is the same for all designs of one device (because the size is the same); this follows from S01 and is checked here with `calc_config_time`.",
        "H2: The time gain of compression is smaller than its size gain because `TPL` is fixed; the faster the interface, the larger this difference.",
        "H3: `calc_config_time` (if available in this Vivado version) agrees with the model `TPL + bits/(width × f)`.",
    ],
    "independent": "Device × configuration mode (SPIx1, SPIx4, BPI16, SelectMAP32) × compression.",
    "controls": "RTL (30% heterogeneous LUT + counter), Vivado, directives.",
    "measured": "Bitstream size, `calc_config_time` (typical/min/max, with clk_freq and POR ramp) for each CONFIG_MODE, datasheet model time.",
}
DEVICES = ["xc7a35t", "xc7a100t", "xc7a200t", "xc7z020", "xc7k160t", "xcau25p", "xcku3p", "xczu3eg"]
# calc_config_time (Vivado 2025.2 help, see work/preflight/calc_config_time_help.txt):
#   calc_config_time [-max|-min|-typical] [-por_ramp ms] [-clk_freq MHz] [-bitstream_size bits]
#   "The Device Configuration Mode must be defined" -> CONFIG_MODE is set per variant.
_B = ["-bitstream_size", "@BITS@"]   # real size of the variant (compressed or not), see build.tcl
CCT_ARGS = [["-typical"] + _B, ["-min"] + _B, ["-max"] + _B, ["-typical", "-clk_freq", "100"] + _B,
            ["-typical", "-por_ramp", "10"] + _B]
CCT_NAMES = ["typical", "min", "max", "typ_clk100", "typ_por10"]
MISSING = []

# variant -> (props, bus width, clock MHz used by the model, master clock?)
def variants_for(f):
    rate = "66" if f in ("7", "Z7") else "63.8"
    off = {"BITSTREAM.GENERAL.COMPRESS": "FALSE"}
    on = {"BITSTREAM.GENERAL.COMPRESS": "TRUE"}
    modes = [
        ("spi1", {"?CONFIG_MODE": "SPIx1", "?BITSTREAM.CONFIG.CONFIGRATE": rate}, 1, float(rate)),
        ("spi4", {"?CONFIG_MODE": "SPIx4", "?BITSTREAM.CONFIG.SPI_BUSWIDTH": "4",
                  "?BITSTREAM.CONFIG.CONFIGRATE": rate}, 4, float(rate)),
        ("bpi16", {"?CONFIG_MODE": "BPI16", "?BITSTREAM.CONFIG.CONFIGRATE": rate}, 16, float(rate)),
        ("smap32", {"?CONFIG_MODE": "S_SELECTMAP32"}, 32, 100.0),
    ]
    out, model = [], {}
    for name, props, w, mhz in modes:
        for tag, c in (("u", off), ("c", on)):
            v = "%s_%s" % (tag, name)
            out.append((v, dict(c, **props)))
            model[v] = (w, mhz)
    return out, model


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
        f = fam(part)
        variants, _ = variants_for(f)
        gen = {"LANES": min(lanes_for(0.3, luts), 400), "HETERO": 1, "COUNTER": 1}
        pts.append(build_point(dev, part, gen, labels={"family": f}, variants=variants,
                               cct=True, cct_args=CCT_ARGS, device=dev))
    return pts


def cct_ms(r, i):
    v = lib.to_float(r.get("cct%d_ms" % i))
    if v is None and r.get("cct%d_raw" % i):
        v = lib.first_time_ms(r["cct%d_raw" % i].replace(" / ", "\n"))
    return v


def report(rows, env):
    L = header(META, env, rows)
    ok = ok_rows(rows)
    byp = {}
    for r in ok:
        byp.setdefault(r["point"], {})[r["variant"]] = r
    L += ["## 3. Sizes, `calc_config_time` and the model", "",
          "Model: `T = TPL + bits / (width × f)`; `f` is CONFIGRATE for master modes and 100 MHz for slave SelectMAP. "
          "`calc_config_time` also includes the device init time; the \"POR ramp 10 ms\" column shows the effect of the supply.", ""]
    tab, pairs = [], []
    for p, vs in byp.items():
        f = next(iter(vs.values())).get("family") or fam(next(iter(vs.values()))["part"])
        _, model = variants_for(f)
        for v in sorted(vs, key=lambda x: (x[2:], x[0])):
            r = vs[v]
            bits = lib.to_int(r["bin_bytes"]) * 8
            w, mhz = model.get(v, (None, None))
            tm = TPL_MS.get(f, 5.0) + bits / (w * mhz * 1e6) * 1e3 if w else None
            cc = [cct_ms(r, i) for i in range(len(CCT_NAMES))]
            typ = cc[3] if v.endswith("smap32") and cc[3] else cc[0]
            tab.append([p, v, lib.fnum(r["bin_bytes"]), lib.fnum(tm, 1), lib.fnum(typ, 1), lib.fnum(cc[1], 1),
                        lib.fnum(cc[2], 1), lib.fnum(cc[4], 1),
                        ("%.2f" % (typ / tm)) if typ and tm else "—"])
            if typ and tm:
                pairs.append((tm, typ))
    L += [lib.md_table(["Device", "variant", "Size (B)", "Model (ms)", "cct typical (ms)", "cct min", "cct max",
                        "cct POR ramp 10ms", "cct ÷ model"], tab), ""]
    L += ["## 4. Time gain of compression (from `calc_config_time`)", ""]
    gt, gains = [], []
    for p, vs in byp.items():
        for m in ("spi1", "spi4", "bpi16", "smap32"):
            u, c = vs.get("u_" + m), vs.get("c_" + m)
            if not (u and c):
                continue
            i = 3 if m == "smap32" else 0
            tu, tc = cct_ms(u, i), cct_ms(c, i)
            su, sc = lib.to_int(u["bin_bytes"]), lib.to_int(c["bin_bytes"])
            if tu and tc:
                gt.append([p, m, lib.pct(1 - sc / su), lib.pct(1 - tc / tu), lib.fnum(tu, 1), lib.fnum(tc, 1)])
                gains.append((1 - sc / su, 1 - tc / tu, m))
    L += [lib.md_table(["Device", "Mode", "Size reduction", "Time reduction", "Time uncompressed (ms)", "Time compressed (ms)"], gt)
          if gt else "No data was obtained from `calc_config_time`; see the error appendix and `work/S08/*/vivado.log`.", ""]
    L += ["## 5. Hypothesis checks", ""]
    if gains:
        h2 = all(g[1] <= g[0] + 1e-6 for g in gains)
        L.append("- **H2** (time gain ≤ size gain): %s" % verdict(h2))
        for m in ("spi1", "spi4", "bpi16", "smap32"):
            gm = [g for g in gains if g[2] == m and g[0]]
            if gm:
                L.append("  - %s: mean of \"time reduction ÷ size reduction\" = %s" % (m, lib.pct(lib.mean([g[1] / g[0] for g in gm]))))
    if pairs:
        fit = lib.linfit([p[0] for p in pairs], [p[1] for p in pairs])
        r = lib.pearson([p[0] for p in pairs], [p[1] for p in pairs])
        L.append("- **H3** (calc_config_time agrees with the model): r = %s, fit cct = %.1f + %.3f × model (R² = %.3f)" % (
            ("%.3f" % r) if r is not None else "—", fit[0], fit[1], fit[2]) if fit else "- **H3**: —")
    else:
        L.append("- **H3**: " + verdict(None))
    L += ["", "## 6. Summary", "",
          "- This study **estimates** the time from the real bitstream size (datasheet model and AMD's official tool); the measurement on a board is S09.", ""]
    return "\n".join(L + failures(rows))
