# T-572 · Does the next pitch cycle have a smaller swing?

**Inconclusive.** Only nine pairs had measurable cycles on both sides.
The [plan](../../experiments/swing-plan.md) required 15 across three dates.
Reducing the forecast by a fifth improved five of nine errors. Two dates
with one case each account for most of the gain. In a separate check,
reducing forecasts also helped at times without a marked opening.

## What the tag can show

One second after the first recorded click, predict how far the potential
recipient's pitch swings within the first full future cycle. Use the
first two upward crossings of a trailing one-second pitch mean above its
four-second mean. Require both within 20 s and 3–10 s apart. Remove the
straight trend between them before measuring peak minus trough in degrees.
This tag proxy can reflect changes of posture. It cannot establish a fluke
stroke, thrust or effort. It differs from [delay](https://github.com/DenisSergeevitch/whales2human/pull/426),
[counts](https://github.com/DenisSergeevitch/whales2human/pull/171)
and [band power](https://github.com/DenisSergeevitch/whales2human/pull/96)
on overlapping material.

The baseline takes the median of three preceding swings and scales it
by the ratio of next to prior median swing at a similar earlier moment.
Even that moment's full follow-up ends at least 10 s before prediction.
The cue forecast multiplies this baseline by 0.8. Both know the wearer
has been cycling steadily. Matching uses dive direction, depth, rate,
pitch, phase, period, three amplitudes, local annotated activity and
proximity in time with [fixed scales](../../experiments/swing-plan.md).
Compare within tag, then average absolute errors equally across dates.
No fitting, no held-out confirmation. All seven development dates are
reused, with one tag per date and all six spent dates excluded.

| Date and tag | Clear prefixes | Matched | Complete | History error ° | Cue error ° |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 sw106a | 13 | 1 | 1 | 9.971 | 7.015 |
| 2014-04-24 sw114b | 5 | 1 | 1 | 3.162 | 1.663 |
| 2014-04-29 sw119a | 8 | 0 | 0 | — | — |
| 2015-03-02 sw061b | 259 | 7 | 4 | 2.125 | 1.806 |
| 2015-03-19 sw078a | 23 | 0 | 0 | — | — |
| 2015-03-26 sw085a | 27 | 0 | 0 | — | — |
| 2015-03-31 sw090a | 39 | 4 | 3 | 3.965 | 4.118 |
| Total and date means | 374 | 13 | 9 | 4.806 | 3.651 |

Gain **1.155°** (20,000 date bootstrap draws, seed 572, central 95%
0.083 to 2.297°). Deleting one date gives 0.555 to 1.592°, including
1.434° without March 2. Drop both singletons and only 0.083° remains,
below the planned 0.1°. Four dates cannot give a precise interval.
Repeated events can share dive state and histories.

## Attempts to break the forecast

- All three rising cases lost (mean gain −0.428°). At [S01](../../SOURCES.md#s01-dominica-dialogues)
  row 2118 the next swing was 11.771° against 3.265° from history
  and 2.612° with the cue. Rows 163, 1246 and 2258 also lost.
  Rows 155, 1218, 2189, 3165 and 3345 won. Even on 3165, the biggest
  win, the reduced 11.826° forecast overshot the observed 4.811°.

  *Added 30 December 2026 by @egbred, audit by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  there are four rising cases, and on average they gain .844°. The result
  stays inconclusive, now with eight complete pairs instead of nine.

- Rerun 30 s before the same openings and rematch. Gain −0.368°
  (nine pairs, three dates). This checks for earlier change on different
  eligible cycles. It cannot exclude a change during the opening.
  Moving sensor alignment −0.5 and +0.5 s gave +1.175° and +0.555°
  (eight pairs each, four and three dates). These checks change membership.
- Post hoc, using the prior median alone gives 4.748° error, reduced
  to 3.758° by the same multiplier. At the nine corresponding controls
  the equivalent errors were 3.058° and 2.251°. Ordinary regression
  toward smaller swings after selecting steady movement may suffice.
  Neither method isolates sound from ascent, approaching glides or
  unmeasured social activity.

## Coverage and attribution

Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) supplied
13,973 marks in 2,491 calls. Exclude 966 local role 1, 525 lacking four
clicks by decision, seven with internal gaps ≤2 ms, 612 with competing
marks from one second before onset through decision and seven failing
unique nonfocal agreement with Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment). Compare on the same
tag within 2 ms per start and first three gaps. These retrospective
labels share source material. They cannot independently prove caller
identity. The isolated prefix screen reduces short echo confusion.
Other same-day tags match rows 2189 and 2258 in count and all gaps
within 2 ms (2477 role 1 and 2546 role 2). Neither assigns the study
wearer as caller by that tag's local role convention. A match can be
accidental. Use those rows only for audit. No direct path, hearing or
travel time is established. Use arrival on the recipient recorder,
without backdating to an assumed emission.

Align Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
by file seconds, sample zero at zero, rounding down to 10 Hz. Trailing
calculations use only available samples. Upstream posture processing
and clock error remain uncertainties. Stop 30 s before suspected W02
release or file end (no flag on sw090a). Of 374 prefixes, five lack
coverage, 132 are shallow, 201 fail prior rhythm, 13 are within 20 s
of an accepted forecast and ten have no match. Keep the earliest tied
control, separating controls by at least 20 s. Missing annotations cannot
establish silence. Later calls can occur during either follow-up.

Of 13 matches, row 591 lacks a qualifying future cycle, 2104 lacks
one at control and 768 and 1133 lack both. A glide, delay or missed
crossing is possible. Conditioning on completed cycles may hide the
largest responses. The first run stopped after three dates on a long
S19A row with no ICI41. Reading only the required three gaps fixed it,
preserving both earlier scores and all gates. A separate direct-sum
[recount](../../experiments/swing_check.py) confirmed all 13 pairs'
measurements and missingness at supplied locators. It does not reselect
controls or supply independent animals.

[Replay](../../experiments/README.md#next-swing) · [T01](dive-intention.md).
Next, use independent synchronized paired tags with verified arrivals
and acceleration-based stroke boundaries. Test shrinkage at calls against
the same shrinkage at controls separately by dive direction, with glides
as their own outcome. The existing sample cannot resolve that comparison.
