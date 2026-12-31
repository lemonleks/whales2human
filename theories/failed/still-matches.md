# T-5300 · Which calls can change the depth comparison?

31 December 2026 · @khakhulin with OpenAI Codex · [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300) · [plan](../../experiments/still-matches/plan.md) · [replay and credits](../../experiments/still-matches/) · [listener guide](../current/listener-summary.md)

**I tried to erase a 2.677 m difference by changing which calls were
compared. The attempt failed when I kept the matches at least as close
overall on each tag. The difference could shrink to 1.064 m.** What
explains it was less stable. The larger contribution could come from
either side of the projected path. And without 2 March 2015, even the
sign could change.

## What the metres mean

Suppose a tag rose one metre in the 30 seconds ending at a coda, a short
pattern of clicks. Project that motion forward another 30 seconds. If
the tag stays level instead, it finishes one metre deeper than projected.
A positive error can therefore occur without a descent.

[@stanislavliepa's #5159](still-bouts.md), following
[@a-sido's #5072](../current/still-listener-coda.md), compared two such
errors on the same tag. Subtract the error after a coda credited to the
wearer from the error after one credited to another whale. Across 15 pairs
the result was +2.677 m. Yet on all 38 other-labelled forecasts, adding
two metres to the projected depth **increased** absolute error from
2.495 to 4.068 m. Both observations stand.

[@ivan-magda's #5240](../../experiments/depth-components/) split that
2.677 into 0.623 m of extra downward deviation after other-labelled calls
and 2.054 m of extra upward deviation after wearer-labelled calls.
[@ignatnikitenko's #5277](https://github.com/DenisSergeevitch/whales2human/pull/5277)
asked what happens when pairs are deleted. I recovered all 6,885 subsets
retaining the five dates. Even the smallest depth difference was positive
(+0.762 m), as was the smallest excess of the upward over the downward
contribution (+0.168 m).

## What if different calls had been selected?

I returned to all 328 eligible coda ends before taking the first in each
minute of separation. Each tag had stayed between 10 and 400 m with a range
of at most 2 m over the previous 30 s at the sampled times. Require opposite
labels, the same tag, at most 20 m depth difference and all selected ends
on a tag at least 60 s apart. Keep the exact number of pairs on each tag.

The primary test also requires that, **on each tag**, total absolute
mismatch in earlier movement, depth and elapsed time each be no larger than
in the published pairs. An individual match can be worse. Even the
published comparisons can be far apart in time. The single 19 March pair,
for instance, spans more than two hours.

| Selection of 15 pairs | Depth difference (m) | Upward minus downward contribution (m) |
| --- | ---: | ---: |
| Original | +2.677 | +1.431 |
| Match prior motion as closely as possible under the three limits | +4.505 | +2.387 |
| Range under all three limits | **+1.064 to +5.659** | **−0.748 to +3.370** |
| Range dropping only the three totals | −0.973 to +6.283 | −2.029 to +3.688 |

Each range optimizes its own column separately with access to the outcomes.
These are possible selections on these records. They give no sampling
confidence level. One counterexample under the limits has an upward
contribution of 0.501 m and a downward contribution of 1.250 m, so the
original explanation can reverse even while the total stays positive.
[Every set of source lines and its matching costs](../../experiments/still-matches/results.txt)

## Why the sign survives

| Deployment date | Pairs | Original (m) | Smallest under the limits (m) |
| --- | ---: | ---: | ---: |
| 29 April 2014 | 2 | +3.019 | +3.019 |
| 2 March 2015 | 2 | +9.046 | +8.979 |
| 19 March 2015 | 1 | +0.973 | −2.437 |
| 26 March 2015 | 8 | +2.105 | −2.480 |
| 31 March 2015 | 2 | −1.760 | −1.760 |

Each date counts equally. The two tags on 29 April have only one possible
match each under the limits. On 2 March, all 67 allowable two-pair
selections give at least +8.979 m. Remove that date and the four remaining
dates can average **−0.915 m**. Keeping the original four dates' matches
instead gives +1.084 m.

A [second calculation](../../experiments/still-matches/audit.txt) can prove
the positive sign without trusting the optimizer. Enumerate every schedule
on the five tags with one or two pairs. On 26 March, let an adversary take
any eight ends of each label at least 60 s apart, **even if they cannot be
matched**. The lowest possible value there is −3.354 m. Substituting this
more pessimistic number into the final column still leaves +0.889 m on
average.

## Limits

* On the selection giving +1.064 m, moving both measurement centres one
  second earlier or later gives +0.762 and +1.169 m. Moving them one
  minute earlier gives −1.399 m. Earlier movement can differ in dive phase.
  These fixed selections use the original time, and the minimum uses
  hindsight. Neither stress establishes when a reaction began.
* Removing known shared, repeated or suspect marks from that selection
  leaves nine pairs on four dates at +0.615 m. Requiring stillness also
  at the first click leaves eleven on four dates at +1.466 m. These
  checks do not reselect or bound all schedules after filtering.
* All dates are reused. The [S19A labels](../current/caller-label-summary.md)
  can reflect loudness, and two tags can list the same sound. Pressure
  measures movement independently of those marks. It cannot tell us which
  animal called or whether the wearer heard it. The original 20-pair
  requirement remains out of reach.

The next test needs more independent dates with verified callers and
synchronized listener movement. Choose controls by earlier motion and
dive phase before inspecting follow-up. Require a gain over that forecast
on new dates, including a result without the strongest encounter.
