# Can a second tag check the shortest gap that matters?

T-4932 · [#4932](https://github.com/DenisSergeevitch/whales2human/pull/4932) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The prediction for window 9 failed.** On 2 March 2015 the two
pressure records give a conditional lower bound of **145.881 ms**
on the extra travel time to the farther tag. The prediction was
more than 200 ms. Five of the 16 required windows do clear 200 ms,
as do four of the other 16. In a follow-up, two local geometries
consistent with the same pressures at window 9 give delays of about
**190 and 370 ms**. An extra 200 ms can miss a possible start even
if the clocks are right.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/372951cd8e3af4ad3c32a49ee0026662495c63f9/experiments/window-clocks/plan.md)
· [All 32 windows and controls](check.txt) · [Derivation and two examples](geometry.md)
· [Follow-up plan](supplement-plan.md) · [Results](supplement.txt)
· [Independent arithmetic](verify.txt)
· [Varying rate and a single map per date](drift.md)

## Why look here?

On the original 14 dates, [T-4557](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary/README.md)
asked how many missing coda starts could erase an excess of changes
between two labels. A start can join two blocks if both new gaps are
at most ten seconds. Every successful reconstruction at the minimum
of 239 insertions uses 16 specific gaps on this date. Rule out a
missing start in **one** of them and that particular minimum fails.
At 306 insertions no single gap is essential. Neither number estimates
actual omissions.

Let A be sw15_061b and B sw15_061c. Of 1,270 A rows in S19A,
four at tied times drop out and no other row fails the binary label
check. Keep the 1,266 starts in the original analysis, breaking at
exclusions and recording changes. For consecutive starts t and u
with 10 < u−t ≤ 20 seconds, number the gaps in time order. A new
start that rejoins them has to arrive on A in W = [u−10, t+10].
Window 9 is the shortest **required** one at 1.4731 s. Window 11
is shorter at 0.1559 s but optional. The [earlier clip inventory](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary/audio.md)
covers only 0.506667 of the required 99.841500 s, all in window 2.
No new continuous waveform was found for window 9 in this check.

## When does a narrow search risk missing the other arrival?

Assume an unobstructed local path from a source within 20 m of either
tag, specified travel and motion limits and an affine clock. Let L
bound **remote minus local** arrival from below. At positive L, if
both roles and both edges are admissible under one clock, a search
covering them all has to reach at least L past the translated right
edge of W and L before its left edge, in A seconds. If some role or
edge is physically impossible, that requirement may weaken. A third
source far from both tags need not obey a positive bound.

Use 0.2 s per edge, the [T-3074 tolerance](../../tools/coda-pairs.md#how-the-pairs-were-found)
for linking **listed** pairs, as a comparison. Applying it to an
unlisted start is a new question. Keep W fixed on A. The nominal map
from a B reading x to A seconds is C + q x. Each cell for window 9 is
a lower bound rounded **down** to whole milliseconds. Counts use exact
values. All 32 windows had full pressure support in every test.

| Clock and measurement assumptions | Window 9 (ms) | Required over 200 ms | Others over 200 ms |
| --- | ---: | ---: | ---: |
| C from 3823 to 3839 s, q within 50 ppm of one | 145 | 5/16 | 4/16 |
| Photo setting 3832 s, q=1 | 149 | 5/16 | 4/16 |
| Shared train setting 3833.84 s, q=1 | 148 | 5/16 | 4/16 |
| Weakest across three intact photo ranges with drift | 34 | 3/16 | 3/16 |
| Central range, more position and timing error | 65 | 2/16 | 0/16 |

Required windows **12, 13, 16, 18 and 19** clear the central test.
Only 16, 18 and 19 clear all three intact photo ranges. Only 18 and
19 clear the separate stress with a 50 m source radius, 50 m depth
error and 10 s motion-clock allowance on each tag. These are conditional
tests on overlapping records of one encounter. They cannot give
population frequencies. Removing this date leaves no pressure test.

For window 9 the central result implies at least **1.764774 s** of B
time to cover the two extreme cases, when both are possible. This
is a minimum length under the stated assumptions. Depth alone supplies
no upper bound on horizontal distance or a sufficient search length.
The [examples](geometry.md#two-local-examples) make that distinction
concrete with the same fixed clock. Their scope is local to each gap.

## Which projection do the recorded clicks favor?

The photo setting and [T-429](../next_click.py) train setting differ
by 1.84 s. That difference, already known before scoring, exceeds the
width of window 9. With equal rates and no allowance for paths the
two projections are disjoint. The recorded time difference combines
clock and travel time. We tested how well each locator recovers the
*recorded* timing of possible copies.

Take nine successive S429C marks, restrict the eight gaps and their
variation as in the [plan](plan.md#observed-timing-controls), and
require a unique match in both directions. On 2 March omit trains
within 60 s of any W under either fixed projection, removing 157 and
1,745 otherwise eligible starts. Require all nine lags within 0.2 s
of the published center O. Count occupied 30 s bins on A. At
O±1.84 s rescore the same matches. At O±60 s redo the search.

| Date and A/B pair | O (s) | Eligible starts A / B | Matches / unique | Passing at O / bins | Bins at each alternative |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 Mar 2015 · 061b/c | 3833.84 | 20,476 / 20,233 | 333 / 333 | 333 / 12 | 0 |
| 29 Apr 2014 · 119a/b | 1870.17 | 30,987 / 18,674 | 406 / 398 | 398 / 13 | 0 |
| 31 Mar 2015 · 090a/b | 1449.72 | 25,640 / 22,961 | 406 / 406 | 406 / 14 | 0 |

All three clear the four-bin minimum and all four comparisons.
On 2 March, 188 trains precede window 9 and 145 follow it, with
starts spanning more than an hour. The bins are strongly dependent.
Joining trains that share a mark on either tag leaves **nine**
connected groups, the largest with 160 train starts. The 333
overlapping trains use only 432 distinct mark pairs. Even separate
groups may be parts of a single event. The original estimates used
shared trains, so passing this replay checks locality and sensitivity
to shifts on reused data.

For a different selection rule on the two dates with S19A on both
tags, require equal click counts of at least five, all gaps present
and positive and corresponding gaps within 2 ms. Form matches unique
in both directions **without looking at start times**. Then test
their starts.

| Date | Eligible A / B | Excluded A / B | Matches / unique | Within 0.2 s at O / O−1.84 / O+1.84 |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr | 93 / 91 | 2 / 3 | 75 / 71 | 71 / 0 / 0 |
| 31 Mar | 332 / 293 | 1 / 2 | 179 / 173 | 173 / 0 / 0 |

Both exceed five pairs and half the unique matches at O. Rhythms
can recur, annotations can share sources and this strict rule misses
real copies [in T-3074](../../tools/coda-pairs.md). These two dates
support starting a search near O on similar tables. They cannot
verify a common origin on 061c, which lacks an S19A list.

## Do the three marks settle anything?

Keep the three previously seen B marks selected using the **photo**
projection of W. At the train setting all three are too late for a
source near B whose first arrival on A fell inside W. None is
excluded for a source near A. Under either the photo setting or the
full central range **neither role is excluded for any of them**.
The [follow-up](geometry.md#does-drift-restore-the-photo-projection)
keeps the B-near exclusion under every affine locator fitting the
432 paired marks to 0.2 s. That fit is a convention for finding
candidate copies. Unknown common path differences could bias it.

With the same 50 ppm limit but a rate allowed to change continuously
in accumulated offset, [a single admissible map](drift.md) gives up
to 70.524 ms of overlap with the original photo projection. The three
photo-selected marks still fail the B-near screen. On the two transfer
dates the train constraints alone guarantee just 0/71 and 1/173
simultaneous coda matches, even though O recovers all.

None of these marks establishes a coda or a caller. In
[T-3054](../../theories/failed/wearer-clock-anchors.md) the click
list recovered 0/1,237 known openings on 061b under its same-tag
test. [The start detection guide](../../theories/current/start-detection-guide.md)
distinguishes finding clicks from identifying starts. Earlier calls,
echoes, overlapping turns and common dive phase remain possible.
No claim about hearing, addresses, response, silence or attachment.

[The T-4599 timing diagnostic](../gap-order-depth/clock.md) and
[transfer study](../gap-order-depth/transfer.md) reuse the same dates
for forecasts of movement. They also hold trains fixed while varying
timing. Their [camera comparison](../gap-order-depth/camera.md) shows
how a depth discrepancy can mimic a time error. Their [missing
depths](../gap-order-depth/missing.md) constrain whether an animal can
reach a depth between two listed readings on other dates. Here the
missing quantity is an acoustic start. The movement data give a
necessary delay for either role while leaving horizontal separation
unknown. No behavioral forecast is scored.

In a [coverage check on A](https://github.com/DenisSergeevitch/whales2human/pull/4932#issuecomment-8183859260), @abarsegov found that the [combined #91 and #465 request](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7904809740) would miss all 32 candidate windows if supplied at the listed boundaries on the same annotation clock. We reproduced the [result](https://github.com/abarsegov/whales2human/blob/d17cd35f6fc2ccdbf4814820425e4838e743719a/experiments/window-overlap/README.md). Even allowing different shifts of up to 0.2 s per excerpt leaves no overlap. The nearest of the 30 ends 1.7666 s before required window 18. The actual holdings and coverage on B remain unknown.

## Replay

Use Python 3.11+ with the standard library. Obtain local copies under
the original terms outside the repository. Set `CSV` to the original
S19A file, `CLICKS` to S429C clall.txt and `S06` to the directory with
the two MAT files. From the repository root run

```sh
cd experiments/window-clocks
python3 -IB tests.py
python3 -IB check.py "$CSV" "$CLICKS" "$S06"
python3 -IB supplement.py "$CSV" "$CLICKS" "$S06"
python3 -IB verify.py "$CSV" "$CLICKS" "$S06"
```

Compare stdout to [check.txt](check.txt), [supplement.txt](supplement.txt)
and [verify.txt](verify.txt). [Synthetic tests](tests.py) cover exact
thresholds, endpoint errors, coverage, nonfinite samples, timing
guards, ambiguous matches and degenerate polygons. The [second
implementation](verify.py) shares the [hash checks and pressure
reader](inputs.py), rereads both tables, matches in reverse search
order, recomputes depth bounds in micrometres and checks the affine
result from two anchors. It is a code check on the same data.
Codex wrote and ran both versions. A separate calculation also
recovered the central count, ranks and window 9 bound.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, field recordings by the
  Dominica Sperm Whale Project (DSWP). [Original table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques and original tag teams including DSWP. Obtain
  clall.txt from Related Files in the [analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
  Only tag and sss enter the analysis. The supplement uses intervals
  from sss. It gives no independent calibration for the listed z
  depths. They may share the pressure sensor. Both tables have
  unclear separate terms. No source rows or absolute event times
  are redistributed. [SHA-256 values](plan.md#inputs-and-units).
* [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs et al.,
  DSWP, [Mendeley version 2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Read p and fs from sw15_061bprh10.mat and sw15_061cprh10.mat
  using the [T-531 hashes](../last-ascent.sha256). Convert p to
  depth ranges for timing checks. The [S1821W](../../SOURCES.md#s1821w-wear-estimates)
  deployment estimates by @yesetsissenov use the same records.
  Apply the 60 s inset in the plan. Separate table terms unclear.

The next decisive observation would be continuous synchronized
audio on both tags through W and its surroundings, with independent
timing anchors and sensitivity to faint and overlapping codas
checked against known starts. Preserve each recorder's full
available context until an upper limit on travel time is justified.
