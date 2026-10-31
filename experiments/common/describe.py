"""Write experiments/SNN_*/README.md (study definition) from each study's META."""
import os

EXPECT = {
    "S01": "UG470 جدول ۱-۱: xc7a35t = ۱۷,۵۳۶,۰۹۶ بیت برای هر طراحی؛ Martina 2006، Koch، VERSATILE و ZyCAP همین را برای دیوایس‌های دیگر نشان داده‌اند.",
    "S02": "UG470/UG570/UG1085؛ گروه‌های هم‌دای مستند: 7A15T/35T/50T، 7A75T/100T، 7S6/7S15، 7Z010/7Z007S، KU3P/KU5P.",
    "S03": "Yan 2017 (Zynq partial): gzip٪ ≈ ۰.۵ + ۰.۲۳ × LUT٪ با r ≈ ۰.۹۸؛ Iša 2017: طراحی تکراری (FIR) تا ۰.۰۳.",
    "S04": "Koch 2007: preload RAM حدود ۱۴٪ بیت‌استریم؛ UG380 (Spartan-6): BRAM ۱۶ تا ۲۲٪؛ Duhem 2012: BRAM صفر بیشترین فشرده‌سازی.",
    "S05": "UG908 پیوست C؛ Yan 2017: per-frame CRC +۴.۳٪.",
    "S06": "منبعی که مستقیم این را اندازه گرفته باشد پیدا نشد؛ این مطالعه کف نویز را برای S01/S03 تعیین می‌کند.",
    "S07": "UG909؛ VERSATILE 2025 (۵ RM، همه ۱,۲۳۸,۳۰۸ B)؛ Duhem 2012 (AES enc/dec/blackbox هم‌اندازه).",
    "S08": "UG470/UG570 (calc_config_time)؛ DS181–183، DS922/923/925 (TPL/TPOR)؛ Meyer 2011.",
    "S09": "Meyer 2011 (Spartan-6، زمان ثابت ۲۰ تا ۳۰ ms)؛ PG213 (زمان = bits/BW بدون TPOR).",
    "S10": "«A New Placement Approach to Minimizing FPGA Reconfiguration Data» (IEEE 4595554) ایده‌ی جایابی برای کم کردن داده‌ی بازپیکربندی را برای partial مطرح کرده است؛ Fritzsch 2022 فشرده‌سازی در سطح بیت‌استریم (iCE40، تا ۷۹٪). اندازه‌گیری کنترل‌شده روی compression خود Xilinx (MFW) با pblock هم‌تراز با ردیف frame پیدا نشد.",
    "S11": "UG901 (گزینه‌های synth_design)؛ اثر روی اندازه‌ی بیت‌استریم در ادبیات اندازه‌گیری نشده است.",
    "S12": "UG904 (directiveهای opt/place/phys_opt/route و Auto_n مبتنی بر ML)؛ S06: تا +۱۶٪ با AltSpreadLogic_high.",
    "S13": "UG903/UG906؛ فرض: فشار timing منطق را تکثیر و پخش می‌کند.",
    "S14": "Iša 2017 (FIR تکراری بسیار فشرده‌پذیر)؛ VERSATILE 2025؛ Koch (IP واقعی).",
    "S15": "UG901 (ram_style، use_dsp، srl_style)؛ UG473/UG474 (ساختار frame برای BRAM/CLB).",
    "S16": "UG470 (UNUSEDPIN، frameهای IOB/clock)؛ UG472 (منابع کلاک).",
    "S17": "UG470 جدول ۱-۱ (اندازه فقط به دای وابسته است)؛ DS181/DS925 (درجه‌ها).",
    "S18": "Yan 2017 (r ≈ ۰٫۹۸ بین LUT٪ و gzip روی Zynq partial)؛ این مطالعه همه‌ی عوامل را با هم و با کف نویز می‌سنجد.",
    "S19": "بهینه‌سازی مبتنی بر مدل جانشین (Bayesian optimisation / SMAC) برای تنظیم ابزار FPGA در ادبیات برای timing/مساحت استفاده شده است؛ برای اندازه‌ی بیت‌استریم/زمان کانفیگ نمونه‌ای پیدا نشد.",
    "S20": "UG909 (frame کل ارتفاع clock region؛ RESET_AFTER_RECONFIG؛ SNAPPING_MODE)؛ S07.",
    "S22": "S19 (نسخه‌ی ۱، AI بدتر از تصادفی)؛ بهینه‌سازی مبتنی بر مدل جانشین (SMAC/BO).",
    "S23": "S03 (اشباع اندازه‌ی فشرده از حدود ۴۲٪ LUT)؛ S10؛ Tan و DeMara 2006 فقط طراحی‌های کوچک.",
    "S24": "S18 (CV ۱۹٪ با seed)؛ Plunify: WNS بین seedها ۴۳ تا ۵۳٪ متغیر؛ UG949 (QoR variability).",
    "S25": "IEEE 4595554 (جایابی برای کمینه کردن داده‌ی بازپیکربندی)؛ configuration sharing؛ UG904 (incremental implementation).",
    "S26": "Tan و DeMara 2006: سیگنال‌های خارجی روی یک لبه و نزدیک منطق → partial کوچک‌تر.",
    "S21": "UG908 پیوست C (فهرست خواص bitstream)؛ S05 (زیرمجموعه‌ی دستی).",
}


def main(studies):
    for s in studies:
        m = s.META
        devs = getattr(s, "DEVICES", None)
        L = ["# %s — %s" % (m["id"], m["title"]), "",
             "> تعریف مطالعه (این فایل از `META` در `study.py` تولید شده است). نتایج بعد از اجرا در `results/` نوشته می‌شوند.", "",
             "## سؤال", "", m["question"], "", "## فرضیه‌ها", ""]
        L += ["- " + h for h in m["hypotheses"]]
        L += ["", "## طراحی آزمایش", "",
              "| مورد | مقدار |", "|---|---|",
              "| متغیر مستقل | %s |" % m["independent"],
              "| متغیرهای کنترل | %s |" % m["controls"],
              "| خروجی‌ها | %s |" % m["measured"],
              "| flow | `%s` (`experiments/common/%s`) |" % (m.get("flow", "build"), m.get("tcl", "build.tcl")),
              ]
        if devs:
            L.append("| دیوایس‌های کاندید (به ترتیب ترجیح) | %s |" % ", ".join("`%s`" % d for d in devs))
        L += ["", "## انتظار از ادبیات", "", EXPECT.get(m["id"], "—"), "",
              "## استقلال", "",
              "- هر نقطه یک فرایند Vivado جدا در `work/%s/<point>/` است؛ هیچ checkpoint یا فایلی بین نقاط مشترک نیست." % m["id"],
              "- variantهای bitstream یک نقطه هر کدام از یک `open_checkpoint` تازه‌ی همان طراحی مسیریابی‌شده نوشته می‌شوند.",
              "- گزارش فقط `results/results.csv` همین مطالعه را می‌خواند.", "",
              "## اجرا", "", "```bash"]
        if m.get("manual"):
            L.append("python3 experiments/run.py hw --part <part-of-your-board>   # e.g. xc7a35tcpg236-1")
        elif m.get("adaptive"):
            L.append("python3 experiments/run.py run %s -j 8     # %d rounds; each round is proposed from the previous results" % (m["id"], m["adaptive"]["rounds"]))
        else:
            L.append("python3 experiments/run.py run %s -j 2" % m["id"])
        L += ["```", "", "## خروجی", "",
              "- `results/results.csv` — یک سطر برای هر (نقطه، variant)",
              "- `results/report.md` — گزارش کامل با بررسی فرضیه‌ها",
              "- `results/environment.json` — نسخه‌ی Vivado، سیستم‌عامل، CPU/RAM، commit", ""]
        with open(os.path.join(s.DIR, "README.md"), "w") as f:
            f.write("\n".join(L))
        print("[readme]", os.path.join(os.path.basename(s.DIR), "README.md"))
