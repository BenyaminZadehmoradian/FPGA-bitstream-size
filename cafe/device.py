"""Device model: the configuration geometry of one FPGA part.

Built from sites.csv, which cafe_prepare.tcl exports once per part:

    site,type,x,y,rpm_x,rpm_y,tile_col,cr

for every SLICE, RAMB18/RAMB36 and DSP site. The configuration-frame model
used everywhere in cafe is the one measured in S01-S27:

    compressed size  ~  a + b * (number of distinct (tile column, clock region)
                                  pairs the implementation touches)

so the model only has to know, for each site, its tile column and its clock
region. x/y are the indices in the site name (SLICE_X<x>Y<y>), rpm_* the
relative placement grid that is common to all site types.
"""
import csv
import re
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass, field

CR_RE = re.compile(r"X(\d+)Y(\d+)")


@dataclass
class Site:
    name: str
    type: str
    x: int
    y: int
    rpm_x: int
    rpm_y: int
    tile_col: int
    cr: str

    def __post_init__(self):
        # parsed once: generate() used to run this regex ~10^7 times (review Q3)
        m = CR_RE.search(self.cr or "")
        self._cr_xy = (int(m.group(1)), int(m.group(2))) if m else (-1, -1)
        self._prefix = self.name.split("_X")[0]

    @property
    def prefix(self):
        return self._prefix

    @property
    def cr_xy(self):
        return self._cr_xy

    @property
    def is_slicem(self):
        return self.type.upper().startswith("SLICEM")


@dataclass
class Device:
    part: str
    slices: list = field(default_factory=list)
    hard: list = field(default_factory=list)          # RAMB18/RAMB36/DSP sites

    # derived ------------------------------------------------------------
    def build(self):
        self.cols = defaultdict(list)                  # slice x -> sorted sites
        for s in self.slices:
            self.cols[s.x].append(s)
        for x in self.cols:
            self.cols[x].sort(key=lambda s: s.y)
        self.col_ys = {x: [s.y for s in v] for x, v in self.cols.items()}
        self.col_mys = {x: [s.y for s in v if s.is_slicem] for x, v in self.cols.items()}
        self.xs = sorted(self.cols)
        self.ymax = max(s.y for s in self.slices)
        # clock-region rows: slice-y range of every CR row (Y index of the CR)
        rows = defaultdict(lambda: [10 ** 9, -1])
        for s in self.slices:
            _, ry = s.cr_xy
            r = rows[ry]
            r[0] = min(r[0], s.y)
            r[1] = max(r[1], s.y)
        self.cr_rows = [tuple(rows[k]) for k in sorted(rows)]   # index = CR Y
        # rpm extents of every slice row / column
        self.row_rpm = {}
        for s in self.slices:
            lo, hi = self.row_rpm.get(s.y, (s.rpm_y, s.rpm_y))
            self.row_rpm[s.y] = (min(lo, s.rpm_y), max(hi, s.rpm_y))
        self.col_rpm = {}
        for s in self.slices:
            lo, hi = self.col_rpm.get(s.x, (s.rpm_x, s.rpm_x))
            self.col_rpm[s.x] = (min(lo, s.rpm_x), max(hi, s.rpm_x))
        # containment of hard blocks uses the tile-column grid (shared by all
        # site types) and clock-region rows - RPM coordinates of RAMB36 sites
        # did not line up with the SLICE grid on xc7a100t
        self.col_tile = {}
        for s in self.slices:
            lo, hi = self.col_tile.get(s.x, (s.tile_col, s.tile_col))
            self.col_tile[s.x] = (min(lo, s.tile_col), max(hi, s.tile_col))
        self.row_of_y = {}
        for s in self.slices:
            self.row_of_y[s.y] = s.cr_xy[1]
        # whole CLB tiles: a rectangle starts at the first and ends at the last
        # SLICE column of a tile. 7-series has two SLICE columns per CLB tile,
        # UltraScale(+) one - so this replaces the old "x0 even, x1 odd" rule,
        # which wrongly removed half the start/end columns on UltraScale+ (B10).
        tile_of = {x: max(set(s.tile_col for s in v), key=[s.tile_col for s in v].count)
                   for x, v in self.cols.items()}
        by_tile = defaultdict(list)
        for x, t in tile_of.items():
            by_tile[t].append(x)
        self.tile_first = {x: x == min(by_tile[tile_of[x]]) for x in self.xs}
        self.tile_last = {x: x == max(by_tile[tile_of[x]]) for x in self.xs}
        self.hard_by_prefix = defaultdict(list)
        for h in self.hard:
            self.hard_by_prefix[h.prefix].append(h)
        self.crs = sorted({s.cr for s in self.slices if s.cr})
        return self

    @property
    def n_cr_rows(self):
        return len(self.cr_rows)

    def slices_in(self, x, y0, y1):
        ys = self.col_ys.get(x, [])
        return bisect_right(ys, y1) - bisect_left(ys, y0)

    def slicem_in(self, x, y0, y1):
        ys = self.col_mys.get(x, [])
        return bisect_right(ys, y1) - bisect_left(ys, y0)

    def sites_in_box(self, x0, x1, y0, y1):
        """Slices in [x0,x1]x[y0,y1] plus the hard sites inside its RPM box."""
        sl = []
        for x in self.xs:
            if x0 <= x <= x1:
                ys = self.col_ys[x]
                sl.extend(self.cols[x][bisect_left(ys, y0):bisect_right(ys, y1)])
        tc0, tc1 = self.col_tile[x0][0], self.col_tile[x1][1]
        r0, r1 = self.row_of_y[y0], self.row_of_y[y1]
        hd = [h for h in self.hard if tc0 <= h.tile_col <= tc1 and r0 <= h.cr_xy[1] <= r1]
        return sl, hd

    def colcr(self, sites):
        return len({(s.tile_col, s.cr) for s in sites})

    def cr_name_at(self, x, y):
        """Clock region of the slice closest to (x, y)."""
        best, bd = None, None
        for s in self.cols.get(x, []) or self.slices:
            d = abs(s.y - y) + abs(s.x - x)
            if bd is None or d < bd:
                best, bd = s, d
        return best.cr if best else ""


def load(sites_csv, part=""):
    dev = Device(part=part)
    with open(sites_csv, newline="") as fh:
        for r in csv.DictReader(fh):
            try:
                s = Site(r["site"], r["type"], int(r["x"]), int(r["y"]),
                         int(float(r["rpm_x"])), int(float(r["rpm_y"])),
                         int(float(r["tile_col"])), r["cr"])
            except (ValueError, KeyError):
                continue
            if s.type.startswith("SLICE"):
                dev.slices.append(s)
            else:
                dev.hard.append(s)
    if not dev.slices:
        raise ValueError(f"{sites_csv}: no SLICE sites")
    return dev.build()


def synthetic(part="mock7a", n_clb_cols=40, cr_cols=2, cr_rows=4, cr_h=50,
              bram_every=8, dsp_every=8):
    """A 7-series-like device for offline tests: CLB columns (2 slices each),
    a BRAM column after every `bram_every` CLB columns and a DSP column after
    every `dsp_every` (offset by half). One BRAM36 / DSP pair per 5 slice rows."""
    dev = Device(part=part)
    tile_col = 0
    sx = 0
    bx = dx = 0
    rpm = 0
    per_cr_x = max(1, n_clb_cols // cr_cols)
    for c in range(n_clb_cols):
        tile_col += 2                                   # INT + CLB
        crx = min(cr_cols - 1, c // per_cr_x)
        for half in (0, 1):
            rpm += 1
            for y in range(cr_rows * cr_h):
                cr = f"X{crx}Y{y // cr_h}"
                dev.slices.append(Site(f"SLICE_X{sx}Y{y}", "SLICEL", sx, y, rpm, 2 * y, tile_col, cr))
            sx += 1
        if (c + 1) % bram_every == 0:
            tile_col += 2
            rpm += 1
            for y in range(0, cr_rows * cr_h, 5):
                cr = f"X{crx}Y{y // cr_h}"
                dev.hard.append(Site(f"RAMB36_X{bx}Y{y // 5}", "RAMB36E1", bx, y // 5, rpm, 2 * y, tile_col, cr))
                for k in (0, 1):
                    dev.hard.append(Site(f"RAMB18_X{bx}Y{2 * (y // 5) + k}", "RAMB18E1", bx, 2 * (y // 5) + k, rpm, 2 * y + k, tile_col, cr))
            bx += 1
        if (c + 1 + dsp_every // 2) % dsp_every == 0:
            tile_col += 2
            rpm += 1
            for y in range(0, cr_rows * cr_h, 5):
                cr = f"X{crx}Y{y // cr_h}"
                for k in (0, 1):
                    dev.hard.append(Site(f"DSP48_X{dx}Y{2 * (y // 5) + k}", "DSP48E1", dx, 2 * (y // 5) + k, rpm, 2 * y + k, tile_col, cr))
            dx += 1
    return dev.build()
