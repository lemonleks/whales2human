# T-429 · Which whale turned less?

@vezmenov · [#454](https://github.com/DenisSergeevitch/whales2human/pull/454) ·
[Plan and correction](../../experiments/turn-window-plan.md) ·
[Replay](../../experiments/README.md#paired-turns)

**Retire the 10% reduction for the receiving wearer on paired
calls.** The forecast already underestimated B's turns on the
two smallest dates (12 calls). Reducing it made the error worse.
With the original timestamps the reduction helped slightly on the
other two dates (89 calls). The April 1 gain depends on how call
times are aligned to movement. Giving each date equal weight, the rule failed
even after dropping any one date. This is a result about forecast
bias. It cannot determine whether B heard or responded to A.

**Tried on planted answers, 25 December 2026:** this test [was given whales that answer. How often it notices them, and what its number still says, is in the tables](../current/which-no.md) ([#2818](https://github.com/DenisSergeevitch/whales2human/pull/2818)). The result below is unchanged.

## The question the second tag can answer

[@weals-theater's #453](https://github.com/DenisSergeevitch/whales2human/pull/453)
tested a shorter turn forecast after marked arrivals, excluding
series matched on another tag. Take the other side of that split.
When two tags record one series, does reducing the forecast for
**B alone** save more error than doing so for **A alone**?
This comparison holds the event fixed. Differences in posture,
activity, tag placement and forecast accuracy can still favor
one role. As in [@lazarevtill's #429](https://github.com/DenisSergeevitch/whales2human/pull/429),
a turn may already be underway.

Use the Dominica Sperm Whale Project recordings retagged by
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
10 Hz depth and attitude. Link the same series with
[@Takexito's four clock offsets](vowel-move.md) and
[the role screens in #436](https://github.com/DenisSergeevitch/whales2human/pull/436).
A's tag credits its wearer, B's a nonwearer. Require 3–41 clicks,
equal counts, positive gaps agreeing within 2 ms and both ends
within .5 s of the offset. Count competing matches for uniqueness
**only inside** this start and end window. Separately exclude a
wearer mark with a matching wearer pattern on the other tag
**at any time**, even outside the window.
The 158 retained links are the panel *before* spacing in #436,
which measured an eight-second endpoint after the coda ended.
These dates have been studied. Only this paired path score on
1 April was kept apart until the earlier calculations were checked.

| Date | Tags | Links | Recent | Scored | A to B, then reverse | Wins / losses |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| 2014-04-29 | 119a/b | 24 | 13 | 11 | SALLY to TBB 7, 4 | 2 / 9 |
| 2015-03-19 | 078a/c | 8 | 7 | 1 | FORK to TWEAK 1, 0 | 0 / 1 |
| 2015-03-31 | 090a/b | 78 | 30 | 48 | PINCHY to FORK 34, 14 | 28 / 20 |
| 2015-04-01 | 091a/b | 48 | 7 | 41 | TBB to SAM 22, 19 | 19 / 22 |

Exclude another nonwearer start on B's tag in the preceding
four seconds. No further losses to ties, missing history or
follow-up. All 101 links also pass .1 s at both ends. Six
wearers, four dyads and repeated calls. Linkage uses the full
series in hindsight. The first marked arrival on each clock
is an analysis origin. Path delays, echoes, earlier unmarked
clicks, interpolation and sensor smoothing limit any live claim.

## What was predicted

Measure degrees per second along the angular path from +2 to
+4 s, summing half-second rotations in ZYX(head, −pitch, roll).
On each tag take the median outcome from its five most similar
earlier instants 12, 18, …, 120 s back. Match on prior depth,
depth change, net and total turning in two preceding two-second
windows and recent starts by both roles. Match separately at
the call and six seconds either side. See the plan for scales,
tie rules, coverage and release limits.

G is the reduction in squared error of log(1 + rate) when
predicting 90% of that median. Compare B's G minus A's G (Δ).
Positive Δ is a win. There were 49 wins, 52 losses and no ties.
Rates are means of prior / observed / predicted uncut rates.
Center each gain by subtracting its average at −6 and +6 s.

| Date | A rates | B rates | G for A | G for B | Δ | Centered Δ |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Apr 29 | 9.66 / 6.02 / 8.26 | 13.66 / 18.29 / 5.70 | .041631 | −.116719 | −.158350 | −.058670 |
| Mar 19 | 5.76 / 4.66 / 8.45 | 10.07 / 26.98 / 13.46 | .087200 | −.138546 | −.225746 | −.230469 |
| Mar 31 | 8.90 / 7.85 / 7.69 | 7.38 / 7.41 / 6.80 | −.007602 | .001234 | .008837 | .007893 |
| Apr 1 | 6.97 / 6.32 / 6.32 | 7.49 / 6.47 / 6.84 | .003126 | .010077 | .006951 | .029585 |
| Equal dates | 7.82 / 6.22 / 7.68 | 9.65 / 14.79 / 8.20 | .031089 | −.060988 | −.092077 | −.062915 |

B's loss rose from .541165 to .602153. A's dropped from .257296
to .226207. Earlier dates gave B −.084677 and Δ −.125086.
The last date passed both sign tests with the original coda
timestamps. The four-date averages fail both. Centered B gain was +.032262
on April 1 and −.019678 overall. Δ was −.007463 at −6 s and
−.050861 at +6 s. The later control may include a response.

Omitting one date gives B −.084677 to −.035136 and Δ −.125715
to −.047521. Flipping the signs of whole date contrasts gives
an upper tail of 13/16, a reference under exchangeable roles.
The roles need not be exchangeable. The two dates with 89 of
101 comparisons both show small improvements. Weighting all
calls equally gives B −.009406 and Δ −.012460, with **positive**
centered Δ +.007089. A one-call date gets the same primary
weight as a 48-call date.

## April clock sensitivity

We kept **all 41 April 1 pairs at their original coda times**.
[@lazarevtill's correction in #429](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7917633514)
reports that the motion record of tag 091a skips time near 6,432 s.
The coda times appear to share the skip. The proposed 11.23 s
correction applies to the separate search-click file when locating
movement after that step. This test uses the coda table. All scored
091a onsets lie between 7,865.26 and 15,197.25 s. The only scored
078c call, at 792.79 s, precedes the reported step at 16,346 s.

Following [@weals-theater's review](https://github.com/DenisSergeevitch/whales2human/pull/454#issuecomment-7910624309)
and the [updated #488 comparison](https://github.com/weals-theater/whales2human/blob/bd7c290e803367b60feb713afdae4be7942154cc/theories/current/coda-clock.md#do-both-april-turn-gains-survive-the-clock-choice),
I reproduced the two earlier 11.27 s shifts as **post hoc stress
tests**. Hold the acoustic links fixed. Move every start on the
specified physical tag before rounding down to a tenth of a second.
Rebuild the recent-start indicators and select all five earlier
matches again. A and B can switch tags between calls.

| Added seconds on 091a, 091b | April B gain | April Δ | B cut loss | B prior loss | Four-date B gain | Four-date Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0, 0 (primary) | +.010077 | +.006951 | .169247 | .173664 | −.060988 | −.092077 |
| 0, −11.27 | −.043520 | −.024450 | .273281 | .122717 | −.074388 | −.099927 |
| +11.27, 0 | +.006285 | +.004808 | .164649 | .135116 | −.061937 | −.092613 |

The two loss columns are for April. Prior repeats B's preceding
two seconds. On lines 2675/2745, moving 091b earlier changes B's
observed rate from 4.69 to 15.56°/s and the uncut forecast from
9.88 to 4.78°/s. B was already turning at 14.02°/s in that shifted
window. Both April gains reverse under this shift. Neither alternative
rescues the four-date prediction. Forecast accuracy alone cannot
establish synchronization. The quaternion check and a separate
matrix calculation agreed on all three April summaries.

## What the gain measures

Following [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/454#pullrequestreview-6434738329),
write r for the observed log rate minus its forecast and d
for the positive change in log forecast from cutting it.
Then G = r² − (r + d)² = −2dr − d². A win for the cut
means the observed log rate lies below the midpoint of the
two forecasts. Across the 202 role cases G correlates −.994
with r. Δ can reflect different forecast biases by role.

- The two smallest dates contribute −.096024 to Δ of −.092077.
  Omitting **both** gives B +.005656 and Δ +.007894. The first
  three results meant April 1 would need B above +.254031
  and Δ above +.375259 to turn both averages positive.
  A modest improvement could pass the April test alone.
  The threshold was severe, though B alone could in principle
  have reached +.359246 with zero observed turning.
- Mean B residual at −6 s was +.149 across dates. On April 29
  B residuals were +.493, +.678 and +.469 at −6, 0 and +6 s.
  Correlations between prior log rate and current residual were
  .540 for B and .070 for A. Across 55 calls where B was already
  turning faster than forecast, Δ was −.042708. For the other
  46 it was +.023707.
- As a sensitivity check, shift both log forecasts for each
  role by that role's mean error at the two neighboring origins
  on the other three dates, weighting dates equally. This gives
  Δ −.064770 across dates but +.017015 across calls. It uses
  other dates in hindsight.
- Group successive calls on the left tag's clock until a gap
  exceeds 30 s. Ten of 21 bout means were positive, average
  −.040196. Resampling 21 bouts with replacement 20,000 times
  gives a central 95% range −.094744 to +.005180. These bouts
  still share whales and dates. All four checks are post hoc.

## Attempts to reverse the conclusion

| Check | Calls | G for B | Δ |
| --- | ---: | ---: | ---: |
| Positive pitch, refit matches | 101 | −.098883 | −.084693 |
| One endpoint rotation | 101 | −.068214 | −.132864 |
| 0.1 s steps | 101 | −.052647 | −.059894 |
| 1 s steps | 101 | −.063826 | −.095120 |
| Body axis alone | 101 | −.036398 | −.035306 |
| Space by ≥12 s on both tags | 45 | −.058818 | −.080553 |
| B starts within (0, 4] s | 26 | −.077825 | −.142840 |
| Equal directions on three two-way dates | 100 | −.021538 | −.032920 |
| Repeat preceding two seconds | 101 | −.052911 | −.079015 |

The last two checks were added after seeing the initial earlier
output. Repeating B's own rate beats the matched median outright
(.368775 vs .541165 uncut). The B-start subgroup uses a future
annotation and has 4, 0, 2 and 20 cases. It cannot identify replies.
On CSV lines 3510 and 3605, B was already turning at 62.43°/s,
reached 94.39 and had a prediction of only 4.81. Removing this
largest uncut B error leaves B −.051627 and Δ −.079272.

**Scoring correction.** The first [earlier summary](https://github.com/vezmenov/whales2human/blob/080698075625420779517f792957343f347dc674/experiments/turn-window-plan.md)
confused the three origins with the three fields per origin.
Its B −.022084 and Δ −.000805 are invalid. Before opening April
I [corrected the indexing](https://github.com/vezmenov/whales2human/commit/636376b35c6bce81ec382db311b3d8403fc0c0ca).
The original 60 case rows stayed identical. A separate calculation
using decimal clocks and explicit quaternions rejects the old
losses. It now agrees on 101 pairs, 606 sets of five anchors per
pitch convention, rates and date scores including centered gains.

A decisive follow-up would use independently localized arrivals
and synchronized posture on new dyads, compare against recent
turn rate and match steady versus already turning recipients
before looking at the response.
