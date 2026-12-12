"""S21 - every BITSTREAM.* / CONFIG_* property and every legal value, enumerated by Vivado itself."""
import lib
from studylib import point2, header, failures, pick, resources, lanes_for, STD_VARIANTS, DEVUS

META = {
    "id": "S21",
    "title": "All bitstream properties and all their allowed values (list from Vivado itself)",
    "flow": "build",
    "min_timeout": 6 * 3600,       # one point writes up to 80 bitstreams
    "question": "Which `BITSTREAM.*` and `CONFIG_*` properties change the bitstream size (without and with compression)? Instead of a manual list (S05), Vivado itself gives all properties and allowed values.",
    "hypotheses": [
        "H1: Most properties do not change the size (only the value of a few registers in the header).",
        "H2: The properties that change the size are few: COMPRESS, PERFRAMECRC, DEBUGBITSTREAM, (on US+) a few others; all are explained by a change of the FDRI data or by a command added to each frame.",
        "H3: No allowed value makes the size smaller than COMPRESS=TRUE.",
    ],
    "independent": "Each (property, non-default allowed value) is one variant, once without and once with COMPRESS.",
    "controls": "One fixed routed design per device (each variant from a fresh open_checkpoint).",
    "measured": "Size, md5, write_bitstream error for each variant.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t"]


# Vivado 2025.2.1 segfaulted (inside write_bitstream) after ~250 bitstreams in one
# process, so the list is split into chunks of CHUNK variants, each in its own
# Vivado run. Vivado is deterministic, so every chunk re-creates the identical
# routed design (S06). 7-series has 183 auto variants; UltraScale+ more.
CHUNK = 40
N_AUTO = {"7": 200, "usp": 320}


def points(ctx):
    pts = []
    for devs, tag in ((DEVICES, "7"), (DEVUS, "usp")):
        part, dev = pick(ctx, devs)
        if not part:
            continue
        luts, _, _ = resources(ctx, part)
        for first in range(0, N_AUTO[tag], CHUNK):
            pts.append(point2("auto_%s_%03d" % (tag, first), part, {"LANES": lanes_for(0.3, luts), "HETERO": 1},
                              variants=STD_VARIANTS, device=dev, clock_period=10, auto_bitstream_props=1,
                              auto_compress_too=1, auto_range=[first, CHUNK], route_footprint=0,
                              labels={"family": tag, "chunk": first}))
    return pts


def report(rows, env):
    L = header(META, env, rows)
    L += ["## 3. Results", ""]
    for fam in sorted({r.get("family") for r in rows if r.get("family")}):
        rs = [r for r in rows if r.get("family") == fam]
        base_u = next((lib.to_int(r["bin_bytes"]) for r in rs if r.get("variant") == "u" and r.get("status") == "OK"), None)
        base_c = next((lib.to_int(r["bin_bytes"]) for r in rs if r.get("variant") == "c" and r.get("status") == "OK"), None)
        L += ["### `%s` (%s) — base: uncompressed %s B, compressed %s B" % (
            fam, rs[0].get("part", ""), lib.fnum(base_u), lib.fnum(base_c)), ""]
        cs = {r.get("bin_md5") for r in rs if r.get("variant") == "c" and r.get("status") == "OK"}
        L += ["- Reproducibility: compressed base in %d chunks → %d distinct md5 (%s)" % (
            len({r.get("point") for r in rs if r.get("variant") == "c"}), len(cs),
            "deterministic ✅" if len(cs) == 1 else "⚠ designs are not identical"), ""]
        by = {}
        for r in rs:
            if not r.get("auto_property"):
                continue
            k = (r["auto_property"], r.get("auto_value"))
            d = by.setdefault(k, {"default": r.get("auto_default", "")})
            comp = str(r.get("auto_compressed")) == "1"
            if r.get("status") == "OK":
                d["c" if comp else "u"] = lib.to_int(r["bin_bytes"])
            else:
                d["err"] = (r.get("error") or r.get("status"))[:80]
        changed, same, err = [], [], []
        for (p, v), d in sorted(by.items()):
            du = (d.get("u") - base_u) if d.get("u") and base_u else None
            dc = (d.get("c") - base_c) if d.get("c") and base_c else None
            row = [p, v, d["default"], lib.fnum(d.get("u")), "%+d" % du if du is not None else "—",
                   lib.fnum(d.get("c")), "%+d" % dc if dc is not None else "—", d.get("err", "")]
            if d.get("err") and d.get("u") is None:
                err.append(row)
            elif (du or 0) != 0 or (dc or 0) != 0:
                changed.append(row)
            else:
                same.append(row)
        hdr = ["Property", "Value", "Default", "Uncompressed (B)", "Δ", "Compressed (B)", "Δ", "Error"]
        L += ["**Properties that change the size (%d):**" % len(changed), "", lib.md_table(hdr, changed) if changed else "None.", "",
              "**No effect on size (%d variants):** %s" % (len(same), ", ".join(sorted({"`%s`" % r[0] for r in same}))), "",
              "**Errors (%d):**" % len(err), "", lib.md_table(hdr, err) if err else "None.", ""]
        tot = len(by)
        L.append("- **H1**: %d of %d (property, value) without effect → %s" % (len(same), tot, "✅" if tot and len(same) > tot / 2 else "❌"))
        smaller = [r for r in changed if r[5] not in ("—", "") and base_c and lib.to_int(r[5].replace(",", "")) and lib.to_int(r[5].replace(",", "")) < base_c]
        L.append("- **H3**: values that are smaller than the compressed base with compression: %s" % (
            ", ".join("%s=%s" % (r[0], r[1]) for r in smaller) or "none (✅)"))
        L.append("")
    L.append("Full list of properties and values for each device: `work/S21/auto_*_000/auto_variants.csv`. Each point (chunk) writes 40 property-values; the u/c base of all chunks must be identical (Vivado is deterministic).")
    L.append("")
    return "\n".join(L + failures(rows))
