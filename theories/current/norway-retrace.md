# T-1774 | One reversal carries the Norwegian average

**Inconclusive.** A busier minute on A preceded an estimated 7.67 m
more doubling back by B over three minutes after accounting for motion
already underway. One comparison supplied the only positive value in
the only positive group. Before the first group exposure flag the
estimate was **-2.92 m**. Only one of three required groups reached ten
comparisons. These data cannot establish a reliable forecast.

[Plan](../../experiments/norway-retrace/plan.md) by @TeaOwl with Codex
for [#5443](https://github.com/DenisSergeevitch/whales2human/pull/5443).
[Source credits and replay](../../experiments/norway-retrace/README.md)
and [all results](../../experiments/norway-retrace/results.txt).

## What changed from earlier tests?

[The original test](vertical-retrace.md) found -1.00 m in 39 comparisons.
[#5437](https://github.com/DenisSergeevitch/whales2human/pull/5437)
found +0.314 m in 54 with pressure through gaps. Here different
deployments provide minute pressure from
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Three steps now cover three minutes and miss faster reversals. This
exploratory transfer reuses the groups of [#5408](sonar-runs.md).
No fit or independent holdout. Keep all views of a deployment together.

At B's minute boundary compare the previous minute's
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
listed marks after filtering rapid runs. Match nearby histories within
both bouts with similar depths, signed changes and B counts, but at
least ten more marks on A. For each period take the smaller of B's
total rise and descent. Subtract low from high A, then subtract the
current contrast from the next. Metres below, each group weighted equally.

| Group | Eligible | Pairs | Earlier | Current | Next | Change |
|---|---:|---:|---:|---:|---:|---:|
| 2005 day 199 | 59 | 3 | -23.746 | -7.857 | 31.603 | 39.460 |
| 2017 day 182 | 77 | 8 | 0.466 | 1.438 | 1.269 | -0.169 |
| 2017 day 186 | 101 | 10 | 8.387 | -1.394 | -3.574 | -2.180 |
| 2019 day 241 | unavailable | — | — | — | — | — |
| 2019 day 255 | 167 | 0 | — | — | — | — |
| 2019 day 259 | 169 | 9 | -6.822 | 1.417 | -5.001 | -6.418 |
| Four scored groups | 573 | 30 | -5.429 | -1.599 | 6.074 | 7.673 |

241b lacks [minute rows](../../experiments/norway-overlap/addendum.md).
Across 12,215 ordered ticks, 6,704 lacked usable histories including
session masks, 3,902 were shallow, 989 lacked recent marks and 47 had
possible copies. Of 573 issues, 513 went unmatched. No matched pair
lost follow-up. Thirteen changes were positive, fifteen negative and
two zero. The +1 m minimum was exceeded but dropping one group yields
-2.922 to +12.370 m. All 16 group sign assignments give at least as
large an absolute mean. This descriptive check assumes sign symmetry.
Adjacent windows and reversed roles share evidence.

## Why the largest comparison matters

For 199b to 199c, A counts 98 and 88 at B rows 304 and 307 accompany
B counts 100 and 99. B retraces 71.238 then 94.808 m at the first
issue and 94.808 then 0 m at the second. The same reversal enters
twice with positive weight, giving +118.379 m before rounding.
The other two pairs in 199 score zero. In contrast, at 182b rows 20
and 15 the high minute goes from 18.873 to 0 m, the low from 0 to
18.263 m. The first signal was already present before the cutoff.

The planned A shifts of -60 and +60 s give -2.735 and +9.151 m.
Five-minute displacements give +0.648 and -41.492 m. The latter
includes a lone -159.217 m comparison in 255. Keeping rapid runs
gives -1.797 m on 29 pairs, widening the copy veto gives +9.873 m
on 27. All three 199 pairs fail the pre-flag screen. The remaining
27 give -2.922 m. This cannot isolate a sonar effect.

Additional checks after scoring, with no change to the verdict.

* Rebuild with at least six minutes between issues to separate current
  and next periods within each pair. The result is +6.227 m on 22.
  Nine minutes also separates earlier periods and leaves -5.752 m
  on 15 in two groups. Changing spacing also changes the sample.
* The [#3146 depth check](transit-dive-boundaries.md) finds 10.616 m
  median disagreement on 199c, 1.949 m on 182a and only 57 close
  timestamps on 199a. Requiring agreement on both tags leaves 19
  comparisons and -4.299 m. Within-tag agreement cannot align tags.
* Given [clock concerns](norway-heading.md), shifting A by -15 or
  +15 s gives +9.455 or -0.446 m. Moving only 259a later by 150 s
  gives +7.580 m overall.

[Within-minute check](../../experiments/norway-retrace/extrema.md)
after review. Shortest travel through the extremes gives +9.596 m
overall and -1.697 m before the flag. Both signs depend on the
unknown path. A scale difference may contribute to the 199c depth
disagreement. We kept all clocks fixed.

[Limiting minute travel](../../experiments/norway-retrace/budget.md)
to the smallest common allowance consistent with the summaries still
permits both signs overall and before the flag. For 199c alone the
first reversal requires 202.010 m in a minute against a minimum common
allowance of 106.065 m in that comparison.

## Open test

The [fault list](../../tools/known-faults.csv) matters here. Removing
all 32 sonar tags leaves only 259a among the planned tags and no
pair. The [list audit](../../experiments/buzz-marks/holds.csv) shows
uneven rapid-mark coverage, especially on 199a/b. Removing runs
cannot restore missed marks. Five matching marks can flag copies
but sparse echoes, propagation delays, other whales and uncertain
[range](https://github.com/DenisSergeevitch/whales2human/pull/3596)
remain. A and B denote records. Neither caller nor reception is verified.

On fresh groups verify direct arrivals, high-rate pressure and
pre-exposure coverage independently. Require disjoint baseline and
outcome periods across comparisons before asking whether a verified
arrival improves forecasts beyond B's own motion and shared dive phase.
