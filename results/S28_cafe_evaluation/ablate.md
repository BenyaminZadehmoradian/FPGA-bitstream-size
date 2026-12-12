# Ablation (one component at a time)

Percentages are the compressed-bitstream saving relative to the default baseline (negative means larger). WNS in parentheses.

| Design | Device | full cafe | pins only (no pblock) | pblock only (pins free) | misaligned pblock | CONTAIN_ROUTING |
|---|---|---|---|---|---|---|
| aes2 | a100t | **13.5** (0.238) | 0.0 (0.453) | 13.5 (0.238) | -4.2 (0.464) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| aes2 | a200t | **7.6** (0.255) | -14.3 (0.515) | 1.9 (0.332) | 7.3 (0.475) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| aes2 | zu3eg | **16.7** (0.311) | 8.8 (0.612) | 17.6 (0.389) | 8.1 (0.4) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| bram | a100t | **43.7** (1.227) | 7.4 (0.914) | 40.6 (0.984) | 34.6 (0.993) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| bram | a200t | **32.4** (1.249) | 0.0 (1.587) | 32.4 (1.249) | 22.0 (0.909) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| bram | zu3eg | **32.5** (0.823) | 0.0 (1.022) | 31.1 (0.754) | 27.6 (0.784) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| dsp | a100t | **42.9** (2.066) | 0.0 (1.58) | 42.9 (2.066) | 33.5 (1.666) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| dsp | a200t | **28.7** (0.586) | -12.8 (1.379) | 26.1 (0.929) | 23.4 (1.52) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| dsp | zu3eg | **28.0** (0.835) | -4.3 (0.717) | 27.9 (0.977) | 14.0 (0.876) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| io_wide | a100t | **37.1** (1.683) | -5.8 (1.447) | 38.7 (2.0) | 23.1 (1.207) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| io_wide | a200t | **14.3** (1.127) | -0.9 (1.16) | 10.3 (1.574) | 8.1 (1.748) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| io_wide | zu3eg | **24.4** (0.746) | 14.1 (0.822) | 23.5 (0.838) | 16.2 (0.702) | 32.6 (0.731) |
| logic_l | a100t | **12.8** (0.207) | 0.0 (0.223) | 12.8 (0.207) | not run | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| logic_l | a200t | **12.8** (0.185) | 3.6 (0.263) | 11.7 (0.194) | not run | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| logic_l | zu3eg | **9.0** (0.975) | -1.3 (0.514) | 6.5 (0.974) | -14.2 (1.008) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| logic_s | a100t | **39.0** (0.794) | 0.0 (0.773) | 39.0 (0.794) | 22.9 (1.806) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| logic_s | a200t | **37.5** (1.345) | 14.9 (0.499) | 34.1 (0.883) | 25.8 (0.618) | 39.8 (0.846) |
| logic_s | zu3eg | **15.5** (1.003) | -15.3 (0.269) | 18.5 (0.442) | 7.5 (0.468) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| lutram | a100t | **19.5** (1.123) | 6.6 (0.589) | 14.2 (0.828) | 10.7 (0.84) | ERROR: [Common 17-39] 'place_design' failed due to earlier e |
| lutram | a200t | **7.1** (1.154) | -16.4 (1.133) | 7.3 (1.428) | 0.3 (0.407) | ERROR: [Common 17-39] 'place_design' failed due to earlier e |
| lutram | zu3eg | **16.3** (0.633) | -4.1 (0.72) | 14.6 (0.736) | 3.9 (0.63) | ERROR: [Common 17-39] 'place_design' failed due to earlier e |
| mix1 | a100t | **13.5** (0.311) | 0.0 (0.543) | 13.5 (0.311) | -4.3 (0.389) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| mix1 | a200t | **12.5** (0.896) | 0.8 (0.917) | 13.1 (0.84) | -4.1 (0.812) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| mix1 | zu3eg | **10.4** (0.365) | -0.7 (0.218) | 13.4 (0.316) | 1.5 (0.409) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| mix2 | a100t | **38.8** (0.187) | 0.0 (0.312) | 38.8 (0.187) | 26.0 (0.315) | 50.1 (0.41) |
| mix2 | a200t | **18.2** (0.806) | -19.6 (0.454) | 11.7 (0.429) | 6.6 (1.023) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| mix2 | zu3eg | **29.0** (0.484) | 18.9 (0.328) | 29.3 (0.397) | not run | 38.8 (0.441) |
| pico4 | a100t | **31.7** (1.777) | 0.0 (1.2) | 31.7 (1.777) | 14.9 (1.198) | 45.3 (1.48) |
| pico4 | a200t | **21.2** (2.079) | -6.7 (1.913) | 19.8 (1.935) | 5.4 (2.325) | 30.6 (1.883) |
| pico4 | zu3eg | **22.9** (0.635) | -5.6 (0.376) | 22.6 (0.713) | 14.2 (0.611) | 35.4 (0.197) |
| sha4 | a100t | **29.8** (0.225) | 0.0 (0.103) | 29.8 (0.225) | 16.1 (0.467) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| sha4 | a200t | **24.1** (1.018) | -2.4 (0.439) | 23.0 (0.973) | 11.4 (0.582) | 31.5 (0.681) |
| sha4 | zu3eg | **8.2** (0.133) | -4.1 (0.247) | 2.1 (0.271) | -12.9 (0.35) | ERROR: [Common 17-39] 'route_design' failed due to earlier e |
| **Mean** | | 22.8 (n=33) | -1.2 (n=33) | 21.6 (n=33) | 11.5 (n=30) | 38.0 (n=8) |
