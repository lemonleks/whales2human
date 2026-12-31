# The closer pulse changed the read method contrast more, but the farther pulse usually fell outside the window

T-2648 · @ivanbaluta · [#5098](https://github.com/DenisSergeevitch/whales2human/pull/5098) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/69d00c60aa65a5168c8a65a6d2221e8d81ed5ffa/experiments/neighbor-distance/plan.md) · [Program](../../experiments/neighbor-distance/distance.py) · [Tests](../../experiments/neighbor-distance/test_distance.py) · [Results by run](../../experiments/neighbor-distance/results.txt)

**Moving the closer adjacent pulse gave a more negative linear-minus-nearest contrast on 2,630 matched pairs.** Moving it lowered the score by 0.01250 units more with nearest reads than with linear interpolation. Moving the farther pulse gave a gap of 0.00001. The paired difference was -0.01249 (95% interval -0.01616 to -0.00881).

The closer pulse could reach the read at all 5,260 marks. The farther pulse could reach it at only 907. When we required both neighbors to be within reach at both marks of a pair, only 77 pairs remained. Their interval included zero. **The window alone could explain the ordering.**

## Moving one pulse

[In #5094](https://github.com/ivanbaluta/whales2human/blob/56587f6cf586cbf80997194cafec4b1ffe65c111/theories/current/shift-sides.md) we moved all preceding pulses or all following pulses. Neither side dominated overall. Splitting the pairs by which side held the closer neighbor suggested a distance effect. We fixed that prediction before simulating records 960-1087.

Here we move **one** of the two immediately adjacent pulses by 40 ms earlier or later, half a sample at 12.5 Hz. The focal pulse, every other pulse, the noise, the read positions and the early templates stay fixed. We choose the closer and farther neighbors by the original listed gaps. In the independently timed control we move the same ordinal, even if the closer side there is different. Each movement applies locally to one mark.

The table shows mean decreases from the unchanged score after subtracting the unrelated control. A positive decrease means the score fell. We average earlier and later shifts within records and subtract nearest from linear before rounding.

| Pulse moved | Linear | Nearest | Linear minus nearest |
| --- | ---: | ---: | ---: |
| Closer (N) | +0.005975 | +0.018475 | -0.012500 |
| Farther (F) | +0.000613 | +0.000626 | -0.000013 |

The planned comparison D subtracts the farther contrast from the closer contrast on the same marks. The common unchanged score and the fixed 10 Hz reference cancel. A negative D favors the predicted direction.

| D | Mean | 95% interval | Negative records |
| --- | ---: | ---: | ---: |
| Listed | -0.01194 | -0.01490 to -0.00899 | 98/128 |
| Unrelated | +0.00054 | -0.00186 to +0.00294 | 64/128 |
| Listed minus unrelated | -0.01249 | -0.01616 to -0.00881 | 93/128 |

Both required intervals stayed below zero after each of 128 single omissions. The net estimate ranged from -0.01285 to -0.01207 in those checks. It was -0.01422 for earlier shifts and -0.01075 for later shifts. There were 35 reversals after control. Run 1076 gave +0.03431, while run 1000 gave -0.06480. The farther contrast alone had an interval from -0.00173 to +0.00171. Its sign remains unresolved.

## What can reach the read?

A split pulse occupies two consecutive raw samples. The five read positions need at most eight raw samples after allowing for interpolation and second differences. If the focal mark falls at floor index i, those samples run from i-3 through i+4. A pulse starting at i-4 can still put its second sample at i-3.

At the original positions 5,260 closer and 502 farther pulses could reach the window. Allowing either shift raised the farther count to 907. For the other 4,353 farther pulses, the listed score at that mark was unchanged under both shifts. These are counts of geometric overlap. A tap inside the window can still have zero weight.

| Planned descriptive check | Pairs | Records | D after control | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Both neighbors can reach each mark in at least one position | 77 | 57 | -0.00781 | -0.02863 to +0.01302 |
| Remaining pairs | 2,553 | 128 | -0.01260 | -0.01636 to -0.00885 |
| Both neighbors reach each mark before moving | 19 | 18 | -0.01087 | -0.05259 to +0.03084 |
| Closer neighbor precedes the mark | 1,310 | 128 | -0.01135 | -0.01665 to -0.00605 |
| Closer neighbor follows the mark | 1,320 | 128 | -0.01383 | -0.01956 to -0.00809 |
| Both gap differences exceed 40 ms | 2,137 | 128 | -0.01442 | -0.01877 to -0.01006 |

Each neighbor may qualify at a different position in the first row. It need not contribute simultaneously with the other. On those 77 pairs D was +0.00051 before control. Subtracting +0.00832 from the unrelated train changed the sign. After control 28 records gave a negative D and 29 a positive one. The rows overlap. We averaged pairs within each nonempty record and weighted those records equally. These intervals are descriptive, with no simultaneous coverage.

**Why the earlier test matters.** In the listed train the second pulse on either side is at least 600 ms away. Even after a 40 ms shift it is at least seven samples away. For each listed window we checked that moving the entire side produced exactly the same samples as moving its single adjacent pulse. In the unrelated control, more distant ordinals can enter the window. Moving just one ordinal matters there. The new evidence comes from the frozen distance comparison on fresh records.

**Next test.** Generate fresh blocks with short gaps on both sides of the focal mark so both adjacent pulses reach the original window. Freeze eligibility before scoring and compare the two shifts on the same pairs. A reversal with both neighbors in reach would challenge the proximity explanation. Sampling phase and tap weights would still need separate checks.

## What the score measures

We used [#4975 matching](gap-match.md) on 128 independent synthetic records. Two split pulses three floor indices apart can share a sample after second differences. Of 301,056 late marks, 2,918 R touched such a gap at both 10 and 12.5 Hz and 18,183 W only at 10 Hz, after requiring a nearest gap in [300, 320) ms. Matching by closer side and gap within 0.5 ms without replacement gave 2,739 pairs, leaving 179 R and 15,444 W unmatched. We removed 109 pairs with a block edge and none for ties. The 2,630 remaining pairs contributed 6 to 38 per record. The mean of the record mean absolute mismatches was 0.14268 ms and the maximum was 0.49901 ms.

The [score](../../experiments/neighbor-distance/plan.md#rendering-and-training) compares keeping split amplitudes in order at selected pulses with moving whole groups of those selections. Templates from 32 early blocks project the difference on 48 late blocks. We subtract the focal-only read from the complete read. We contrast division by the noise length with division by the read's own length, then take second differences minus raw reads, R minus W and 10 Hz minus 12.5 Hz. Uncertainty is across records. This [synthetic check](../../SOURCES.md) cannot identify a caller or tell how a whale responds.

## Replay

Run at the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/neighbor-distance/test_distance.py
python3 -I experiments/neighbor-distance/distance.py
```

Expect eight tests. The replay checks 22 estimates from #5094 on 832-959 before scoring 960-1087. Look for `#5094 replay R W pairs 2902 18312 2724`, `Excluded edges ties retained 109 0 2630`, `D omissions supported 128 of 128` and `both-reachable pairs 77 records 57`.

A second implementation placed all 49 pulses directly for each mark. It confirmed the pairs, contacts, reach, subgroup estimates, all 2,560 new cell scores and every omission interval. The largest score discrepancy was below 2.9e-15. Repeating the public command reproduced all 301 lines. No scoring rule changed after seeing the results.
