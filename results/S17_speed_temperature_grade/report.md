# S17 — Speed grade, temperature, low voltage and automotive/defense versions of one die

> This report is generated automatically from `results/results.csv` of this study (`python3 experiments/run.py report S17`). No data from other studies is read.

## 1. Study definition

**Question:** Do parts that share a die but differ in speed grade, temperature or voltage have bitstreams of the same size? How much does the compressed size of the same RTL differ on them (only through the timing-driven path)?

**Hypotheses:**

- H1: The uncompressed size is the same for all parts of one die (xc/xa/xq, -1/-2/-3/-2L, i/l).
- H2: The compressed size differs a little (< 2%) between speed grades, because timing-driven placement uses a different delay model.

**Independent variable:** Part (all installed grades and versions of the 7A100T and 7A35T/50T dies, and ZU3EG if possible).

**Fixed (controlled) variables:** RTL (30% heterogeneous LUT), package as identical as possible, 5 ns clock (so that timing-driven decisions have an effect).

**Measured outputs:** Size without/with compression, WNS, non-zero frames.

## 2. Run environment

| Item | Value |
|---|---|
| Vivado version | 2025.2.1 |
| Operating system | Linux-7.0.0-38-generic-x86_64-with-glibc2.43 |
| CPU / RAM | 16 cores / 91.7 GB |
| Repository commit | 10b8469 |
| Start / end | 2026-10-28T23:21:15 / 2026-10-29T01:24:48 |
| Points run (successful/total) | 54 / 54 |

## 3. Results

### Die `a100t`

| Point | device_name | speed | package | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a100t__xc7a100tcsg324-2 | xc7a100t | -2 | csg324 | 15,104 | 16,290 | 0.0 | 0 | -1.158 | 1.522 | 35.8% | 228 | 1,640,596 | — | 908 |
| a100t__xc7a100tcsg324-2L | xc7a100t | -2L | csg324 | 15,104 | 16,290 | 0.0 | 0 | -1.158 | 1.522 | 35.8% | 228 | 1,640,596 | — | 856 |
| a100t__xa7a100tcsg324-2I | xa7a100t | -2I | csg324 | 15,104 | 16,290 | 0.0 | 0 | -1.158 | 1.522 | 35.8% | 228 | 1,640,596 | — | 886 |
| a100t__xq7a100tcs324-2I | xq7a100t | -2I | cs324 | 15,101 | 16,290 | 0.0 | 0 | -0.982 | 1.529 | 39.8% | 239 | 1,776,432 | — | 900 |
| a100t__xc7a100tcsg324-1 | xc7a100t | -1 | csg324 | 15,099 | 16,290 | 0.0 | 0 | -2.412 | 1.530 | 41.5% | 256 | 1,842,168 | — | 1,024 |
| a100t__xc7a100ticsg324-1L | xc7a100ti | -1L | csg324 | 15,099 | 16,290 | 0.0 | 0 | -2.412 | 1.375 | 41.5% | 256 | 1,842,168 | — | 1,010 |
| a100t__xa7a100tcsg324-1I | xa7a100t | -1I | csg324 | 15,099 | 16,290 | 0.0 | 0 | -2.412 | 1.530 | 41.5% | 256 | 1,842,168 | — | 946 |
| a100t__xq7a100tcs324-1I | xq7a100t | -1I | cs324 | 15,100 | 16,290 | 0.0 | 0 | -1.869 | 1.520 | 41.9% | 254 | 1,844,828 | — | 1,065 |
| a100t__xq7a100tcs324-1IL | xq7a100t | -1IL | cs324 | 15,100 | 16,290 | 0.0 | 0 | -1.869 | 1.366 | 41.9% | 254 | 1,844,828 | — | 1,073 |
| a100t__xq7a100tcs324-1M | xq7a100t | -1M | cs324 | 15,100 | 16,290 | 0.0 | 0 | -1.837 | 1.521 | 41.8% | 253 | 1,847,516 | — | 1,030 |
| a100t__xa7a100tcsg324-1Q | xa7a100t | -1Q | csg324 | 15,098 | 16,290 | 0.0 | 0 | -2.441 | 1.526 | 41.7% | 261 | 1,852,020 | — | 1,011 |
| a100t__xc7a100tcsg324-3 | xc7a100t | -3 | csg324 | 15,070 | 16,290 | 0.0 | 0 | -0.203 | 1.523 | 42.2% | 273 | 1,879,956 | — | 1,019 |
| a100t__xc7a100tlcsg324-2L | xc7a100tl | -2L | csg324 | 15,483 | 16,290 | 0.0 | 0 | -3.345 | 1.268 | 46.4% | 279 | 2,009,624 | — | 1,209 |

- **H1**: ✅ — uncompressed sizes: 3,825,788
- **H2**: range of the compressed size = 22.49% → ❌

### Die `a35t`

| Point | device_name | speed | package | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a35t__xq7a50tcs325-2I | xq7a50t | -2I | cs325 | 4,892 | 5,346 | 0.0 | 0 | 0.149 | 0.532 | 19.2% | 89 | 614,516 | — | 285 |
| a35t__xc7a35tcpg236-2 | xc7a35t | -2 | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.233 | 0.533 | 26.8% | 112 | 765,220 | — | 288 |
| a35t__xc7a35tcpg236-2L | xc7a35t | -2L | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.233 | 0.533 | 26.8% | 112 | 765,220 | — | 282 |
| a35t__xa7a35tcpg236-2I | xa7a35t | -2I | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.233 | 0.533 | 26.8% | 112 | 765,220 | — | 301 |
| a35t__xc7a50tcpg236-2 | xc7a50t | -2 | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.233 | 0.533 | 26.8% | 112 | 765,220 | — | 283 |
| a35t__xc7a50tcpg236-2L | xc7a50t | -2L | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.233 | 0.533 | 26.8% | 112 | 765,220 | — | 286 |
| a35t__xa7a50tcpg236-2I | xa7a50t | -2I | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.233 | 0.533 | 26.8% | 112 | 765,220 | — | 295 |
| a35t__xc7a35tlcpg236-2L | xc7a35tl | -2L | cpg236 | 4,895 | 5,346 | 0.0 | 0 | -0.956 | 0.448 | 29.7% | 110 | 814,780 | — | 500 |
| a35t__xa7a35tcpg236-1Q | xa7a35t | -1Q | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.633 | 0.538 | 30.6% | 109 | 833,096 | — | 405 |
| a35t__xa7a50tcpg236-1Q | xa7a50t | -1Q | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.633 | 0.538 | 30.6% | 109 | 833,096 | — | 406 |
| a35t__xc7a35tcpg236-1 | xc7a35t | -1 | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.794 | 0.538 | 30.7% | 112 | 836,832 | — | 421 |
| a35t__xc7a35ticpg236-1L | xc7a35ti | -1L | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.794 | 0.482 | 30.7% | 112 | 836,832 | — | 438 |
| a35t__xa7a35tcpg236-1I | xa7a35t | -1I | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.794 | 0.538 | 30.7% | 112 | 836,832 | — | 434 |
| a35t__xc7a50tcpg236-1 | xc7a50t | -1 | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.794 | 0.538 | 30.7% | 112 | 836,832 | — | 421 |
| a35t__xc7a50ticpg236-1L | xc7a50ti | -1L | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.794 | 0.482 | 30.7% | 112 | 836,832 | — | 415 |
| a35t__xa7a50tcpg236-1I | xa7a50t | -1I | cpg236 | 4,896 | 5,346 | 0.0 | 0 | -0.794 | 0.538 | 30.7% | 112 | 836,832 | — | 424 |
| a35t__xq7a50tcs325-1I | xq7a50t | -1I | cs325 | 4,894 | 5,346 | 0.0 | 0 | -0.961 | 0.540 | 35.0% | 133 | 920,624 | — | 376 |
| a35t__xq7a50tcs325-1IL | xq7a50t | -1IL | cs325 | 4,894 | 5,346 | 0.0 | 0 | -0.961 | 0.484 | 35.0% | 133 | 920,624 | — | 376 |
| a35t__xq7a50tcs325-1M | xq7a50t | -1M | cs325 | 4,894 | 5,346 | 0.0 | 0 | -0.896 | 0.541 | 35.1% | 132 | 926,704 | — | 404 |
| a35t__xc7a35tcpg236-3 | xc7a35t | -3 | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.379 | 0.535 | 38.8% | 146 | 1,015,020 | — | 291 |
| a35t__xc7a50tcpg236-3 | xc7a50t | -3 | cpg236 | 4,893 | 5,346 | 0.0 | 0 | 0.379 | 0.535 | 38.8% | 146 | 1,015,020 | — | 280 |

- **H1**: ✅ — uncompressed sizes: 2,192,012
- **H2**: range of the compressed size = 65.17% → ❌

### Die `zu3eg`

| Point | device_name | speed | package | LUT | FF | BRAM | DSP | WNS (ns) | Power (W) | Non-zero frames | Column×CR | Compressed (B) | Δ vs base | Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zu3eg__xazu3eg-sbva484-1LV-i | xazu3eg | -1LV | sbva484 | 16,674 | 18,082 | 0.0 | 0 | 0.408 | 0.947 | 38.3% | 164 | 3,092,996 | — | 755 |
| zu3eg__xczu3eg-sbva484-1LV-i | xczu3eg | -1LV | sbva484 | 16,674 | 18,082 | 0.0 | 0 | 0.398 | 0.947 | 38.3% | 163 | 3,095,048 | — | 734 |
| zu3eg__xqzu3eg-sfra484-1LV-i | xqzu3eg | -1LV | sfra484 | 16,674 | 18,082 | 0.0 | 0 | 0.398 | 0.947 | 38.3% | 163 | 3,095,048 | — | 781 |
| zu3eg__xczu3cg-sbva484-1LV-i | xczu3cg | -1LV | sbva484 | 16,674 | 18,082 | 0.0 | 0 | 0.398 | 0.947 | 38.3% | 163 | 3,095,048 | — | 811 |
| zu3eg__xczu3eg-sbva484-1-e | xczu3eg | -1 | sbva484 | 16,613 | 18,082 | 0.0 | 0 | 0.841 | 1.271 | 43.1% | 194 | 3,336,192 | — | 1,199 |
| zu3eg__xczu3eg-sbva484-1L-i | xczu3eg | -1L | sbva484 | 16,613 | 18,082 | 0.0 | 0 | 0.841 | 1.271 | 43.1% | 194 | 3,336,192 | — | 1,227 |
| zu3eg__xczu3cg-sbva484-1-e | xczu3cg | -1 | sbva484 | 16,613 | 18,082 | 0.0 | 0 | 0.841 | 1.271 | 43.1% | 194 | 3,336,192 | — | 1,177 |
| zu3eg__xczu3cg-sbva484-1L-i | xczu3cg | -1L | sbva484 | 16,613 | 18,082 | 0.0 | 0 | 0.841 | 1.271 | 43.1% | 194 | 3,336,192 | — | 1,133 |
| zu3eg__xqzu3eg-sfra484-1-i | xqzu3eg | -1 | sfra484 | 16,613 | 18,082 | 0.0 | 0 | 0.694 | 1.271 | 43.3% | 196 | 3,351,056 | — | 1,201 |
| zu3eg__xqzu3eg-sfra484-1L-i | xqzu3eg | -1L | sfra484 | 16,613 | 18,082 | 0.0 | 0 | 0.694 | 1.271 | 43.3% | 196 | 3,351,056 | — | 1,180 |
| zu3eg__xazu3eg-sbva484-1-i | xazu3eg | -1 | sbva484 | 16,613 | 18,082 | 0.0 | 0 | 1.029 | 1.277 | 43.3% | 194 | 3,354,496 | — | 1,180 |
| zu3eg__xazu3eg-sbva484-1Q-q | xazu3eg | -1Q | sbva484 | 16,613 | 18,082 | 0.0 | 0 | 1.029 | 1.277 | 43.3% | 194 | 3,354,496 | — | 1,185 |
| zu3eg__xqzu3eg-sfra484-1M-m | xqzu3eg | -1M | sfra484 | 16,613 | 18,082 | 0.0 | 0 | 0.922 | 1.273 | 43.3% | 195 | 3,357,860 | — | 1,150 |
| zu3eg__xczu3eg-sbva484-2LV-e | xczu3eg | -2LV | sbva484 | 16,675 | 18,082 | 0.0 | 0 | 1.066 | 0.946 | 43.2% | 193 | 3,371,296 | — | 923 |
| zu3eg__xczu3cg-sbva484-2LV-e | xczu3cg | -2LV | sbva484 | 16,675 | 18,082 | 0.0 | 0 | 1.066 | 0.946 | 43.2% | 193 | 3,371,296 | — | 715 |
| zu3eg__xqzu3eg-sfra484-2-i | xqzu3eg | -2 | sfra484 | 16,611 | 18,082 | 0.0 | 0 | 1.359 | 1.286 | 45.0% | 204 | 3,426,412 | — | 1,167 |
| zu3eg__xczu3eg-sbva484-2-e | xczu3eg | -2 | sbva484 | 16,611 | 18,082 | 0.0 | 0 | 1.359 | 1.286 | 45.1% | 203 | 3,430,392 | — | 1,189 |
| zu3eg__xczu3eg-sbva484-2L-e | xczu3eg | -2L | sbva484 | 16,611 | 18,082 | 0.0 | 0 | 1.359 | 1.286 | 45.1% | 203 | 3,430,392 | — | 1,174 |
| zu3eg__xczu3cg-sbva484-2-e | xczu3cg | -2 | sbva484 | 16,611 | 18,082 | 0.0 | 0 | 1.359 | 1.286 | 45.1% | 203 | 3,430,392 | — | 1,071 |
| zu3eg__xczu3cg-sbva484-2L-e | xczu3cg | -2L | sbva484 | 16,611 | 18,082 | 0.0 | 0 | 1.359 | 1.286 | 45.1% | 203 | 3,430,392 | — | 909 |

- **H1**: ✅ — uncompressed sizes: 5,568,668
- **H2**: range of the compressed size = 10.91% → ❌

## Appendix: errors

No errors were recorded.
