"""Candidate floorplans and their analytic cost.

A candidate is one rectangle (pblock) that holds the whole design: a run of
SLICE columns [x0, x1] and a run of whole clock-region rows [r0, r0+k-1], plus
every RAMB/DSP site inside its RPM box. Its cost is the number of distinct
(tile column, clock region) pairs it covers - the quantity that S10/S23/S24
showed drives the compressed bitstream (r = 0.97..0.998 across designs) - plus
a routing penalty for fixed I/O pins outside the rectangle (S26: far pins +5..32 %).

The estimate ranks candidates only roughly *within* one design (S28: median
Spearman 0.58 over 33 pairs; the cheapest estimate was the smallest result in
6 of 33 pairs), because placement and routing decide which columns inside the
rectangle are really touched. That is why cafe implements K candidates in
Vivado instead of trusting the cheapest one (review M1).

The search is exhaustive over (height k, start row r0, left column x0, fill);
for each it grows x1 until the slices, BRAM36 and DSP demand fit, so every
returned candidate is feasible by construction (capacity-wise; timing is
decided by the Vivado evaluation).
"""
import math
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass, field, replace

# Heuristic constants (review Q7). None is fitted; they are the values the S28
# campaign ran with, and each can be overridden from the command line.
#
# DEFAULT_FILLS (--fills): target slice utilisation inside the rectangle. S10
#   placed designs at 0.85 without timing failures at a 10 % clock margin, and
#   S28 at zero margin rejected 14 of 198 floorplans (7 of them at 0.85); lower fills
#   give the placer headroom at the cost of more (column, CR) pairs. Four
#   levels keep one candidate per level when K = 6 (pick()).
# SLICE_MARGIN: one extra slice so rounding never makes a rectangle one slice
#   short (Vivado rejects a pblock that cannot hold its cells).
# NEAR_COLS: pick() treats two rectangles with the same rows whose edges differ
#   by at most this many SLICE columns as duplicates; 4 columns is about one
#   CLB/BRAM/DSP column group on 7-series, so near duplicates touch the same
#   tile columns and would waste a Vivado run.
# io_weight (--io-weight, 0.5): fraction of the columns between the rectangle
#   and a far pin that its routing touches; S26 measured +5..32 % for far pins,
#   0.5 keeps that penalty below the cost of one extra CR row.
DEFAULT_FILLS = (0.85, 0.7, 0.55, 0.4)
SLICE_MARGIN = 1
NEAR_COLS = 4


@dataclass
class Demand:
    luts: int = 0           # LUTs as Vivado's report_utilization counts them
    ffs: int = 0
    bram36: int = 0         # RAMB36 + FIFO36 + ceil((RAMB18 + FIFO18) / 2)
    dsp: int = 0
    lut_mem: int = 0        # LUTs used as memory (LUTRAM / SRL): need SLICEM
    lut_per_slice: float = 4.0
    ff_per_slice: float = 8.0
    io_crs: list = field(default_factory=list)      # clock regions of fixed pins

    def slices(self, fill):
        return int(math.ceil(max(self.luts / self.lut_per_slice, self.ffs / self.ff_per_slice) / fill)) + SLICE_MARGIN

    def slicems(self, fill):
        return int(math.ceil(self.lut_mem / self.lut_per_slice / fill)) if self.lut_mem else 0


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
    contain: bool = False   # also set CONTAIN_ROUTING on the pblock (idea 25)

    @property
    def cost(self):
        return self.colcr + self.io_penalty

    def xdc(self, name="cafe_pb", contain_routing=False):
        return (f"# cafe: rows={self.rows} fill={self.fill:.2f} est_colcr={self.colcr} io_penalty={self.io_penalty:.1f}\n"
                + pblock_xdc(self.ranges, contain_routing, name))

    def row(self):
        return {"cid": self.cid, "fill_target": self.fill_target, "fill": round(self.fill, 3),
                "rows": self.rows, "r0": self.r0, "x0": self.x0, "x1": self.x1,
                "y0": self.y0, "y1": self.y1, "slices": self.slices, "est_colcr": self.colcr,
                "io_penalty": round(self.io_penalty, 1), "est_cost": round(self.cost, 1),
                "ranges": " ".join(self.ranges), "crs": " ".join(self.crs), "contain_routing": int(self.contain)}


# The cells a floorplan constrains: every placeable primitive except I/O, clock
# and configuration cells (which have no sites inside the rectangle).
PBLOCK_CELLS = ("IS_PRIMITIVE && PRIMITIVE_LEVEL != INTERNAL && PRIMITIVE_GROUP != IO && "
                "PRIMITIVE_GROUP != I/O && PRIMITIVE_GROUP != CLOCK && PRIMITIVE_GROUP != CONFIGURATION && "
                "PRIMITIVE_GROUP != OTHERS")


def pblock_xdc(ranges, contain_routing=False, name="cafe_pb"):
    """The floorplan as XDC. The SAME text is read by every measured job and is
    what the user receives in best_pblock.xdc (review B3)."""
    if not ranges:
        return ""
    lines = [f"create_pblock {name}",
             f"resize_pblock [get_pblocks {name}] -add {{{' '.join(ranges)}}}",
             f"add_cells_to_pblock [get_pblocks {name}] [get_cells -quiet -hierarchical -filter {{{PBLOCK_CELLS}}}]"]
    if contain_routing:
        lines.append(f"set_property CONTAIN_ROUTING 1 [get_pblocks {name}]")
    return "\n".join(lines) + "\n"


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
    # (tile column, CR) pairs and CR names of every slice column per CR row, so a
    # candidate's cost is a union of small precomputed sets (review Q3)
    colpairs = defaultdict(lambda: defaultdict(set))
    colcrs = defaultdict(lambda: defaultdict(set))
    for sl in dev.slices:
        r = dev.row_of_y.get(sl.y)
        if r is not None:
            colpairs[sl.x][r].add((sl.tile_col, sl.cr))
            if sl.cr:
                colcrs[sl.x][r].add(sl.cr)
    hard_rows = {}
    for k in range(1, max_rows + 1):
        for r0 in range(0, nrows - k + 1):
            y0 = dev.cr_rows[r0][0]
            y1 = dev.cr_rows[r0 + k - 1][1]
            hd = sorted((h for h in dev.hard if r0 <= h.cr_xy[1] <= r0 + k - 1), key=lambda h: h.tile_col)
            hard_rows[(k, r0)] = hd
            hx = [h.tile_col for h in hd]
            pre36 = [0]
            pred = [0]
            for h in hd:
                pre36.append(pre36[-1] + (1 if h.prefix.startswith("RAMB36") else 0))
                pred.append(pred[-1] + (1 if h.prefix.startswith("DSP") else 0))
            cnt = {x: dev.slices_in(x, y0, y1) for x in dev.xs}
            cntm = {x: dev.slicem_in(x, y0, y1) for x in dev.xs} if demand.lut_mem else None
            for fill in fills:
                need = demand.slices(fill)
                need_m = demand.slicems(fill)
                for i0, x0 in enumerate(dev.xs):
                    if not dev.tile_first[x0]:
                        continue                                # start on a whole CLB tile
                    got = gotm = 0
                    for i1 in range(i0, len(dev.xs)):
                        x1 = dev.xs[i1]
                        got += cnt[x1]
                        if cntm is not None:
                            gotm += cntm[x1]
                        if got < need or gotm < need_m:
                            continue
                        if not dev.tile_last[x1]:
                            continue                            # end on a whole CLB tile
                        bx0, bx1 = dev.col_tile[x0][0], dev.col_tile[x1][1]
                        a, b = bisect_left(hx, bx0), bisect_right(hx, bx1)
                        if pre36[b] - pre36[a] >= demand.bram36 and pred[b] - pred[a] >= demand.dsp:
                            key = (x0, x1, y0, y1)
                            if key not in out:
                                out[key] = (fill, k, r0, x0, x1, y0, y1, got, i0, i1, a, b)
                            break
    cands = []
    full = max(demand.luts / demand.lut_per_slice, demand.ffs / demand.ff_per_slice)
    for (fill, k, r0, x0, x1, y0, y1, got, i0, i1, a, b) in out.values():
        hd = hard_rows[(k, r0)][a:b]
        pairs, crset = set(), set()
        for x in dev.xs[i0:i1 + 1]:
            for r in range(r0, r0 + k):
                pairs |= colpairs[x][r]
                crset |= colcrs[x][r]
        pairs |= {(h.tile_col, h.cr) for h in hd}
        crs = sorted(crset)
        ranges = [f"SLICE_X{x0}Y{y0}:SLICE_X{x1}Y{y1}"] + _hard_ranges(hd)
        c = Candidate(cid="", fill_target=fill, rows=k, r0=r0, x0=x0, x1=x1, y0=y0, y1=y1,
                      slices=got, fill=full / max(got, 1), colcr=len(pairs),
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
    duplicates (same rows and r0, both edges within NEAR_COLS columns)."""
    chosen = []

    def near(a, b):
        return a.rows == b.rows and a.r0 == b.r0 and abs(a.x0 - b.x0) <= NEAR_COLS and abs(a.x1 - b.x1) <= NEAR_COLS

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


def contain_variants(chosen, n):
    """Idea 25: the n cheapest chosen floorplans once more with CONTAIN_ROUTING
    (routing kept inside the rectangle). Measured in S28: it routes in only 8 of
    33 pairs, but where it routes it saves more (38.0 against 28.7 %), so it is an
    extra candidate, never a replacement."""
    out = []
    for c in sorted(chosen, key=lambda c: c.cost)[:max(0, n)]:
        if c.contain:
            continue
        out.append(replace(c, cid=c.cid + "_cr", contain=True))
    return out


def by_fill(cands):
    d = defaultdict(list)
    for c in cands:
        d[c.fill_target].append(c)
    return d
