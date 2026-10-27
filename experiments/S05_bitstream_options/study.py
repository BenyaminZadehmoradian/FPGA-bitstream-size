"""S05 - non-RTL factors: bitstream generation options on ONE routed design."""
import lib
from studylib import build_point, header, failures, ok_rows, verdict, pick, resources, lanes_for

META = {
    "id": "S05",
    "title": "گزینه‌های تولید بیت‌استریم (عوامل غیر RTL)",
    "flow": "build",
    "question": "روی **یک** طراحیِ مسیریابی‌شده‌ی ثابت، کدام گزینه‌های `write_bitstream` اندازه را تغییر می‌دهند و چقدر؟",
    "hypotheses": [
        "H1: `USERID` و `CONFIGRATE` فقط محتوا را عوض می‌کنند، نه اندازه را.",
        "H2: `PERFRAMECRC` اندازه را حدود ۴٪ بزرگ می‌کند (Yan 2017: +۴.۳٪).",
        "H3: `DEBUGBITSTREAM` اندازه را به‌شدت بزرگ می‌کند (نوشتن frame به frame).",
        "H4: `SPI_BUSWIDTH`، `SPI_32BIT_ADDR` و `CRC=Disable` فقط چند کلمه‌ی فرمان اضافه/کم می‌کنند.",
        "H5: رمزنگاری (AES) اندازه را تقریباً ثابت نگه می‌دارد.",
    ],
    "independent": "گزینه‌ی bitstream (هر variant یک گزینه نسبت به پایه).",
    "controls": "یک طراحی ثابت (۵۰٪ LUT + ۱۶ BRAM تصادفی) که **یک بار** مسیریابی شده؛ هر variant از یک open_checkpoint تازه نوشته می‌شود تا گزینه‌ها به هم نشت نکنند.",
    "measured": "اندازه‌ی `.bin`، اختلاف با پایه (بایت و درصد)، md5.",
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
    "userid": "فقط مقدار رجیستر USERID", "configrate33": "فقط مقدار رجیستر COR",
    "compress": "Multiple Frame Write", "perframecrc": "CRC بعد از هر frame",
    "crc_disable": "حذف فرمان‌های CRC", "spi_x4": "فرمان bus-width", "spi_32bit": "فرمان آدرس ۳۲ بیتی",
    "spi_x4_compress": "ترکیب", "debug": "LOUT/FAR برای هر frame", "encrypt": "AES-256 + HMAC",
    "encrypt_compress": "ترکیب",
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
            tab.append([name, "خطا / پشتیبانی نمی‌شود", "—", "—", "—", (err or "")[:80].replace("|", "/")])
            continue
        b = lib.to_int(r["bin_bytes"])
        d = b - lib.to_int(base["bin_bytes"]) if base else None
        tab.append([name, lib.fnum(b), lib.fnum(d), lib.pct(d / lib.to_int(base["bin_bytes"]), 2) if base else "—",
                    "یکسان" if base and r["bin_md5"] == base["bin_md5"] else "متفاوت", NOTES.get(name, "")])
    L += ["## ۳. نتایج", "", "دیوایس: `%s`" % (base or {}).get("part", "—"), "",
          lib.md_table(["variant", "اندازه (B)", "Δ بایت", "Δ ٪", "md5 نسبت به پایه", "توضیح"], tab), ""]
    L += ["## ۴. بررسی فرضیه‌ها", ""]
    def d(name):
        r = ok.get(name)
        if not (r and base):
            return None
        return (lib.to_int(r["bin_bytes"]) - lib.to_int(base["bin_bytes"])) / lib.to_int(base["bin_bytes"])
    h1 = None if d("userid") is None else (d("userid") == 0 and (d("configrate33") in (0, None)))
    L.append("- **H1** (USERID/CONFIGRATE بی‌اثر بر اندازه): %s" % verdict(h1))
    pf = d("perframecrc")
    L.append("- **H2** (PERFRAMECRC ≈ +۴٪): %s %s" % (verdict(None if pf is None else 0.02 <= pf <= 0.07),
                                                    "(%s)" % lib.pct(pf, 2) if pf is not None else ""))
    db = d("debug")
    L.append("- **H3** (DEBUGBITSTREAM بزرگ): %s %s" % (verdict(None if db is None else db > 0.2),
                                                      "(%s)" % lib.pct(db, 1) if db is not None else ""))
    small = [d(n) for n in ("spi_x4", "spi_32bit", "crc_disable") if d(n) is not None]
    L.append("- **H4** (فرمان‌ها فقط چند کلمه): %s %s" % (verdict(None if not small else all(abs(x) < 0.001 for x in small)),
                                                       "(بیشترین |Δ| = %s)" % lib.pct(max(abs(x) for x in small), 3) if small else ""))
    en = d("encrypt")
    L.append("- **H5** (رمزنگاری تقریباً هم‌اندازه): %s %s" % (verdict(None if en is None else abs(en) < 0.01),
                                                            "(%s)" % lib.pct(en, 3) if en is not None else ""))
    L += ["", "## ۵. جمع‌بندی", "",
          "- این مطالعه نشان می‌دهد «اندازه‌ی ثابت بیت‌استریم» فقط برای **یک مجموعه گزینه‌ی ثابت** صادق است؛ گزینه‌ها مستقل از RTL اندازه را تغییر می‌دهند.", ""]
    return "\n".join(L + failures(rows))
