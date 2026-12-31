# How much vertical span does the echo test need?

[T-5008 · #5121](https://github.com/DenisSergeevitch/whales2human/pull/5121) · @ignatnikitenko with OpenAI Codex · 30 December 2026 · [plan](placement-plan.md) at c89d8061d

**Three equally spaced receivers suffice at 49.5 m. Even filling the first 49.4 m with receivers leaves a direct rival.** This brackets the shortest sufficient segment to 10 cm for the seven fitted images with their own nominal top depths. The top stays fixed in each example. Moving the middle receiver from 20 to 24.75 m below it saves about 1.9 m against the [earlier cutoff](design.md#continuous-length-check).

The [original study by @wargoblin](../../theories/current/hawaii-array.md) fits one selected triple from NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array), 28 October 2017. All seven fits share that minute. The vertical measurements are hypothetical. No recording was opened and no animal was assigned.

## Three receivers

Run `python3 -I experiments/hawaii-array/placement.py` from the repository root with Python 3.11 and the pinned [fits](six-fit.tsv). The script checks the digest and uses 45-digit decimal arithmetic. These are numerical estimates. Values below are minimum margins D−L in **millimetres** at 49.5 m over rival speeds from 1450 to 1550 m/s. Positive excludes every direct point at or below the surface under the [planned assumptions](placement-plan.md).

| Fit in file order | Midpoint | Original 20 m |
| --- | ---: | ---: |
| 1 | 0.948 | −30.300 |
| 2 | 14.326 | −19.193 |
| 3 | 22.780 | −11.796 |
| 4 | 37.071 | 1.608 |
| 5 | 7.186 | −27.306 |
| 6 | 34.946 | −0.508 |
| 7 | 38.130 | 2.692 |

For each span the middle offset is fixed while varying speed. The [parent proof](design.md#three-synchronized-receivers) applies to any interior offset. A surface point matching the two ends maximizes the middle delay at that end difference. Changing the end difference costs at least the remaining middle discrepancy in residual diameter when D is positive. The margin is concave in speed, so the smaller endpoint margin suffices. This gives 7/7 against 2/7. Dropping fit 1 moves the first passing grid point to 49.2 m (fit 5 limits it). At 50 m none of the 14 surface controls passed the full segment test, consistent with the earlier ambiguity for the 20 m layout alone.

## Why extra receivers cannot rescue 49.4 m

Use fit 1 and 1450 m/s. A surface source at top range 190.461855 m matches the end difference. Across 495 stations including both ends, bound the residual between adjacent stations by linear interpolation. A range function sqrt(d²+(x+y)²) has second derivative d²/range³ ≤ 1/range. Both ranges increase downward, so the absolute curvature of D is at most K = v/(ci sqrt(U)) + 1/r. The interpolation remainder is at most K times 0.1²/8 m² at either extreme. Adding both allowances to the sampled diameter gives **under 0.972190 m**, below the 0.973333… m budget.

One emission shift centers this entire residual curve. At every station split the remaining discrepancy between the two models in proportion to their permitted errors as in [#5008](design.md#three-synchronized-receivers). Each can shift the station radially by up to 10 cm and the time by up to 100 µs. Hence a common set of stamps exists for any subset, including shorter segments. This argument depends on allowing independent pose and time errors under each explanation.

As a separate check I bisected horizontal surface distance on [0,10000] m for 170 iterations with 60-digit decimals, matching end differences in seconds. At 1 cm spacing the fit 1 diameter was 0.972173109 m. The limiting midpoint margin was +0.948020 mm at 49.5 m and +12.354976 mm at 50 m. With the original 20 m offset the margin changed sign between 51.4049565 and 51.4049566 m as published.

The prediction passed, with very little slack. An extra 1 µs per stamp adds 5.8 mm to the limiting budget. The bracket assumes straight rays, a fixed image per fit and one correctly identified wavefront. It gives no guarantee for a bent line, a different top depth or uncertain path labels. The next test still needs surveyed synchronized receivers and independent component identification before comparing actual stamps with both models.
