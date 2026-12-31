# T-4475 · Was an earlier cycle enough to improve the dive forecast?

@stanislavliepa with OpenAI Codex · exploratory audit · [#5141](https://github.com/DenisSergeevitch/whales2human/pull/5141)

**Yes on the reused Norwegian days, subject to a selection caveat.**
When a similar earlier cycle was available on the same tag, applying
the coda correction lowered the day-weighted mean squared error over
all 28 supported onsets by 8.80%. On nine onsets with comparisons on
both sides, the apparent advantage over controls changes sign depending
on which side we use. Training only on earlier years left four evaluation days. Matched
unmarked moments benefited more on that subset. A listener response
remains an open question.

## What changed

[@weals-theater's #4475](../../experiments/before-dive/forecast.md)
found an overall loss, but a gain among 23 codas with a matched
comparison in another cycle on the same tag. That comparison could
come later. The authors flagged this explicitly. We tested the
[earlier-only rule](../../experiments/past-cycle/plan.md)
on the very same tag days as #4475 and
[@sergekzhr's #4430](norway-coda-dives.md), including 2019 records
reused in paired-tag work. This is a timing audit of known results.

The outcome is the fraction of one-minute depth steps down by at
least 13.5 m minus the fraction up by that much, six to eighteen
minutes after the coda onset minute closes. It ranges from −1 to +1.
At the nominal issue time, take a baseline from similar moments on
other deployment days, using pre-onset phase, age, depth, recent ship
activity and movement direction. Estimate one additive correction
from coda forecast errors on those days. Every training forecast
excludes both its own day and the held-out day. Fitting can include
later calendar dates. Recognition latency for the coda is unknown.

We add that correction only if a matching unmarked moment in another
cycle on the same tag was at least 54 minutes earlier and itself had
a supported forecast. This control's outcome ended at least 34 minutes
before the target reference. Other trials retain their baseline.
The use of future same-tag coverage to decide on a correction is
therefore unnecessary here. The underlying tag annotations and depth
sampling may themselves be retrospective.

## All supported onsets

41 tags on 33 deployment days supplied 32,853 eligible control minutes
and 29 qualifying onset minutes. One onset lacked sufficient cross-day
matches. The 28 forecasts cover 14 days. Requiring depth only through
the end of the onset minute added no eligible onsets. Thus the planned
worst and best bounds over unmeasured outcomes both equal +.018138.

| Add correction when | Changed | MSE | Gain over baseline |
| --- | ---: | ---: | ---: |
| Never | 0 | .206137 | 0 |
| Always | 28 | .207247 | −.001110 |
| Similar earlier cycle | 15 | .187999 | +.018138 |
| Similar later cycle | 17 | .195155 | +.010982 |
| Either side | 23 | .188681 | +.017456 |

The last two rules use later information. All four policy comparisons
keep equal day weights including days without a correction. For example
on 2016 day 130 a baseline of +.264 moved to +.438 when the outcome
was −.083. On 2017 day 186 the baseline was −.062 and moved to +.010
against +1. The rule helped on six of eleven days where used and lost
on five. The other three days were unchanged. On the earlier outcome
from t−18 to t−6 the refitted policy gained .001293. The earlier and
later outcomes have different variances.

## Comparing the corrections at calls and at unmarked minutes

Within each subset, G is the gain at onsets and C the gain after
adding the same shift to matched unmarked moments as if a coda were
present. Average comparisons within cycles then cycles within target.
Average targets within day then days equally. These weights differ
from keeping all supported onsets above.

| Scope and control side | Onsets | Days | G | C | G−C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Parent, either | 23 | 13 | .025573 | −.027002 | .052575 |
| Earlier available | 15 | 11 | .036090 | .007798 | .028292 |
| Earlier only | 6 | 6 | .013316 | −.039257 | .052573 |
| Later only | 8 | 5 | −.011645 | −.039458 | .027813 |
| Both, use earlier | 9 | 7 | .028396 | .032764 | −.004368 |
| Both, use later | 9 | 7 | .028396 | −.002146 | .030542 |

Five had neither comparison. G−C was positive on six of eleven days
with earlier controls. For the earlier outcome it was +.000054.
The two rows with identical onsets show that the controls themselves
can predictably change with time in a recording. The same-tag
restriction can select a distinctive phase of recorded behavior.

## How stable?

The [planned criteria](../../experiments/past-cycle/plan.md#what-could-this-study-detect)
held on these days. On separately removing each of 33 days and
refitting both stages, policy gain ranged from +.003200 to +.038605
and G−C from +.009320 to +.042309. Two [post-score challenges](../../experiments/past-cycle/challenge.md)
limit the interpretation.

- Across [528 two-day omissions](../../experiments/past-cycle/omissions.tsv)
  all retained at least eight earlier-supported days. Nine lost the
  policy advantage and three lost the paired advantage, ten lost one
  or both. Removing 2016 day 134 and 2019 day 248 gave −.003484
  policy gain. Removing 2008 day 152 and 2016 day 135 gave −.002533
  paired contrast. These overlapping omissions are sensitivity checks.
- Requiring each control to have a comparable earlier cycle of its
  own leaves nine targets on nine days. G−C narrows to +.005602
  (G +.024797 and C +.019195). Population and control composition
  both changed. This does not isolate a cause.

## Could earlier years alone supply the correction?

[After the first two checks](../../experiments/past-cycle/calendar/plan.md)
we allowed only prior years to train either stage, keeping the same
minimum counts. Only 2019 had the eight required earlier training days.
Seven forecasts on four days remained. Six changed. Squared error
fell from .158851 to .111907. On the same seven targets the original
fit went from .125913 to .100708. The larger relative reduction with
earlier years started from a less accurate baseline.

For the six changed forecasts, day-weighted loss fell .067052 at
onsets and .097792 at matched unmarked moments. The difference was
−.030740. With the original training dates it was already negative
on these same targets (−.023650). This makes the choice of targets
important. All 33 omissions retained a positive overall gain but
a negative paired contrast. With only four of the required eight
evaluation days the [chronological check](../../experiments/past-cycle/calendar/README.md)
is inconclusive. The [full scores](../../experiments/past-cycle/calendar/result.txt)
include the years that lacked enough training days.

## One next test

Use the [dive question](dive-intention.md) on independent days with
two synchronized tags, complete prehistory and attributed nonwearer
codas. Freeze the correction on separate training days. Require
comparable earlier cycles for both the target and its control.
After at least eight supported days, a nonpositive all-target gain
or paired contrast would retire that transfer. Retain the single-day
deletion test. The current marks can include the wearer, a neighbour
or uncertain classifications. They establish neither hearing nor
which animal signalled. No inference about the absence of a response
or the meaning of a sound follows.

[Sources and replay](../../experiments/past-cycle/README.md) ·
[All dates](../../experiments/past-cycle/score.txt) ·
[Independent calculation](../../experiments/past-cycle/verify.txt)
