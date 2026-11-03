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
    return (r.get("done") and fnum(r.get("bytes_compressed")) is not None
            and int(fnum(r.get("route_errors"), 0)) == 0 and int(fnum(r.get("unrouted"), 0)) == 0)


def timing_floor(rows, wns_tol):
    """Required WNS: >= -wns_tol, but never stricter than what the unconstrained
    (baseline) implementation itself achieves - a design that does not meet
    timing without a floorplan must not get worse."""
    base = next((r for r in rows if r["cid"] == "free" and ok(r)), None)
    floor = -wns_tol
    if base is not None and fnum(base.get("wns")) is not None:
        floor = min(floor, fnum(base["wns"]) - wns_tol)
    return floor


def select(rows, wns_tol=0.0):
    floor = timing_floor(rows, wns_tol)
    feas = [r for r in rows if ok(r) and fnum(r.get("wns"), 0.0) >= floor]
    for r in rows:
        r["feasible"] = r in feas
    best = min(feas, key=lambda r: fnum(r["bytes_compressed"])) if feas else None
    return best, floor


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
    L = []
    L.append(f"# cafe report: {meta.get('design', '')} on {meta.get('part', '')}\n")
    L.append(f"Vivado {meta.get('vivado', '?')}; {len(cands)} feasible floorplans generated, "
             f"{len(rows) - 1} implemented, plus the unconstrained baseline. "
             f"Timing requirement: WNS >= {floor + 0.0:.3f} ns.\n")
    d = meta.get("demand", {})
    L.append(f"Demand: {d.get('luts')} LUT, {d.get('ffs')} FF, {d.get('bram36')} BRAM36, {d.get('dsp')} DSP; "
             f"fixed-pin clock regions: {', '.join(d.get('io_crs') or []) or 'none'}.\n")
    L.append("## Result\n")
    if base is not None and ok(base) and best is not None:
        b0, b1 = fnum(base["bytes_compressed"]), fnum(best["bytes_compressed"])
        L.append(f"| | compressed bytes | WNS (ns) | power (W) | (column, CR) touched |")
        L.append("|---|---|---|---|---|")
        for name, r in (("baseline (no floorplan)", base), (f"cafe best ({best['cid']})", best)):
            L.append(f"| {name} | {int(fnum(r['bytes_compressed'])):,} | {r.get('wns', '')} | {r.get('power_w', '')} | {r.get('all_colcr', '')} |")
        L.append(f"\n**Saving: {100 * (b0 - b1) / b0:.1f} %** of the compressed bitstream "
                 f"({int(b0 - b1):,} bytes).\n")
        if best["cid"] == "free":
            L.append("No floorplan beat the unconstrained implementation within the timing requirement; "
                     "keep the default flow for this design.\n")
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
        L.append(f"| {r['cid']} | {r.get('est_cost', '')} | {r.get('rows', '')} | {r.get('fill', '')} | "
                 f"{int(fnum(r['bytes_compressed'])) if fnum(r.get('bytes_compressed')) else ''} | {r.get('wns', '')} | "
                 f"{r.get('all_colcr', '')} | {'yes' if r.get('feasible') else 'no'} | {note} |")
    L.append("")
    front = pareto(rows)
    if front:
        L.append("## Pareto front (size vs. WNS)\n")
        L.append(", ".join(f"{r['cid']} ({int(fnum(r['bytes_compressed'])):,} B, {r['wns']} ns)" for r in front) + "\n")
        if base is not None and ok(base) and fnum(base.get("wns")) is not None:
            L.append("Trade-off against the baseline (WNS run-to-run noise is typically 0.1-0.2 ns):\n")
            L.append("| accepted WNS loss vs. baseline (ns) | choice | compressed bytes | saving |")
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
        L.append("Set `BITSTREAM.GENERAL.COMPRESS TRUE` (and `CONFIG_MODE` for your flash, ~2 % smaller - S21).\n")
    L.append("## Notes\n")
    L.append("- Compressed size is driven by the (tile column x clock region) pairs that placement and routing touch "
             "(studies S10, S23, S24); the cost model counts them for each rectangle.")
    L.append("- Configuration times exclude the fixed power-up time; they scale with the bitstream size (S08).")
    L.append("- One implementation per floorplan: run-to-run placement noise is up to 68 % without a floorplan and "
             "much smaller with one (S18, S24).")
    open(path, "w").write("\n".join(L) + "\n")
