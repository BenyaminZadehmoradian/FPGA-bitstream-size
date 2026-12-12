"""S15 - same function, different implementation style (BRAM/LUTRAM/FF, DSP/LUT, SRL/FF)."""
import itertools
import lib
from studylib import (point2, header, failures, pick, resources, ofat_rows, ofat_table, correlations,
                      generic_checks, DEV7, lanes_for)

META = {
    "id": "S15",
    "title": "Implementation style of one function: memory (BRAM/LUTRAM/FF), multiply (DSP/LUT), shift (SRL/FF)",
    "flow": "build",
    "question": "If the function stays fixed and only the hardware resource that implements it changes, how does the compressed size change? Which resource is the \"cheapest\" in the bitstream?",
    "hypotheses": [
        "H1: The uncompressed size is constant.",
        "H2: Memory in BRAM has the smallest compressed size (BRAM frames are filled only with non-zero content); LUTRAM and FF more.",
        "H3: Multiplication in DSP is smaller than multiplication in LUTs (few DSP frames and simple settings).",
        "H4: SRL is smaller than an FF chain (one LUT instead of 32 FFs).",
        "H5: The effects are about additive (small interaction in the factorial design).",
    ],
    "independent": "Full factorial design: MEM_STYLE (block/distributed/registers) × MULT_STYLE (DSP/LUT) × SR_STYLE (SRL/FF) = 12 points.",
    "controls": "Function (8 memories of 256×32, 16 multipliers, 64 chains of 64 bits, 5% lanes), device, 10 ns clock.",
    "measured": "LUT/FF/LUTRAM/SRL/BRAM/DSP, WNS, power, column×CR, size without/with compression.",
}
DEVICES = DEV7
MEM = {0: "block", 1: "dist", 2: "regs"}
MUL = {0: "dsp", 1: "lut"}
SR = {0: "srl", 1: "ff"}


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, _, _ = resources(ctx, part)
    pts = []
    for m, u, s in itertools.product(MEM, MUL, SR):
        gen = {"LANES": lanes_for(0.05, luts), "HETERO": 1, "MEM_N": 8, "MEM_DEPTH": 256, "MEM_STYLE": m,
               "MULT_LANES": 16, "MULT_STYLE": u, "SR_N": 64, "SR_LEN": 64, "SR_STYLE": s}
        pid = "mem_%s__mul_%s__sr_%s" % (MEM[m], MUL[u], SR[s])
        pts.append(point2(pid, part, gen, device=dev, clock_period=10,
                          labels={"mem_style": MEM[m], "mult_style": MUL[u], "sr_style": SR[s]}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    recs = ofat_rows(rows)
    base = next((x for x in recs if x["point"] == "mem_block__mul_dsp__sr_srl" and x["cb"]), None)
    for x in recs:
        if base and x["cb"]:
            x["delta"] = x["cb"] / float(base["cb"]) - 1
    L += ["## 3. Results", "", ofat_table(recs, ["mem_style", "mult_style", "sr_style", "m_lutram", "m_srl"]), ""]
    L += correlations(recs) + ["## 4. Hypothesis checks", ""] + generic_checks(recs)
    ok = [x for x in recs if x["cb"]]

    def main_effect(key, a, b):
        A = [x["cb"] for x in ok if x["a"].get(key) == a]
        B = [x["cb"] for x in ok if x["a"].get(key) == b]
        if A and B:
            return lib.mean(B) / lib.mean(A) - 1
        return None
    for h, key, a, others in (("H2", "mem_style", "block", ("dist", "regs")), ("H3", "mult_style", "dsp", ("lut",)),
                              ("H4", "sr_style", "srl", ("ff",))):
        effs = [(b, main_effect(key, a, b)) for b in others]
        txt = ", ".join("%s against %s: %s" % (b, a, lib.pct(e, 2)) for b, e in effs if e is not None)
        okh = all(e is not None and e > 0 for _, e in effs) if effs else None
        L.append("- **%s**: %s — %s" % (h, "✅" if okh else ("⚪" if okh is None else "❌"), txt or "—"))
    # additivity: predict every point from main effects
    if base and len(ok) >= 8:
        eff = {}
        for key, ref in (("mem_style", "block"), ("mult_style", "dsp"), ("sr_style", "srl")):
            for v in {x["a"].get(key) for x in ok}:
                e = main_effect(key, ref, v)
                eff[(key, v)] = e or 0.0
        errs = []
        for x in ok:
            pred = base["cb"] * (1 + sum(eff[(k, x["a"].get(k))] for k in ("mem_style", "mult_style", "sr_style")))
            errs.append(abs(x["cb"] / pred - 1))
        L.append("- **H5** (additivity): mean error of the main-effects model = %s, max = %s" % (
            lib.pct(lib.mean(errs), 2), lib.pct(max(errs), 2)))
    L.append("")
    return "\n".join(L + failures(rows))
