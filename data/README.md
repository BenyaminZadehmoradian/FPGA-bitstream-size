# داده‌ها

هر CSV یک ستون `source` (یا معادل) دارد که سند/جدول دقیق را نام می‌برد. همه‌ی اعداد vendor با PDF محلی بررسی شده‌اند مگر جایی که خلافش نوشته شده باشد.

| فایل | محتوا |
|---|---|
| `amd_7series_bitstream.csv` | UG470 v1.17 جدول ۱-۱ + DS180 (Spartan/Artix/Kintex/Virtex-7) + UG585 (Zynq-7000 PL) |
| `amd_ultrascale_bitstream.csv` | UG570 v1.20.1، ۴۳ دیوایس با frame و overhead |
| `amd_zynq_usplus_bitstream.csv` | UG1085 v2.5 جدول ۱۱-۱۰ (۲۹ پارت ZU+، ناسازگاری‌های سند علامت خورده) |
| `amd_spartan6_bitstream.csv` | UG380 v2.11 جدول ۵-۵ و ۵-۲۲ (سهم BRAM) |
| `amd_virtex4_bitstream.csv` | UG071 v1.12 جدول ۷-۱ |
| `amd_tandem_pg213.csv` | PG213: بیت‌استریم کامل و Tandem Stage 1 در UltraScale+ |
| `amd_powerup_timing.csv` | TPL و TPOR از DS162، DS181–183، DS922/923/925 |
| `sellers_absolute_sizes.csv` | اندازه‌ی مطلق فشرده‌ی Sellers (مشتق از UG071) |
| `intel_bitstream.csv` | Cyclone V، Cyclone 10 GX، Agilex 7، Agilex 5 (worst-case فشرده) |
| `intel_config_time.csv` | Cyclone V جدول ۶۶، Agilex 7 جدول ۱۵، Agilex 5 جدول ۱۷ |
| `lattice_ecp5_frames.csv` | هندسه‌ی frame در ECP5 (Project Trellis) |
| `lattice_ecp5_config_bits.csv` | ECP5 TN-02039 جدول ۴.۱ (بدون EBR و با حداکثر EBR) |
| `same_device_designs.csv` | طراحی‌های مختلف روی یک دیوایس (Martina، Liu، Dandalis، Stefan، Wang، Duhem، VERSATILE) |
| `same_design_devices.csv` | یک طراحی روی دیوایس‌های مختلف (Sellers) |
| `measurements.csv` | سایر اعداد اندازه‌گیری‌شده از مقالات (زمان، throughput، نسبت فشرده‌سازی) |
