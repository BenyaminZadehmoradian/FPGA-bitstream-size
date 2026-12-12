# S26 — Location of the I/O pins relative to the logic (with and without a floorplan)

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S26`). No data from other studies is read.

## 1. Study definition

**Question:** Tan and DeMara (2006) proposed placing external signals on one edge and close to the logic so that routes touch fewer columns. How large is the effect of the pin location (near, far, scattered, free) on the compressed size, and does it change with a pblock?

**Hypotheses:**

- H1: Pins close to the logic region (same clock region) give the smallest compressed size; scattered the largest.
- H2: The effect of pin location is larger with a pblock (routes from the compact region to far pins touch new columns).
- H3: The effect is explained by the number of routing column×CR.

**Independent variable:** Pin location (free, near X0Y0, farthest clock region, scattered) × placement (free, aligned one-CR pblock in the X0Y0 corner) × I/O width (16 and 48 pins in each direction).

**Fixed (controlled) variables:** RTL (12% heterogeneous LUT), device xc7a100t with the largest installed package, LVCMOS33, 10 ns clock.

**Measured outputs:** Compressed size, placement and routing column×CR, WNS, clock regions of the pins.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-42-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 2d5924b |
| Start / end | 2026-11-02T19:57:43 / 2026-11-02T19:57:56 |
| Points run (successful/total) | 16 / 16 |

## 3. Results

### 16 pins, placement free

| Point | io | io_regions | m_route_colcr | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w16_io_near__free | near |  | 98 | 6,357 | 6,528 | 0.0 | 0 | 4.611 | 0.429 | 16.1% | 98 | 916,996 | -4.50% | 450 |
| w16_io_free__free | free |  | 103 | 6,365 | 6,528 | 0.0 | 0 | 4.378 | 0.430 | 17.3% | 103 | 960,200 | 0.00% | 449 |
| w16_io_far__free | far |  | 141 | 6,361 | 6,528 | 0.0 | 0 | 4.916 | 0.433 | 21.5% | 141 | 1,128,844 | 17.56% | 437 |
| w16_io_scatter__free | scatter |  | 254 | 6,366 | 6,528 | 0.0 | 0 | 3.610 | 0.432 | 35.0% | 254 | 1,621,084 | 68.83% | 457 |

### 16 pins, placement pb

| Point | io | io_regions | m_route_colcr | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w16_io_free__pb | free |  | 82 | 6,364 | 6,528 | 0.0 | 0 | 4.071 | 0.429 | 13.6% | 82 | 821,112 | 0.00% | 446 |
| w16_io_near__pb | near |  | 117 | 6,359 | 6,528 | 0.0 | 0 | 4.982 | 0.429 | 16.5% | 117 | 937,508 | 14.18% | 436 |
| w16_io_scatter__pb | scatter |  | 162 | 6,360 | 6,528 | 0.0 | 0 | 4.665 | 0.429 | 16.5% | 162 | 981,340 | 19.51% | 445 |
| w16_io_far__pb | far |  | 164 | 6,365 | 6,528 | 0.0 | 0 | 5.081 | 0.431 | 18.9% | 164 | 1,085,328 | 32.18% | 444 |

### 48 pins, placement free

| Point | io | io_regions | m_route_colcr | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w48_io_free__free | free |  | 136 | 6,378 | 6,592 | 0.0 | 0 | 2.198 | 0.523 | 22.5% | 136 | 1,148,696 | 0.00% | 423 |
| w48_io_near__free | near |  | 145 | 6,374 | 6,592 | 0.0 | 0 | 2.068 | 0.524 | 23.8% | 145 | 1,202,896 | 4.72% | 414 |
| w48_io_far__free | far |  | 154 | 6,378 | 6,592 | 0.0 | 0 | 3.377 | 0.525 | 25.3% | 154 | 1,255,652 | 9.31% | 387 |
| w48_io_scatter__free | scatter |  | 272 | 6,378 | 6,592 | 0.0 | 0 | 2.078 | 0.525 | 39.7% | 272 | 1,804,688 | 57.11% | 457 |

### 48 pins, placement pb

| Point | io | io_regions | m_route_colcr | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w48_io_near__pb | near |  | 109 | 6,371 | 6,592 | 0.0 | 0 | 2.121 | 0.522 | 15.7% | 109 | 922,120 | -1.11% | 410 |
| w48_io_free__pb | free |  | 117 | 6,377 | 6,592 | 0.0 | 0 | 2.613 | 0.522 | 16.2% | 117 | 932,504 | 0.00% | 406 |
| w48_io_far__pb | far |  | 143 | 6,376 | 6,592 | 0.0 | 0 | 2.425 | 0.522 | 16.4% | 143 | 983,344 | 5.45% | 381 |
| w48_io_scatter__pb | scatter |  | 200 | 6,372 | 6,592 | 0.0 | 0 | 2.601 | 0.523 | 21.9% | 200 | 1,215,856 | 30.39% | 454 |

| Predictor | r with compressed size | n |
|---|---|---|
| LUT | 0.390 | 16 |
| FF | 0.246 | 16 |
| Non-zero frames | 0.995 | 16 |
| Placement column×CR | 0.968 | 16 |
| Routing column×CR | 0.934 | 16 |
| Total column×CR | 0.934 | 16 |
| WNS | -0.341 | 16 |
| Power | 0.267 | 16 |

## Appendix: errors

No errors were recorded.
