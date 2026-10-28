"""S21 - every BITSTREAM.* / CONFIG_* property and every legal value, enumerated by Vivado itself."""
import json
import lib
from studylib import point2, header, failures, pick, resources, lanes_for, STD_VARIANTS, DEVUS

META = {
    "id": "S21",
    "title": "همه‌ی خواص bitstream و همه‌ی مقادیر مجازشان (فهرست از خود Vivado)",
    "flow": "build",
    "min_timeout": 6 * 3600,       # one point writes up to 80 bitstreams
    "question": "کدام خواص `BITSTREAM.*` و `CONFIG_*` اندازه‌ی بیت‌استریم (بدون و با compression) را عوض می‌کنند؟ به‌جای فهرست دستی (S05)، Vivado خودش همه‌ی خواص و مقادیر مجاز را می‌دهد.",
    "hypotheses": [
        "H1: اکثر خواص اندازه را تغییر نمی‌دهند (فقط مقدار چند رجیستر در header).",
        "H2: خواصی که اندازه را تغییر می‌دهند محدودند: COMPRESS، PERFRAMECRC، DEBUGBITSTREAM، (در US+) چند خاصیت دیگر؛ همه‌ی آن‌ها با تغییر داده‌ی FDRI یا افزودن دستور به هر frame توضیح داده می‌شوند.",
        "H3: هیچ مقدار مجازی اندازه را کمتر از COMPRESS=TRUE نمی‌کند.",
    ],
    "independent": "هر (خاصیت، مقدار مجاز غیرپیش‌فرض) یک variant، یک بار بدون و یک بار با COMPRESS.",
    "controls": "یک طراحی مسیریابی‌شده‌ی ثابت در هر دیوایس (هر variant از open_checkpoint تازه).",
    "measured": "اندازه، md5، خطای write_bitstream برای هر variant.",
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
    L += ["## ۳. نتایج", ""]
    for fam in sorted({r.get("family") for r in rows if r.get("family")}):
        rs = [r for r in rows if r.get("family") == fam]
        base_u = next((lib.to_int(r["bin_bytes"]) for r in rs if r.get("variant") == "u" and r.get("status") == "OK"), None)
        base_c = next((lib.to_int(r["bin_bytes"]) for r in rs if r.get("variant") == "c" and r.get("status") == "OK"), None)
        L += ["### `%s` (%s) — مبنا: بدون compression %s B، با compression %s B" % (
            fam, rs[0].get("part", ""), lib.fnum(base_u), lib.fnum(base_c)), ""]
        cs = {r.get("bin_md5") for r in rs if r.get("variant") == "c" and r.get("status") == "OK"}
        L += ["- تکرارپذیری: مبنای فشرده در %d chunk → %d md5 متمایز (%s)" % (
            len({r.get("point") for r in rs if r.get("variant") == "c"}), len(cs),
            "قطعی ✅" if len(cs) == 1 else "⚠ طراحی‌ها یکسان نیستند"), ""]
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
        hdr = ["خاصیت", "مقدار", "پیش‌فرض", "بدون comp. (B)", "Δ", "با comp. (B)", "Δ", "خطا"]
        L += ["**خواصی که اندازه را تغییر می‌دهند (%d):**" % len(changed), "", lib.md_table(hdr, changed) if changed else "هیچ.", "",
              "**بدون اثر روی اندازه (%d variant):** %s" % (len(same), "، ".join(sorted({"`%s`" % r[0] for r in same}))), "",
              "**خطا (%d):**" % len(err), "", lib.md_table(hdr, err) if err else "هیچ.", ""]
        tot = len(by)
        L.append("- **H1**: %d از %d (خاصیت، مقدار) بدون اثر → %s" % (len(same), tot, "✅" if tot and len(same) > tot / 2 else "❌"))
        smaller = [r for r in changed if r[5] not in ("—", "") and base_c and lib.to_int(r[5].replace(",", "")) and lib.to_int(r[5].replace(",", "")) < base_c]
        L.append("- **H3**: مقادیری که با compression از مبنای فشرده کوچک‌ترند: %s" % (
            "، ".join("%s=%s" % (r[0], r[1]) for r in smaller) or "هیچ (✅)"))
        L.append("")
    L.append("فهرست کامل خواص و مقادیر هر دیوایس: `work/S21/auto_*_000/auto_variants.csv`. هر نقطه (chunk) ۴۰ خاصیت-مقدار را می‌نویسد؛ مبنای u/c همه‌ی chunkها باید یکسان باشد (Vivado قطعی است).")
    L.append("")
    return "\n".join(L + failures(rows))
