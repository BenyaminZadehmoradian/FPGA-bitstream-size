# Data

Each CSV has a `source` column (or equivalent) that names the exact document and table. All vendor numbers were checked against the local PDF unless stated otherwise.

| File | Content |
|---|---|
| `amd_7series_bitstream.csv` | UG470 v1.17 Table 1-1 + DS180 (Spartan/Artix/Kintex/Virtex-7) + UG585 (Zynq-7000 PL) |
| `amd_ultrascale_bitstream.csv` | UG570 v1.20.1, 43 devices with frames and overhead |
| `amd_zynq_usplus_bitstream.csv` | UG1085 v2.5 Table 11-10 (29 ZU+ parts; inconsistencies in the document are flagged) |
| `amd_spartan6_bitstream.csv` | UG380 v2.11 Tables 5-5 and 5-22 (BRAM share) |
| `amd_virtex4_bitstream.csv` | UG071 v1.12 Table 7-1 |
| `amd_tandem_pg213.csv` | PG213: full bitstream and Tandem Stage 1 on UltraScale+ |
| `amd_powerup_timing.csv` | TPL and TPOR from DS162, DS181–183, DS922/923/925 |
| `sellers_absolute_sizes.csv` | Absolute compressed sizes of Sellers (derived from UG071) |
| `intel_bitstream.csv` | Cyclone V, Cyclone 10 GX, Agilex 7, Agilex 5 (worst-case compressed) |
| `intel_config_time.csv` | Cyclone V Table 66, Agilex 7 Table 15, Agilex 5 Table 17 |
| `lattice_ecp5_frames.csv` | Frame geometry of ECP5 (Project Trellis) |
| `lattice_ecp5_config_bits.csv` | ECP5 TN-02039 Table 4.1 (without EBR and with maximum EBR) |
| `same_device_designs.csv` | Different designs on one device (Martina, Liu, Dandalis, Stefan, Wang, Duhem, VERSATILE) |
| `same_design_devices.csv` | One design on different devices (Sellers) |
| `measurements.csv` | Other measured numbers from papers (time, throughput, compression ratio) |
