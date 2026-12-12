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
  - 8 slides marked "NOT IN THE GITHUB REPOSITORY" need a screenshot (6, 66, 68, 74, 87, 98, 142 and one more);
  - 24 "⚠ CHECK" boxes point at the vendor or paper page to confirm.
