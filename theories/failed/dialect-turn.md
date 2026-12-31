# T-329 · Does a regional click rhythm predict a turn?

**Retire this forecast.** The order of long gaps distinguished two sets
of Caribbean and Pacific recordings. Near Dominica, adding that order
to the tagged whale's recent movement, local activity and the lengths
of the gaps **raised** five-second prediction error by 0.46%. It helped
261 times and hurt 311 times across seven dates. On all seven dates
the order helped estimate movement **before** the clicks.

[Plan before scoring](https://github.com/Waland2/whales2human/blob/1e5c9ffc90e5e2e43baf15a4e45b814d20dd4c31/experiments/dialect-turn-plan.md)
· [Decisions and corrections](../../experiments/dialect-turn-plan.md)
· [Replay and all misses](../../experiments/README.md#t-329-regional-rhythm-and-turning)
· [#329](https://github.com/DenisSergeevitch/whales2human/pull/329)
· @Waland2 with OpenAI Codex · exploratory

## What sounded local?

Five clicks have four gaps. Call the order **12** if the first two
gaps are the long ones, **34** if the last two are. Allow all six pairs
of positions. To resolve a pair, the longer gaps must sum to at least
1.4 times the shorter pair and the middle ranks must differ by at least
2 ms. Use the opening even if the call continues. Keep four gaps of
15–1,000 ms each. Collapse identical openings on the same date within
each regional archive.

For each pair, compute its share of *all* retained openings each day,
then average days equally. Subtract the Pacific share from the
Dominica share. Give an unresolved order zero. The first two long gaps
scored +.4622 (47.95% vs 1.73%), the last two −.2076 (3.16% vs 23.92%).
These weights came entirely from recordings predating the movement test.

| Role and source | Calls / clicks | Short / invalid / repeat | Openings / dates | Order 12 | Order 34 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fit · Dominica 2005–12 [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) | 4,930 / 26,369 | 550 / 12 / 2 | 4,366 / 80 | 2,041 | 100 |
| Fit · Pacific before 2014 [Hersh et al., S02](../../SOURCES.md#s02-pacific-codas) | 23,275 / 129,789 | 7,218 / 49 / 59 | 15,949 / 217 | 230 | 2,761 |
| Check · Caribbean 2019–20 [Vachon et al., S28V](../../SOURCES.md#s28v-caribbean-codas) | 6,181 / 34,728 | 588 / 5 / 0 | 5,588 / 57 | 1,943 | 279 |
| Check · Galápagos 2023 [Beguš, S03](../../SOURCES.md#s03-galapagos-codas) | 687 / 3,597 | 302 / 6 / 0 | 379 / 23 | 22 | 222 |

On the two check archives the mean score was **+.16373 vs −.10517**.
The difference stayed positive after removing any single date
(+.26357 to +.28128). Restricting the checks to exactly five clicks
gave +.32415 difference across 3,940 openings on 55 dates and 175
on 23 dates. The score separates these archives. Sampling, annotation
and the mix of social groups could all contribute. It cannot assign a
caller to a clan or say whether the tagged whale knows this rhythm.

## What did the tagged whale do next?

[W03](../../discoveries/paired-starts.md) makes arrival time important.
The [regional vocal test](https://github.com/DenisSergeevitch/whales2human/pull/204)
often saw a whale repeat its own rhythm. Here a separate sensor tracks
movement. [#13](https://github.com/DenisSergeevitch/whales2human/pull/13)
and [#39](https://github.com/DenisSergeevitch/whales2human/pull/39)
examined net turns. Here a 10° turn followed by a 10° return
contributes 20° if sampled at the bend.

At the fifth marked arrival from another voice A on whale B's tag, I
predicted **more** turning by B after higher scores. Shared activity
could already have changed both whales' behavior. I compared three
forecasts on exactly the same calls.

1. Repeat B's last five seconds of turning.
2. Fit B's previous one second, five seconds and preceding five seconds
   of turning, current depth and pitch and their five-second changes,
   starts by B and others in the last ten seconds, the sorted lengths
   of A's four gaps, their total span and whether an order resolves.
3. Add just the regional score. This gives the order a chance to help
   even when the lengths themselves are already known.

Use pitch and heading from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
at the last sample at or before arrival and each of the next five
whole seconds relative to it. Sum the five angles between successive
forward directions in 3D. This misses motion between samples and can
include tag motion. Use natural logs of gap lengths and span, and
log(1 + degrees) for turning. Fit ridge regression per call with
training means and scales, free intercept and penalty 10. Hold out
each entire development date. Average squared log errors within date
and then across dates. Positive saving means lower error with order.

With at least 100 calls, five dates and three dates with varying scores,
a nonpositive saving or fitted slope retires the rule. A candidate
needed at least 1% lower error and the [other checks](../../experiments/dialect-turn-plan.md#challenges-and-stopping).
Six of seven dates varied. The slope was positive (+.06211 per training
standard deviation), but the error rose on four dates.

| Development date · tag | Calls / recordings | 12 | Improved | Context | + order | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 9 / 1 | 1 | 5 | .15708 | .15536 | +.00172 |
| 2014-04-24 · 114b | 12 / 3 | 12 | 3 | .17162 | .17813 | −.00651 |
| 2014-04-29 · 119b | 18 / 3 | 13 | 9 | .48547 | .48354 | +.00193 |
| 2015-03-02 · 061b | 273 / 15 | 221 | 127 | .21763 | .21787 | −.00024 |
| 2015-03-19 · 078a | 47 / 7 | 38 | 13 | .15570 | .15982 | −.00413 |
| 2015-03-26 · 085a | 111 / 21 | 86 | 54 | .17157 | .17360 | −.00203 |
| 2015-03-31 · 090b | 102 / 19 | 75 | 50 | .18684 | .18464 | +.00219 |
| **Seven dates** | **572 / 69** | **446** | **261** | **.22084** | **.22185** | **−.00101** |

Repeating B's last turn scored .23679. Mean absolute error rose from
6.25° to 6.28° with order. Flipping signs of the seven daily savings
gave at least the observed mean in 103/128 arrangements. These are
descriptive comparisons because the training folds overlap.
Leaving out each date and refitting gave savings from −.001970
(without the busiest day, March 2) to +.000069 (without April 24,
when every opening scored the same). A small benefit remains possible.

Two isolated **34** examples both passed the pulse and low-motion
checks below. In [S01](../../SOURCES.md#s01-dominica-dialogues) row
3558 on 119b, order lowered the forecast from 13.97° to 11.82° and B
turned 4.67°. In row 1345 on 078a, it lowered 12.97° to 10.27° but
B turned **18.37°**. The common **12** also missed in row 1839 on
085a, raising 10.56° to 11.79° against 7.44°. Rows count the header.

## Could a different explanation do better?

- **Shared activity.** Keep the acoustic information fixed and move
  both motion history and outcome ten seconds earlier. Even the
  longest eligible opening lasts only four seconds, so the outcome
  ends before the first click. This retrospective estimate improved
  on all seven dates (.24498 to .23628, slope −.10555). The saving
  remained +.00191 to +.01146 on refitting without each date, +.00540
  after removing the largest contributor (sw119b001_1690) from scoring,
  and +.00450 in 105 cases with no marked start during that interval.
  The earlier association also failed to transfer. It warns how easily
  a relation to movement can appear with the time order reversed.
- **Place the same scores elsewhere.** Rotate within each tag and
  recording, refit 999 times and count equal or larger savings, adding
  one to numerator and denominator. For future / earlier movement the
  fractions were .454 / .011 (377 movable calls), or .662 / .002
  keeping resolution status fixed (239 movable). Reversing the four
  gaps saved −.00011. Shifting the motion clock −1 or +1 s saved
  −.00056 or +.00327. The exact alignment matters.
- **Already moving or another voice present.** Savings stayed negative
  when B turned at most 5° in the second before both first and fifth
  arrivals (393 calls, −.00148), when no other click was marked
  between them (374, −.00071), and when within-click pulse spacing
  differed from B's history (366 of 555 measurable, −.00100).
  For the last check use the median of at least three usable intervals
  among the first five clicks, more than .10 ms from the median of
  at least three earlier wearer medians, following [#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
  All subsets keep the original fits.

  *Added 30 December 2026 by @egbred, audits by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765),
  [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  not all of these savings stay negative. With no other click marked
  between the arrivals it is +.00005. In the item above, reversing the
  four gaps saves +.00039 and moving the motion clock by −1 s saves
  +.00005. All three are next to nothing. The order still raises the
  error, by 0.16% instead of 0.46%, and by 0.80% if only the [wrong
  compasses are repaired](../../experiments/compass-audit/README.md). The
  forecast stays retired.

- **Too little variety.** Of 572 openings, 446 were 12 and 106 were
  unresolved. Only 20 had another resolved order (11 improved,
  saving −.02054). Duplicating the resolution flag saved −.00004.
  Subtracting the 12 weight from all resolved scores, which changes
  how ridge penalizes the same information, saved −.00134. Artificially
  multiplying 1 + degrees by 1.5 after 12 improved .22376 to .22037
  when both models were refit. A 1.2 multiplier failed (.22107 to
  .22111). This design can miss real effects.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the multiplier of
1.2 lowers the error a little, .21929 to .21907 (with the joined codas
cut apart too .21974 to .21938). This design can still miss real
effects.

## Did the later gain require knowing the order?

[Freeze before the later dates](https://github.com/Waland2/whales2human/commit/b5525fae617c1569d6ecb83536e1ba4375ca0745).
Train on the seven development dates. Keep the extra [Assayag et al.,
S19A](../../SOURCES.md#s19a-retagged-deployment) date outside S01
separate from the six [previously scored dates](dive-state.md).
All dates are now used. The numbers below give the same errors as above.

| Date · tag | Calls / recordings | Improved | Context | + order | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Extra** 2016-04-12 · 103a | 34 / 10 | 20 | .32625 | .31383 | +.01242 |
| 2015-04-01 · 091b | 36 / 9 | 19 | .15391 | .15213 | +.00178 |
| 2015-04-07 · 097a | 13 / 3 | 4 | .06270 | .06246 | +.00023 |
| 2015-04-10 · 100b | 52 / 5 | 22 | .18463 | .18747 | −.00285 |
| 2016-04-24 · 115b | 17 / 2 | 7 | .16427 | .18313 | −.01886 |
| 2016-05-12 · 133b | 0 | — | — | — | Unknown focal labels |
| 2016-05-13 · 134a | 14 / 5 | 8 | .20363 | .19991 | +.00372 |
| **Previously scored** · five usable dates | **132 / 24** | **60** | **.15382** | **.15702** | **−.00320** |

The extra date gave **no 12s**. In S19A row 3115, order 23 hurt. In
3116, order 24 helped. The 32 unresolved calls contributed 97.3% of
the total saving. Adding a predictor changes the coefficients on
the other predictors too. In a post hoc check I set the score to zero
for **every** test call and kept the fit and resolution flag fixed.
Error was .31401. That preserves **98.5% of the gain** without
knowing which gaps came first.

Dropping each recording gave +.00911 to +.01462. The rotation tails
(.042 or .001 preserving resolution) include retraining. With training
fixed, only one recording permits rearrangement. The actual positions
rank first among just **five** cyclic alignments or **two** preserving
resolution. The earlier movement check saved −.00047 on 103a and
−.00360 across the previously scored dates. Neither timing result
establishes a response.

## Who and what counted?

Use [T-37](../current/entry-motion.md)'s development views and one
view per later date. B wears the tag. A pools local nonwearer roles
(Whale > 1) in the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues).
Require exactly one [S19A](../../SOURCES.md#s19a-retagged-deployment)
match on the tag within 2 ms each for onset and four gaps, explicitly
non-focal. Both annotations come from the same field data. On 103a
there is only the S19A assignment. Retain ambiguous marks as potential
interference. Apply the [disputed credit](masked.md) and
[two-tag](latest-gap.md#checking-both-tags) checks across other views
without counting them again.

Exclude any other mark within 2 ms of an opening click up to decision
time, or an already complete matching opening within one second
of onset. These screens catch some close copies and echoes. They
cannot establish direct paths, distinct individuals or hearing. Work
in arrival time on B's tag, with no assumed travel time back to A.
Role labels and quality checks are retrospective. Clock alignment,
annotation precision and the delay between sound at the tag and at B's
ears are uncertain. A missing mark cannot establish silence.

I used file seconds from sample zero, 10 Hz except 133b and 134a
at 12.5 Hz. Require finite data from 20 seconds before through five
seconds after the decision. Stop 30 seconds before known development
release flags. Later checks rely on file coverage alone. Space
decisions at least six seconds apart across each deployment. Histories
can overlap. A recording ID (REC) is a section within a day. Counts
of distinct encounters or individuals remain unknown.

| First reason or outcome | Development | 103a | Previously scored |
| --- | ---: | ---: | ---: |
| Starts / marked clicks / REC | 2,453 / 13,891 / 101 | 134 / 659 / 14 | 592 / 3,290 / 40 |
| Wearer | 860 | 47 | 149 |
| Short / invalid gaps | 271 / 10 | 38 / 0 | 3 / 0 |
| Disputed / unverified | 2 / 28 | 0 / 0 | 0 / 162 |
| Competing click / possible copy | 131 / 2 | 1 / 0 | 26 / 0 |
| Missing coverage or release buffer | 25 | 0 | 0 |
| Too soon / disputed history | 548 / 4 | 14 / 0 | 116 / 4 |
| **Scored** | **572** | **34** | **132** |

All 157 S19A rows on 133b lacked focal labels. The first development
run improved 264/576 (.21962 to .22062 overall). During independent
recount I found four forecasts around disputed starts. Resolving
S01 row 2384 used a gap ending .567 s after the forecast on 2383.
I withdrew slots 2383, 2387, 2438 and 2550 without replacements,
refit both models and imposed the same veto before scoring later dates.

Codex chose the test, implemented it and checked the result separately
from the source tables using integer times, pair enumeration, spherical
distances and augmented least squares. All 738 selections, matched rows
and orders agreed. Differences in turns, both forecasts and losses were
under 10⁻⁸. This checks arithmetic on reused data.

**Next test.** Seek new passive recordings with synchronized tags
and localized callers in both regions. Compare the same recipient's
turning after 12 and 34 at matched pace and prior motion. If local
familiarity matters, the direction should reverse between communities
where opposite orders predominate. Require both orders in each
community and show that the change begins after the cue arrives.
