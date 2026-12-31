# T-426 · Did pitch and its magnetic projection miss the same cycle?

**Only five of 14 late pitch crossings also lacked a magnetic
crossing.** Seven had one on time. Two could not be checked.
On a separate half-second decision clock the forecast of a delay
in both signals lost to matched controls in both date groups.
The only later joint delay crossed the magnetic threshold just
three samples beyond the last allowed sample.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired it is five
of 15. The new one follows line 156 and could not be checked, like
two others.

[PR #427](https://github.com/DenisSergeevitch/whales2human/pull/427) ·
@vezmenov with OpenAI Codex for design, implementation, replay
and verification. [Plan and decisions](../../experiments/second-sensor-plan.md)
· [Reproduce](../../experiments/README.md#second-sensor).
An exploratory measurement check on the recordings in
[@Takexito's #426](https://github.com/DenisSergeevitch/whales2human/pull/426)
at a7d1fca. All dates already examined. We saw the pitch results
before choosing this test. [#132](pitch-delay.md) tested a pitch
forecast at coda onset. Here we compare two crossing rules on the same tag
and estimate matched risks after a marked ending.

## What a sensor can tell us

A coda from A is a series annotated as coming from someone other
than B, the whale carrying the tag. Use the Dominica Sperm Whale
Project observations in Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment), with pressure,
pitch and M on the same tag clock from Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture). Follow Johnson's
[DTAG convention](../../SOURCES.md#s427j-tag-coordinates) for the
magnetic vector in tag coordinates. A rhythm in tag pitch can stop
crossing zero during acceleration or a change in posture. A projection
can cross zero even when its amplitude has fallen nearly to zero.
Disagreement can therefore reflect a poor fit, low amplitude or
threshold timing. Neither crossing rule directly measures a stroke.
See the [instrument and kinematics references](../../SOURCES.md#s427j-tag-coordinates)
for the distinction between orientation and acceleration.

Use the same forward-only 0.10–0.35 Hz filter on pitch and each
magnetic component. Fit filtered pitch from the three components
over the first 20 s of the preceding 30. Freeze this linear
projection. Keep it only if RMS error in the last ten seconds
through issue is at most 60% of filtered pitch RMS in **those same
ten seconds**. Both windows end at the last sample at or before issue. Neither sensor is
an independent observation of a fluke. They share a mounting,
posture, processing and sea conditions. The projection deliberately
uses prior pitch. A heading change alone can invalidate it later.

## A check on the earlier result

At the marked end, match #426's 14/91 delays and 825/12,890 controls
on the seven development dates. The magnetic check passes for 52
of those 91 cues. Among the 14 late pitch crossings, both signals
are late at S19A lines 266, 286, 550, 701 and 1129, all on 061b.
Lines 227, 695, 708, 741, 762, 2084 and 3653 have an on-time
magnetic crossing. Lines 1231 and 2260 fail calibration.

The six original later dates have three pitch delays in 31 cues.
Only 115b line 3450 also has a measured magnetic delay. Both other
delays there fail calibration. Adding the missing sw103a file
(12 April 2016, [source and recount](https://github.com/DenisSergeevitch/whales2human/pull/426#issuecomment-7898113645))
gives 16 more cues with one delay (line 3165, also late on M)
and 79/1,091 grid delays. The added day is a separate spent check.

## Forecast from half a second after the last click

At issue B must still be at least 20 m deep, with at least four
upward pitch crossings in 30 s, median period 3–10 s, coefficient
of variation ≤.25, RMS ≥1° and last crossing at most 1.5 periods
ago. B cannot have been calling during A's series or up to issue.
Advance the last crossing by whole median periods to the first
prediction strictly after issue. Allow half a period extra.
**Joint delay** means neither trace crosses upward by then.

Use the same state and sensor checks at 10 s grid points without
an ongoing annotation or one ending within 10 s. Take five nearest
controls at least a minute away on the same tag and in the same
vertical direction. Match on pace, amplitude, phase, regularity,
recent posture, depth, speed, time and calibration error. See the
[fixed scales](../../experiments/second-sensor-plan.md). Timing,
annotations and use of the same tag control some shared conditions.
Controls can be later and reused. These are matched comparisons
of a fixed rule, not prospective estimates of absolute risk.

Given h joint delays among six moments, assign the observed
configuration twice the weight if the cue is a delay. Compared
with uniform allocation, the log gain is log(2) for a cued hit
or zero otherwise, **minus log(1 + h/6)**. A set of six identical
outcomes contributes zero. Average within date then equally over
dates with sets. Positive favors the cue.

| Date | Cued hits | Control hits | Informative sets | Gain in nats |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/3 | 0/15 | 0 | 0 |
| 2014-04-24 | 0/9 | 5/45 | 4 | −.08335 |
| 2014-04-29 | 0/3 | 1/15 | 1 | −.05138 |
| 2015-03-02 | 7/29 | 28/145 | 24 | −.00983 |
| 2015-03-26 | 0/2 | 0/10 | 0 | 0 |
| 2015-03-31 | 0/8 | 3/40 | 2 | −.05523 |
| Earlier | 7/54 | 37/270 | 31 | **−.03330** |
| 2015-04-01 | 0/2 | 1/10 | 1 | −.07708 |
| 2015-04-07 | 0/1 | 0/5 | 0 | 0 |
| 2015-04-10 | 0/4 | 0/20 | 0 | 0 |
| 2016-04-12 | 0/13 | 4/65 | 4 | −.04743 |
| 2016-04-24 | 1/2 | 0/10 | 1 | +.26950 |
| 2016-05-12 | 0/1 | 1/5 | 1 | −.15415 |
| Later | 1/23 | 6/115 | 7 | **−.00153** |

Both panels clear the floor of 20 sets, five informative and
three dates. Both fail the score rule. Removing one date gives
−.03996 to −.02329 earlier and −.05573 to +.02900 later.
Removing April 12 alone gives +.00765 later. Joint labels rotated
in time order within each tag give a later tail of .314 with
999 draws and the observed statistic included. Shifts break
alignment with dive state too.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the later range is
−.0845 to +.0002, and without April 12 it is −.0211, a loss. The numbers
are the same with the joined codas cut apart too. Fails as before.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides),
on the published rows, the later gain in this table is +.00450, not
−.00153. The earlier one stays below zero, −.01869, so the forecast still
fails its rule. Two later gains in the list below turn too: pitch alone
gives −.00064, not +.02963, and no new marked click during the wait gives
+.00210, not −.00219.

## Denominators and counterexamples

Twelve earlier and nine later tags. Omit sw114a (no cue) and
sw133b (157 missing wearer labels). Keep the original in-place
gap rule of #426, including the incomplete vectors discussed in
[#388](https://github.com/DenisSergeevitch/whales2human/pull/388).
The cross-tag check flags 457 rows including both views. A duplicate
in the following 15 s can veto a trial, a retrospective screen.
Follow [W02](../../experiments/dive.py) release flags where available.
March 19 has no eligible cue and May 13 has one failing calibration.

| Stage | Earlier | Later |
| --- | ---: | ---: |
| Non-wearer candidates | 1,876 | 477 |
| Unknown cue end, recent unknown or sensor gap | 19 | 7 |
| Shallow | 992 | 105 |
| Few, irregular, weak or interrupted | 552 | 191 |
| Wearer calling | 39 | 34 |
| Duplicate history or target | 58 | 35 |
| Release guard | 2 | 0 |
| Spacing below ten seconds | 118 | 55 |
| Eligible on pitch | 96 | 50 |
| Fail magnetic calibration | 42 | 27 |
| Matched | 54 | 23 |
| Grid candidates → eligible → calibrated | 45,089 → 12,876 → 7,051 | 27,218 → 8,213 → 4,704 |
| Distinct controls used | 149 | 80 |

- **Pitch alone** on the same sets gives 13/54 vs 39/270 and
  2/23 vs 10/115. Gains +.01075 and +.02963, only two of six
  dates positive in each. On line 741, 061b, magnetic error
  was only .136 of prior pitch RMS. Its projection crossed at
  16,154.4 s, before the 16,159.5 s last allowed sample.
  Pitch crossed at 16,162.9 s. The two signals disagree by 8.5 s.
- **No new marked click during the wait** leaves 47 and 21 sets,
  gains −.02643 and −.00219. Earlier controls only leave 51
  and 17 sets, −.01256 and −.04150. The 500 ms wait does not
  guarantee a recognizable end. Line 695 changes from disagreement
  to joint delay because a magnetic crossing occurs during the wait.
- **Post-score deadline check.** Moving only the magnetic deadline
  earlier by .10 period gives −.01885 and −.00153. Moving it later
  gives −.02677 and −.03360. On 115b line 3450 the last allowed
  sample was 544. The projected crossing at 547 now counts as on
  time. Dropping every later set reusing any control leaves 24 earlier
  and 12 later sets at the original deadline, −.01580 and +.05130.
  With the extra .10 period the latter turns negative again.

The separate [recount](../../experiments/second_sensor_check.py)
reconstructed the clocks, pitch crossings and magnetic projections at
all 284 retained cue moments on the two clocks and the 385 matched
control slots, using the logged locators. It also reproduces both
scores. It does not independently select the matches.

## After review

[@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/427#pullrequestreview-6434217861)
reproduced the forecasts and raised control reuse and sensitivity.
I counted [the logged sets again](../../experiments/second_balance.py).
The counts below refer to the half-second clock. A slot is one use of
a control. Each distinct control is a tag and a grid second.

| Check | Earlier | Later |
| --- | ---: | ---: |
| Distinct late controls / late slots | 12/37 | 3/6 |
| Median cue depth minus control over slots | −73.50 m | −31.41 m |
| Slots more than 30 minutes from cue | 152/270 | 70/115 |
| Slots with a marked start during follow-up | 17/270 | 1/115 |
| Sets left after dropping those with any such start | 41 | 22 |
| Gain on remaining sets | −.02240 | −.00219 |

The fit to depth and time is loose even within tag and direction.
The table takes one difference per slot using pressure-derived depth
at issue. Medians of the five differences first, then across sets,
give −66.36 m and −22.02 m. These estimands give different values
from the review's earlier depth summary.

On 061b alone, 29 of 54 earlier sets supply all seven cued hits.
Six late controls there account for 28 slots. The 16,150 s control
appears seven times and line 741 begins during its outcome window.
Excluding 061b leaves 0/25 against 9/125. Four of six later late
slots use 103a at 11,890 s. Removing sets with new starts is a
retrospective diagnostic, as the starts occur after issue.

**How often could a real doubling miss the score rule?** Fix each
set's observed total h. Under the forecast the cued moment is late
with probability 2h/(6+h). Enumerate independent assignments with
those probabilities, keeping date sizes and weights. Positive gain
has probability .699 earlier and .560 later. Even under this idealized
model both are positive only .391 of the time, before any other
success conditions. This calculation ignores repeated controls,
serial dependence and uncertainty in totals. It is not a power
estimate for a new population.

**The fixed forecast failed its planned rule. A doubling is unsupported
and remains plausible.** I initially used stronger language than this
design warrants. The data do not settle whether strokes paused.
Validate fluke motion separately and localize calls on new dives.
