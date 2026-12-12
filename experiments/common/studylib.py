"""Helpers shared by the study definitions (points + report skeleton)."""
import os
import lib

RTL_TOP = [os.path.join(lib.RTL, "top.v"), os.path.join(lib.RTL, "lane.v")]

COMPRESS = {"BITSTREAM.GENERAL.COMPRESS": "TRUE"}
UNCOMPRESSED = {"BITSTREAM.GENERAL.COMPRESS": "FALSE"}
STD_VARIANTS = [("u", UNCOMPRESSED), ("c", COMPRESS)]


def build_point(pid, part, generics=None, labels=None, variants=None, mem=None,
                place="Default", route="Default", cct=False, cct_args=None,
                top="top", rtl=None, device=""):
    variants = variants or STD_VARIANTS
    cfg = {
        "part": part,
        "top": top,
        "rtl": rtl or RTL_TOP,
        "generics": dict(generics or {}),
        "place_directive": place,
        "route_directive": route,
        "drc_downgrade": ["NSTD-1", "UCIO-1", "ZPS7-1"],
        "variants": [[n, p] for n, p in variants],
        "cct": 1 if cct else 0,
        "cct_args": cct_args or [[]],
    }
    return {"id": pid, "device": device, "labels": dict(labels or {}), "cfg": cfg, "mem": mem,
            "variant_props": {n: p for n, p in variants}}


def ok_rows(rows, variant=None, kind=None):
    out = []
    for r in rows:
        if r.get("status") != "OK":
            continue
        if variant is not None and r.get("variant") != variant:
            continue
        if kind is not None and r.get("kind", "full") != kind:
            continue
        out.append(r)
    return out


def by_point(rows, variant):
    return {r["point"]: r for r in ok_rows(rows, variant)}


def header(meta, env, rows):
    n_pts = len({r.get("point") for r in rows})
    n_ok = len({r.get("point") for r in rows if r.get("status") == "OK"})
    lines = [
        "# %s — %s" % (meta["id"], meta["title"]),
        "",
        "> This report is generated automatically from `results/results.csv` of this study "
        "(`python3 experiments/run.py report %s`). No data from other studies is read." % meta["id"],
        "",
        "## 1. Study definition",
        "",
        "**Question:** " + meta["question"],
        "",
        "**Hypotheses:**",
        "",
    ]
    for h in meta["hypotheses"]:
        lines.append("- " + h)
    lines += ["", "**Independent variable:** " + meta["independent"],
              "", "**Fixed (controlled) variables:** " + meta["controls"],
              "", "**Measured outputs:** " + meta["measured"], "",
              "## 2. Run environment", "",
              lib.md_table(["Item", "Value"], [
                  ["Vivado version", env.get("vivado_version", "—")],
                  ["Operating system", env.get("os", "—")],
                  ["CPU / RAM", "%s cores / %s GB" % (env.get("cpus", "—"), env.get("mem_gb", "—"))],
                  ["Repository commit", env.get("git_commit", "—")],
                  ["Start / end", "%s / %s" % (env.get("started", "—"), env.get("finished", "—"))],
                  ["Points run (successful/total)", "%d / %d" % (n_ok, n_pts)],
              ]), ""]
    return lines


def failures(rows):
    bad = [r for r in rows if r.get("status") not in ("OK",)]
    if not bad:
        return ["## Appendix: errors", "", "No errors were recorded.", ""]
    lines = ["## Appendix: errors and failed runs", "",
             "These points are not included in the analysis above. Full log: `work/<study>/<point>/vivado.log`.", ""]
    lines.append(lib.md_table(["Point", "variant", "Status", "Message"],
                              [[r.get("point"), r.get("variant", ""), r.get("status"),
                                (r.get("error") or "")[:160].replace("|", "/")] for r in bad]))
    return lines + [""]


def verdict(ok):
    if ok is None:
        return "⚪ undetermined (not enough data)"
    return "✅ confirmed" if ok else "❌ rejected"


def pick(ctx, devices):
    """First installed device of a preference list -> (part, device) or (None, None)."""
    for d in devices:
        p = ctx.part(d)
        if p:
            return p, d
    return None, None


def resources(ctx, part, default_lut=20800, default_bram=50, default_dsp=90):
    info = ctx.info(part) if part else {}
    return (lib.to_int(info.get("lut_elements")) or default_lut,
            lib.to_int(info.get("block_rams")) or default_bram,
            lib.to_int(info.get("dsp")) or default_dsp)


LUT_PER_LANE = 75   # measured with Yosys on lane.v; Vivado reports the real number


def lanes_for(frac, luts):
    return max(0, int(round(frac * luts / LUT_PER_LANE)))


def kb(x):
    return lib.fnum(lib.to_float(x) / 1024.0 if lib.to_float(x) is not None else None, 1)


# =========================================================================== S10+ helpers
TP = os.path.join(lib.RTL, "third_party")
RTL_TOP2 = [os.path.join(lib.RTL, "top2.v"), os.path.join(lib.RTL, "lane.v")]
RTL_REAL = [os.path.join(lib.RTL, "real_top.v"),
            os.path.join(TP, "picorv32", "picorv32.v"),
            os.path.join(TP, "sha256", "sha256_core.v"), os.path.join(TP, "sha256", "sha256_k_constants.v"),
            os.path.join(TP, "sha256", "sha256_w_mem.v"),
            os.path.join(TP, "aes", "aes_core.v"), os.path.join(TP, "aes", "aes_encipher_block.v"),
            os.path.join(TP, "aes", "aes_decipher_block.v"), os.path.join(TP, "aes", "aes_key_mem.v"),
            os.path.join(TP, "aes", "aes_sbox.v"), os.path.join(TP, "aes", "aes_inv_sbox.v")]

# implementation knobs understood by build.tcl (see its header)
KNOBS = ["clock_period", "synth_args", "xdc_lines", "opt_skip", "opt_directive", "opt_args", "power_opt",
         "pblock", "place_args", "post_place_power_opt", "phys_opt", "route_args", "post_route_phys_opt",
         "tcl_post_synth", "metrics", "route_footprint", "auto_bitstream_props", "auto_compress_too", "auto_range", "io_place", "pair_generics", "pair_incremental",
         "cct", "cct_args"]

DEV7 = ["xc7a100t", "xc7a75t", "xc7a50t", "xc7a35t", "xc7z020"]
DEV7_SMALL = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
DEVUS = ["xczu3eg", "xcau15p", "xcku3p", "xczu2eg", "xcau25p", "xcku5p"]


def point2(pid, part, generics=None, labels=None, variants=None, mem=None, top="top2", rtl=None,
           device="", place="Default", route="Default", **knobs):
    """build_point + any build.tcl knob; every knob is also copied to a k_* label (ML features)."""
    p = build_point(pid, part, generics, labels, variants, mem, place=place, route=route,
                    top=top, rtl=rtl or (RTL_REAL if top == "real_top" else RTL_TOP2), device=device)
    for k, v in knobs.items():
        if k not in KNOBS:
            raise KeyError("unknown build.tcl knob: " + k)
        if v is None or v == "" or v == [] or v == {}:
            continue
        p["cfg"][k] = v
    lab = p["labels"]
    lab.setdefault("k_top", top)
    lab.setdefault("k_place", place)
    lab.setdefault("k_route", route)
    for k, v in (generics or {}).items():
        lab.setdefault("g_" + k, v)
    for k in ("clock_period", "opt_directive", "power_opt", "phys_opt", "post_route_phys_opt",
              "post_place_power_opt", "opt_skip"):
        if k in p["cfg"]:
            lab.setdefault("k_" + k, p["cfg"][k])
    if "synth_args" in p["cfg"]:
        lab.setdefault("k_synth_args", " ".join(str(x) for x in p["cfg"]["synth_args"]))
    if "pblock" in p["cfg"]:
        for k, v in p["cfg"]["pblock"].items():
            lab.setdefault("pb_" + k, v)
    return p


def mixed_generics(luts, frac=0.25, mult=16, nbram=8, mem_n=4, sr_n=16):
    """A synthetic design that offers something to every optimisation: LUT/carry
    logic, DSP multipliers, initialised BRAM, plain memories and shift registers."""
    return {"LANES": lanes_for(frac, luts), "HETERO": 1, "MULT_LANES": mult, "NBRAM": nbram,
            "MEM_N": mem_n, "MEM_DEPTH": 512, "SR_N": sr_n, "SR_LEN": 64}


MEM_RANDOM = lambda nbram, seed=1: {"mode": "random", "words": max(1, nbram) * 1024, "seed": seed}

REAL_MIX = {"CORE": 3, "N": 2, "P_MUL": 1, "P_DIV": 1}


def f(r, k):
    return lib.to_float(r.get(k))


def ofat_rows(rows, base_point=None):
    """Join u/c variants per point -> list of dicts with the main metrics."""
    u, c = by_point(rows, "u"), by_point(rows, "c")
    base = c.get(base_point) if base_point else None
    out = []
    for p, a in u.items():
        b = c.get(p)
        rec = {"point": p, "a": a, "ub": lib.to_int(a.get("bin_bytes")),
               "cb": lib.to_int(b.get("bin_bytes")) if b else None,
               "nz": f(a, "nonzero_frac"), "lut": f(a, "lut_used"), "ff": f(a, "ff_used"),
               "bram": f(a, "bram_used"), "dsp": f(a, "dsp_used"), "wns": f(a, "m_wns"),
               "pw": f(a, "m_power_total_w"), "colcr": f(a, "m_all_colcr"),
               "pcolcr": f(a, "m_place_colcr"), "rcolcr": f(a, "m_route_colcr"),
               "t": f(a, "run_seconds")}
        if base and rec["cb"]:
            rec["delta"] = rec["cb"] / lib.to_float(base["bin_bytes"]) - 1
        out.append(rec)
    return out


def ofat_table(recs, label_keys, sort="cb"):
    recs = sorted(recs, key=lambda x: (x.get(sort) is None, x.get(sort) or 0))
    hdr = ["Point"] + label_keys + ["LUT", "FF", "BRAM", "DSP", "WNS (ns)", "Power (W)",
                                   "Non-zero frames", "Column×CR", "Compressed (B)", "Δ vs base", "Time (s)"]
    tab = []
    for x in recs:
        a = x["a"]
        tab.append([x["point"]] + [str(a.get(k, ""))[:28] for k in label_keys] +
                   [lib.fnum(x["lut"]), lib.fnum(x["ff"]), lib.fnum(x["bram"], 1), lib.fnum(x["dsp"]),
                    lib.fnum(x["wns"], 3), lib.fnum(x["pw"], 3), lib.pct(x["nz"]), lib.fnum(x["colcr"]),
                    lib.fnum(x["cb"]), lib.pct(x.get("delta"), 2) if x.get("delta") is not None else "—",
                    lib.fnum(x["t"])])
    return lib.md_table(hdr, tab)


def correlations(recs, target="cb"):
    """Pearson r of the compressed size with every numeric predictor (where available)."""
    L = []
    for k, name in (("lut", "LUT"), ("ff", "FF"), ("bram", "BRAM"), ("dsp", "DSP"), ("nz", "Non-zero frames"),
                    ("pcolcr", "Placement column×CR"), ("rcolcr", "Routing column×CR"), ("colcr", "Total column×CR"),
                    ("wns", "WNS"), ("pw", "Power")):
        pairs = [(x[k], x[target]) for x in recs if x.get(k) is not None and x.get(target)]
        if len(pairs) >= 4 and len({p[0] for p in pairs}) > 1:
            r = lib.pearson([p[0] for p in pairs], [p[1] for p in pairs])
            if r is not None:
                L.append([name, "%.3f" % r, len(pairs)])
    if not L:
        return []
    return [lib.md_table(["Predictor", "r with compressed size", "n"], L), ""]


def generic_checks(recs, noise=0.01):
    """H-checks shared by all one-factor studies."""
    L = []
    us = {x["ub"] for x in recs if x["ub"]}
    L.append("- **H1 – constant uncompressed size:** %s (%s)" % (
        verdict(len(us) == 1) if us else verdict(None), ", ".join(lib.fnum(u) for u in sorted(us))))
    cs = [x["cb"] for x in recs if x["cb"]]
    if len(cs) >= 2:
        spread = (max(cs) - min(cs)) / min(cs)
        L.append("- **H2 – the factor affects the compressed size (range > %s):** %s — range %s (%s to %s B)" % (
            lib.pct(noise, 1), verdict(spread > noise), lib.pct(spread, 2), lib.fnum(min(cs)), lib.fnum(max(cs))))
        best = min((x for x in recs if x["cb"]), key=lambda x: x["cb"])
        worst = max((x for x in recs if x["cb"]), key=lambda x: x["cb"])
        L.append("  - Smallest: `%s`; largest: `%s`." % (best["point"], worst["point"]))
    met = [x for x in recs if x["cb"] and x["wns"] is not None and x["wns"] >= 0]
    if met and len(met) < len([x for x in recs if x["cb"]]):
        b = min(met, key=lambda x: x["cb"])
        L.append("  - Smallest with timing met (WNS ≥ 0): `%s` = %s B." % (b["point"], lib.fnum(b["cb"])))
    return L
