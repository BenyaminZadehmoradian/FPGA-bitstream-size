"""S25 - two revisions of a design: how many frames change? (difference-based reconfiguration cost)"""
import lib
from studylib import (point2, header, failures, pick, resources, lanes_for, DEV7)

META = {
    "id": "S25",
    "title": "Two versions of one design: how many frames change? (cost of difference-based reconfiguration)",
    "flow": "build",
    "question": "When a design changes a little (one more lane, one multiplier, or another seed), in how many frames does the new bitstream differ from the old one? What effect do free placement, an aligned pblock and incremental implementation (`read_checkpoint -incremental`) have on this number? This number is the size of a difference-based partial.",
    "hypotheses": [
        "H1: With free placement and a fresh implementation, even a small change alters a large part of the used frames (the placement of the whole design moves).",
        "H2: Incremental implementation greatly reduces the number of differing frames.",
        "H3: An aligned pblock confines the differing frames to the pblock region (fewer than the free case).",
        "H4: The smallest difference is with pblock + incremental.",
    ],
    "independent": "Type of change (one added lane, one added multiplier, another seed) × placement (free, pblock) × implementation (fresh, incremental) × design (5% and 12% LUT).",
    "controls": "Device xc7a100t, 10 ns clock, default options.",
    "measured": "Frames that differ between the two uncompressed bitstreams, number of runs, estimated size of the difference partial, compressed size of both versions.",
}
DEVICES = DEV7


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for dn, frac in (("l05", 0.05), ("l12", 0.12)):
        g1 = {"LANES": lanes_for(frac, luts), "HETERO": 1, "SEED": 1}
        changes = [("add_lane", dict(g1, LANES=g1["LANES"] + 1)),
                   ("add_mult", dict(g1, MULT_LANES=1)),
                   ("new_seed", dict(g1, SEED=2))]
        for cid, g2 in changes:
            for pm, pb in (("free", None), ("pb", {"mode": "slices", "fill": 0.7, "rows_cr": 1})):
                for inc in (0, 1):
                    pid = "%s_%s_%s_%s" % (dn, cid, pm, "incr" if inc else "fresh")
                    pts.append(point2(pid, part, g1, device=dev, clock_period=10, pblock=pb,
                                      pair_generics=g2, pair_incremental=inc,
                                      labels={"design": dn, "change": cid, "placement": pm, "impl": "incr" if inc else "fresh"}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    pts = {}
    for r in rows:
        if r.get("status") == "OK" and r.get("variant") == "u":
            pts[r["point"]] = r
    c2 = {r["point"]: r for r in rows if r.get("status") == "OK" and r.get("variant") == "p2c"}
    c1 = {r["point"]: r for r in rows if r.get("status") == "OK" and r.get("variant") == "c"}
    tab = []
    for p, r in sorted(pts.items()):
        nz = lib.to_float(r.get("nonzero_frac"))
        frames = lib.to_float(r.get("pair_frames_a"))
        df = lib.to_int(r.get("pair_diff_frames"))
        tab.append([r.get("design"), r.get("change"), r.get("placement"), r.get("impl"),
                    lib.fnum(df), lib.pct(lib.to_float(r.get("pair_diff_frac")), 2),
                    lib.pct(df / (nz * frames), 1) if df is not None and nz and frames else "—",
                    lib.fnum(r.get("pair_diff_runs")), lib.fnum(r.get("pair_diff_bytes_est")),
                    lib.fnum(c1.get(p, {}).get("bin_bytes")), lib.fnum(c2.get(p, {}).get("bin_bytes"))])
    L += ["## 3. Results", "",
          lib.md_table(["Design", "Change", "Placement", "Implementation", "Differing frames", "Share of all", "Share of the non-zero frames of version 1",
                        "Runs", "Difference partial (B, estimate)", "Compressed version 1", "Compressed version 2"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    def get(d, c, pm, im):
        return lib.to_int(pts.get("%s_%s_%s_%s" % (d, c, pm, im), {}).get("pair_diff_frames"))
    for d in ("l05", "l12"):
        for c in ("add_lane", "add_mult", "new_seed"):
            v = {(pm, im): get(d, c, pm, im) for pm in ("free", "pb") for im in ("fresh", "incr")}
            if None in v.values():
                continue
            L.append("- %s / %s: free-fresh %s, free-incremental %s, pblock-fresh %s, pblock-incremental %s frames" % (
                d, c, lib.fnum(v[("free", "fresh")]), lib.fnum(v[("free", "incr")]), lib.fnum(v[("pb", "fresh")]), lib.fnum(v[("pb", "incr")])))
    L += ["", "- H2: incremental column against fresh; H3: pblock against free; H4: minimum in pblock-incremental.", ""]
    return "\n".join(L + failures(rows))
