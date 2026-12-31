# T-1520 · Does a change in click rhythm predict a burst of movement?

**The forecast failed.** We expected a change in the rhythm of another
voice to predict a short burst of movement by the whale wearing the
recorder. Across seven recording dates, adding the
rhythm change to movement and calling history raised mean squared error
from **1.518482 to 1.520777**. All six training groups estimated a
change in the opposite direction. The data leave small effects open.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the error rises by 0.07% instead of 0.15%, and with the joined codas cut
apart too it falls by 0.58%. The plan asked for 2%, and all training
groups still estimate a change in the opposite direction.

@DenisSamilton with OpenAI Codex · 2026-12-22 · [#1520](https://github.com/DenisSergeevitch/whales2human/pull/1520)
· [T01](../current/dive-intention.md) · [Frozen plan](../../experiments/rhythm-bursts/plan.md)
· [Decisions](../../experiments/rhythm-bursts/decisions.md)
· [Replay](../../experiments/README.md#rhythm-and-movement-bursts)

## Same amount, different timing

Imagine the same amount of movement packed into two seconds or spread
evenly across ten. [#18](acceleration.md) and [#874](rhythm-disruption.md)
studied overall activity. Here we sum the lengths of consecutive changes
in the tag's three-axis acceleration within each second. If each second
accounts for a fraction of the total, the inverse sum of squared fractions
gives **effective seconds**. Two equal bursts each confined to a different
second score 2. Ten equal shares score 10. This measures concentration,
without telling us which seconds were active or which movement occurred.

At click five compare the four gaps with those of the latest qualifying
outside opening in the same excerpt whose fifth click preceded this
start by at most 10 seconds. Code each step between gaps as shorter, stable within
10 ms, or longer. Count how many of the three codes changed. Predict
effective seconds from 1 to 11 s after click five. Shared activity could
affect both rhythms and movement. Both forecasts use earlier spread and
amount of movement, acceleration variability up to issue, depth, pitch,
recent calling, prior pattern, both opening lengths in seconds, delay
and local role change. Only the second adds the count of changed codes.

## What happened on each date?

**Exploratory.** Reuse one recorder per [development date](../../experiments/README.md#which-recordings-count).
Keep all views of each date together and hold out 078a and 085a together
because the wearer repeats. Fit the two ridge regressions on the other
groups. Give each date equal weight in the final mean squared errors
(effective seconds squared). Times are the range of forecast times in
file seconds rounded down, with gaps between excerpts.

| Date | Tag | Excerpts | Times | Changed / scored | Helped | History | + Change |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 1 | 10023–10104 | 11/15 | 5 | .445378 | .471024 |
| 2014-04-24 | 114b | 3 | 3547–4357 | 12/18 | 8 | 1.402578 | 1.410955 |
| 2014-04-29 | 119a | 2 | 2896–3662 | 25/34 | 21 | 1.558914 | 1.530717 |
| 2015-03-02 | 061b | 12 | 4428–25078 | 329/448 | 237 | 2.006189 | 2.005568 |
| 2015-03-19 | 078a | 7 | 414–8847 | 64/75 | 32 | 1.793539 | 1.812020 |
| 2015-03-26 | 085a | 19 | 72–21898 | 109/159 | 80 | 1.630847 | 1.622715 |
| 2015-03-31 | 090a | 17 | 616–33734 | 87/129 | 64 | 1.791927 | 1.792438 |
| **All** | | **61** | | **637/878** | **447** | **1.518482** | **1.520777** |

All dates met the comparison minimum. The extra cue helped 447 times
and hurt 431. The size of each miss matters. On [S01](../../SOURCES.md#s01-dominica-dialogues)
line 2119 (header = 1), all three codes changed from 2118. The tag
scored 4.51. The extra cue moved the prediction from 8.41 to 8.52,
further away. On line 2188 no code changed from 2187. The forecast
improved from 8.19 to 8.08 against 4.43. The separate fits can change
predictions even at zero changes. Both fits exceeded 10 on lines 1079
and 1081 (maximum 10.07). We retained those unbounded predictions.

Repeating the preceding spread scored 2.570899. Adding the cue to history
saved **−0.15%** against a required +2%. The fitted slopes ranged from
+0.003 to +0.092 effective seconds per changed code. None was negative.
The gain of −0.002295 had a delete-group jackknife standard error of
0.006317. Refitting without each group gave −0.006971 to +0.001576.
Only dropping 106a made the gain positive. Without the largest date,
2 March, the gain was −0.005911. Six groups with shared training data
give limited precision.

## Could the earlier situation explain the prediction?

- Rotate patterns within excerpt, previous pattern and role-switch status.
  Of 310 groups, those with varying counts covered 643 forecasts.
  The mean gain over 999 refits was −0.004242. The add-one upper tail
  was .348, missing the planned .05.
- Move the movement windows earlier, ending the target a second before
  the first click. Keep the actual calling context for this retrospective
  control. Error rose 1.701543 → 1.703660 (0.12%). The forward forecast
  did no better. Movement may have begun before the first arrival.
- Refit with issues at least 11 s apart (319 forecasts, −0.52% saving)
  or only pairs with the same local role (664, −0.34%). Moving the sensor
  clock by −0.5 or +0.5 s kept all 878, switched the winner on 92 or 97
  rows and gave −0.06% or −0.10% saving. These shifts probe sensitivity.
  The actual clock error, drift and sensor filtering delay are unknown.
- As a positive control, subtract half an effective second per changed
  code from the target, flooring it at one. The refitted model saved
  8.31%. This checks one artificial change. It cannot estimate power
  for a particular biological response.

## Who was calling?

Sharma, Gero and colleagues' [S01](../../SOURCES.md#s01-dominica-dialogues)
assignments used acoustic features and field observations. We require
agreement on both openings with Assayag and colleagues' [S19A](../../SOURCES.md#s19a-retagged-deployment)
nonfocal labels. Both tables cover the same sounds. We condition on
these retrospective assignments. [Local numbers can be ambiguous](role-one.md)
and the previous outside voice could be a different whale.

Of 13,973 marked clicks in 2,491 rows across 103 excerpts, 966 rows had
the wearer label and 268 other rows had fewer than five clicks. Of
1,257 outside openings we excluded 8 with a gap below 15 ms, 140 with a
competing mark within 5 ms, 2 possible copies and 171 without a qualifying
predecessor. Of 936 pairs, 38 failed the label check. Deleting later S01
marks left both openings unchanged for all 898 remaining pairs.
The disputed wearer lines 2100 and 2152 stayed as potential conflicts.
Neither entered a scored start count. Their possible copies on 090b
were outside the forecast sample.

Twenty on 106a already lay beyond the release cutoff (8/8/4/0 at
0/1/2/3 changes). All 878 issued forecasts had follow-up (241/408/198/31).
We used Jacobs and colleagues' [S06](../../SOURCES.md#s06-depth-and-posture)
10 Hz records, [S18](../../SOURCES.md#s18-tag-fields) field conventions
and the [W02](../../experiments/dive.py) 30 s release buffers where
available. There is no such flag on 090a. All windows ended before the
last depth exceeding 5 m. Deployment records and continued diving support
attachment but cannot rule out tag slips, waves or other artifacts.

## A different result in five excerpts

In a secondary audit we looked for each call on a second tag that
credited its own wearer. We required unique full-call matches within
2 ms per gap and 100 ms of [earlier clock offsets](../../experiments/incoming/audit.py),
screening competing marks and conflicting wearer credits. We could
check 238 forecasts on three dates. Of 279 distinct openings including
predecessors, 274 passed the receiver screen and 31 matched. Shifting
by each whole second from ±1 to ±10 gave zero matches. This audit uses
later marks and cannot select cases at prediction time.

| Receiver → alternate | Current linked / scored | Prior linked | Both | History on current links | + Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119a → 119b | 14/34 | 14 | 12 | 1.82802 | 1.79872 |
| 078a → 078c | 3/75 | 2 | 2 | .33954 | .29577 |
| 090a → 090b | 11/129 | 10 | 9 | 1.44777 | 1.35668 |

The unchanged predictions improved on 17/28 current links. Error fell
from 1.205110 to 1.150392. **Post hoc**, dropping any one date from
evaluation left gains of +0.0365 to +0.0674. Requiring both links gave
15/23 wins and 1.322498 → 1.259007. Gains before onset were smaller
(+0.003690 on 28, +0.017043 on 23) but were also positive.

Keeping fits fixed, 33 of 1,008 ways of rotating the change counts within
the five excerpts tied or beat the actual gain. The average rotation
retained +0.030399 of the observed +0.054718. This exploratory comparison
moves 27 forecasts at most. Only 11 survive spacing, including just one
on 078a. The three 078a forecasts on lines 1347–1349 span under five
seconds and share much of their target. Repeated calls and retrospective
selection limit the timing comparison. The [two-tag ambiguity](../current/pair-range.md)
remains. Echoes, clipping, masking and direct travel paths are unresolved.
A mark on a recorder cannot establish hearing.

The linked gain came from a model that learned **more evenly distributed**
movement with more changes. It cannot rescue the predicted burst. Check
that opposite direction on new, independently localized pairs with
verified tag attachment, synchronized direct arrivals and both animals'
movement histories. Freeze the link rule using only evidence available
by click five and measure movement before and after the call.

Codex rebuilt the forecasts from the external files. A separate Codex
implementation used integer click times, direct vector distances and
least squares with penalty rows. It matched all pair selections and
predictions within 2 × 10⁻¹⁴ and reproduced the link counts and 33/1,008.
This checks the calculations on the same recordings.
