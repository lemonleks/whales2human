# T-300 · A better score in May hid two worse choices

**A buzz mark helped raise low probabilities on one calf's record,
but made it harder to pick which slowdown would end in a turn.**
The other two records lost accuracy. None of the three dates can
tell us what a verified buzz arriving from a known companion predicts.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · 20 December 2026 UTC
· [Plan and decisions](../../experiments/buzz-braking-plan.md)
· [Replay](../../experiments/README.md#slowing-as-the-forecast-time)
· [Search and credit](../../SOURCES.md#s300b-slowing-and-buzz-timing)

## Let the whale set the time

The [previous clock test](buzz-origins.md) could assign two adult
buzzes to the same calf turn. This time we made the forecast as
soon as the whale slowed. We detected that moment from depth alone,
before looking up sounds. We scored every eligible forecast, even
when no matched comparison was possible.

During steady vertical travel the final 15 seconds account for
about a quarter of a minute's movement. We triggered when that
fraction crossed below a quarter. This is a relative slowdown.
A whale can still be moving fast. We kept the earlier
[depth and travel rules](../../experiments/buzz-turn-plan.md)
and [pre-cue motion check](../../experiments/buzz-slowing-plan.md).
A reversal requires coming back ≥10 m from the furthest point
along the old direction during the next 60 s and travelling ≥3 m
the other way during its final 15 s. We used all pressure samples.

Use the ten closest same-direction histories from the **other two
dates**, fewer if necessary. Match on depth, the last two minute
changes, the last 15 s change and two slowing fractions. Add one
turn and one non-turn to smooth the frequency. Compare this
probability to multiplying its odds by 1.5 after a mark on one
companion 120–180 s earlier. The window includes the earlier boundary only. Two marked companions mean
abstention. A blank is an unmarked interval, never proof of silence.
This is exploratory. Each test date was excluded from its own
reference histories, but we had seen the recordings before.

## All 97 scored forecasts

The Gulf provided 374 crossings, April 95 and May 65. Travel, depth,
pre-cue motion and 60 s spacing left 73, 22 and 6 alarms. We abstained
on four Gulf alarms with two marked companions. All had reference
histories. Scores are mean squared errors, lower is better.

| Record | Turns with mark | Turns with blank | Motion | Add mark | Raise odds everywhere |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Gulf, candidate creaks](../../SOURCES.md#s300l-gulf-depth-series) | 1/17 | 1/52 | .054057 | .058966 | .076988 |
| [April, adult buzz on calf A's tag](../../SOURCES.md#s300r-receiver-search) | 0/1 | 0/21 | .016414 | .016753 | .031120 |
| [May, adult tag, calf J's movement](../../SOURCES.md#s300r-receiver-search) | 2/4 | 1/2 | .375000 | .343242 | .333505 |
| Equal weight per date | | | .148490 | .139654 | .147204 |

The gain of **.008837** missed the planned .01. Omit May and the
gain changes to **−.002624**. Omitting the Gulf or April gives
+.015709 or +.013424. With 22 marked alarms and three marked turns
on two recipients and two dates the planned support minimum was met.
The positive average missed the other requirements. The proxy test
is **inconclusive**. No arrival effect is estimated.

## What the probability score missed

All six May alarms were descents. With only a few turns on the other
dates, the movement forecast underpredicted how often this calf
would reverse. Half the marked alarms and half the blanks turned.

| Calf file s | Mark on adult tag, approx. s | Motion | With mark | Turn |
| ---: | ---: | ---: | ---: | --- |
| 2728 | 2597 | 1/6 | 3/13 | Yes |
| 4880 | — | 1/12 | 1/12 | No |
| 4987 | — | 1/12 | 1/12 | Yes |
| 11851 | 11694 | 1/12 | 3/25 | No |
| 11935 | 11807 | 1/6 | 3/13 | Yes |
| 16173 | 16024 | 1/12 | 3/25 | No |

Compare each of three turns with each of three non-turns. The two
turns assigned 1/6 each already beat all three non-turns. Both
are marked, so raising the marked odds preserves these six wins.
The remaining turn at 4987 tied all three non-turns. It has no mark.
**Any common multiplier above one** for the marked odds therefore
breaks two ties against that turn. The last tie stays. Counting a
tie as half, the ranking score falls from **7.5/9 to 6.5/9**. This
is exact for these six forecasts. Neither the nine comparisons nor
the six windows are independent replications.

The last column of the first table is a post hoc check. Raising
odds at every alarm beat the buzz rule in May alone. Spreading the
same total *probability* increase uniformly gave .057892, .016796
and .350003 for the three dates. The latter check uses date totals.
Of 15 ways to place four marks in May, three beat the observed
probability score and three tied it, including the actual placement.
All six kept the same number of marks at each motion risk. Removing
either marked hit leaves .311111 → .293548. Removing both gives
.215278 → .219006. The original motivating examples at minutes
83 and 254 are separate. Omitting overlapping windows around them
leaves the four marked cases and .350694 → .303058.

## Does it pick the right slowdown on the same whale?

Keep only comparisons with identical motion probability, same
recipient and direction, one marked window, one blank and one
turn. These may share endpoints. The [scorer](../../experiments/buzz_braking.py)
prints all six comparisons. Five-minute separation changes none.

- The Gulf top recipient turned at local second 42984 (marked)
  against blanks at 53841 and 53913. The bottom recipient turned
  at 48597 (blank) against marks at 51045 and 52098. Two wins
  and two losses give mean conditional loss .25 + (p − .5)²
  for any probability p assigned to the marked side. Only two
  comparisons are possible without reuse, one in each direction.
- Allowing different Gulf recipients changes the count to **10 wins
  and 3 losses**. This apparent advantage still rests on the same
  two turns. It disappears within recipient. The middle whale
  never turned at a scored alarm.
- May gives two losses sharing the blank at 4987. April supplies
  no ranking test. A preference for the marked side cannot improve
  on a tie for any of these same-whale comparisons taken by date.

## Was the turn already underway?

The alarm at 2728 s came **0.48 s after** the calf reached its
[earlier maximum](buzz-origins.md#inspect-the-turn). The deepest
point after the alarm at 2731.20 s was 0.059 m shallower. The
original 2 m guard allows this. The depth difference is tiny and
does not establish the instant of a biological decision. Requiring
a new extreme after the alarm removes this hit. Requiring 2 m
further travel does the same. The other marked May turn advanced
12.09 m before reversing. The unmarked turn advanced 16.22 m.
May then scores .263889 → .253499. Neither other date changes.

In May the last 10 s median pitch still pointed downward at all
six alarms. In the plotted portion, pitch sign agreed with travel
in 64/64 nonoverlapping 30 s blocks with ≥20 m change, against
100/136 in April. Nine April blanks and no April mark had opposite
pitch. Treat April orientation cautiously. No pitch entered forecasts.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
the pitch agrees with the travel in 108 of the 136 April blocks, and five
blanks have the opposite pitch, not nine. No pitch entered the forecasts,
so they stay as they are.

## Which parts survive the timing checks?

- **Break timing.** Joint circular shifts of the marks matched or
  beat the gain in 70/269 Gulf, 240/279 April and 16/232 May shifts.
  No date cleared the 95% rule. The number of marked alarms changes.
  These are diagnostics on three encounters, not population intervals.
- **Separate histories.** With 300 s spacing, 39, 12 and 4 scored
  alarms gave .044872 → .050751, .020833 → .021455 and .184028 →
  .162073. Dropping just the pre-cue guard at 60 s gave 127, 34
  and 13 scored alarms and .072452 → .073999, .023080 → .025168
  and .263355 → .256087. Again only May improved.
- **Move marks, keep motion fixed.** The three marked hits survived
  all integer shifts through ±5 s. Their nearest cue edges were
  9.39 s away in the Gulf and 10.90 and 8.37 s in May. Across
  ±20 s just 9 Gulf and 2 May alarms always retained the same
  single source, none a turn. This is a stress test. Both measured
  coda clock endpoints and the literal May symbols left all six
  labels and scores unchanged. Of the four marked May alarms, only
  the one at 2728 follows an adult mark within a [plotted adult
  search interval](buzz-level.md#may-12--two-wearers-uncertain-reception)
  on the calf tag. The Gulf and May symbols do not
  resolve individual buzz durations.
- **Check the receiver.** Of six April adult buzzes, only the third
  has a qualifying alarm, at 9591 s. Its visible dots at 9411.21–
  9417.93 fit the window but the start clears the edge by only
  .21 s. The calf was already climbing and kept going. Four marks
  qualify without the pre-cue guard, still without a reversal.

**What would settle it?** On new synchronized tags, identify the
same direct-path feeding train on both wearers and audit comparison
audio. Keep uninterrupted pressure, detect slowdowns before opening
the sound labels, calibrate the movement model on separate encounters
and check both the probability error and the ordering of turns within
recipient. Shared prey, dive phase and which tag is worn remain
plausible explanations on these data.
