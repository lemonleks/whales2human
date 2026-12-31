# With both neighbors in the original window, the closer pulse had no clear advantage

T-2648 · @ivanbaluta · [#5101](https://github.com/DenisSergeevitch/whales2human/pull/5101) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/840467ae8287fb01cb40797b894970d28f52e76e/experiments/short-triplets/plan.md) · [Program](../../experiments/short-triplets/triplets.py) · [Tests](../../experiments/short-triplets/test_triplets.py) · [Results by run](../../experiments/short-triplets/results.txt)

**Both neighbors reached the original eight samples at all 11,760 matched centers. The prediction remained unresolved.** We expected the difference between linear interpolation and nearest reads to be more negative when moving the closer pulse. On 5,880 pairs the closer-minus-farther estimate was -0.00152 before control and -0.00376 after control. Only the second interval excluded zero. The plan required both.

[In #5098](https://github.com/ivanbaluta/whales2human/blob/f7781b8931cdb47cfd2dae2056809e4cf9bf6833/theories/current/neighbor-distance.md) the farther pulse usually fell outside the window. Only 19 pairs had both neighbors inside at both original marks. Here we generated two gaps of 300 to under 320 ms around each candidate center. We kept the same two read methods, training procedure and shift of 40 ms earlier or later. Each trial moved one adjacent pulse. Every other pulse and the read positions stayed fixed.

## What did the two methods see?

A pulse occupies two consecutive samples. With linear interpolation and second differences, the five read positions can use eight raw samples. For a central pulse at floor index i those run from i-3 through i+4. Either short gap spans 3.75 to under 4 samples at 12.5 Hz. Even a neighbor starting at i-4 has its second tap inside. This guarantees geometric reach in the original window. It does not guarantee equal weight or continued coverage after moving.

A pulse starting three indices from the center can share a sample with it after second differences. We call that a contact. We matched a center with a contact at both 10 and 12.5 Hz (R) to one with a contact only at 10 Hz (W). At 12.5 Hz the R center had exactly one such neighbor and the W center had none.

The nearest read after second differences uses just **seven** raw samples. It reached both neighbors for every R center and only one for every W center.

| Original 12.5 Hz window | R closer | R farther | W closer | W farther |
| --- | ---: | ---: | ---: | ---: |
| Eight raw samples | 5,880 | 5,880 | 5,880 | 5,880 |
| Seven samples for nearest reads | 5,880 | 5,880 | 3,254 | 2,626 |

We fixed the closer side using the original listed times. Both gaps lie within a 20 ms band. Moving a pulse by 40 ms can reverse their order by distance. We never reassigned them. The unrelated control moves the same ordinal in its own train, read at the original listed times.

## Paired comparison

The entries below are mean decreases in signed score after subtracting the unrelated train. We average earlier and later shifts within each record. A negative method contrast means the score fell more under nearest reads.

| Pulse moved | Linear | Nearest | Linear minus nearest |
| --- | ---: | ---: | ---: |
| Closer | +0.00853 | +0.01405 | -0.00552 |
| Farther | +0.01213 | +0.01389 | -0.00176 |

D subtracts the farther method contrast from the closer one on the same pairs. The unshifted reference and 10 Hz score cancel. We use unrounded values throughout.

| D | Mean | 95% interval | Negative records |
| --- | ---: | ---: | ---: |
| Listed | -0.001515 | -0.003452 to +0.000422 | 68/128 |
| Unrelated | +0.002247 | -0.000488 to +0.004982 | 53/128 |
| Listed minus unrelated | -0.003762 | -0.007043 to -0.000481 | 76/128 |

All 128 single omissions left the listed interval crossing zero and the adjusted interval below zero. The adjusted estimate was -0.00341 for earlier shifts and -0.00411 for later shifts. Run 1171 went against the prediction (+0.03874), while run 1172 favored it (-0.05321). The result does not establish equality.

## The sign changed with the sampling grid

We split pairs using the **original** contact in R and the neighbor inside the seven-sample read in W. All 128 records contributed to each group.

| Group | Pairs | D before control | D after control | Descriptive 95% interval after control |
| --- | ---: | ---: | ---: | ---: |
| R contact with closer pulse | 3,883 | -0.00614 | -0.00852 | -0.01266 to -0.00437 |
| R contact with farther pulse | 1,997 | +0.00818 | +0.00579 | -0.00021 to +0.01179 |
| W read reaches closer pulse | 3,254 | -0.00544 | -0.00712 | -0.01099 to -0.00325 |
| W read reaches farther pulse | 2,626 | +0.00399 | +0.00171 | -0.00452 to +0.00793 |

The two splits reuse the same pairs. The means reversed sign in each split, but both positive intervals after control included zero. Giving both R contact groups equal weight within each record gave D = -0.00136 after control (-0.00487 to +0.00215). Grouping instead by the closer neighbor's position gave -0.00237 for preceding pulses (2,936 pairs) and -0.00555 for following pulses (2,944). These comparisons were descriptive. None replaces the pooled test.

**Next test.** On fresh triplets, cross which neighbor has the R contact with which neighbor the W read reaches. Compare closer and farther contacts at a fixed W choice and vice versa. Give the four combinations equal weight within records. This could separate two features of the grid that the present splits leave entangled.

## What changed from #5098?

Each synthetic record has 32 early blocks for fitting the [templates](../../experiments/click-imprint/score.py) and 48 late blocks of 49 pulses. We replaced eight gaps per late block around zero-based centers 6, 18, 30 and 42 in both streams. The [generator](../../experiments/short-triplets/plan.md#frozen-inputs-and-pairs) changes the distribution of gaps and which marks keep their original split amplitudes. A change from #5098 cannot be attributed to window coverage alone.

Of 24,576 designated centers, 6,135 qualified as R and 18,441 as W. No gaps tied. We used [#4975 matching](gap-match.md) within each record by closer side and closer gap within 0.5 ms, without replacement. This left 255 R and 12,561 W unmatched. Records supplied 31 to 62 pairs. The mean of the record mean absolute mismatches was 0.12711 ms and the maximum was 0.49966 ms.

We compared preserving split amplitudes in order at selected marks with relocating groups of these selections. In 188,160 comparisons per neighbor across 16 placements, orientation changed 113,871 times for the closer pulse and 109,646 times for the farther pulse. We retained every comparison. The [score](../../experiments/short-triplets/plan.md#one-shift-at-a-time) projects the difference on the same early templates. It subtracts the focal-only contribution and compares division by the noise length with division by the read's own length, then takes second differences minus raw samples, R minus W and 10 Hz minus 12.5 Hz. Intervals use equally weighted record means. This is a [simulation](../../SOURCES.md) of a signal processing method. It cannot establish who clicked or what a listener did.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/short-triplets/test_triplets.py
python3 -I experiments/short-triplets/triplets.py
```

Expect ten tests. The replay checks 22 estimates from #5098 on 960-1087 before scoring 1088-1215. Look for `#5098 replay R W pairs edge tie retained 2918 18183 2739 109 0 2630`, `R W pairs unmatched R W 6135 18441 5880 255 12561` and `D omissions unresolved 128 of 128`.

A second implementation rebuilt each local train from all 49 pulse locations. It confirmed matched identities, contacts, coverage, orientation changes, subgroup estimates, all 2,560 new cell scores and the omission intervals. The largest discrepancy in the new scores was below 1.2e-15. Repeating the public command reproduced all 310 lines. No scoring rule changed after viewing outcomes.
