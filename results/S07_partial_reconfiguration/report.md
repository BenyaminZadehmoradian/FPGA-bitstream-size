# S07 — Partial reconfiguration (DFX): partial bitstream size

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S07`). No data from other studies is read.

## 1. Study definition

**Question:** What does the partial bitstream size depend on: the RM content or the region (pblock) size?

**Hypotheses:**

- H1: In a fixed pblock, all RMs (counter, 4 lanes, 8 lanes and blank) have partial bitstreams of the **same size** (VERSATILE 2025, Duhem 2012).
- H2: The partial size grows with the pblock size (number of frames).
- H3: The full bitstream of all configurations has the same size.

**Independent variable:** pblock width (25%, 50%, 100% of the SLICE columns of one clock region) × RM.

**Fixed (controlled) variables:** Device, static design (locked in each run), Vivado, default bitstream options.

**Measured outputs:** Partial and full size, number of partial frames, md5.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | e1d57d8 |
| Start / end | 2026-10-27T15:09:59 / 2026-10-27T15:25:29 |
| Points run (successful/total) | 3 / 3 |

## 3. Results

Device: `xc7a35tcpg236-1`

| pblock | Range | RM | Type | Size (B) | Frames | md5 |
|---|---|---|---|---|---|---|
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | blank | full | 2,192,012 | 5,420 | 9aa74db4 |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | cnt | full | 2,192,012 | 5,420 | 5853d83c |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l4 | full | 2,192,012 | 5,420 | e92be37e |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l8 | full | 2,192,012 | 5,420 | bcf951a6 |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | blank | partial | 266,992 | 660 | b2deccef |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | cnt | partial | 266,992 | 660 | 0ad6830c |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l4 | partial | 266,992 | 660 | ba491418 |
| pblock_025 | SLICE_X47Y50:SLICE_X54Y99 | l8 | partial | 266,992 | 660 | 5859a511 |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | blank | full | 2,192,012 | 5,420 | 0660c685 |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | cnt | full | 2,192,012 | 5,420 | de93aa1f |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l4 | full | 2,192,012 | 5,420 | 87bf5e3f |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l8 | full | 2,192,012 | 5,420 | 552585cf |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | blank | partial | 325,168 | 804 | 14d698c2 |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | cnt | partial | 325,168 | 804 | fb17e5fb |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l4 | partial | 325,168 | 804 | e89cd59f |
| pblock_050 | SLICE_X43Y50:SLICE_X57Y99 | l8 | partial | 325,168 | 804 | 5acc2159 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | blank | full | 2,192,012 | 5,420 | d90c4542 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | cnt | full | 2,192,012 | 5,420 | 95e0d956 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l4 | full | 2,192,012 | 5,420 | 4a91457f |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l8 | full | 2,192,012 | 5,420 | 6864888e |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | blank | partial | 713,816 | 1,766 | 9fb2d144 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | cnt | partial | 713,816 | 1,766 | 5db0f965 |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l4 | partial | 713,816 | 1,766 | 8383da7e |
| pblock_100 | SLICE_X36Y50:SLICE_X65Y99 | l8 | partial | 713,816 | 1,766 | 2e1c7be3 |

## 4. Hypothesis checks

- **H1** (partial same size in one pblock): ✅ confirmed
  - pblock_025: cnt=266,992 B, l4=266,992 B, l8=266,992 B, blank=266,992 B
  - pblock_050: cnt=325,168 B, l4=325,168 B, l8=325,168 B, blank=325,168 B
  - pblock_100: cnt=713,816 B, l4=713,816 B, l8=713,816 B, blank=713,816 B
- **H2** (partial grows with the pblock): ✅ confirmed — 25% → 266,992 B (660 frames), 50% → 325,168 B (804 frames), 100% → 713,816 B (1,766 frames)
- **H3** (full same size): ✅ confirmed (2,192,012)

## 5. Summary

- If H1 and H2 hold: in DFX, the RTL has no effect on the partial size (and therefore on the reconfiguration time); only the **shape and location of the region** matter.
- The DFX run needs a Partial Reconfiguration license (free in Vivado ML). If it failed, see the error appendix.

## Appendix: errors

No errors were recorded.
