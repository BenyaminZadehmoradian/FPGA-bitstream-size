# Slides: Compressed Bitstream Size of FPGA Designs

343 slides (HTML, 1920×1080), with Persian speaker notes in `notes.md`.

```bash
cd docs/slides && python3 -m http.server 8000     # then open http://localhost:8000
```

Keys: arrows / space = next, `F` = full screen, `S` = presenter window, `A` = autoplay with subtitles.
Opening `index.html` directly also works, but the presenter notes need the local server (browsers block
`fetch` of `notes.md` from `file://`).

## Status (checked 2026-12-12)

- All 343 slides were rendered: no element leaves the slide or overlaps the top/bottom bars, no missing image.
- Numbers were checked against `results/`. Corrected to the verified values:
  - repeats: 21.3 % on 5 fresh runs; 26/33 significant after Holm;
  - "seed": an RTL constant, not a placer seed;
  - ML: R² 0.88–0.91 when tested on unseen designs, 906 runs;
  - fixed board pins: 24.1 % in campaign 2;
  - headline saving: about 21–23 %.
- Still open for the author:
  - slides 68, 74 and 142 now show a real hex dump of `work/S01/D0_empty/v_u.bin` and excerpts of
    Qian et al. (arXiv 2407.12027v2, p. 10) and Bonamy et al. 2012 (Table II);
  - 5 slides still marked "NOT IN THE GITHUB REPOSITORY":
    - 6 and 87: Vivado Device view;
    - 44: `write_verilog` netlist (needs Vivado);
    - 66 and 98: UG470, UG570 and Cyclone V pages (PDFs not in the project);
  - 24 "⚠ CHECK" boxes point at the vendor or paper page to confirm.

## Image audit (2026-12-12)

- **Screenshots (95 `img/src_*.png`):** each was read back with OCR and compared, line by line, with the
  file it names at the commit it names (3557ee8).
  - All shown lines and cells match. The few OCR misses (`ratios_7series.csv`, `benchmark_partial_frames.csv`,
    the S04 and S26 tables) were checked cell by cell instead.
  - Since 3557ee8, the review changed some of the code shown: `cafe/*.py`, `cafe/tcl/*`,
    `experiments/common/build.tcl`, `run.py`, `lib.py` and `tools/bitstream_frames.py`. Those
    screenshots show the code as it was at 3557ee8, as their header says.
  - The results CSVs shown only gained a `compressed` column (review B14); the shown values are unchanged.
- **Charts (inline SVG):** the S01, S25, S26, S28, ablation, Martina and Yan charts match the data.
  Two were corrected:
  - ML R² chart: updated to the current `results/ml/metrics.csv` (906 runs; A 0.79/0.67, B 0.80/0.62,
    C 0.97/0.87, D 0.97/0.86);
  - S27 MFW median: 35.3 % (was 35.4 %).
- **Second pass, every remaining chart point by point:** the SVG coordinates were converted back to data values
  with each chart's own axis and compared with the CSV rows.
  - S03 (33 points, 3 lines), S18 seeds (12 dots), S24 (60 dots + 2 dashed minima; "1,200 bytes above the line"
    is exact), mechanism (121 dots) and the S11–S13/S18 spread bars (40 %, 43 %, 25 %, 50 %, 34 %, 68 %) all
    match within the pixel rounding (≤ 3 KB, ≤ 0.2 %).
  - S23: the curves match, but the text said "33–38 %" at 10–20 % LUT; the data give 35.6–38.3 %, now "36–38 %"
    (also in `docs/analysis.md`).
  - Mechanism slide: the dots are the 121 xc7a100t runs of S28 (not all 726); the caption now says so.
