#!/usr/bin/env python3
"""S38 - cafe v3 features measured in Vivado on the S28 pairs.

Two cafe result sets (cafe/eval/evaluate.py --set ...), same pairs, same clock
periods (the shared calibration of cafe_runs/eval):

  full    cafe -k 6 --contain-top 1 --keep-netlists          (every floorplan routed)
  screen  cafe -k 6 --route-top 2                            (all placed, 2 routed)

and the co-simulation results of tools/netlist_cosim.py --cafe-out <full pairs>.

  A  function check: netlist hashes after opt_design and after routing, every
     floorplan against the pair's baseline; co-simulation where they differ
  B  idea 25: the cheapest floorplan once more with CONTAIN_ROUTING
  C  idea 19: place-only screening - same winner? bytes lost? Vivado time saved?

    python3 -I experiments/analysis/cafe_v3_study.py cafe_runs/v3 cafe_runs/v3rt \
        cafe_runs/v3/cosim.json results/S38_cafe_function_screening
"""
import csv
import json
import math
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cafe import analysis  # noqa: E402

f = analysis.fnum
T_KEYS = ("t_opt", "t_netlist_opt", "t_place", "t_checkpoint", "t_load", "t_route", "t_netlist_route",
          "t_measure", "t_bitstream")


def load_set(d):
    out = {}
    for p in sorted(Path(d).glob("*@*")):
        res, summ = p / "cafe" / "results.csv", p / "cafe" / "summary.json"
        if not (res.exists() and summ.exists()):
            continue
        rows = list(csv.DictReader(open(res)))
        for r in rows:
            r["done"] = r.get("done") == "True"
        out[p.name] = {"rows": {r["cid"]: r for r in rows}, "summary": json.loads(summ.read_text())}
    return out


def choose(rows, keep=lambda r: True):
    """cafe's selection (timing met, hold met, smallest) over the rows kept"""
    own = [r for r in rows.values() if not r["cid"].startswith("free_") and (r["cid"] == "free" or keep(r))]
    best, _ = analysis.select([dict(r) for r in own], 0.0)
    return best


def saving(base, r):
    b0 = f(base.get("bytes_compressed"))
    return round(100 * (1 - f(r["bytes_compressed"]) / b0), 2) if (r and b0) else None


def vtime(r, wall_keys=("wall_full", "wall_place", "wall_route")):
    """(wall-clock seconds of the Vivado processes, seconds of the measured stages)"""
    w = sum(f(r.get(k), 0.0) for k in wall_keys)
    t = sum(f(r.get(k), 0.0) for k in T_KEYS)
    return w, t


def mean(v):
    v = [x for x in v if x is not None]
    return (round(st.mean(v), 2) if v else None), len(v)


def plain(r):
    return r["cid"] != "free" and not r["cid"].startswith("free_") and str(r.get("contain_routing", "0")) != "1"


# ----------------------------------------------------------------------------- A function
def part_a(full, screen, cosim, L, recs):
    L.append("## A. Does a floorplan change the implemented function?\n")
    L.append("Each run writes its functional netlist (`write_verilog -mode funcsim`) after opt_design and after "
             "routing; cafe hashes it without comments and attributes (`cafe/flow.py` `netlist_digest`). "
             "Equal hashes = identical cells, connections and INIT values = the same function.\n")
    tot = {"opt_n": 0, "opt_same": 0, "route_n": 0, "route_same": 0}
    best_opt, best_route, det = [], [], []
    for pair, s in sorted(full.items()):
        rows = s["rows"]
        base = rows.get("free", {})
        bo, br = base.get("netlist_opt_sha"), base.get("netlist_route_sha")
        fp = [r for r in rows.values() if r["cid"] != "free" and not r["cid"].startswith("free_")]
        on = [r for r in fp if r.get("netlist_opt_sha")]
        rn = [r for r in fp if r.get("netlist_route_sha")]
        rec = recs.setdefault(pair, {"pair": pair})
        rec.update(opt_checked=len(on), opt_same=sum(r["netlist_opt_sha"] == bo for r in on),
                   route_checked=len(rn), route_same=sum(r["netlist_route_sha"] == br for r in rn))
        tot["opt_n"] += rec["opt_checked"]; tot["opt_same"] += rec["opt_same"]
        tot["route_n"] += rec["route_checked"]; tot["route_same"] += rec["route_same"]
        n = s["summary"].get("netlist") or {}
        rec["best"] = s["summary"].get("best")
        rec["best_opt_same"], rec["best_route_same"] = n.get("best_opt_same"), n.get("best_route_same")
        if rec["best"] not in (None, "free"):
            if rec["best_opt_same"] is not None:
                best_opt.append(rec["best_opt_same"])
            if rec["best_route_same"] is not None:
                best_route.append(rec["best_route_same"])
        o = screen.get(pair, {}).get("rows", {}).get("free", {})
        if bo and o.get("netlist_opt_sha"):
            det.append(bo == o["netlist_opt_sha"])
            rec["baseline_opt_same_across_sets"] = int(bo == o["netlist_opt_sha"])
    L.append("| | checked | identical to the baseline |")
    L.append("|---|---|---|")
    L.append(f"| every floorplan, after opt_design | {tot['opt_n']} | {tot['opt_same']} |")
    L.append(f"| every floorplan, after routing | {tot['route_n']} | {tot['route_same']} |")
    L.append(f"| cafe's choice, after opt_design | {len(best_opt)} | {sum(1 for x in best_opt if x)} |")
    L.append(f"| cafe's choice, after routing | {len(best_route)} | {sum(1 for x in best_route if x)} |")
    if det:
        L.append(f"| baseline of the two sets (separate synthesis), after opt_design | {len(det)} | {sum(det)} |")
    L.append("")
    if cosim:
        done = [c for c in cosim if c.get("ok") is not None and "cycles" in c]
        L.append("**Co-simulation** (`tools/netlist_cosim.py`, xsim, random inputs every cycle, all outputs compared "
                 "every cycle) of the baseline against cafe's choice:\n")
        L.append("| pair | post-route hash equal | cycles | output bits | mismatches |")
        L.append("|---|---|---|---|---|")
        for c in sorted(cosim, key=lambda c: c.get("cafe_out", "")):
            pair = Path(c.get("cafe_out", "")).parent.name
            rec = recs.setdefault(pair, {"pair": pair})
            rec.update(cosim_cycles=c.get("cycles"), cosim_mismatches=c.get("mismatches"), cosim_reason=c.get("reason", ""))
            if "cycles" in c:
                L.append(f"| {pair} | {c.get('netlist_route_same')} | {c['cycles']} | {c.get('output_bits')} | {c['mismatches']} |")
            else:
                L.append(f"| {pair} | {c.get('netlist_route_same')} | — | — | {c.get('reason', '')} |")
        L.append(f"\n{sum(1 for c in done if c['mismatches'] == 0)} of {len(done)} co-simulations without a mismatch.\n")


# ----------------------------------------------------------------------------- B contain
def part_b(full, L, recs):
    L.append("## B. Idea 25: CONTAIN_ROUTING as an extra candidate\n")
    L.append("`--contain-top 1`: the cheapest floorplan is implemented once more with `CONTAIN_ROUTING` "
             "(routing kept inside the rectangle).\n")
    n = routed = feas = wins = 0
    sv_with, sv_without, delta = [], [], []
    for pair, s in sorted(full.items()):
        rows = s["rows"]
        base = rows.get("free")
        if not base or not analysis.ok(base):
            continue
        cr = [r for r in rows.values() if str(r.get("contain_routing", "0")) == "1"]
        if not cr:
            continue
        n += 1
        b_all = choose(rows)
        b_plain = choose(rows, plain)
        rec = recs.setdefault(pair, {"pair": pair})
        rec["contain_routed"] = int(any(analysis.ok(r) for r in cr))
        rec["contain_wins"] = int(bool(b_all) and b_all["cid"].endswith("_cr"))
        rec["saving_with_contain"] = saving(base, b_all)
        rec["saving_without_contain"] = saving(base, b_plain)
        routed += rec["contain_routed"]
        wins += rec["contain_wins"]
        floor = analysis.timing_floor(list(rows.values()), 0.0)
        hfloor = analysis.hold_floor(list(rows.values()), 0.0)
        feas += int(any(analysis.feasible(r, floor, hfloor) for r in cr))
        sv_with.append(rec["saving_with_contain"])
        sv_without.append(rec["saving_without_contain"])
        if rec["saving_with_contain"] is not None and rec["saving_without_contain"] is not None:
            delta.append(rec["saving_with_contain"] - rec["saving_without_contain"])
    if not n:
        L.append("No CONTAIN_ROUTING runs in this set.\n")
        return
    mw, mo = mean(sv_with)[0], mean(sv_without)[0]
    L.append("| | value |")
    L.append("|---|---|")
    L.append(f"| pairs | {n} |")
    L.append(f"| CONTAIN_ROUTING routed without errors | {routed} |")
    L.append(f"| ... and met timing | {feas} |")
    L.append(f"| chosen by cafe | {wins} |")
    L.append(f"| mean saving without / with the extra candidate | {mo} % / {mw} % |")
    if delta:
        L.append(f"| gain (percentage points): mean / max | {round(st.mean(delta), 2)} / {round(max(delta), 2)} |")
    L.append("")


# ----------------------------------------------------------------------------- C screening
def part_c(full, screen, L, recs):
    L.append("## C. Idea 19: place every floorplan, route only 2 (`--route-top 2`)\n")
    L.append("The screening set runs cafe again with `--route-top 2`; the full set routes all six. Same pairs, same "
             "clock; synthesis is repeated per set (deterministic: see A). Times: wall clock of every Vivado "
             "process of the floorplans (start-up and checkpoint loading included) and the sum of the stages "
             "measured inside Vivado. Baselines are the same in both and are left out.\n")
    same = n = 0
    regret, tw_f, tw_s, ts_f, ts_s, offl = [], [], [], [], [], []
    for pair in sorted(set(full) & set(screen)):
        fr, sr = full[pair]["rows"], screen[pair]["rows"]
        base_f, base_s = fr.get("free"), sr.get("free")
        if not (base_f and base_s and analysis.ok(base_f) and analysis.ok(base_s)):
            continue
        bf = choose(fr, plain)
        bs = choose(sr, plain)
        n += 1
        rec = recs.setdefault(pair, {"pair": pair})
        rec["full_best"], rec["screen_best"] = (bf or {}).get("cid"), (bs or {}).get("cid")
        rec["full_saving"], rec["screen_saving"] = saving(base_f, bf), saving(base_s, bs)
        same += int(rec["full_best"] == rec["screen_best"])
        if rec["full_saving"] is not None and rec["screen_saving"] is not None:
            regret.append(rec["full_saving"] - rec["screen_saving"])
        wf = [vtime(r) for r in fr.values() if plain(r)]
        ws = [vtime(r) for r in sr.values() if plain(r)]
        rec["full_wall_s"], rec["screen_wall_s"] = round(sum(w for w, _ in wf), 1), round(sum(w for w, _ in ws), 1)
        rec["full_stage_s"], rec["screen_stage_s"] = round(sum(t for _, t in wf), 1), round(sum(t for _, t in ws), 1)
        tw_f.append(rec["full_wall_s"]); tw_s.append(rec["screen_wall_s"])
        ts_f.append(rec["full_stage_s"]); ts_s.append(rec["screen_stage_s"])
        # the same rule applied to the full set (as S31): would the 2 smallest placed footprints hold the winner?
        cands = [r for r in fr.values() if plain(r) and f(r.get("place_colcr")) is not None]
        cands.sort(key=lambda r: (f(r["place_colcr"]), f(r.get("est_cost"), 0)))
        top = {r["cid"] for r in cands[:2]}
        bo = choose(fr, lambda r: plain(r) and r["cid"] in top)
        rec["offline_saving"] = saving(base_f, bo)
        if rec["offline_saving"] is not None and rec["full_saving"] is not None:
            offl.append(rec["full_saving"] - rec["offline_saving"])
    if not n:
        L.append("No pairs in both sets yet.\n")
        return
    pct = lambda a, b: round(100 * (1 - sum(b) / sum(a)), 1) if sum(a) else None
    L.append("| | value |")
    L.append("|---|---|")
    L.append(f"| pairs | {n} |")
    L.append(f"| same floorplan chosen | {same} |")
    if regret:
        L.append(f"| saving lost (percentage points): mean / median / max | {round(st.mean(regret), 2)} / "
                 f"{round(st.median(regret), 2)} / {round(max(regret), 2)} |")
    L.append(f"| mean saving: all routed / screening | {mean([recs[p].get('full_saving') for p in recs])[0]} % / "
             f"{mean([recs[p].get('screen_saving') for p in recs])[0]} % |")
    L.append(f"| Vivado wall time of the floorplans: all routed / screening | {round(sum(tw_f) / 3600, 2)} h / "
             f"{round(sum(tw_s) / 3600, 2)} h (**{pct(tw_f, tw_s)} % less**) |")
    L.append(f"| sum of measured stages: all routed / screening | {round(sum(ts_f) / 3600, 2)} h / "
             f"{round(sum(ts_s) / 3600, 2)} h ({pct(ts_f, ts_s)} % less) |")
    if offl:
        L.append(f"| same rule applied to the full set (as S31): loss mean / max | {round(st.mean(offl), 2)} / "
                 f"{round(max(offl), 2)} pp |")
    L.append("")


def main(argv=None):
    argv = argv or sys.argv[1:]
    if len(argv) < 4:
        sys.exit(__doc__)
    full, screen = load_set(argv[0]), load_set(argv[1])
    cj = Path(argv[2])
    cosim = json.loads(cj.read_text()) if cj.exists() else []
    out = Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    recs = {}
    L = ["# S38: cafe function check, CONTAIN_ROUTING candidate and place-only screening (Vivado)", "",
         f"Full set: {len(full)} pairs (`{argv[0]}`); screening set: {len(screen)} pairs (`{argv[1]}`); "
         f"co-simulations: {len(cosim)}.", ""]
    part_a(full, screen, cosim, L, recs)
    part_b(full, L, recs)
    part_c(full, screen, L, recs)
    rows = [recs[k] for k in sorted(recs)]
    analysis.write_csv(out / "pairs.csv", rows)
    (out / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
