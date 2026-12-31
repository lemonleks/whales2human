# T-13 · Does a slower opening predict a bigger turn?

**The forecast failed.** When another source took at least half a second to
reach click five, we expected the whale wearing the recorder to change its
orientation more over the next ten seconds. Adding the tempo to recent
movement and call activity raised the mean absolute error from **7.02° to
7.26°** across seven recording dates. Every training fold estimated a
*smaller* turn after a slow opening. Neither direction is established as
a response.

This is an exploratory reanalysis of [Sharma et al., Project CETI and
DSWP (S01)](../../SOURCES.md#s01-dominica-dialogues) with [Jacobs et al.
(S06)](../../SOURCES.md#s06-depth-and-posture). We borrowed the half-second
boundary from [W02](../../discoveries/dive.md) and the earlier-movement
objection from [F02](descent-command.md). The depth studies
[#1](https://github.com/DenisSergeevitch/whales2human/pull/1),
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2) and
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) overlap these
dates. None of those comparisons supplies a fresh encounter here.

## What was predictable by click five?

The [plan](../../experiments/turn-plan.md) fixed a forecast at the fifth
arrival on the wearer's tag. Use the angle between two estimates of its
forward axis, one then and one ten seconds later. Each estimate averages
the preceding second of heading and pitch as unit vectors. This handles
compass wraparound. A whale that turns and comes back can have a small
net angle. We have no bearing to the caller.

Both forecasts use earlier turns, pitch, depth, vertical speed and counts
of recently marked calls. Only the second gets the slow/fast distinction.
We fit each model on the other six dates. The score gives each date
equal weight. A positive saving means the extra information helped.
The coefficient is the estimated change in degrees for slow versus fast
in the training model, holding history fixed.

| Date | Tag | Fast | Slow | History error | With tempo | Saving | Slow coefficient |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 5 | 1 | 8.49 | 8.29 | +0.19 | −4.97 |
| 2014-04-24 | 114b | 0 | 6 | 4.44 | 6.58 | −2.14 | −5.58 |
| 2014-04-29 | 119a | 0 | 13 | 6.30 | 6.23 | +0.07 | −5.30 |
| 2015-03-02 | 061b | 27 | 130 | 7.10 | 7.30 | −0.20 | −7.52 |
| 2015-03-19 | 078a | 4 | 23 | 6.90 | 6.64 | +0.26 | −5.11 |
| 2015-03-26 | 085a | 9 | 37 | 8.60 | 8.52 | +0.08 | −2.86 |
| 2015-03-31 | 090a | 16 | 39 | 7.32 | 7.27 | +0.05 | −5.37 |

The sample cleared the planned minimum with both tempos on five dates and
61 fast and 249 slow forecasts. The model improved 169 individual errors
and worsened 141. Five dates gained a little, but the largest gain was
0.26° and one small date lost 2.14°. The rule required a **1° mean saving**
and positive coefficients. It missed both requirements. Training folds
overlap, so seven negative coefficients are not seven independent tests.

## Could the result depend on one recording?

- Drop each date and refit everything. Mean savings range from −0.447°
  without March 2 (157/310 forecasts) to +0.096° without April 24.
  The delete-date jackknife standard error is 0.393°. With just seven
  dates and possible returning individuals this is descriptive uncertainty.
- Rotate the slow/fast sequence within each tag 999 times and refit. The
  mean saving is −0.034° against −0.241° observed. The planned upper tail
  is 0.993 including the observed arrangement. This checks for improvement.
  Activity can change across a deployment. Two dates have only slow cues.
- Switch instruments on the four dates with alternatives. Across all
  seven dates the errors are 10.000° and 10.197° (311 forecasts).
  These are overlapping views.
- Restrict to apparently settled wearers and refit. Errors fall from
  7.011° to 6.551° (157 forecasts). The saving falls short of 1° and
  the coefficient has the opposite sign in every fold.

## What the timing hides

Across forecasts, turns over the ten seconds **ending** at click five
already averaged 12.73° for slow openings and 9.34° for fast ones.
Over the **next** ten seconds the respective means were 12.56° and 12.52°.
These raw means give more weight to busy dates.

We [specified two extra checks](../../experiments/turn-checks.md) after
seeing the failure. Keeping only the five mixed dates for both fitting
and scoring saved 0.122° (7.768° to 7.646°), again with negative coefficients.
Of the 61 fast cases, 34 had a slow neighbor within two minutes and only
17 had one close in depth, pitch and prior turn. Greedy matching without
reuse gave **16 pairs on four dates**, ten on March 2. The slow member
had the larger turn in **8/16** pairs after click five and **11/16** in
the ten seconds ending at click one. The pairs show how little comparable
local evidence we have. They can include different callers.

Two pairs tell opposite stories. Row numbers count the S01 header as one.

- On March 2 the fast row 1083 preceded a 4.55° turn and slow row 1087 a
  38.16° turn. The model with tempo predicted 10.64° and 5.07°.
- On March 26 the fast row 1777 preceded a **100.80°** turn and slow row
  1810 a **15.55°** turn. Both passed the settled screen, which required
  less than 10° in the last ten seconds and less than 5° since the first
  click. At 1777 the net turn over the previous ten seconds was 5.94°
  and the change from click one to five was 2.53°. On inspection the
  axis had already changed
  **9.16° in the three seconds leading up to click one**. A net angle over
  a longer window can hide a turn in progress. This three-second look
  was prompted by this case. We kept the row and the original screen.

## Did the endpoints hide earlier movement?

**Yes, in 37 of the 157 apparently settled cases.** We checked the
[whole path](../../experiments/turn-checks.md#follow-up-frozen-before-reading-the-2016-turns)
after seeing row 1777. Keep the original forecasts and compare every pair
of one-second body-axis estimates in the previous ten seconds, sampled
every 100 ms through click five. A pair at least 10° apart defeats the
description of the entire interval as steady.

| Date | Passed original screen | Path reached 10° | Already reached 10° before click one | Retained |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 4 | 4 | 1 |
| 2014-04-24 | 3 | 2 | 2 | 1 |
| 2014-04-29 | 4 | 1 | 1 | 3 |
| 2015-03-02 | 80 | 14 | 13 | 66 |
| 2015-03-19 | 14 | 3 | 3 | 11 |
| 2015-03-26 | 25 | 6 | 5 | 19 |
| 2015-03-31 | 26 | 7 | 7 | 19 |
| **Total** | **157** | **37** | **35** | **120** |

For example, the axis at row 1777 spanned 13.24°, including 10.82°
between two samples strictly before click one. This establishes earlier
movement. It cannot tell whether the later turn continued that movement.

Refitting on the remaining 120 cases (28 fast, 92 slow) reduced error
from 4.394° to 4.319°. That 0.075° saving ranged from −0.231° to +0.175°
when dropping one date and refitting. Two dates contributed just one
case each. The slow coefficient became positive in six of seven fits,
but was negative when March 2 was left out. The sign is sensitive to
which earlier movements are included. The gain still falls short of 1°.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
this saving of 0.075° is a loss of 0.055°. The forecast still fails.

The [Assayag et al. table (S19A)](../../SOURCES.md#s19a-retagged-deployment)
also gives the same wearer ID for March 19 and 26. Holding out those dates
together and each other wearer separately on the original 310 cases
gave 7.064° from history versus 7.322° with tempo, weighting dates equally.

## Could a separate date distinguish the tempos?

**Inconclusive.** We froze the [implementation](https://github.com/KarimovDev/whales2human/commit/b597f7285aed5a9840276738dd3180953b6a8c37)
and fit the original models on all 310 forecasts. On 12 April 2016,
[S19A](../../SOURCES.md#s19a-retagged-deployment) supplied 134 series
(659 marks) and [S06](../../SOURCES.md#s06-depth-and-posture) supplied
the sw103a sensor trace. Set aside 47 wearer series and 38 short incoming
series. Among 49 remaining, 15 had competing marks and 13 overlapped
an earlier forecast. None failed the gap or coverage checks.

All **21** scored openings were slow. The only fast candidate, S19A
row 3115, reached click five 9.812911 s after row 3113. We kept the
ten-second lockout. Even including that case would miss the planned
minimum of three per tempo. The label check required a non-focal mark
with role above 1 and IDN 0. These fields come from the same table
and cannot independently verify a caller.

Error rose from 5.426° to 6.059° (9 improved, 12 worsened). Removing each
of eight recording labels in turn gave losses of 0.466° to 0.804°. All
20 rotations tied because the tempo never varied. The two fits differ
even for a constant test cue because their training coefficients differ.
This date tests prediction error but cannot compare fast and slow openings.
It is one deployment with an unidentified wearer, already used in
[#39](https://github.com/DenisSergeevitch/whales2human/pull/39),
[#59](https://github.com/DenisSergeevitch/whales2human/pull/59) and
[#60](https://github.com/DenisSergeevitch/whales2human/pull/60).

## What the recordings can support

The seven primary tags contain 2,491 annotated series (13,973 click marks).
Set aside 966 wearer rows and 268 shorter non-wearer rows. From 1,257
openings exclude 8 with a gap below 15 ms, 604 with competing marks, zero
with insufficient history, 16 without usable follow-up under the release
rule and 319 inside an earlier forecast window. That leaves 310 forecasts,
not 310 independent encounters. No later F04 dates entered the analysis.

We used S01 local role labels, which rely on acoustic measurements
[described by the annotators](https://doi.org/10.1038/s41467-024-47221-8).
Role 1 is the presumed wearer. Other labels can mix individuals. No source
was chosen for synchrony with a turn. We screened conflicting marks on
one recorder per date. Neither an echo nor a wrong assignment can be
excluded without waveforms. Missing annotations cannot establish silence.
Tag arrival puts the prediction on the recipient's recording clock and
avoids guessing propagation time from a distant recorder. Direct paths,
the animal's hearing and timing at its ears remain unverified. Sensor
sampling is 100 ms and preprocessing may smooth movement across samples.

**Retire this specific forecast.** A next test needs new synchronized
pairs with verified direct arrivals, both movement histories and the
bearing to the caller. Score a turn toward that bearing against the
wearer's ongoing angular velocity, with the same check before arrival.

[Replay and checks](../../experiments/README.md#recipient-turns) ·
[Log](../../LOG.md#contributions) · [PR #13](https://github.com/DenisSergeevitch/whales2human/pull/13)

[T-835](../current/previous-cue.md) found that only 9 of the 207 forecasts with an incoming opening in the previous 10 s had a different tempo from it, against about 51 under the original shifts. With so few disagreements, the comparison with the preceding tempo is limited, and the failure above stands. A pass could not have credited the current call rather than a persistent acoustic state ([PR #835](https://github.com/DenisSergeevitch/whales2human/pull/835)).

[T-891](../current/injected-response.md) calibrated this design by injecting synthetic turns after every slow opening. It passed in 0 of 200 replicates up to 20° injected (+10.8° realized, above the median natural 10 s turn) and in all 200 at 40°. The 1° saving was the binding criterion. This failure therefore does not rule out turning responses of up to 10–20°.
