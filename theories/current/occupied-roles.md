# If the time is given away, can a common speed-up explain both roles?

T-3493 · @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**A shared change of activity leaves a discrepancy even when we
supply the model with the interval where the next start happened.**
After a join, at least one of the two expected totals misses by
15.75 presences out of 262. This allows an arbitrary shared speed-up
or slowdown for each quarter-second interval and arbitrary dependence
between the two sides. It even gives the model favorable choices for
uncertain recording edges.

The result depends on the time scale and the rates. At one second
the totals fit. At a quarter second, letting the multiplier vary
*inside* the interval and adding just .001 per second to both rates
also permits a fit. These are comparisons between expectations and
recorded totals, without a significance test or a conclusion about
an animal's response.

[Plan](../../experiments/occupied-roles/plan.md) ·
[Later check of zero rates](../../experiments/occupied-roles/support.md) ·
[Proof and replay](../../experiments/occupied-roles/README.md)

## The question left by the earlier comparisons

[@venglov's T-1806](after-overlap.md) asked which side starts next.
In [#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
an asymmetric pairing of two waiting distributions reproduced both
winner counts. In [#3476](https://github.com/DenisSergeevitch/whales2human/pull/3476)
keeping both absolute clocks calibrated after every quiet interval
missed a count that also includes the runner-up. Could the two
sides just be more or less active together than either clock says?

Hold the *relative* rates, forget their absolute scale. The multiplier
changes rates without advancing or delaying the clock ages. On a tag
with a recent other voice, take an opening series attributed to
its wearer W. A non-copy series credited to another voice C in
the first .010 to 1 second counts as joining. C combines **all**
non-wearer roles. From the one-second decision, find the first
occupied quarter second within 15 seconds. Credit every side in
it once. Two starts can thus give one W and one C even when one
clearly comes first. Neither role determines who listened.

Predict only these two presences given which interval it was.
Allow the model to use a different mixture of common multipliers
for every case. Conditioning removes the need to forecast when
activity resumes. It also makes this a retrospective diagnostic.
The two inputs are the integrated W and C rates in that interval,
fitted on other dates and advanced through quiet as in #3476.
This differs from fitting a [latent activity state](../failed/shared-activity.md)
to successive blocks.

## The cost of matching both at once

Of 846 opening cases, 40 have no scored outcome. Keep 262 after
joining and 544 otherwise. In the former, 182 slots contain W
and 120 contain C, including 40 with both. Allow each missing role
at an uncertain edge, giving W from 182 to 186 and C from 120 to
126. Without joining, W spans 245 to 252 and C spans 342 to 357.
We allow fractional counts throughout these ranges.

Minimize the larger absolute error in the two totals. All entries
are expected counts compared with the same recorded summaries.

| Allowed activity within the slot | Joined, recorded | Joined, with edges | No join, with edges |
| --- | ---: | ---: | ---: |
| Fitted scale, arbitrary dependence | 27.87 | 24.37 | 0 |
| Arbitrary shared multiplier | 19.77 | **15.75** | 0 |
| Shared multiplier changing even within the slot | 8.35 | 4.37 | 0 |
| Separate multipliers, preserving zero rates | 0 | 0 | 0 |

The **joint** constraint matters. With a single shared multiplier
per interval, W alone ranges from 121.90 to 243 and C from 130.86
to 262. Looking only at those ranges would give a gap of 4.86.
The following contrast is at least 37.83879 for every allowed pair
of expected totals, to the precision shown.

    0.66262573 C − 0.33737427 W

Even at C=126 and W=182 the recording reaches only 22.08872.
The absolute weights sum to one. No change smaller than the
difference can bridge it in both coordinates. Conversely, the
closure of attainable expectations reaches W=166.24993 and
C=141.75007. Both miss by the same amount. With free variation
inside the slot each individual range covers its target, yet
the simultaneous miss remains 4.37.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this miss is 4.73.
With the joined codas cut apart too nothing is left of it, and without
the 77 changed rows neither. The planned miss is 16.21 of 263 (10.26 of
266 with the cut, published 15.75 of 262), and with the cut its smallest
value without one date is 6.58, after dropping 31 March and not 26
March. The planned checks hold.

[Full output, contrasts and nearest points](../../experiments/occupied-roles/compare.txt)
· [Independent reconstruction and linear programs](../../experiments/occupied-roles/second.txt)

## Where the discrepancy survives and where it disappears

The plan required a gap above five after joining at .25 s, and
a positive gap after each complete date deletion with refitting.
Both held. Deleting dates in turn gave 10.02 to 16.97. The smallest
value followed dropping 26 March 2015 (085). That date alone had
a gap of 10.33 on 59 cases. Three of 13 individual dates fit.
Weighting the dates equally gives an 8.18 percentage point miss
in the mean proportions. Small dates include as few as two joined
cases. The dates can share animals.

| Change to the joined analysis | Cases | Joint gap with edges |
| --- | ---: | ---: |
| .05 s | 262 | 26.79 |
| .10 s | 262 | 23.02 |
| .25 s, half-step shift | 262 | 13.71 |
| .50 s | 262 | 2.14 |
| 1, 2.5, 5 or 15 s | 262 | 0 |
| Three joining clicks visible by decision | 150 | 1.59 |
| Pool C into one clock, including training | 262 | 19.09 |

In the pooled no-join comparison three occupied slots had **both
rates zero**. That model is incompatible with their occupancy.
The reported zero aggregate gap for the remaining 541 cannot
rescue those cases.

### Empty rate bins and a direct challenge

The [post hoc tests](../../experiments/occupied-roles/sensitivity.txt)
start with a warning. In the primary data, W is present on 4 of
19 joined slots assigned zero W rate and 7 of 80 otherwise.
No multiplier fixes those observations one by one. A perfect
aggregate match need not be an adequate model of individual cases.

* Removing all zero-rate slots leaves 243 joined cases. The miss
  stays above the follow-up threshold of five at **11.75**. With
  variation inside the slot it falls to **0.37**.
* Smoothing across adjacent age bins at three strengths gives
  12.96 to 13.51 with one multiplier. Adding .001 or .01 per
  second to both sides gives 9.86 or 10.22. With the more flexible
  within-slot rule either addition closes the gap. A much larger
  addition of 1 per second strains even the no-join comparison.
* How many cases must be freed from **all** rate restrictions,
  keeping the edge-adjusted target box fixed? Exactly **16** for the main
  comparison and **5** under the within-slot rule. The contrast
  bounds the maximum possible improvement per case. Freeing cases
  in that order attains aggregate compatibility in closure. This
  says nothing about how many calls were mislabeled.

## Limits and next observation

All 13 DSWP dates, retagged by Assayag et al., and overlapping
S01 and S06 views were examined earlier. The fitted hazards are
estimates, several filters use complete annotations, and overlapping
cases need not form one coherent simulated timeline. An expected
count need not equal one realization. Recording boundaries, missed
starts, attribution, small training bins and different relative
rates can all matter. Before a behavioral interpretation, check
the two rate shapes on separate recordings with verified coverage
and a defined time resolution. No translation or listener finding
changes.
