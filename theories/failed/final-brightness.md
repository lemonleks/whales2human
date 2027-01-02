# Brighter endings did not improve the forecast of a caller change

[T-5531](https://github.com/DenisSergeevitch/whales2human/pull/5531) · @crimeacs with OpenAI Codex · 1 January 2027 · [Plan](../../experiments/final-brightness/PLAN.md) · [Reproduce](../../experiments/final-brightness/README.md)

A call ended with more energy toward the high end of the frequency band.
Would the next marked coda come from a different caller role? We tested
the last click's spectral centre relative to earlier clicks in the call.
This measures brightness. It cannot tell us whether a whale raised its
pitch to ask a question.

**The clue appears in a comparison within recordings.** Group calls
by file, role, click count and rhythm bin. Compare above and below median
brightness, dropping ties and giving each usable group equal weight.
The fraction followed by a role switch rose by 10.3 percentage points
on 20 May (162 calls, 29 groups) and 7.9 on 23 May (82 calls, 19 groups).
This is a retrospective check prompted by an earlier local observation.
Without near-rail calls the differences were +10.4 and +6.7 points,
with only 14 calls in three groups left on the latter date.

**It failed the forecast.** We fitted on one date and scored the other.
The controls use call shape, earlier sound, saturation risk and the history
of each role. Four adds recent activity of the opposite role, surprise of
this rhythm, relative last interval and relative last level. Five adds
brightness. A lower log loss rewards assigning higher probabilities to
what happened, with a large penalty for a confident mistake.

| Test date and target | Cases | Training frequency or median | Controls | Four | Five |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 20 switch | 191 | 0.700 | 1.340 | 1.311 | 1.363 |
| May 23 switch | 100 | 0.695 | 0.612 | 0.807 | 0.811 |
| May 20 delay error in seconds | 97 | 1.052 | 2.828 | 2.635 | 2.116 |
| May 23 delay error in seconds | 45 | 1.101 | 1.216 | 1.197 | 1.199 |
| May 20 rhythm | 97 | 4.335 | 5.585 | 5.629 | 5.626 |
| May 23 rhythm | 45 | 2.209 | 3.969 | 4.200 | 4.458 |

Five picked the correct role transition 106/191 and 72/100 times. In
sw140b_Coda_13 a wearer cue was followed by a switch given only 0.04%
probability. In sw143a_Coda_8 the model gave a switch 99.2% and the
wearer role repeated. Among switches only, it picked the next rhythm
21/97 and 7/45 times. Some rhythm bins were absent from training, so the
probability floor matters. Delay predictions were unconstrained and can
fall outside the possible window. These fits can badly overstate certainty.

## How stable was the failure?

* Adding brightness to four worsened loss in both initiating roles on both
  dates. Excluding cues near saturation and refitting gave 0.952 to 0.998
  on May 20 and 1.324 to 1.366 on May 23 (134 and 25 tests).
* Replacing final with first brightness gave 1.633 and 0.805. Rotating
  brightness gave 1.381 and 0.820. The latter can use later cues and is
  solely a sham comparison. Controls plus brightness alone gave 1.391
  and 0.611. None supports a reliable advantage specific to the ending.
* After scoring we removed the largest file per date from both folds.
  Loss changed from 1.660 to 1.703 and 0.801 to 0.798. The smaller
  difference can reverse. Stronger shrinkage (C 0.1 and 0.01) reduced
  overconfidence. At 0.01 the five features beat controls on both dates,
  but adding brightness changed loss by only −0.00002 and +0.00081.
  [All diagnostics](../../experiments/final-brightness/diagnostics.txt).
* A [separately planned check](../../experiments/final-brightness/MARCH.md)
  trained on both May dates and scored one previously studied March 2015
  encounter. On each channel five got 70/100 right against 69 and 68
  for four. Loss rose from 0.6885 to 0.6918 and 0.6890 to 0.6914.
  Among 45 switches, delay error was 1.118 and 1.119 seconds against
  0.955 for the median. Rhythm hits were 24 and 25 against 9 for the
  most common training class, yet log loss was worse than that baseline.
  [Both channels](../../experiments/final-brightness/march.txt) heard the same calls.

## Was the next rhythm already predictable?

After scoring, we tested the apparent March gain over the most common
class against a closer comparison. Given a switch, repeat the last
completed rhythm of the role about to call. Use the May mode for the
three missing histories. [This rule](../../experiments/final-brightness/history.txt)
got **29/45** right against **24 and 25** for five. With both histories
observed it got 28/42 against 22 and 23. Omitting the largest bout gave
23/34 against 18 and 19.

When the next role was the wearer, five got **0 and 1 of 10** right.
For the pooled other role it got **24 of 35** on each channel, against
28 for the last rhythm. That role can include several animals. This
comparison cannot establish an individual copying a partner or repeating
its own call.

These are date contrasts on reused recordings, too few for a population
interval. [S04](../../SOURCES.md#s04-may-recordings) and
[S07](../../SOURCES.md#s07-wham-clips) with [S19A](../../SOURCES.md#s19a-retagged-deployment)
share the Dominica field project. The [caller audit](../current/caller-audio.md)
shows how closely Focal labels track loudness. Zero pools other animals.
Direction, recording gain, clipping and ongoing exchanges remain alternatives.
No claim about a named listener, intent, silence or absence of an effect.
The [earlier accent test](click-accent.md) concerned gaps inside a call.
A new listener test needs separate tracks for identified partners, calibrated
audio and independent behavior across new encounters.
