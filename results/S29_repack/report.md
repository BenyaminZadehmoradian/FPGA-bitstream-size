# S29 — ideas 9 and 10: re-packing Vivado's compressed bitstreams (no Vivado, no board)

> `python3 -I experiments/analysis/repack_study.py <work> <debug.bin> <out>`; frame-address order of each die from a Vivado debug bitstream of that die. All numbers are file byte counts and exact replay comparisons.

## 1. Idea 10 — the configuration-memory model

| check | passed / files |
|---|---|
| Vivado CRC values reproduced by the model | 103 / 103 |
| replay(uncompressed) == replay(Vivado compressed) | 49 / 49 |
| keep_zero: replay(re-packed) == replay(Vivado) | 103 / 103 |
| keep_zero: CRC of re-packed file correct | 103 / 103 |
| skip_zero: replay(re-packed) == replay(Vivado) | 103 / 103 |
| skip_zero: CRC of re-packed file correct | 103 / 103 |

## 2. Idea 9 — size of the re-packed file relative to Vivado's compressed file

| mode | n | min | median | mean | max | files smaller than Vivado |
|---|---|---|---|---|---|---|
| keep_zero | 103 | -17.2% | -3.7% | -4.3% | -1.5% | 103 / 103 |
| skip_zero | 103 | -90.6% | -18.6% | -20.7% | -7.0% | 103 / 103 |

## 3. By study / die

| group | n | median keep_zero | median skip_zero |
|---|---|---|---|
| S01 | 3 | -3.0% | -20.0% |
| S02 | 5 | -10.8% | -53.8% |
| S04 | 8 | -6.3% | -24.8% |
| S06 | 7 | -3.0% | -9.2% |
| S17 | 11 | -4.4% | -16.9% |
| S18 | 19 | -4.0% | -17.1% |
| S19 | 25 | -2.9% | -15.7% |
| S21 | 1 | -3.7% | -13.3% |
| S22 | 24 | -3.3% | -19.3% |

## Limits

- keep_zero writes every frame, so it makes no assumption about the device state.
- skip_zero relies on configuration memory being cleared before configuration (power-up or PROG_B, UG470). It is not valid for a bitstream loaded on top of another design without a full reset, and it was not tried on a board.
- The model reproduces what Vivado's own files write; acceptance of a re-packed file by a real device is not measured here (no board in this project).
- Frame order is die-specific; a file whose FAR values are not in the die's order is skipped.
