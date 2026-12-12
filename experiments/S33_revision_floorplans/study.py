"""S33 - idea 11: floorplans for version updates. How many frames differ between two
revisions, on more revision pairs, pblock fills and two devices than S25?"""
import lib
from studylib import point2, header, failures, resources, lanes_for

META = {
    "id": "S33",
    "title": "A fence for version updates (idea 11): frames that differ between two versions",
    "flow": "build",
    "question": "Do a pblock and incremental implementation also reduce the number of frames that differ between version 1 and 2 for more kinds of change, two pblock fills and two devices (extension of S25)?",
    "hypotheses": [
        "H1: pblock + incremental has the fewest differing frames for all changes and both devices.",
        "H2: A fuller pblock (fill 0.85) gives fewer differing frames than a less full pblock (fill 0.5).",
        "H3: Without incremental, a pblock alone does not reduce the differing frames (S25: free and fresh pblock are both large).",
    ],
    "independent": "Change (5 kinds) × placement (free, pblock fill 0.85, pblock fill 0.5) × implementation (fresh, incremental) × design (5% and 12% LUT) × device (xc7a100t, xc7a200t).",
    "controls": "10 ns clock, default options, fixed RTL top2.",
    "measured": "Frames that differ between the two uncompressed bitstreams (tools/bitstream_frames.py frame_diff), compressed size of both versions.",
}
DEVICES = ["xc7a100t", "xc7a200t"]
PLACE = [("free", None), ("pb85", {"mode": "slices", "fill": 0.85, "rows_cr": 1}),
         ("pb50", {"mode": "slices", "fill": 0.5, "rows_cr": 1})]


def points(ctx):
    pts = []
    for dev in DEVICES:
        part = ctx.part(dev)
        if not part:
            continue
        luts, _, _ = resources(ctx, part)
        for dn, frac in (("l05", 0.05), ("l12", 0.12)):
            g1 = {"LANES": lanes_for(frac, luts), "HETERO": 1, "SEED": 1}
            changes = [("add_lane", dict(g1, LANES=g1["LANES"] + 1)),
                       ("remove_lane", dict(g1, LANES=g1["LANES"] - 1)),
                       ("add_mult", dict(g1, MULT_LANES=1)),
                       ("add_counter", dict(g1, COUNTER=1)),
                       ("new_seed", dict(g1, SEED=2))]
            for cid, g2 in changes:
                for pm, pb in PLACE:
                    for inc in (0, 1):
                        pid = "%s_%s_%s_%s_%s" % (dev, dn, cid, pm, "incr" if inc else "fresh")
                        pts.append(point2(pid, part, g1, device=dev, clock_period=10, pblock=pb,
                                          pair_generics=g2, pair_incremental=inc,
                                          labels={"device": dev, "design": dn, "change": cid, "placement": pm,
                                                  "impl": "incr" if inc else "fresh"}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    u = {r["point"]: r for r in rows if r.get("status") == "OK" and r.get("variant") == "u"}
    tab = []
    for p, r in sorted(u.items()):
        tab.append([r.get("device"), r.get("design"), r.get("change"), r.get("placement"), r.get("impl"),
                    lib.fnum(lib.to_int(r.get("pair_diff_frames"))), lib.pct(lib.to_float(r.get("pair_diff_frac")), 2)])
    L += ["## Results", "", lib.md_table(["Device", "Design", "Change", "Placement", "Implementation", "Differing frames", "Share of all"], tab), ""]
    # H1: per (device, design, change) the minimum
    L += ["## Hypothesis checks", ""]
    groups = {}
    for p, r in u.items():
        groups.setdefault((r.get("device"), r.get("design"), r.get("change")), {})[(r.get("placement"), r.get("impl"))] = \
            lib.to_int(r.get("pair_diff_frames"))
    wins = 0
    n = 0
    for k, v in sorted(groups.items()):
        v = {kk: vv for kk, vv in v.items() if vv is not None}
        if len(v) < 6:
            continue
        n += 1
        best = min(v, key=v.get)
        wins += best[0].startswith("pb") and best[1] == "incr"
        L.append("- %s / %s / %s: fewest %s frames with %s-%s" % (k[0], k[1], k[2], lib.fnum(v[best]), best[0], best[1]))
    L += ["", "H1: pblock + incremental was the lowest in %d of %d groups." % (wins, n), ""]
    return "\n".join(L + failures(rows))
