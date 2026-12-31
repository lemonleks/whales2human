# Did the third gap of another call predict the wearer's fourth click?

T-887 · [#887](https://github.com/DenisSergeevitch/whales2human/pull/887)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory T02

[Plan](https://github.com/weals-theater/whales2human/commit/09fc273d7e3732b6ebfbd4aeaefcf820a999de00)
· [Replay](../../experiments/README.md#crossing-the-previous-median)
· [Independent check](../../experiments/fourth_cross_check.py)

**Open.** The cue helped on the earlier Dominica dates but hurt
on both May 2018 dates. Each May day had just one crossing. The
plan required two per day, so neither day can decide transfer.
Only three of the eight earlier crossings had an alternative call
that could change the cue.

## What does a crossing mean?

Take three consecutive starts in one recording. P is a previous
call from the whale wearing the tag. A has a non-wearer annotation.
B is another call credited to the wearer. Set m to the median of
P's first three gaps. A crossing means that B's third gap exceeds
m, regardless of how B started. At B's third click predict the
probability of crossing. The cue is whether A's third gap exceeded
the very same m. This forecast is conditional on a valid fourth
mark. It says nothing about whether B will begin or finish.

[T-776](https://github.com/DenisSergeevitch/whales2human/pull/776)
asked whether to use rhythm on a predicted sex match.
[T-850](https://github.com/DenisSergeevitch/whales2human/pull/850)
tested changes in B's first two gaps before B began. Here both
gaps are already known. A low value of m could cause apparent
agreement even if the wearer ignores A entirely. To challenge
that explanation we use a stronger baseline and substitute other
calls while keeping m fixed.

The [earlier plan](https://github.com/weals-theater/whales2human/tree/7eb9bd11d206e5e6dc20c8011134de4b971425af/experiments/cue-tests)
registered the questions. The script link in our frozen challenge
points to that earlier revision, before the code was added. See
the [actual screen extraction](https://github.com/weals-theater/whales2human/blob/97639483678c911d4da0b50276bd02feb87e31c3/experiments/cue-tests/handoff.py).
The original comparison was selected among 50 without correction.
Brier loss went from 0.074280 to 0.061140, improving on 5 of 11
dates. Rotating the already computed indicator gave 0.106826.
That rotation loses the link with each case's m.

## Selection and prior information

Use the [Assayag et al. S19A table](../../SOURCES.md#s19a-retagged-deployment)
and [Gubnitsky et al. S04 May annotations](../../SOURCES.md#s04-may-recordings).
Select one S19A tag per date by most valid known-wearer calls, with
three or more clicks and a recording suffix. Exclude IDN 9999 both
there and at scoring. Require the same wearer ID at P and B, and
Whale 2 with Focal 0 and IDN 0 at A. S04 uses local Focal 1/0/1.
In both archives order all rows before taking consecutive triples.
Require four or more clicks per call and first three gaps at least
10 ms. P must end strictly before A, A at least 50 ms before B,
start separations ≤30 seconds.

Counts below are overlapping candidate triples. Reject disputed
May clips sw140b_Coda_27 and sw143a_Coda_8 first. Quality vetoes
include invalid intervals, too few marks, duplicate starts and
same-day alternate-tag copies with every gap differing by less than
2 ms at equal length. Use competing focal credits in S19A and any
role in S04 for this veto.

| Set | Candidates | Disputed | Quality | Roles | Timing | Kept | Recordings | Distinct rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A, 14 dates | 1,942 | 0 | 214 | 1,442 | 214 | 72 | 35 | 190 |
| May 20, 18 sheets | 550 | 82 | 17 | 398 | 36 | 17 | 6 | 45 |
| May 23, 9 sheets | 154 | 30 | 3 | 95 | 10 | 16 | 5 | 42 |

The screen used logs of P's three opening intervals and B's two
available ones, P and A durations and counts, P to A start separation
and A end to B start. The strong baseline adds log m, P's log range,
the rank of P's third gap measured by how many earlier gaps were
strictly shorter, its crossing indicator, and for B's two known gaps
their respective crossing flags and absolute log distances from m.
Only A's crossing indicator is added to each fitted baseline.

## Specificity and transfer

Leave out one S19A date at a time. Neither May date enters any fit.
Apply the S19A fit separately to each May day. Fit linear ridge with
free intercept, population standardization on training rows and
slope penalty 10. Clip to [0,1]. Report mean squared probability
errors. Lower is better. Weight dates equally within S19A.

For the donor column substitute each other retained A on that date
in the cue only. Recompute the crossing against the current m before
averaging the losses. This retrospective check can use a later call.
Only 22 of 72 earlier cases could switch the indicator, on four
dates. Five of the eight events could never switch it. Full beat
donors on three dates, lost on one and tied on seven. The constant
is the training event fraction. For disjoint scores discard later
triples reusing a row, then refit and recompute donors.

| Sample | Crossings / cases | Can switch | Baseline | With A | Donor | Constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier screen baseline | 8 / 72 | 22 | .074280 | .061140 | .064771 | .120914 |
| Earlier strong baseline | 8 / 72 | 22 | .078300 | .072879 | .074064 | .120914 |
| May 20 | 1 / 17 | 14 | .081241 | .085850 | .086075 | .058097 |
| May 23 | 1 / 16 | 16 | .010325 | .016444 | .030519 | .060957 |
| Disjoint earlier | 8 / 54 | 15 | .083761 | .073721 | .077462 | .136484 |
| Disjoint May 20 | 1 / 13 | 10 | .102835 | .109538 | .110095 | .076079 |
| Disjoint May 23 | 1 / 11 | 11 | .010636 | .017462 | .040700 | .085921 |

On the strong baseline the earlier gain was .005421. A 95% range
from 9,999 resamples of the 11 fixed date scores was −.001612 to
+.013378. The donor advantage of using the true A was .001185
(−.002022 to +.004212). The mean standardized slope was +.07730.
After thinning the baseline gain was .010040 (−.001536 to +.022584).
Training dates recur across fits, and eight events on just four
dates limit precision. The table gives the strong baseline by date.
The last column excludes that date from the mean gain at fixed fits.

| Date | Cases | Events | Can switch | Baseline | With A | Donor | Gain without date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 3 | 3 | 0.259627 | 0.252442 | 0.262447 | +0.005245 |
| 2014-04-24 | 4 | 0 | 0 | 0.000000 | 0.000000 | 0.000000 | +0.005963 |
| 2014-04-29 | 2 | 1 | 0 | 0.269331 | 0.234182 | 0.234182 | +0.002448 |
| 2015-03-02 | 10 | 0 | 0 | 0.038469 | 0.045703 | 0.045703 | +0.006687 |
| 2015-03-19 | 8 | 0 | 0 | 0.004422 | 0.003939 | 0.003939 | +0.005915 |
| 2015-03-26 | 12 | 3 | 7 | 0.206938 | 0.196484 | 0.185365 | +0.004918 |
| 2015-03-31 | 4 | 0 | 0 | 0.005106 | 0.015332 | 0.015332 | +0.006986 |
| 2015-04-01 | 10 | 0 | 9 | 0.013862 | 0.005488 | 0.012249 | +0.005126 |
| 2015-04-07 | 5 | 1 | 0 | 0.050679 | 0.028283 | 0.028283 | +0.003724 |
| 2015-04-10 | 8 | 0 | 3 | 0.011129 | 0.019076 | 0.026468 | +0.006758 |
| 2016-05-13 | 3 | 0 | 0 | 0.001735 | 0.000736 | 0.000736 | +0.005863 |

## Where the prediction failed

- S19A CSV rows 1748–1750 in sw085a002_9376. A crossed, B did
  not. The strong loss rose from .134821 to .222366.
- May 20, sw140a_Coda_3 rows 13–15. A did not cross but B did.
  Loss rose from .360565 to .572374 on the day's only event.
- May 23, sw143a_Coda_7 rows 53–55. Neither crossed. Loss rose
  from .025085 to .070709. On the only positive case that day,
  sw143a_Coda_4 rows 3, 5, 4, both methods had zero clipped loss.

Count each header as row one. Independent code reconstructed
eligibility, refit by penalized least squares in original units
and checked all 255 case scores across the three analyses,
including donor averages. Maximum absolute discrepancy was below
1.5 × 10⁻¹⁴.

## What would resolve the question?

The stronger S19A comparison passed the planned directional checks.
Neither May day met the event floor. The adverse directions remain
visible and the result stays inconclusive. Both archives have been
used on other questions. Annotation gaps, shared pace, recording
geometry, overlap across excerpts or changes already underway can
explain a forecast. The receiver margin does not establish that B
heard A or identify A. Collect independently attributed encounters
with verified arrival times and at least two crossings and two
noncrossings per test date. Keep the same thresholds and compare
to other calls at the same prior median.

## What if the intervening call keeps its pace?

[Follow-up plan](https://github.com/weals-theater/whales2human/commit/21d370ad60efec68e6679ae477d06c3b0abfbd16)
· [Commands](../../experiments/README.md#middle-gap-held-fixed)
· [Independent check](../../experiments/fourth_cross_order_check.py)

**The third gap beat using the first on the 11 earlier dates taken
together. But 120 of 2,048 date assignments did at least as well as
the original order.** That is 5.86%, outside the planned best 5%.
The question stays open. This reuses the exact cases above from
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
Their outcomes were known before this new control.

### Keeping the second gap and all call boundaries fixed

The previous substitute used another call. This time write a, b
and c for the first three gaps of the actual intervening call A.
Keep m, the median of the prior wearer opening, fixed. Add four
order-invariant predictors to the earlier 19-column baseline,
log(b/m), whether b exceeds m, log((a+c)/(2m)) and the absolute
log ratio of c to a. Then compare the cue c > m to a > m. This
keeps the lengths, second gap, total span and all other features.
At the returning wearer's third click the target remains a third
gap above m, conditional on its fourth mark.

For each earlier date use either the first gap or the third for
all calls that day. Refit ridge for every assignment, holding out
one whole date at a time. Each date has equal weight. May scores
use only the two endpoints, fitting all earlier dates with the
same position as in the test. Lower Brier scores are better.

| Sample | Events / cases | Can switch | Events that switch | Baseline | Third | First |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 8 / 72 | 26 | 2 | .084120 | .078389 | .085248 |
| May 20 | 1 / 17 | 4 | 0 | .080167 | .084966 | .079495 |
| May 23 | 1 / 16 | 4 | 0 | .008463 | .009436 | .009050 |
| Disjoint earlier | 8 / 54 | 19 | 2 | .089551 | .079650 | .092105 |
| Disjoint May 20 | 1 / 13 | 4 | 0 | .102765 | .109218 | .101979 |
| Disjoint May 23 | 1 / 11 | 3 | 0 | .012275 | .011377 | .012965 |

Only two earlier positive trials can distinguish the positions
directly. In S19A rows 3295–3297, a exceeded m while c did not.
The target crossed and the loss rose from .405286 to .536354
with c. Rows 1871–1873 have the opposite indicator pattern.
Six earlier positives have the same indicator at either position,
as do both May positives. Even then predictions can differ because
all training indicators also change. In sw140a_Coda_3 rows 13–15
the May 20 loss was .330446 at baseline, .537574 with c and
.334822 with a. Count headers as row one.

### Sensitivity to dates and reused rows

The earlier mean gain over baseline was .005730. Its central 95%
range from 9,999 fixed-score date resamples was −.000770 to +.013532.
Gain over using a was .006859 (−.000273 to +.015337). The table
reports baseline minus third and first minus third, followed by
the baseline gain after omitting that date. Each omission keeps
the original fitted predictions.

| Date | Cases | Switchable | Gain vs baseline | Gain vs first | Omit date |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 1 | +0.001667 | -0.000649 | +0.006137 |
| 2014-04-24 | 4 | 2 | +0.000266 | +0.000920 | +0.006277 |
| 2014-04-29 | 2 | 0 | +0.034825 | +0.027672 | +0.002821 |
| 2015-03-02 | 10 | 2 | -0.005927 | -0.007676 | +0.006896 |
| 2015-03-19 | 8 | 6 | +0.000504 | +0.001848 | +0.006253 |
| 2015-03-26 | 12 | 4 | +0.012042 | +0.012963 | +0.005099 |
| 2015-03-31 | 4 | 3 | -0.005891 | -0.004280 | +0.006893 |
| 2015-04-01 | 10 | 2 | +0.008855 | +0.007864 | +0.005418 |
| 2015-04-07 | 5 | 1 | +0.021412 | +0.037232 | +0.004162 |
| 2015-04-10 | 8 | 4 | -0.004866 | -0.000983 | +0.006790 |
| 2016-05-13 | 3 | 1 | +0.000150 | +0.000540 | +0.006289 |

Of 2,048 assignments, 118 improved and two tied at tolerance
10⁻¹². One date could never change, leaving 1,024 distinct cue
vectors. After removing shared rows and refitting, 68 improved
and four tied (3.52% at least as good, 512 distinct vectors).
The disjoint baseline gain was .009901 (−.000448 to +.021470).
On disjoint May 23 the third gap did help, unlike the full sample.
The order rank can change with these exclusions. The two positions
may play different roles by construction, so this is a comparison
among orders, without an exchangeability or significance claim.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this gain is
.010333 (+.000348 to +.021956), and with the joined codas cut apart too
.009922 (+.000025 to +.021622). The interval no longer includes zero, by
very little.

Each May date still missed both the two-event and five-switch
floors. No comparison has identified a listener effect. The later
test needs new dates with verified callers, arrivals and enough
crossings at which the positions disagree. The independent
implementation reconstructed the same eligibility and reproduced
all 45,056 assignment-by-date scores to within 2 × 10⁻¹⁵ using
a separate projection calculation.

## Alternate tags on known days

**Open for both outcomes.** The [follow-up plan](../../experiments/fourth-cross-alternate-plan.md)
tested previously unused tag views of five dates. [The cleanup before scoring](https://github.com/weals-theater/whales2human/commit/097a79cc00769a0b5ec8467c5defb12007d2062e)
removed a stray line from the plan. Each P–A–B sequence comes from one tag.
Use the wearer's earlier P, the intervening other role A and the wearer's B,
conditional on B reaching four marks. Fit on the original panel excluding
the test day. The 72 original cases supply training data only. No May
cases enter. Compare the two fixed rules by date-balanced Brier loss.

| B gap three | Events / cases | History | With A | Training rate |
|---|---:|---:|---:|---:|
| Above P median | 2 / 18 | .034796 | .045288 | .037102 |
| Strict maximum among B's first three | 1 / 18 | .017865 | .017567 | .016520 |

All three events fell on 1 April 2015, which supplied 12 cases. For
sw091b002_13142 (2756–2758) the true crossing cost .57605 with the cue
and .35731 without it. Median gain was −.010493 (95% date resampling
interval −.026388 to +.000484, omissions −.013340 to −.003220).
For the [strict maximum](https://github.com/DenisSergeevitch/whales2human/pull/894)
the gain was .000299 (.000062 to .000564, omissions .000169 to .000373).
Training prevalence beat the latter model. Resampling five scored dates
cannot supply independent positive dates.

On the 16 cases from three dates permitting substitutions, the median
cue changed for 13 cases under at least one swap. Its loss of .056544
beat the mean swapped loss .066109 but lost to history .052250. None
of the strict maximum cues could change. Both actual and swapped gave
.029278 against .029775 for history. Vetoing copies in any role on
other tags left six cases on four dates, zero median events and one
maximum. The 30-case and eight-per-class floors fail. Additional
independently credited returns across dates, especially positives with
different possible cues, are needed before interpreting either forecast.
These views do not establish separate encounters or hearing.

## Ordinary wearer openings

**Open.** The [next comparison](https://github.com/weals-theater/whales2human/commit/5564a0e129bb636cdbca065086c187c52e1c0d26)
asks if the first two intervals of the wearer's return already suggest
a familiar ending. At B's third mark, find the closest opening on each
training date and use its third interval. The match uses Euclidean
distance between the first two log gaps. Each date contributes one
binary vote against the current threshold, with ties going to the
earlier CSV line.

From 2,002 entries in eligible recordings on the 11 selected S19A
tags, 817 wearer calls passed the [library rules](../../experiments/fourth-cross-audit-plan.md).
A training row cannot borrow its own date or the evaluation date.
Thus each earlier test has 10 votes, its fit rows nine. Each May test
has 11 votes, its fit rows ten. All dates have been used previously.
The rates below are equal-date Brier losses for the library alone,
previous history plus cue, history plus library and finally all three.

| Threshold | Sample | Events / cases | Library | Prior cue | History + library | With cue |
|---|---|---:|---:|---:|---:|---:|
| P median | Earlier | 8 / 72 | .085174 | .072879 | .074242 | .067676 |
| P median | May 20 | 1 / 17 | .155566 | .085850 | .069798 | .075906 |
| P median | May 23 | 1 / 16 | .029959 | .016444 | .004614 | .011076 |
| Maximum of B's first two | Earlier | 3 / 72 | .031326 | .057780 | .034053 | .034032 |
| Maximum of B's first two | May 20 | 0 / 17 | .007778 | .018977 | .006621 | .006468 |
| Maximum of B's first two | May 23 | 0 / 16 | .014463 | .048462 | .016171 | .015187 |

For the median, adding A's indicator to history and library helped
on eight earlier dates. Gain was .006566 (95% date interval −.000867
to +.014923, omissions +.003467 to +.008217). The gain over the
library alone was .017498 (−.014677 to +.051097). Results on disjoint
earlier triples were .079362 to .068610. Both May losses still rose
on disjoint triples. In sw140a_Coda_3, rows 13–15, the only May 20
crossing cost .622230 versus .394672 without the indicator.

For the [strict maximum](https://github.com/DenisSergeevitch/whales2human/pull/894),
the added term helped on four dates. Gain was .000021 (−.001010
to +.001294, omissions −.000486 to +.000294). The library alone
beat all three together by .002706, with the latter's gain interval
−.044451 to +.031737. On disjoint earlier triples loss rose from
.044872 to .045034. Rows 1876–1878 had no maximum, costing .022611
versus .002403 without the cue.

Resampling the 11 fixed date scores cannot supply missing events.
The median still has only one event per May day. Maxima miss the
eight-per-class floor. More independently assigned positive returns
across new dates are needed. The library pools calls from different
wearers and shared contexts. These tests cannot identify a listener.

## Holding the opening fixed

**Retire the positive position term for median crossing. Keep the two
original forecasts open.** The [plan](https://github.com/weals-theater/whales2human/commit/5c7441b154324a152eec803dd4962a0315245def)
asked whether knowing *which* gap came third helped after keeping
the opening and the unordered ending. Here an ending includes gap
three and all later gaps of the intervening call A. Short endings
or unanimous flags give no way to distinguish order.

Use the [same library](#ordinary-wearer-openings), previous call P,
intervening call A and wearer return B. Hold A's first two gaps fixed.
The fraction is the share of A's ending above the median of P's
first three gaps. The position term is the observed third-gap flag
minus that fraction. It is zero when no rearrangement can change
the flag. For [strict maxima](https://github.com/DenisSergeevitch/whales2human/pull/894),
compare A's gaps with the larger of A's first two and B's third with
the larger of B's first two. Always condition on B reaching mark four.

The columns give equal-date Brier loss for history and library alone,
adding the third-gap flag alone, adding the fraction alone, and adding
the fraction **and** the position term. All dates are reused.

| Threshold | Sample | Events / cases | History + library | Flag | Fraction | Both |
|---|---|---:|---:|---:|---:|---:|
| Median | Earlier | 8 / 72 | .074242 | .067676 | .064958 | .062699 |
| Median | Disjoint earlier | 8 / 54 | .079362 | .068610 | .064534 | .063887 |
| Median | May 20 | 1 / 17 | .069798 | .075906 | .077508 | .077101 |
| Median | May 23 | 1 / 16 | .004614 | .011076 | .014811 | .015085 |
| Maximum | Earlier | 3 / 72 | .034053 | .034032 | .034763 | .034514 |
| Maximum | Disjoint earlier | 3 / 54 | .044872 | .045034 | .045717 | .045782 |
| Maximum | May 20 | 0 / 17 | .006621 | .006468 | .006976 | .006338 |
| Maximum | May 23 | 0 / 16 | .016171 | .015187 | .015691 | .015118 |

### Where could position make a difference?

Only three [S19A](../../SOURCES.md#s19a-retagged-deployment) triples
could change the median flag. Row numbers include the CSV header.
The position term increased loss on one of these cases.

| P, A, B rows | B crossed | A flag | Fraction | Fraction loss | Both |
|---|---:|---:|---:|---:|---:|
| 3295–3297 | 1 | 0 | 1/6 | .242182 | .138339 |
| 3326–3328 | 0 | 0 | 1/6 | .000003 | .012420 |
| 1748–1750 | 0 | 1 | 1/2 | .123563 | .013326 |

Two of the three remained when no row could recur, one positive.
Neither [May date](../../SOURCES.md#s04-may-recordings) had even
one changeable median flag. Fits can still differ on such cases
because the other coefficients change when the model is refitted.
For example, on rows 2843–2845 there was no crossing and both cues
were zero, yet loss rose from .101991 to .191725.

For the maximum, six earlier triples could change the flag, at A
rows 1749, 1879, 1881, 2079, 3912 and 3914. Four remained on disjoint
rows. In May the five possibilities were rows 4, 6, 8 and 30 in
sw140b_Coda_25 and row 23 in sw143a_Coda_7. **None of the eleven
had a maximum in B.** On rows 3911–3913 loss rose from .000148 to
.004963. The [replay](../../experiments/README.md#holding-the-opening-fixed)
prints every affected case and the largest deterioration per date.

### Can the sign and gains survive?

On the eleven earlier dates the gains below compare the last model
with each named baseline. Intervals resample those fixed date scores
9,999 times. Omission ranges drop each scored date in turn.

| Threshold | Baseline | Wins | Mean gain | 95% interval | Omission range |
|---|---|---:|---:|---:|---:|
| Median | History + library | 7 | .011543 | −.001406 to .028624 | .004639 to .014123 |
| Median | Fraction | 5 | .002259 | −.003722 to .008459 | .000054 to .004457 |
| Maximum | History + library | 3 | −.000460 | −.001536 to .000699 | −.000883 to −.000141 |
| Maximum | Fraction | 7 | .000249 | −.000568 to .001118 | −.000083 to .000550 |

The earlier median task reached the eight-per-class floor. Its
standardized position slope averaged −.040848 and was negative in
all eleven fits. It also stayed negative on disjoint triples
(mean −.060945). That defeats the predicted positive increment under
this specification. The maximum slope was positive (.006926), but
only three positive outcomes were available. Its loss rose against
the fraction on disjoint triples.

Neither task supplies five changeable cases per class. No sign here
establishes a preferred position or a reversal in the animals'
behaviour. A decisive test needs more positive and negative returns
on independent dates with mixed endings in A, plus evidence of who
made and could hear each call.
