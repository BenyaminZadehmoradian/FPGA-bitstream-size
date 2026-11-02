"""Candidate floorplans and their analytic cost.

A candidate is one rectangle (pblock) that holds the whole design: a run of
SLICE columns [x0, x1] and a run of whole clock-region rows [r0, r0+k-1], plus
every RAMB/DSP site inside its RPM box. Its cost is the number of distinct
(tile column, clock region) pairs it covers - the quantity that S10/S23/S24
showed drives the compressed bitstream (r = 0.97..0.998) - plus a routing
penalty for fixed I/O pins outside the rectangle (S26: far pins +5..32 %).

The search is exhaustive over (height k, start row r0, left column x0, fill);
for each it grows x1 until the slices, BRAM36 and DSP demand fit, so every
returned candidate is feasible by construction (capacity-wise; timing is
decided by the Vivado evaluation).
"""
import math
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass, field

DEFAULT_FILLS = (0.85, 0.7, 0.55, 0.4)


@dataclass
class Demand:
    luts: int = 0           # LUTs incl. 2 per LUTRAM
    ffs: int = 0
    bram36: int = 0         # RAMB36 + ceil(RAMB18 / 2)
    dsp: int = 0
    lut_per_slice: float = 4.0
    ff_per_slice: float = 8.0
    io_crs: list = field(default_factory=list)      # clock regions of fixed pins

    def slices(self, fill):
        return int(math.ceil(max(self.luts / self.lut_per_slice, self.ffs / self.ff_per_slice) / fill)) + 1


@dataclass
class Candidate:
    cid: str
    fill_target: float
    rows: int
    r0: int
    x0: int
    x1: int
    y0: int
    y1: int
    slices: int
    fill: float             # achieved: slice demand at fill 1 / slices in box
    colcr: int
    io_penalty: float
    ranges: list
    crs: list

    @property
    def cost(self):
        return self.colcr + self.io_penalty

    def xdc(self, name="cafe_pb"):
        return "\n".join([
            f"# cafe: rows={self.rows} fill={self.fill:.2f} est_colcr={self.colcr} io_penalty={self.io_penalty:.1f}",
            f"create_pblock {name}",
            f"resize_pblock [get_pblocks {name}] -add {{{' '.join(self.ranges)}}}",
            f"add_cells_to_pblock [get_pblocks {name}] -top",
        ]) + "\n"

    def row(self):
        return {"cid": self.cid, "fill_target": self.fill_target, "fill": round(self.fill, 3),
                "rows": self.rows, "r0": self.r0, "x0": self.x0, "x1": self.x1,
                "y0": self.y0, "y1": self.y1, "slices": self.slices, "est_colcr": self.colcr,
                "io_penalty": round(self.io_penalty, 1), "est_cost": round(self.cost, 1),
                "ranges": " ".join(self.ranges), "crs": " ".join(self.crs)}


def _cr_xy(name):
    import re
    m = re.search(r"X(\d+)Y(\d+)", name or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def _hard_ranges(sites):
    lo, hi = {}, {}
    for s in sites:
        p = s.prefix
        if p not in lo:
            lo[p] = [s.x, s.y]
            hi[p] = [s.x, s.y]
        lo[p] = [min(lo[p][0], s.x), min(lo[p][1], s.y)]
        hi[p] = [max(hi[p][0], s.x), max(hi[p][1], s.y)]
    return [f"{p}_X{lo[p][0]}Y{lo[p][1]}:{p}_X{hi[p][0]}Y{hi[p][1]}" for p in sorted(lo)]


def io_penalty(dev, crs, io_crs, weight=0.5):
    """Routing from the rectangle to pins in other clock regions: crossing d_x
    CR columns touches ~d_x * (tile columns per CR) pairs in one row, crossing
    d_y rows ~d_y pairs; `weight` < 1 because a bundle does not hit every column."""
    if not io_crs:
        return 0.0
    box = [c for c in (_cr_xy(n) for n in crs) if c]
    ncrx = max(1, len({_cr_xy(n)[0] for n in dev.crs if _cr_xy(n)}))
    tile_cols = len({s.tile_col for s in dev.slices} | {h.tile_col for h in dev.hard})
    w_cr = tile_cols / ncrx
    pen = 0.0
    for name in set(io_crs):
        c = _cr_xy(name)
        if not c or not box or c in box:
            continue
        dx, dy = min(((abs(c[0] - b[0]), abs(c[1] - b[1])) for b in box), key=lambda d: d[0] * w_cr + d[1])
        pen += weight * (dx * w_cr + dy)
    return pen


def generate(dev, demand, fills=DEFAULT_FILLS, max_rows=None, io_weight=0.5):
    """All feasible, de-duplicated candidates, cheapest first."""
    out = {}
    nrows = dev.n_cr_rows
    max_rows = nrows if max_rows is None else min(max_rows, nrows)
    # hard sites by rpm for fast counting
    for k in range(1, max_rows + 1):
        for r0 in range(0, nrows - k + 1):
            y0 = dev.cr_rows[r0][0]
            y1 = dev.cr_rows[r0 + k - 1][1]
            if y0 not in dev.row_rpm or y1 not in dev.row_rpm:
                continue
            by0 = dev.row_rpm[y0][0]
            by1 = dev.row_rpm[y1][1]
            hd = sorted((h for h in dev.hard if by0 <= h.rpm_y <= by1), key=lambda h: h.rpm_x)
            hx = [h.rpm_x for h in hd]
            pre36 = [0]
            pred = [0]
            for h in hd:
                pre36.append(pre36[-1] + (1 if h.prefix.startswith("RAMB36") else 0))
                pred.append(pred[-1] + (1 if h.prefix.startswith("DSP") else 0))
            cnt = {x: dev.slices_in(x, y0, y1) for x in dev.xs}
            for fill in fills:
                need = demand.slices(fill)
                for i0, x0 in enumerate(dev.xs):
                    if x0 % 2:
                        continue                                # start on a whole CLB
                    got = 0
                    for x1 in dev.xs[i0:]:
                        got += cnt[x1]
                        if got < need:
                            continue
                        if x1 % 2 == 0 and (x1 + 1) in dev.cols:
                            continue                            # end on a whole CLB
                        bx0, bx1 = dev.col_rpm[x0][0], dev.col_rpm[x1][1]
                        a, b = bisect_left(hx, bx0), bisect_right(hx, bx1)
                        if pre36[b] - pre36[a] >= demand.bram36 and pred[b] - pred[a] >= demand.dsp:
                            key = (x0, x1, y0, y1)
                            if key not in out:
                                out[key] = (fill, k, r0, x0, x1, y0, y1, got)
                            break
    cands = []
    full = max(demand.luts / demand.lut_per_slice, demand.ffs / demand.ff_per_slice)
    for (fill, k, r0, x0, x1, y0, y1, got) in out.values():
        sl, hd = dev.sites_in_box(x0, x1, y0, y1)
        crs = sorted({s.cr for s in sl if s.cr})
        used_hard = [h for h in hd]
        ranges = [f"SLICE_X{x0}Y{y0}:SLICE_X{x1}Y{y1}"] + _hard_ranges(used_hard)
        c = Candidate(cid="", fill_target=fill, rows=k, r0=r0, x0=x0, x1=x1, y0=y0, y1=y1,
                      slices=got, fill=full / max(got, 1), colcr=dev.colcr(sl + hd),
                      io_penalty=io_penalty(dev, crs, demand.io_crs, io_weight),
                      ranges=ranges, crs=crs)
        cands.append(c)
    # cheapest first; at equal cost the looser (lower fill) rectangle first
    cands.sort(key=lambda c: (round(c.cost, 3), c.fill, c.rows, c.r0, c.x0))
    for i, c in enumerate(cands):
        c.cid = f"c{i:03d}"
    return cands


def pick(cands, k=6, fills=DEFAULT_FILLS):
    """K candidates to evaluate in Vivado: the cheapest one per fill level
    (timing headroom), then the cheapest remaining ones that are not near
    duplicates (same rows and r0, left edge within 4 columns)."""
    chosen = []

    def near(a, b):
        return a.rows == b.rows and a.r0 == b.r0 and abs(a.x0 - b.x0) <= 4 and abs(a.x1 - b.x1) <= 4

    for f in fills:
        for c in cands:
            if c.fill_target == f and not any(near(c, d) for d in chosen):
                chosen.append(c)
                break
        if len(chosen) >= k:
            break
    for c in cands:
        if len(chosen) >= k:
            break
        if c not in chosen and not any(near(c, d) for d in chosen):
            chosen.append(c)
    chosen.sort(key=lambda c: c.cost)
    return chosen[:k]


def by_fill(cands):
    d = defaultdict(list)
    for c in cands:
        d[c.fill_target].append(c)
    return d
