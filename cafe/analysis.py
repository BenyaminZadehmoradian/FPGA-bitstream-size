"""Selection, Pareto front, cost-model fit, configuration time and the report."""
import csv
import math

# (name, data width in bits, CCLK MHz). Time = bits / (width * f); the fixed
# power-up time (T_PL, a few ms) is not included - it does not depend on the design.
CONFIG_MODES = [
    ("SPI x1 @ 3 MHz (7-series default CCLK)", 1, 3),
    ("SPI x1 @ 50 MHz", 1, 50),
    ("SPI x4 @ 50 MHz", 4, 50),
    ("BPI x16 @ 50 MHz", 16, 50),
    ("SelectMAP x32 @ 100 MHz", 32, 100),
]

CONFIG_MODE_PROPS = {
    "SPIx1": {"CONFIG_MODE": "SPIx1"},
    "SPIx2": {"CONFIG_MODE": "SPIx2", "BITSTREAM.CONFIG.SPI_BUSWIDTH": "2"},
    "SPIx4": {"CONFIG_MODE": "SPIx4", "BITSTREAM.CONFIG.SPI_BUSWIDTH": "4"},
    "SPIx8": {"CONFIG_MODE": "SPIx8", "BITSTREAM.CONFIG.SPI_BUSWIDTH": "8"},
    "BPI16": {"CONFIG_MODE": "BPI16"},
    "SMAP32": {"CONFIG_MODE": "S_SELECTMAP32"},
}


def fnum(v, default=None):
    try:
        x = float(v)
        return x if math.isfinite(x) else default
    except (TypeError, ValueError):
        return default


def config_ms(nbytes, width, mhz):
    return nbytes * 8 / (width * mhz * 1e6) * 1e3


def ok(r):
    """A run counts only if everything needed to judge it was actually measured
    (fail-closed, review B8): a bitstream, a setup slack, and a routing result
    that was read and is clean."""
    if not (r.get("done") and fnum(r.get("bytes_compressed")) is not None and fnum(r.get("wns")) is not None):
        return False
    if r.get("route_ok") not in (None, ""):
        return str(r["route_ok"]) == "1"
    re_, un, bad = fnum(r.get("route_errors")), fnum(r.get("unrouted")), fnum(r.get("route_bad_nets"))
    if re_ is None and bad is None:
        return False                      # routing state unknown
    return (re_ or 0) == 0 and (un or 0) == 0 and (bad or 0) == 0


def _base(rows):
    return next((r for r in rows if r["cid"] == "free" and ok(r)), None)


def timing_floor(rows, wns_tol, mode="met"):
    """Required WNS.
    met      : WNS >= -wns_tol (the timing constraint is met); if the unconstrained
               baseline itself misses timing, WNS must be at least the baseline's.
               A floorplan may therefore LOSE slack as long as the constraint holds.
    no-worse : WNS >= baseline WNS - wns_tol (slack is never given away)."""
    base = _base(rows)
    bw = fnum(base.get("wns")) if base is not None else None
    if mode == "no-worse" and bw is not None:
        return bw - wns_tol
    floor = -wns_tol
    if bw is not None:
        floor = min(floor, bw - wns_tol)
    return floor


def hold_floor(rows, wns_tol):
    """Required WHS: >= 0, or the baseline's if the baseline itself fails hold (B7)."""
    base = _base(rows)
    bh = fnum(base.get("whs")) if base is not None else None
    return min(-wns_tol, bh - wns_tol) if bh is not None else -wns_tol


def feasible(r, floor, hfloor):
    if not ok(r) or fnum(r["wns"]) < floor:
        return False
    whs = fnum(r.get("whs"))
    if whs is not None and whs < hfloor:
        return False
    if r.get("ths") not in (None, "") and fnum(r.get("ths"), 0.0) < 0 and hfloor >= 0:
        return False
    return True


def select(rows, wns_tol=0.0, mode="met"):
    floor = timing_floor(rows, wns_tol, mode)
    hfloor = hold_floor(rows, wns_tol)
    feas = [r for r in rows if feasible(r, floor, hfloor)]
    for r in rows:
        r["feasible"] = r in feas
    best = min(feas, key=lambda r: fnum(r["bytes_compressed"])) if feas else None
    return best, floor


def netlist_summary(rows, best):
    """Did a floorplan change the implemented function? Compares the hashes of
    the functional netlists (flow.netlist_digest) with the baseline's.
    opt   : after opt_design - the logical netlist the placer gets. Equal hashes
            mean the floorplan did not change the logic at all.
    route : after routing - place_design and route_design may still replicate or
            re-map cells (physical optimization), which changes the netlist text
            but not the function; a difference there is checked by simulation
            (tools/netlist_cosim.py)."""
    base = next((r for r in rows if r["cid"] == "free"), None)
    out = {"checked": 0}
    if base is None:
        return out
    for k in ("opt", "route"):
        ref = base.get(f"netlist_{k}_sha") or ""
        have = [r for r in rows if r["cid"] != "free" and r.get(f"netlist_{k}_sha")]
        out[f"{k}_with_hash"] = len(have)
        out[f"{k}_same_as_baseline"] = sum(1 for r in have if ref and r[f"netlist_{k}_sha"] == ref)
        out[f"baseline_{k}_sha"] = ref
        if best is not None and best["cid"] != "free":
            h = best.get(f"netlist_{k}_sha") or ""
            out[f"best_{k}_same"] = (h == ref) if (h and ref) else None
    out["checked"] = max(out.get("opt_with_hash", 0), out.get("route_with_hash", 0))
    return out


def pareto(rows):
    pts = [r for r in rows if ok(r) and fnum(r.get("wns")) is not None]
    front = []
    for r in pts:
        b, w = fnum(r["bytes_compressed"]), fnum(r["wns"])
        if not any(fnum(o["bytes_compressed"]) <= b and fnum(o["wns"]) >= w and
                   (fnum(o["bytes_compressed"]) < b or fnum(o["wns"]) > w) for o in pts):
            front.append(r)
    return sorted(front, key=lambda r: fnum(r["bytes_compressed"]))


def fit(rows):
    """Least squares bytes = a + b * est_cost over the evaluated floorplans."""
    pts = [(fnum(r["est_cost"]), fnum(r["bytes_compressed"])) for r in rows
           if r["cid"] != "free" and ok(r) and fnum(r.get("est_cost")) is not None]
    if len(pts) < 3:
        return None
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    syy = sum((p[1] - my) ** 2 for p in pts)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    if sxx == 0 or syy == 0:
        return None
    b = sxy / sxx
    return {"a": my - b * mx, "b": b, "r": sxy / math.sqrt(sxx * syy), "n": n}


def write_csv(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def report(path, meta, rows, best, floor, cands, fit_):
    base = next((r for r in rows if r["cid"] == "free"), None)
    n_fp = sum(1 for r in rows if not r["cid"].startswith("free"))
    n_dir = sum(1 for r in rows if r["cid"].startswith("free_"))
    L = []
    L.append(f"# cafe report: {meta.get('design', '')} on {meta.get('part', '')}\n")
    L.append(f"Vivado {meta.get('vivado', '?')}; {len(cands)} feasible floorplans generated, {n_fp} implemented, "
             f"plus the unconstrained baseline" + (f" and {n_dir} unconstrained runs with other place directives" if n_dir else "")
             + f". Timing requirement ({meta.get('timing_mode', 'met')}): WNS >= {floor + 0.0:.3f} ns, hold met.\n")
    for w in meta.get("warnings", []):
        L.append(f"> **WARNING:** {w}\n")
    d = meta.get("demand", {})
    L.append(f"Demand: {d.get('luts')} LUT, {d.get('ffs')} FF, {d.get('bram36')} BRAM36, {d.get('dsp')} DSP; "
             f"fixed-pin clock regions: {', '.join(d.get('io_crs') or []) or 'none'}.\n")
    L.append("## Result\n")
    if base is not None and ok(base) and best is not None:
        b0, b1 = fnum(base["bytes_compressed"]), fnum(best["bytes_compressed"])
        L.append("| | compressed bytes | WNS (ns) | power (W) | (column, CR) touched |")
        L.append("|---|---|---|---|---|")
        for name, r in (("baseline (no floorplan)", base), (f"cafe best ({best['cid']})", best)):
            L.append(f"| {name} | {int(fnum(r['bytes_compressed'])):,} | {r.get('wns', '')} | {r.get('power_w', '')} | {r.get('all_colcr', '')} |")
        L.append(f"\n**Saving: {100 * (b0 - b1) / b0:.1f} %** of the compressed bitstream "
                 f"({int(b0 - b1):,} bytes).\n")
        v = meta.get("verify")
        if v:
            if v.get("ok"):
                L.append(f"Verification - the delivered `best_pblock.xdc` implemented on its own: "
                         f"{int(v['bytes']):,} bytes ({v['saving_pct']:.1f} % saving), WNS {v['wns']} ns, WHS {v.get('whs', '')} ns.\n")
            else:
                L.append(f"> **Verification FAILED** for the delivered `best_pblock.xdc`: {v.get('reason', '')}\n")
        if best["cid"] == "free":
            L.append("No floorplan beat the unconstrained implementation within the timing requirement; "
                     "keep the default flow for this design.\n")
        n = meta.get("netlist")
        if n and n.get("checked"):
            def yn(v):
                return {True: "identical", False: "DIFFERENT", None: "not available"}[v]
            L.append("### Function check (netlist hashes)\n")
            L.append(f"Functional netlist (`write_verilog -mode funcsim`, comments and attributes ignored) "
                     f"compared with the baseline's. After opt_design: {n.get('opt_same_as_baseline', 0)} of "
                     f"{n.get('opt_with_hash', 0)} floorplans identical; after routing: "
                     f"{n.get('route_same_as_baseline', 0)} of {n.get('route_with_hash', 0)}.")
            if best["cid"] != "free":
                L.append(f"Chosen floorplan: after opt_design {yn(n.get('best_opt_same'))}, after routing "
                         f"{yn(n.get('best_route_same'))}. An identical post-opt netlist means the floorplan did "
                         "not change the logic; a post-route difference comes from physical optimization "
                         "(replication, re-mapping) and is checked by simulation with tools/netlist_cosim.py.\n")
            else:
                L.append("")
        L.append("### Configuration time (data transfer only)\n")
        L.append("| interface | baseline (ms) | cafe (ms) |")
        L.append("|---|---|---|")
        for name, w, f in CONFIG_MODES:
            L.append(f"| {name} | {config_ms(b0, w, f):.1f} | {config_ms(b1, w, f):.1f} |")
        L.append("")
    elif best is not None:
        L.append(f"Best: {best['cid']}, {int(fnum(best['bytes_compressed'])):,} bytes (baseline failed).\n")
    else:
        L.append("No implementation met the requirements.\n")
    L.append("## Evaluated implementations\n")
    L.append("| id | est. cost | rows | fill | compressed bytes | WNS | (col, CR) measured | feasible | note |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: fnum(r.get("bytes_compressed"), 1e18)):
        note = r.get("error", "")[:60] if not ok(r) else ""
        if str(r.get("screened_out", "")) == "1":
            note = f"placed only (placed footprint {r.get('place_colcr', '?')}; not among the --route-top)"
        if str(r.get("contain_routing", "")) == "1":
            note = ("CONTAIN_ROUTING; " + note).rstrip("; ")
        L.append(f"| {r['cid']} | {r.get('est_cost', '')} | {r.get('rows', '')} | {r.get('fill', '')} | "
                 f"{int(fnum(r['bytes_compressed'])) if fnum(r.get('bytes_compressed')) else ''} | {r.get('wns', '')} | "
                 f"{r.get('all_colcr', '')} | {'yes' if r.get('feasible') else 'no'} | {note} |")
    L.append("")
    front = pareto(rows)
    if front:
        L.append("## Pareto front (size vs. WNS)\n")
        L.append(", ".join(f"{r['cid']} ({int(fnum(r['bytes_compressed'])):,} B, {r['wns']} ns)" for r in front) + "\n")
        if base is not None and ok(base) and fnum(base.get("wns")) is not None:
            L.append("What an accepted negative slack would buy (WNS run-to-run noise is typically 0.1-0.2 ns). "
                     "Threshold = min(0, baseline WNS) - tolerance:\n")
            L.append("| tolerance (ns) | choice | compressed bytes | saving |")
            L.append("|---|---|---|---|")
            b0, w0 = fnum(base["bytes_compressed"]), fnum(base["wns"])
            for tol in (0.0, 0.1, 0.25, 0.5):
                c = [r for r in rows if ok(r) and fnum(r.get("wns")) is not None and fnum(r["wns"]) >= min(w0, 0.0) - tol]
                if c:
                    m = min(c, key=lambda r: fnum(r["bytes_compressed"]))
                    L.append(f"| {tol} | {m['cid']} | {int(fnum(m['bytes_compressed'])):,} | {100 * (1 - fnum(m['bytes_compressed']) / b0):.1f} % |")
            L.append("")
    if fit_:
        L.append("## Analytic cost model\n")
        L.append(f"bytes ~ {fit_['a']:,.0f} + {fit_['b']:,.1f} x est_cost; r = {fit_['r']:.3f} over {fit_['n']} floorplans. "
                 "A high r means the ranking (no Vivado run) already orders the candidates correctly.\n")
    if best is not None and best["cid"] != "free":
        L.append("## Use it in your project\n")
        L.append("`best_pblock.xdc` holds the floorplan; add it to the implementation constraints:\n")
        L.append("```tcl\n" + meta.get("best_xdc", "") + "```\n")
        L.append("The file already sets `BITSTREAM.GENERAL.COMPRESS TRUE` and any `--config-mode`/`--bit-prop` "
                 "properties (`CONFIG_MODE` for your flash is ~2 % smaller - S21).\n")
    L.append("## Notes\n")
    L.append("- Compressed size is driven by the (tile column x clock region) pairs that placement and routing touch "
             "(studies S10, S23, S24); the cost model counts them for each rectangle.")
    L.append("- Configuration times exclude the fixed power-up time; they scale with the bitstream size (S08).")
    L.append("- One implementation per floorplan. With the netlist fixed, run-to-run size noise without a floorplan "
             "is 4 % on average and up to 14 % (S28 replicates); it is smaller with one. The 68 % of S18 also "
             "includes netlist changes (the RTL SEED parameter).")
    open(path, "w").write("\n".join(L) + "\n")
