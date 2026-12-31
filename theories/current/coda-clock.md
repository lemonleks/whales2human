# Which April coda times line up with depth?

T-429 · [#488](https://github.com/DenisSergeevitch/whales2human/pull/488) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

**Use unshifted codas with pressure on 1 April.** This updates our earlier
recommendation after [@lazarevtill's correction to #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
On 091a the pressure record skips time near 6432 s. The codas appear to
share that skip. The search-click table counts those seconds. For later
091a search clicks, subtract 11.23 s to look up pressure. A depth listed
against an uncorrected time can agree with that lookup even when the lookup
itself is late. Our original four-click test abstained and cannot adjudicate
this. Independent movement evidence in #429 changes which join we favor.

The two shifted coda joins below are now sensitivity tests only. Keep the
original +0.184 m change for the second bout and the original paired
turn comparison on 41 calls. Neither establishes a response. The
[pressure recovery check in #899](https://github.com/weals-theater/whales2human/blob/33a5ab57d2c2bafe9ade88fa2dac421794bd0d26/theories/failed/nearby-search-runs.md)
also cautions against inferring subsecond precision from a depth step.
No scores, selectors or data were changed in this correction.

## Original comparison

Even on the two reference
dates the detection list recovered no four-click coda openings. On 1 April 2015 either
proposed 11.27 s shift changes the absolute depth difference at **all 48**
linked calls by at least 1 m. On the second bout the increase from first to
last call goes from **0.184 m** unshifted to **5.236 or 6.559 m**. These
are alternative readings of the same two traces. [A separate check](#is-the-search-click-depth-on-the-pressure-clock)
on 274 and 273 search-click minutes favors unshifted pressure on
each tag. That comparison alone could not select a coda correction.
The [paired turn comparison](#do-both-april-turn-gains-survive-the-clock-choice)
also changes sign depending on which tag shifts.

[First plan](../../experiments/coda-clock-plan.md) ·
[Additional checks](../../experiments/coda-clock-check.md) ·
[Replay](../../experiments/README.md#april-coda-clock)

## What was known

[@lazarevtill in #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reported A minus B on tags 091a/b as 2011.47 s from shared search clicks
and 2000.20 s from shared codas. The two methods agreed closely on
090 and 119. A relative offset alone cannot tell us how to join either
coda clock to its own movement record. We asked whether the same four
clicks recur in two tables **on each tag separately**. We also tested how
much the choice would matter for the depth comparison in
[@Takexito's #297](pair-range.md). The question matters for short
movement windows such as [#453](https://github.com/DenisSergeevitch/whales2human/pull/453).
That PR rechecks the single-tag forecast. Below we also check
the paired April result from #454.

We knew the published clocks, #297's endpoints and earlier lag summaries.
The [first plan](https://github.com/weals-theater/whales2human/blob/cdfcd28c56c4f602cf5f7a9232dafad3869700cf/experiments/coda-clock-plan.md)
was committed locally before matching or changing the depth joins. Its
public copy followed the run. These are three reused dates, including
the already scored 091 day. No training, new encounters or prediction of
future behavior. Both tables are available only after recording. The
comparison assigns neither caller nor recipient.

## Test on each tag

Take any role in [S01, Sharma et al. with Project CETI and the Dominica
Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues). Require
at least four clicks and three positive opening gaps. Compare to the
sorted unique detection times for the same tag in
[S429C, Marques and the field teams](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Seek four consecutive detections. The first must lie within 100 ms
of the shifted coda start. The other three must each fall within 3 ms
of their expected time relative to that detection. Reject multiple
matches and any unique hits sharing a detection within the same test.

A winning offset needs at least three clean hits in at least two recording
excerpts (REC) and strictly more hits than every rival. Compare zero,
+11.27 and −11.27 s to each other, to the 60 nonzero integer shifts from
−30 to +30 s and to reversing the three gaps or using the other tag's
raw clock at each of the three candidate offsets. All four reference tags
must favor zero. On 091 the two tags must then distinguish shifting A
forward from shifting B back. A clear incompatible outcome on both tags
would defeat the single-tag explanation. Otherwise abstain.

The three near counts give the number of eligible rows with even one
detection in the start window at the indicated shifts. Each tag has its
own denominator. A coda on two tags can appear in both rows of this table.

| Date | Tag | Eligible / rows | Unique detections | Near 0 | Near +11.27 | Near −11.27 | Best four-click count |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a | 93 / 95 | 34,648 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 119b | 92 / 94 | 23,139 | 0 | 0 | 0 | 0 |
| 2015-03-31 | 090a | 333 / 334 | 28,071 | 0 | 4 | 2 | 0 |
| 2015-03-31 | 090b | 296 / 297 | 25,531 | 2 | 5 | 2 | 0 |
| 2015-04-01 | 091a | 119 / 119 | 25,788 | 0 | 1 | 1 | 0 |
| 2015-04-01 | 091b | 130 / 130 | 24,453 | 4 | 7 | 1 | 0 |

**Abstain.** No candidate or decoy had a hit at 1, 3 or 5 ms. There were
no ambiguous hits, shared-detection vetoes or contributing RECs to omit.
Even the seven starts near +11.27 s on 091b failed the four-click test.
Neither dropping a date nor dropping an excerpt can supply the missing
positive controls.

**Post hoc coverage check.** After seeing the zeros we removed the start
window and uniqueness requirement. At 3 ms no eligible row had a matching
quadruple anywhere on its own tag. Changing a constant offset cannot
alter these relative times. At 5 ms only S01 lines 2189 and 2294 on 090a
and 2445 on 090b had any match, still none on 091. All line numbers
count the header as line 1. The detection list may omit coda clicks or
include extra detections between them. Different marking or timing errors
could also break a match. We cannot infer silence, identify direct paths
or echoes, or select a tag to correct.

## What a shift would change

Hold [#297's links](../../experiments/pair_range.py) fixed. Of 88 candidates
on 091, 28 fell outside the timing window, six had wearer credit on both
sides, two on neither and four had competing marks. The remaining 48
shared calls count once each in two bouts separated by over 120 s.
The local role labels reproduce that selection without verifying identity.
Read [S06, Jacobs et al. v2](../../SOURCES.md#s06-depth-and-posture)
depth at the last 10 Hz sample at or before each shifted time on its own
tag. Compare the absolute depth gap at the first and last link. A negative
change means the two depths became more similar. No sample was missing.

| S01 A/B lines, first to last | Links | Shift of coda times | First gap (m) | Last gap (m) | Change (m) | Gaps changed ≥1 m |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 2645/2736 to 2671/2762 | 15 | Neither | 2.783 | 2.372 | −0.412 | 0 |
| | 15 | A +11.27 s | 13.201 | 9.824 | −3.377 | 15 |
| | 15 | B −11.27 s | 14.123 | 12.350 | −1.773 | 15 |
| 2695/2765 to 2735/2805 | 33 | Neither | 2.258 | 2.442 | +0.184 | 0 |
| | 33 | A +11.27 s | 12.281 | 17.518 | +5.236 | 33 |
| | 33 | B −11.27 s | 11.777 | 18.335 | +6.559 | 33 |

Changes use unrounded depths. Perturbing either single-tag shift by
±0.1 s still changes 48/48 gaps by at least 1 m. The changes from first to
last span −3.411 to −1.730 m and +5.208 to +6.561 m across those four
perturbations. The signs already held without a shift. With fixed links
and a free intercept, adding a constant to the delay leaves the acoustic
slope unchanged. The fitted path changes stay −0.139 and +2.984 m. This
leaves #297's acoustic classifications and inconclusive verdict intact.

**Post hoc split check.** After seeing both single-tag results we tried
adding x to A and x − 11.27 to B for every x from 0 to 11.27 s. We checked
both endpoints and every change of the floor sample index. A single x
applies throughout each endpoint comparison. The changes span −3.517 to
−1.511 m in the first bout and +5.162 to +6.559 m in the second. The
closest any individual gap came to its old value was a **7.285 m** change
at 2700/2770, with x = 11.1755 s. The closest in the first bout was
7.452 m at 2671/2762 with x = 11.2264 s. This range covers only splits of
the specified discrepancy, with no extra common shift or time-varying
error. It is a sensitivity range on one date. Dropping that date leaves
no depth test.

## What would those depths require of the sources?

Suppose each credit really names the whale carrying that tag. How
far from its own tag would at least one sound have to originate?
This [follow-up plan](https://github.com/weals-theater/whales2human/blob/1b06480a1090fa86e780370c4362529781f0381b/experiments/coda-depth-plan.md)
was recorded after the depth results above. It compares the same
possible time alignments and uses no pulse features from
[#479](https://github.com/DenisSergeevitch/whales2human/pull/479).
[#295](https://github.com/DenisSergeevitch/whales2human/pull/295)
compares reciprocal range estimates with depth. Here the distance of
interest is from the emission point to the credited tag at reception.

Assume direct arrivals at 1500 m/s, relative clock rate within 50 ppm,
total error up to 1 ms per measured B minus A lag d, and up to 2 m
combined error in the depth gap, including sampling, sensor placement
and pressure error. These are scenarios without field calibration.
Subtract the depth allowance and floor at zero to get Z. The distance
between the two receiver positions at the two arrivals must be at
least Z. If every source lies within H of its credited receiver,
B path minus A path is at least Z − 2H on an A credit and at most
2H − Z on a B credit, by the triangle inequality.

For an A credit i and B credit j, subtract delays to eliminate the
unknown clock intercept. Use elapsed A time t in seconds and B as the
reference. Even with all errors in the favorable direction we need

    4H ≥ Z_i + Z_j − 1500 (d_i − d_j + 0.000050 |t_i − t_j| + 0.002).

Use the strongest nonnegative bound within each bout. Adding the same
constant to every lag cancels. A clock choice changes which pressure
samples give Z. The bound need not be physically attainable.

| First S01 line | Opposite-credit pairs | Original (m) | B −11.27 s (m) | A +11.27 s (m) | All splits (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2645 | 44 | 0 | 5.249 | 5.695 | 5.237 to 5.728 |
| 2695 | 260 | 0 | 5.435 | 6.230 | 5.417 to 6.230 |

For the first bout the limiting A-tag lines under the two corrections
(B then A) are 2654 with 2650 and 2651 with 2650. For the second they
are 2735 with 2734 and 2723 with 2722. Zero means the inequality
gives no information. The change in the bound exceeds the planned
3 m in both bouts for every split. Deleting any one link from both
joins leaves minima of 4.965 and 5.384 m. Using 100 ppm, 2 ms, 4 m
and 1536 m/s together gives minima of 3.360 and 3.578 m. The last
speed is a numerical stress test only.

**The result is insensitive to which call got which label.** Every
cyclic shift of the credits within a bout, including zero, also clears
3 m (15/15 and 33/33, ranges of minimum contrasts 5.048–5.684 and
5.417–7.747 m). These are dependent comparisons. A second calculation
with running maxima by direction on the full 0.1 ms grid reproduced
the bounds, omissions and shifts. Changing the join changes a necessary
constraint. It does not imply that anatomy or physical separation
changed, that either assignment is correct, or that a source more than
5 m from a tag is implausible.

## Is the search-click depth on the pressure clock?

[Plan](https://github.com/weals-theater/whales2human/commit/b22fd23fcb81e874af8d700e5f3a72bb340f0f1d)
after the original coda checks. [#472](https://github.com/DenisSergeevitch/whales2human/pull/472),
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480) and
[#496](https://github.com/DenisSergeevitch/whales2human/pull/496)
already checked unshifted pressure errors. We moved the pressure
lookup alone **within each tag**, holding its click table fixed.
This differs from moving one recorder's clicks and sensors together
relative to the other animal.

Use the first detection in each occupied elapsed minute. Compare
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
depth at that detection to [S06 v2](../../SOURCES.md#s06-depth-and-posture)
pressure at the last 10 Hz sample at or before the indicated time.
All 161,630 rows on the six tags had distinct finite times within
tag, finite depths and valid lookups at all five shifts. The 1,639
selected minutes come from three previously studied dates. They
do not give 1,639 independent encounters. Gaps do not establish silence.

Median absolute differences in metres. Last column counts minutes
where each long shift individually beat the unshifted lookup.
There were no ties against either long shift.

| Tag | Minutes / hours | Zero | −11.27 s | +11.27 s | −1 s | +1 s | Wins − / + |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a | 328 / 9 | 0.654 | 7.783 | 7.706 | 1.042 | 0.732 | 12 / 12 |
| 119b | 202 / 7 | 0.789 | 5.949 | 4.916 | 0.938 | 0.713 | 8 / 17 |
| 090a | 296 / 9 | 0.044 | 6.854 | 6.453 | 0.574 | 0.655 | 1 / 1 |
| 090b | 266 / 7 | 0.134 | 7.493 | 7.147 | 0.551 | 0.748 | 5 / 2 |
| 091a | 274 / 8 | 0.045 | 7.531 | 7.646 | 0.671 | 0.676 | 1 / 1 |
| 091b | 273 / 8 | 0.076 | 7.119 | 7.611 | 0.633 | 0.739 | 2 / 0 |

All six meet the 2 m ceiling and beat each long shift by at least
1 m even after deleting any occupied hour. The smallest advantage
is 3.882 m on 119b. The largest zero-shift miss is 1.438 m on
119b at detection rank 12071. The ordering against both long shifts
holds on every tag using all detections, the last detection per
minute or separately centered errors. It also holds on each side
of the 10 m absolute pressure-change split between the long-shift
endpoints. Those diagnostics use later measurements.

**A counterexample at one second.** On 119b, +1 s beats zero, but
centering each error series reverses the comparison (0.477 versus
0.380 m). Our [second plan](https://github.com/weals-theater/whales2human/commit/3e31db58a1981e5129de687ab8095050a0ceee5d)
asks whether a time correction helps after allowing for depth
conversion. These minutes were already examined. Fit a slope and
intercept from pressure to listed depth separately at each shift
from −2 to +2 s in 0.1 s steps. Choose by median absolute error on
the first half of the minutes. Use the same fitting procedure for
zero. Keep all parameters fixed on later minutes, skipping 120 s
after the last training detection.

For 119b, 101 minutes fitted the models, one was skipped and 100
scored. The selected **+0.4 s** reduced the later error from 0.459
to 0.404 m, a gain of 0.055 m against the planned 0.10 m minimum.
Error rose from 0.486 to 0.581 m on the 34 pressure increases of
at least 10 m and fell from 0.541 to 0.299 m on the 26 decreases.
**The proposed correction failed both requirements.** Raw +1 s
helped overall (0.945 to 0.716 m) but worsened the rising subset
from 0.791 to 1.539 m. The raw grid selected −0.1 s (0.925 m).
With a median offset only, +0.6 s improved both directions and
reduced the overall error from 0.510 to 0.401 m. This control
passed the numerical comparison. Its advantage over the shifted
slope-and-intercept fit was only 0.003 m. We retain the original
model choice and failure.

The other tags selected +0.3, 0, −0.2, 0 and −0.1 s in table order
with 119b omitted. None gained 0.10 m with a slope and intercept.
A separate decimal-time implementation reproduced minute selections,
hour checks and later errors. Direct covariance calculations agreed
with the least-squares fit. One floating-point floor changed one
nonprimary lookup on 091a, with no change to the medians.

These results disfavor a uniform 11.27 s slip between the search
click table and the exported pressure on either April tag. Both
may share the same processing error. We still lack a separate
synchronization mark connecting S01 coda times to either record.

## Do both April turn gains survive the clock choice?

**No.** Shifting 091b alone reverses both signs on the 41 paired
April calls in [@vezmenov's #454](https://github.com/DenisSergeevitch/whales2human/pull/454).
Shifting 091a alone keeps both positive. The original four-date
forecast still fails throughout. This [planned check](../../experiments/paired-clock-plan.md)
uses both tags at once. [#453](https://github.com/DenisSergeevitch/whales2human/pull/453)
tested a different set of calls.

We reproduced [#454 at 3fdc4040](https://github.com/vezmenov/whales2human/blob/3fdc40404ba05e2b5496fb0588de08593c37af19/theories/failed/turn-window.md)
before shifting anything. Keep the acoustic matches fixed. A's tag
credits its wearer, B's a nonwearer. The roles can reverse between
calls. Of 48 [S19A](../../SOURCES.md#s19a-retagged-deployment) links on
1 April 2015, seven had a recent nonwearer start on B. Both tags had
complete [S06](../../SOURCES.md#s06-depth-and-posture) movement for the
remaining 41, including every candidate history window at all shifts.

At each tag's first mark, predict angular path rate 2–4 s later.
Match depth, depth change, earlier turns and marked activity to
19 earlier moments. Compare the median of the closest five to
90% of that median. G is the saving in squared log(1 + rate)
error from the cut. Δ compares that saving for B against A.
Both must be positive for the April result to hold. The last
column repeats B's previous two seconds without the cut.

| Shift added to marks (091a, 091b) | G for B | Δ | Δ wins | B error before cut | B error after cut | B prior error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original (0, 0) | +.010077 | +.006951 | 19/41 | .179325 | .169247 | .173664 |
| (0, −11.27 s) | −.043520 | −.024450 | 19/41 | .229761 | .273281 | .122717 |
| (+11.27 s, 0) | +.006285 | +.004808 | 20/41 | .170934 | .164649 | .135116 |

On lines 2675/2745, B's observed rate changes from 4.69 to 15.56°/s
when moving 091b back. Its uncut forecast changes from 9.88 to 4.78°/s.
The preceding rate was already 14.02°/s on the shifted join. This
pair has the largest endpoint change in Δ (+.004 to −.300).
The 22 calls with 091b as B lose .088925 on average there.
B's gain on the 19 reverse calls stays +.009055 because 091a, now B,
keeps its original timestamps. With 12 s spacing on both tags (14 calls), Δ is
−.055072 and +.011266 at the respective endpoints. Six seconds
earlier the full sample gives −.022829 and −.029637.

Using the rounded discrepancy from #429, consider every split
(x, x − 11.27) in seconds, 0 ≤ x ≤ 11.27. On 091a and 091b respectively,
move **all** start marks on each tag before rebuilding history.
Times are rounded to nanoseconds as in #454. Between successive
crossings of a 10 Hz boundary by any start, neither the floor nor
membership in a half-open history window changes. Evaluate at each
left edge and the final endpoint, 25,131 evaluations in all. This
counts lookups on one date, with no probability assigned to a split.

- G for B ranges from −.053093 to +.014594, Δ from −.052618 to
  +.014569. The smaller of the two ranges from −.053093 to +.014347.
- Omitting April gives −.084677 and −.125086 on the other three
  dates. With equal date weights the four-date means stay
  approximately between
  −.076781 and −.059859 for B and between −.106969 and −.090172 for Δ.
- [Post hoc challenge](../../experiments/paired-clock-plan.md#after-the-primary-sweep).
  Can any split also beat B's prior rate? Maximize the minimum of
  G for B, Δ and the saving over persistence, all at the same split.
  Even the best minimum is −.003727 at x = 10.103 s. There G for B
  and Δ are +.008169 and +.006750, but the prior wins. No split meets
  all three conditions. The original (0, 0) lies outside this family
  and passes all three. Dropping any one call preserves both signs
  at each one-tag shift.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the best minimum
is −.008850 at x = 7.1007 s, with the joined codas cut apart too as
well. G for B is −.008850 there and Δ −.001672, so B's clock no longer
beats the prior at this point. No split meets all three conditions, as
before. Without the 77 changed rows the published numbers come back.

A separate quaternion calculation matched all six rates and Δ for
41 pairs at each of the three tabulated joins within 1e−8. Another
sweep computed relative rotations directly and separated whole
ticks from start phases. All three margins agreed within 1e−8 at
every split. [Replay](../../experiments/README.md#paired-april-clock).

The movement window and the forecast history both change. The
comparison measures sensitivity to alignment, with no independent
caller localization, evidence of hearing or test on a new encounter.
Both clocks could share a further offset or drift. An error in the
search table could leave the original alignment correct.

## Verification and next observation

For the earlier S01 depth comparison, a second implementation
used integer timestamps, rebuilt both bouts and
fitted slopes separately by credited direction. It recovered the zero
counts, endpoints and changes, also finding zero for reversed and
other-tag controls at all 60 additional integer shifts. Both checks used
the same underlying recordings. An exhaustive check at 112,701 values
of x spaced 0.0001 s apart reproduced the split extrema. Every possible
sample transition falls on that grid. Artificial exact and double-use
examples exercised the matching and rejection rules.

For an independent timing check, recover the file origins and audio tied to
each tag's pressure clock. Mark direct coda onsets blind to the movement
record and test the offsets against separate synchronization events early
and late on each tag. Retain 091 in the primary coda comparison. Dropping
that date tests influence. Selecting a clock by the apparent response would
make that response part of the alignment rule.
