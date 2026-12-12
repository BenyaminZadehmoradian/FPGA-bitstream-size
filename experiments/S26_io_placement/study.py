"""S26 - pin placement relative to the logic (Tan & DeMara 2006: put the signals on one edge, near the logic)."""
from studylib import (point2, header, failures, ofat_rows, ofat_table, correlations, resources, lanes_for)

META = {
    "id": "S26",
    "title": "Location of the I/O pins relative to the logic (with and without a floorplan)",
    "flow": "build",
    "question": "Tan and DeMara (2006) proposed placing external signals on one edge and close to the logic so that routes touch fewer columns. How large is the effect of the pin location (near, far, scattered, free) on the compressed size, and does it change with a pblock?",
    "hypotheses": [
        "H1: Pins close to the logic region (same clock region) give the smallest compressed size; scattered the largest.",
        "H2: The effect of pin location is larger with a pblock (routes from the compact region to far pins touch new columns).",
        "H3: The effect is explained by the number of routing column×CR.",
    ],
    "independent": "Pin location (free, near X0Y0, farthest clock region, scattered) × placement (free, aligned one-CR pblock in the X0Y0 corner) × I/O width (16 and 48 pins in each direction).",
    "controls": "RTL (12% heterogeneous LUT), device xc7a100t with the largest installed package, LVCMOS33, 10 ns clock.",
    "measured": "Compressed size, placement and routing column×CR, WNS, clock regions of the pins.",
}
DEVICES = ["xc7a100t", "xc7a75t", "xc7a200t"]
PKG = ["fgg676", "fgg484", "csg324"]


def points(ctx):
    part = dev = None
    for d in DEVICES:
        for pk in PKG:
            p = ctx.part(d, package=pk)
            if p:
                part, dev = p, d
                break
        if part:
            break
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for w in (16, 48):
        gen = {"LANES": lanes_for(0.12, luts), "HETERO": 1, "IO_W": w}
        for io in ("free", "near", "far", "scatter"):
            for pm, pb in (("free", None), ("pb", {"mode": "slices", "fill": 0.7, "rows_cr": 1, "x0_frac": 0.0})):
                pts.append(point2("w%02d_io_%s__%s" % (w, io, pm), part, gen, device=dev, clock_period=10, pblock=pb,
                                  io_place={"mode": io, "cr": "X0Y0"} if io != "free" else None,
                                  xdc_lines=["set_property IOSTANDARD LVCMOS33 [get_ports {din[*] dout[*]}]"],
                                  labels={"io_w": w, "io": io, "placement": pm}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    L += ["## 3. Results", ""]
    for w in sorted({x["a"].get("io_w") for x in recs}):
        for pm in ("free", "pb"):
            xs = [x for x in recs if x["a"].get("io_w") == w and x["a"].get("placement") == pm]
            base = next((x for x in xs if x["a"].get("io") == "free" and x["cb"]), None)
            for x in xs:
                if base and x["cb"]:
                    x["delta"] = x["cb"] / float(base["cb"]) - 1
            L += ["### %s pins, placement %s" % (w, pm), "", ofat_table(xs, ["io", "io_regions", "m_route_colcr"]), ""]
    L += correlations([x for x in recs if x["cb"]])
    return "\n".join(L + failures(rows))
