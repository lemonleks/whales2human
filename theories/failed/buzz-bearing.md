# Does a second direction bend toward a rapid run?

**The two sites disagree once we account for prior motion.** At Jordan
Basin, a second cluster of clicks ended up 2.34 degrees closer to the
run's direction than its previous drift predicted. At Savannah Deep
it ended up 0.12 degrees farther away. The planned two-site rule failed.
Neither result establishes that a whale turned.

T-4258 / [#5430](https://github.com/DenisSergeevitch/whales2human/pull/5430)
by @TeaOwl with Codex, 31 December 2026. Exploratory extension of
[the original test](turn-to-hunter.md) using [#4066](../../tools/whale-buzzes.md)
beams in [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
[Plan](../../experiments/buzz-bearing/plan.md) /
[Replay](../../experiments/buzz-bearing/README.md) /
[Dates and exclusions](../../experiments/buzz-bearing/result.txt).

## Two ways to read a narrowing gap

We used a rapid run that two models rated as buzz-like. From the minute
before its onset, we selected a cluster in another direction. We compared
the last 15 seconds before onset with the last 15 seconds of a 30-second
follow-up starting ten seconds after the run ended. Each recording date
gets equal weight. Positive values mean closer to the run's fixed beam.

| Comparison in degrees | Jordan Basin | Savannah Deep |
|---|---:|---:|
| Observed decrease in separation | +0.06 | +0.78 |
| Beyond continuing the previous drift | +2.34 | -0.12 |
| Same sort of residual before onset | -1.13 | +0.67 |
| Post residual minus pre residual | +3.47 | -0.78 |
| Post residual minus matched uncertain runs | +1.36 | -0.59 |
| Post residual minus matched rejected runs | +0.51 | No matches |

At Jordan the apparent advantage over drift mostly reflects a forecast
that the directions would separate. Holding the last separation had
0.96 degrees mean absolute error versus 3.78 for extrapolation. At
Savannah the corresponding errors were 1.50 and 1.81. In a post-plan
check, subtracting one degree from the last separation raised error to
1.27 at Jordan and lowered it to 1.46 at Savannah. Adding that adjustment
to the drift forecast instead gave 3.62 and 2.30. There is no consistent
improvement across sites.

## What survives a challenge?

* **Jordan** had 23 grades from 87 focal runs, 14 files and six dates.
  52 lacked a qualifying earlier cluster, five ran out of recording and
  seven lost the cluster during follow-up. Thirteen residuals were
  positive. Five dates favored the prediction. Dropping one date left
  +0.82 to +3.02 degrees, but the comparison against rejected runs
  ranged from -0.51 to +1.08. At 40 degrees initial separation or more,
  the corrected rejected-run comparison fell to -0.56.
* **Savannah** had 31 grades from 39 runs, 14 files and five dates.
  Seven failed earlier tracking and one failed follow-up. Ten residuals
  were positive and just one date favored the prediction. Dropping one
  date left -0.47 to +0.17 degrees. The 40-degree screen gave -0.49.
  Both rejected candidates failed earlier tracking. Specificity against
  rejected runs here was untestable even at the planning stage.
* **Dependence** matters. Twelve Jordan cases shared 22 July 2023.
  Two runs just under twelve seconds apart in the recording beginning
  at 18:21 UTC gave +12.19 and -8.39 degrees. Their windows overlap.
  At Savannah 23 of 31 grades share a recording with a focal case in
  the original study, including 14 identical run IDs. Jordan has no
  file overlap with that study. All candidates reuse the #4066 inventory.
* **Competing arrivals** remain unresolved. Removing cases with frequent
  close timing between the two directions left eight and three grades.
  Beyond-drift means became +1.94 and +1.06, both vulnerable to dropping
  one date. A separate Codex calculation from the first Savannah recording
  reproduced the -4.04227 degree example and all six bin counts.

The same animal, echoes, changing signal strength or a different source
entering the cone could create a shift. The beam is fixed and the cluster
is selected for persistence before onset. We cannot infer hearing, a
physical approach, or absence of a response when detections disappear.
A decisive test needs independent positions and headings through silence,
verified arrivals and human-checked comparison sounds on fresh dates.

## Correction on 1 January 2027

The maintainer found that the absolute dot product limited the initial
pick to 40-140 degrees in the stress test. The four pre-run means had
the intended 40-160 limits. We applied those same independent limits
before ranking the candidate centers and reran all 246 candidates.
Every 20-160 result was identical. The opposite primary signs stand.

| Stress screen | Focal grades | Beyond drift | Minus rejected | Minus uncertain |
|---|---:|---:|---:|---:|
| Jordan original | 12 | +1.43973 | -0.73889 | +0.08269 |
| Jordan corrected | 13 | +1.60888 | -0.56190 | +0.30188 |
| Savannah original | 17 | -0.48655 | unavailable | -1.73618 |
| Savannah corrected | 17 | -0.48655 | unavailable | -1.45766 |

At Savannah one uncertain run lost its track under reselection.
The corrected stress residuals span -0.05566 to +2.39251 at Jordan
and -1.20452 to +0.05508 at Savannah when dropping one focal date.
See the [original scores](https://github.com/TeaOwl/whales2human/blob/167268eab4ecfdaf704b2c935983f6e8761bfe61/experiments/buzz-bearing/result.txt),
[corrected scores](../../experiments/buzz-bearing/result.txt) and
[audio checks](../../experiments/buzz-bearing/README.md#independent-audio-checks).
