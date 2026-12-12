"""S05 - non-RTL factors: bitstream generation options on ONE routed design."""
import lib
from studylib import build_point, header, failures, ok_rows, verdict, pick, resources, lanes_for

META = {
    "id": "S05",
    "title": "Bitstream generation options (non-RTL factors)",
    "flow": "build",
    "question": "On **one** fixed routed design, which `write_bitstream` options change the size, and by how much?",
    "hypotheses": [
        "H1: `USERID` and `CONFIGRATE` change only the content, not the size.",
        "H2: `PERFRAMECRC` makes the size about 4% larger (Yan 2017: +4.3%).",
        "H3: `DEBUGBITSTREAM` makes the size much larger (frame-by-frame writing).",
        "H4: `SPI_BUSWIDTH`, `SPI_32BIT_ADDR` and `CRC=Disable` only add or remove a few command words.",
        "H5: Encryption (AES) keeps the size nearly constant.",
    ],
    "independent": "Bitstream option (each variant one option relative to the base).",
    "controls": "One fixed design (50% LUT + 16 random BRAMs) routed **once**; each variant is written from a fresh open_checkpoint so that options do not leak into each other.",
    "measured": "`.bin` size, difference from the base (bytes and percent), md5.",
}
DEVICES = ["xc7a35t", "xc7a50t", "xc7a100t", "xc7z020"]
KEY = "0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF"
HKEY = "FEDCBA9876543210FEDCBA9876543210FEDCBA9876543210FEDCBA9876543210"
VARIANTS = [
    ("base", {}),
    ("userid", {"BITSTREAM.CONFIG.USERID": "0x12345678"}),
    ("configrate33", {"BITSTREAM.CONFIG.CONFIGRATE": "33"}),
    ("compress", {"BITSTREAM.GENERAL.COMPRESS": "TRUE"}),
    ("perframecrc", {"BITSTREAM.GENERAL.PERFRAMECRC": "Yes"}),
    ("crc_disable", {"BITSTREAM.GENERAL.CRC": "Disable"}),
    ("spi_x4", {"BITSTREAM.CONFIG.SPI_BUSWIDTH": "4"}),
    ("spi_32bit", {"BITSTREAM.CONFIG.SPI_32BIT_ADDR": "Yes"}),
    ("spi_x4_compress", {"BITSTREAM.CONFIG.SPI_BUSWIDTH": "4", "BITSTREAM.GENERAL.COMPRESS": "TRUE"}),
    ("debug", {"BITSTREAM.GENERAL.DEBUGBITSTREAM": "Yes"}),
    ("encrypt", {"BITSTREAM.ENCRYPTION.ENCRYPT": "Yes", "BITSTREAM.ENCRYPTION.ENCRYPTKEYSELECT": "bbram",
                 "BITSTREAM.ENCRYPTION.KEY0": KEY, "BITSTREAM.ENCRYPTION.HKEY": HKEY}),
    ("encrypt_compress", {"BITSTREAM.ENCRYPTION.ENCRYPT": "Yes", "BITSTREAM.ENCRYPTION.ENCRYPTKEYSELECT": "bbram",
                          "BITSTREAM.ENCRYPTION.KEY0": KEY, "BITSTREAM.ENCRYPTION.HKEY": HKEY,
                          "BITSTREAM.GENERAL.COMPRESS": "TRUE"}),
]


def points(ctx):
    part, dev = pick(ctx, DEVICES)
    if not part:
        return []
    luts, brams, _ = resources(ctx, part)
    nb = max(1, min(16, int(brams * 0.3)))
    gen = {"LANES": lanes_for(0.5, luts), "HETERO": 1, "COUNTER": 1, "NBRAM": nb}
    return [build_point("options", part, gen, labels={"generics": str(gen)}, variants=VARIANTS,
                        mem={"mode": "random", "words": nb * 1024, "seed": 5}, device=dev)]


NOTES = {
    "userid": "only the value of the USERID register", "configrate33": "only the value of the COR register",
    "compress": "Multiple Frame Write", "perframecrc": "CRC after every frame",
    "crc_disable": "CRC commands removed", "spi_x4": "bus-width command", "spi_32bit": "32-bit address command",
    "spi_x4_compress": "combination", "debug": "LOUT/FAR for every frame", "encrypt": "AES-256 + HMAC",
    "encrypt_compress": "combination",
}


def report(rows, env):
    L = header(META, env, rows)
    ok = {r["variant"]: r for r in ok_rows(rows)}
    base = ok.get("base")
    tab = []
    for name, _ in VARIANTS:
        r = ok.get(name)
        if not r:
            err = next((x.get("error", "") for x in rows if x.get("variant") == name), "")
            tab.append([name, "error / not supported", "—", "—", "—", (err or "")[:80].replace("|", "/")])
            continue
        b = lib.to_int(r["bin_bytes"])
        d = b - lib.to_int(base["bin_bytes"]) if base else None
        tab.append([name, lib.fnum(b), lib.fnum(d), lib.pct(d / lib.to_int(base["bin_bytes"]), 2) if base else "—",
                    "same" if base and r["bin_md5"] == base["bin_md5"] else "different", NOTES.get(name, "")])
    L += ["## 3. Results", "", "Device: `%s`" % (base or {}).get("part", "—"), "",
          lib.md_table(["variant", "Size (B)", "Δ bytes", "Δ %", "md5 vs base", "Note"], tab), ""]
    L += ["## 4. Hypothesis checks", ""]
    def d(name):
        r = ok.get(name)
        if not (r and base):
            return None
        return (lib.to_int(r["bin_bytes"]) - lib.to_int(base["bin_bytes"])) / lib.to_int(base["bin_bytes"])
    h1 = None if d("userid") is None else (d("userid") == 0 and (d("configrate33") in (0, None)))
    L.append("- **H1** (USERID/CONFIGRATE do not affect size): %s" % verdict(h1))
    pf = d("perframecrc")
    L.append("- **H2** (PERFRAMECRC ≈ +4%%): %s %s" % (verdict(None if pf is None else 0.02 <= pf <= 0.07),
                                                    "(%s)" % lib.pct(pf, 2) if pf is not None else ""))
    db = d("debug")
    L.append("- **H3** (DEBUGBITSTREAM large): %s %s" % (verdict(None if db is None else db > 0.2),
                                                      "(%s)" % lib.pct(db, 1) if db is not None else ""))
    small = [d(n) for n in ("spi_x4", "spi_32bit", "crc_disable") if d(n) is not None]
    L.append("- **H4** (commands only a few words): %s %s" % (verdict(None if not small else all(abs(x) < 0.001 for x in small)),
                                                       "(largest |Δ| = %s)" % lib.pct(max(abs(x) for x in small), 3) if small else ""))
    en = d("encrypt")
    L.append("- **H5** (encryption about the same size): %s %s" % (verdict(None if en is None else abs(en) < 0.01),
                                                            "(%s)" % lib.pct(en, 3) if en is not None else ""))
    L += ["", "## 5. Summary", "",
          "- This study shows that a \"fixed bitstream size\" holds only for **one fixed set of options**; the options change the size independently of the RTL.", ""]
    return "\n".join(L + failures(rows))
