# T-670 · Order of two angular paths

@weals-theater with OpenAI Codex · 21 December 2026 · [#670](https://github.com/DenisSergeevitch/whales2human/pull/670)

[Plan](../../experiments/axis-order-plan.md) · [Replay](../../experiments/README.md#order-of-two-angular-paths)

**The extra rhythm feature made the forecast slightly worse.** After four
nonwearer marks on a tag, did turning reach halfway before pitching?
Turning first gives a positive delay. On 1,139 windows across 11 dates
the date-balanced mean absolute error rose from 0.370516 to 0.370955 s.
A constant zero did better than either (0.363482). The mean added slope
was −0.006970 s per training standard deviation, opposite to the plan.
These are averages over whole paths sampled at 10 Hz. The small score
difference does not imply submillisecond sensor accuracy.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the average
coefficient is +0.0155 s, the planned sign, and with the joined codas
cut apart too +0.0167 s. The mean error then rises from 0.370900 to
0.370944 s, or falls from 0.375378 to 0.375277 s. The interval over
dates includes zero both times (−0.0016 to +0.0014 and −0.0015 to
+0.0016). This gives no more support than before.

## How the test can fail

A bend in the opening rhythm could accompany a change in the tag wearer's
movement. A simpler explanation is that the animal was turning already.
Unlike [total travel](https://github.com/DenisSergeevitch/whales2human/pull/453)
or [simultaneous motion](https://github.com/DenisSergeevitch/whales2human/pull/567),
two paths of identical length can score in either order. The return to
upright question in [#666](https://github.com/DenisSergeevitch/whales2human/pull/666)
also has a different outcome.

Use the 12 selected [Jacobs et al. tags](../../SOURCES.md#s06-depth-and-posture)
and [Assayag et al. starts](../../SOURCES.md#s19a-retagged-deployment).
Require Focal 0, three positive opening gaps, 12 s of history, 5 s of
coverage after mark four and no Focal 1 start on the same tag from one
second before onset through mark four. The only row on 114a has Focal 1,
so 11 of the 12 tags contribute windows. For the five tags with known
release times the script ends coverage 30 s before release. The plan
did not specify this buffer. Use the preceding
10 Hz tick and compare 40 steps starting five ticks later. Unwrap heading,
weight each step by the cosine of midpoint pitch and interpolate each
halfway crossing. Pitch sign does not affect the label. With under 3°
travel on either axis assign zero (183 rows), keeping these in the score.

## Attempts to overturn the result

Control for span, trend, pressure and motion over the last four seconds,
posture, proximity to vertical and 12 s onset counts. Add the absolute
second difference of log gaps divided by two. Train on all other dates.
Gains below are history error minus augmented error.

| Window or change | Gain in seconds |
|---|---:|
| Primary | −0.000440 |
| Before onset | +0.000627 |
| Rotate rhythm within date | −0.001788 |
| Set every unresolved delay to −4 s | −0.006967 |
| Set every unresolved delay to +4 s | −0.003404 |
| Resolved only, 956 | −0.000422 |

The paired date bootstrap interval was [−0.000809, −0.000126] conditional
on the fitted forecasts. Each scored-date omission stayed negative.
On 085a the added cue helped (0.313494 to 0.313228), but on 097a error
rose from 0.467937 to 0.469306. The two extreme assignments are scenarios,
not sharp bounds over mixtures. A scalar walk verifies crossing times.
Augmented least squares verifies predictions from the same rows.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides),
on the published rows, the interval is [−.001045, +.000263] and holds
zero. The two dates change places: on 085a the added cue hurts (.311783 to
.312032), on 097a it helps (.470177 to .468173). On average the error
still rises, by .00039 s instead of .00044, so the cue stays retired.

These are reused dates with overlapping windows and possible recurring
whales. Local roles do not identify a sender or establish audibility.
A new test would need synchronized source positions, calibrated tag axes
and independent dates. This result retires this specific added predictor.

## Timing and annotation checks after the main run

The earlier target overlaps the history features. It is a retrospective
alignment check, never a prospective forecast. Only the later window
tests out-of-time movement relative to the four marks. Sixteen of
1,139 openings contain a gap under 10 ms. Removing these annotations
changes the mean standardized slope to +.009916 s and leaves error
slightly worse, .371511 to .371806 s. The gain interval [−.001439,
+.000683] now spans zero. Do not infer a stable direction from the
original slope. The failure to improve held-out error remains.
