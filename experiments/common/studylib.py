"""Helpers shared by the study definitions (points + report skeleton)."""
import os
import lib

RTL_TOP = [os.path.join(lib.RTL, "top.v"), os.path.join(lib.RTL, "lane.v")]

COMPRESS = {"BITSTREAM.GENERAL.COMPRESS": "TRUE"}
UNCOMPRESSED = {"BITSTREAM.GENERAL.COMPRESS": "FALSE"}
STD_VARIANTS = [("u", UNCOMPRESSED), ("c", COMPRESS)]


def build_point(pid, part, generics=None, labels=None, variants=None, mem=None,
                place="Default", route="Default", cct=False, cct_args=None,
                top="top", rtl=None, device=""):
    variants = variants or STD_VARIANTS
    cfg = {
        "part": part,
        "top": top,
        "rtl": rtl or RTL_TOP,
        "generics": dict(generics or {}),
        "place_directive": place,
        "route_directive": route,
        "drc_downgrade": ["NSTD-1", "UCIO-1", "ZPS7-1"],
        "variants": [[n, p] for n, p in variants],
        "cct": 1 if cct else 0,
        "cct_args": cct_args or [[]],
    }
    return {"id": pid, "device": device, "labels": dict(labels or {}), "cfg": cfg, "mem": mem,
            "variant_props": {n: p for n, p in variants}}


def ok_rows(rows, variant=None, kind=None):
    out = []
    for r in rows:
        if r.get("status") != "OK":
            continue
        if variant is not None and r.get("variant") != variant:
            continue
        if kind is not None and r.get("kind", "full") != kind:
            continue
        out.append(r)
    return out


def by_point(rows, variant):
    return {r["point"]: r for r in ok_rows(rows, variant)}


def header(meta, env, rows):
    n_pts = len({r.get("point") for r in rows})
    n_ok = len({r.get("point") for r in rows if r.get("status") == "OK"})
    lines = [
        "# %s — %s" % (meta["id"], meta["title"]),
        "",
        "> این گزارش به‌طور خودکار از `results/results.csv` همین مطالعه ساخته شده است "
        "(`python3 experiments/run.py report %s`). هیچ داده‌ای از مطالعه‌های دیگر خوانده نشده است." % meta["id"],
        "",
        "## ۱. تعریف مطالعه",
        "",
        "**سؤال:** " + meta["question"],
        "",
        "**فرضیه‌ها:**",
        "",
    ]
    for h in meta["hypotheses"]:
        lines.append("- " + h)
    lines += ["", "**متغیر مستقل:** " + meta["independent"],
              "", "**متغیرهای ثابت (کنترل):** " + meta["controls"],
              "", "**خروجی‌های اندازه‌گیری‌شده:** " + meta["measured"], "",
              "## ۲. محیط اجرا", "",
              lib.md_table(["مورد", "مقدار"], [
                  ["نسخه‌ی Vivado", env.get("vivado_version", "—")],
                  ["سیستم‌عامل", env.get("os", "—")],
                  ["CPU / RAM", "%s هسته / %s GB" % (env.get("cpus", "—"), env.get("mem_gb", "—"))],
                  ["commit مخزن", env.get("git_commit", "—")],
                  ["شروع / پایان", "%s / %s" % (env.get("started", "—"), env.get("finished", "—"))],
                  ["نقاط اجراشده (موفق/کل)", "%d / %d" % (n_ok, n_pts)],
              ]), ""]
    return lines


def failures(rows):
    bad = [r for r in rows if r.get("status") not in ("OK",)]
    if not bad:
        return ["## پیوست: خطاها", "", "هیچ خطایی ثبت نشد.", ""]
    lines = ["## پیوست: خطاها و اجراهای ناموفق", "",
             "این نقاط در تحلیل بالا شرکت داده نشده‌اند. لاگ کامل: `work/<study>/<point>/vivado.log`.", ""]
    lines.append(lib.md_table(["نقطه", "variant", "وضعیت", "پیام"],
                              [[r.get("point"), r.get("variant", ""), r.get("status"),
                                (r.get("error") or "")[:160].replace("|", "/")] for r in bad]))
    return lines + [""]


def verdict(ok):
    if ok is None:
        return "⚪ نامشخص (داده کافی نیست)"
    return "✅ تأیید شد" if ok else "❌ رد شد"


def pick(ctx, devices):
    """First installed device of a preference list -> (part, device) or (None, None)."""
    for d in devices:
        p = ctx.part(d)
        if p:
            return p, d
    return None, None


def resources(ctx, part, default_lut=20800, default_bram=50, default_dsp=90):
    info = ctx.info(part) if part else {}
    return (lib.to_int(info.get("lut_elements")) or default_lut,
            lib.to_int(info.get("block_rams")) or default_bram,
            lib.to_int(info.get("dsp")) or default_dsp)


LUT_PER_LANE = 75   # measured with Yosys on lane.v; Vivado reports the real number


def lanes_for(frac, luts):
    return max(0, int(round(frac * luts / LUT_PER_LANE)))


def kb(x):
    return lib.fnum(lib.to_float(x) / 1024.0 if lib.to_float(x) is not None else None, 1)
