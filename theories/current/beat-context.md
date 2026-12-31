# T-5087 · Can the interval just outside a sequence break a tie?

30 December 2026 · [#5087](https://github.com/DenisSergeevitch/whales2human/pull/5087) · @Serouce with OpenAI Codex

Two recordings from different days can both predict the same click
on a third recording. **Check the delay across the four surrounding
marks first.** In 152 such comparisons at Blake Escarpment, a constant
delay picked out the simultaneous recording alone 135 times. The
interval just outside the sequence did so 110 times. Neither check
picked only the other day on this panel. Each sometimes let both
through or rejected both.

The outside interval did help in some of the cases the delay check
left unresolved. That pattern emerged **after scoring**. There is
also a [case where it picks the wrong day](#what-happened-when-delay-couldnt-choose).
Keep those cases open for review before scoring a [pause](listener-summary.md).

[First plan](https://github.com/Serouce/whales2human/commit/cf86352bea244cd385a81fdd29bc9724d769bd74) ·
[Code before scoring](https://github.com/Serouce/whales2human/commit/3e225480afbdb447f544abebae2bab37eb7f58b7) ·
[Exact rules and correction](../../experiments/beat-context/plan.md) ·
[Tables, terms and replay](../../experiments/beat-context/README.md)

## Two recordings compete for the same mark

[Across the gap](across-the-gap.md) used a second recorder to find
pulses the first detector missed. [Wrong day, same pulse](wrong-day.md)
showed that a recording from another date can lead to **the very same
peak**. Here we give both recordings that advantage by design. Can
a little more of the rhythm separate them?

We used all [62 remaining pairs](../../experiments/beat-context/views.csv)
of AMAR384 and AMAR705 files from the [190 catalogued pairs](../../experiments/ble-label-coverage/coverage.csv),
28 October–12 November 2019. None of the 128 pairs used in #4968
entered the primary test. We knew the previous results and catalogue.
37 pairs come from six dates outside #4968 and 25 from nine shared
dates. The first plan said 36 and 26. Counting the unchanged roster
corrected that before scoring. These dates may include returning animals.
Two pairs also appear in [#3326](../../experiments/ble-missing-middle/cases.csv),
one of those in [#4350](../failed/ble-beat-loss.md).

1. Match four marks surrounding a middle mark on the simultaneous
   recording to four on the target. Allow 2 s between clocks at the
   anchor. Use the middle's position between its neighbours to predict
   its target time. Require one visible target mark within 4 ms of
   the prediction and no rival in the inner search region.
2. Hold those **same four target marks and that same middle** fixed.
   Align a recording of the other device from another date freely at
   the anchor. Again require the four marks to match and the prediction
   to land within 4 ms. Choose the first qualifying file and anchor in
   time order, before looking outside. This deliberate search for a
   close rival cannot estimate how often a wrong date would fit in use.
3. On each side take the nearest mark in the original 6° cone 0.15 to
   2.4 s beyond the outer mark. Only test a side available on **all
   three** recordings. The outside check (E) passes if at least one
   such interval agrees with the target to within 6 ms. A regular
   rhythm alone might pass. Keep both ties in the denominator.
4. Compare two checks using just the four marks. **F22** shifts all
   four by the offset at the second mark and allows 22 samples
   (1.375 ms) at the other three, as [@vivogf proposed](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673).
   **D16** allows a linear change in delay between the outer marks
   and requires the two inner marks to fit within 16 samples (1 ms).

The detector uses the full excerpt and the outside check looks ahead.
This is a retrospective measurement. No caller, echo path, species,
recipient or earlier behaviour was assigned. Simultaneous recorders
can share noise or reflections or follow different animals. Only
the different date rules out a common emission by construction.

## The primary comparison

Of 1,407 timed visible marks, 358 had a rival matching the flanks,
153 also met the middle requirement and 152 had a common side.
These are 152 distinct target marks in 45 files on nine dates. They
reuse some of the 147 distinct rival middles from 12 dates.
The score is the percentage passing on the simultaneous recording
minus the percentage passing on the other day.

| Check on the same 152 | Simultaneous only | Other only | Both | Neither | Score in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Outside interval E | 110 | 0 | 28 | 14 | +72.37 |
| E with intervals shifted −120 ms | 0 | 0 | 0 | 152 | 0 |
| E with intervals shifted +120 ms | 0 | 1 | 0 | 151 | −0.66 |
| Changing delay D16 | 133 | 0 | 2 | 17 | +87.50 |
| Constant delay F22 | 135 | 0 | 1 | 16 | +88.82 |
| D16 and E | 125 | 0 | 0 | 27 | +82.24 |
| F22 and E | 125 | 0 | 0 | 27 | +82.24 |

**Outside timing passed the planned test.** It kept 138/152 simultaneous
matches (90.79%) and 28/152 rivals. Earlier intervals alone kept
111 vs 19 of 147, later ones 110 vs 12 of 139. Requiring E as well
as F22 removed the last rival at a cost of 11 simultaneous matches.

**The stronger prediction failed.** E needed to beat the better
delay check by at least 5 points. It trailed by 16.45 points.
Deleting each date from both roles left E at +61.73 to +75.18
and its difference from the better check at −30.86 to −7.61.
Resampling all 15 dates together in both roles 20,000 times gave
central 95% ranges of +41.67 to +85.44 and −51.20 to +6.74 respectively
(106 empty draws). These ranges describe sensitivity to this panel.
They leave room for a different ranking on other recordings.

| Target date in 2019 | Cases | E simultaneous | E rival | D16 net count | F22 net count |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oct 29 | 34 | 32 | 8 | 26 | 27 |
| Oct 30 | 7 | 4 | 1 | 5 | 5 |
| Nov 2 | 1 | 1 | 0 | 1 | 1 |
| Nov 3 | 3 | 0 | 0 | 3 | 3 |
| Nov 4 | 25 | 24 | 7 | 25 | 25 |
| Nov 5 | 2 | 2 | 0 | 2 | 2 |
| Nov 10 | 36 | 35 | 8 | 35 | 35 |
| Nov 11 | 43 | 40 | 4 | 36 | 37 |
| Nov 12 | 1 | 0 | 0 | 0 | 0 |

Six dates contributed no eligible target. On AMAR384 E passed 80 vs
17 of 85, on AMAR705 58 vs 11 of 67. Thinning overlapping sequences
gave 81 vs 14 of 91, removing #3326 and #4350 in either role gave 84
vs 23 of 94, and requiring both dates outside #4968 gave 73 vs 15 of 77.
Taking the closest rival on the four marks gave E 138 vs 28, D16
135 vs 7 and F22 136 vs 2 of 152.

## What happened when delay couldn't choose?

**Exploratory, added after seeing the scores.** F22 passed both
recordings once and rejected both 16 times. In the latter 16 cases
E singled out the simultaneous one 12 times. Including the one double
pass gives 13 of 17 across five target dates, zero for the other day,
one double pass and three double rejections by E. With the closest
rival E singled out the simultaneous one in 12 of 18 ties and the
other day in none.

As a separate check we offered different-date rivals from the previous
128 pairs to the **same** 1,407 targets. Of these, 1,113 had the
flanks, 636 the timing and 634 a common side. E kept 577 simultaneous
and 114 rivals (468 simultaneous only, five rival only, 109 both, 52
neither). D16 kept 554 vs 26 and F22 559 vs 11. In 82 F22 ties, E
chose the simultaneous one alone 58 times, the other day once and
tied 23 times. With the closest rival there were 100 ties, with
69 and three such choices respectively. Do not pool these panels.

Join [links.csv](../../experiments/beat-context/links.csv) and
[pairs.csv](../../experiments/beat-context/pairs.csv) by `id`, using
`first` or `both`. Times below are samples at 16 kHz.

* **33, new pool C.** On 29 October the target mark was 334,111.
  The simultaneous prediction missed by one sample and 11 November
  missed by 11. F22 rejected both. The preceding outside interval
  measured 8,732 on target, 8,724 simultaneous and 8,967 on the
  other date. Only the first difference (8 vs 235) was within 96.
* **682, C.** F22 accepted both. The next interval measured 7,951
  on 10 November, 7,950 simultaneous and 7,613 on 29 October.
  This time the right side separated them.
* **1646, previous pool B.** F22 rejected both. On 12 November the
  simultaneous prediction was exactly 64 samples late. On the right
  the target interval was 9,341. Simultaneous gave 9,130 (off by 211)
  and 1 November gave 9,270 (off by 71). Neither passed on the left.
  E selected the impossible match alone.

These are reasons to inspect a tie, especially a double rejection.
They do not justify restoring a rejected link. A direct test would
freeze this tie rule on other synchronized arrays, label direct paths,
competing sources and genuine pauses independently of both rules, then
count extra correct links and false insertions by encounter. Drop the
proposal if it fails to add correct links or increases insertions on
verified pauses.

## Why this cannot yet fill a gap

Before seeking rivals we ran the original clock restriction on the
new files in [both directions](../../experiments/beat-context/flow.csv).
The train counts include reuse against different target files.

| Stage | Simultaneous | Different dates |
| --- | ---: | ---: |
| Ordered file comparisons | 124 | 6,460 |
| Trains considered | 6,971 | 365,359 |
| Four flanks matched | 2,993 | 215 |
| Unique within file comparison | 1,760 | 166 |
| Repeated brackets removed | 0 | 1 |
| Crowded middles set aside | 213 | 61 |
| Visible within 4 ms / visible | 1,407 / 1,456 | 28 / 93 |
| Waveform hits / detector gaps | 85 / 91 | 7 / 11 |
| D16 / F22 / F16 on those hits | 58 / 61 / 54 | 1 / 0 / 0 |

Only seven wrong-day hits give little basis for ranking gap checks.
In the separate free alignment test, of 85 simultaneous gap hits,
28 had matching flanks in pool C, nine met the time limit, all nine
landed on the **identical accepted peak** and all had a common side.
E kept 9 vs 2, F22 8 vs 0. Pool B gave 67 with flanks, 40 timed,
39 identical peaks and 38 comparable. E kept 34 vs 4 and F22 27 vs 2.
For example, in **212, B**, both searches found sample 580,479.
F22 passed only the wrong date and E only the simultaneous recording.
A waveform peak alone cannot establish a missed click or true silence.

## Parent check and reproduction

On [#4968](wrong-day.md) we reproduced @vivogf's F22 counts of
888/1,172 simultaneous and 3/260 wrong-day gap hits against D16's
887 and 11. The earlier constant 16-sample check retained 782 and
zero. Its minimum visible retention minus wrong-hit retention was
**75.99** points excluding 4 November in both roles, correcting
the printed 76.67. The parent decision stands.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) ·
University of New Hampshire and JASCO Applied Sciences (2020), Jennifer
Miksis-Olds and the ADEON team, NOAA NCEI,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
We reused @lemonleks' inventory, @abarsegov's lander, @eugeneasib's
#3063 and #3835 coverage work and the #4624 and #4968 methods.
Codex prepared the plan, analysis and text for @Serouce. A second
implementation reused the detector, redetected all 380 excerpts,
checked matches by direct timeline lookup and rechecked peaks by
interpolation. All agreed. This checks computation on shared inputs.

Run `python -I experiments/beat-context/score.py` with NumPy to
recount the tables. See the [replay](../../experiments/beat-context/README.md)
for input checksums, archive access and the full cross-check.
