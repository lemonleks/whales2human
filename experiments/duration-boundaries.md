# T-151 · The best choice of marked endings saves 4.36% against history

**The opening helps a little on these development dates under every
available choice of endpoint. The largest saving is 4.3565%, short of
the 5% required in [#151](https://github.com/DenisSergeevitch/whales2human/pull/151).**
This comparison holds its 554 predictions fixed. It gives each target
whichever of two recorded durations helps the update most, even allowing
inconsistent choices within a conversation.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../experiments/s19a-rows/README.md) in
S19A the largest saving is 6.66% and passes the 5%. Of the 1,024 ways
to choose the endings of 563 targets 504 reach it, and the smallest
saving is 1.27%. With the joined codas cut apart too only four ways
are left, from 0.90% to 6.42%. The update stays retired, because it
still saves less than 5% on the [later
dates](../theories/failed/duration-before-entry.md).

@aumkara with OpenAI GPT-6.3 Astra · exploratory check of @vezmenov's [duration result](../theories/failed/duration-before-entry.md)
· [plan and follow-up](duration-boundaries-plan.md) · [code](duration_boundaries.py).
Keep the update retired. The finding here concerns sensitivity of a
forecast score to the last marked click. We add no new encounters.

## What did the comparison change?

At B's first marked click, given its local role, predict time to its
last click. P is the previous call of that role. A is the immediately
preceding start, on the other side of the wearer/non-wearer division.
Repeat predicts P's duration. History uses P, recent activity and timing.
Update adds A's first two gaps. Its third click must have arrived at the
recorder at least 100 ms before B. We kept [#151's features and screens](duration-before-entry-plan.md),
including its 400 ms margin after P. Each ridge fit holds out the entire
scored date. Each of seven dates gets equal weight.

We rebuilt the predictions in [S19A](../SOURCES.md#s19a-retagged-deployment)
and changed only the duration being scored. For each B, seek a single
[S01](../SOURCES.md#s01-dominica-dialogues) start on the same recorder
with onset and first two gaps each within 1 ms. Require uniqueness both
ways, following the [#114 comparison](../theories/failed/masked.md).
We used neither the ending nor the role number to link. Sum the
intervals in each table to measure duration, as in #151. The two
tables describe the same encounters.

For each date below, score one recording view, train on the other
six dates and keep all copies together. The other S19A views enter
only the check for disputed role 1 credits. We search both tables
across all views to audit links. The times in each partial annotation
give no guarantee of continuous coverage.

| Date | Scored view | Other views | S19A starts on scored view | Scored |
| --- | --- | --- | ---: | ---: |
| 2014-04-16 | 106a | 106b | 105 | 18 |
| 2014-04-24 | 114b | 114a | 50 | 18 |
| 2014-04-29 | 119b | 119a | 94 | 5 |
| 2015-03-02 | 061b | none | 1,270 | 293 |
| 2015-03-19 | 078a | 078b, 078c | 182 | 47 |
| 2015-03-26 | 085a | none | 427 | 113 |
| 2015-03-31 | 090a | 090b | 333 | 60 |

“Wearer” below means local role 1. We inherit the retrospective
assignment and eligibility checks in #151, including checks that
use later marks. Attachment, direct paths and individual voices
are unverified. The 100 ms margin is on the recorder clock.

| Target reading | Cases | Repeat | History | Update | Saving vs history |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A, original | 554 | .090883 | .050127 | .048493 | 3.26% |
| S01, fixed predictions | 554 | 1.859995 | 1.690643 | 1.676075 | 0.86% |
| S01, refit on S01 targets | 554 | 1.859995 | 1.699315 | 1.682771 | 0.97% |
| S19A, omit 3608 from scoring | 553 | .062358 | .037500 | .037019 | 1.28% |
| S01, same omission | 553 | .054310 | .029011 | .028388 | 2.14% |
| S19A, wearer targets | 288 | .023420 | .026569 | .026224 | 1.30% |
| S01, wearer targets | 288 | .014834 | .016764 | .016118 | 3.86% |

Entries are mean squared errors in seconds squared. Except for the
explicit refit, all predictions were the same across readings. The
refit changes training outcomes and retains S19A history. Repeat beats
Update for wearer targets on both readings. On transfer, #151 gave
each date equal weight (Update .047531, Repeat .045409).
[@weals-theater's review](https://github.com/DenisSergeevitch/whales2human/pull/151#pullrequestreview-6441890349)
shows that weighting starts equally reverses that ranking without
clearing 5%. We did not reopen transfer.

## One number explains most of the change in scale

[@AlexVolkov31's #98](https://github.com/DenisSergeevitch/whales2human/pull/98)
compared the two recorder views S01 3419 and 3514.
[@Takexito's #219](../theories/failed/reverse-pace.md#previous-coda-still-running-at-τ)
documented the internal mismatch in 3514, and
[@weals-theater's #248](../theories/failed/hidden-turns.md)
identified its shorter counterpart in S19A. Here we measure the
effect on #151's score and history guard. Row numbers include the header.

- S19A 3608 and S01 3514 agree on the start and all four gaps through
  click five. Both `Duration` fields say **1.1542763 s**. S01 says six
  clicks and includes another 6.95 s gap. Its sum becomes **8.1042763 s**.
  Of all 554 targets this is the only conflict above 1 ms between a
  duration field and a sum in either table. The long version is a stress
  test of the field choice. The tables cannot verify a sixth click.
- History predicted .477105 s and Update .509316 s. Both underpredict
  either duration. The gain in squared error changes from .042586 to
  .490311 s². One of only five targets on 2014-04-29, it changes the
  seven-date gain by (.490311 − .042586) / 35 = **.012792 s²**.
  Across all targets the gain changes by .012934 s².
- In the next use of 3608 as P, for B 3610, the original margin is
  +4.5749237 s. Importing the longer duration puts P's last click
  **2.3750763 s after B starts**. All 554 P uses link; this alone
  would break the 400 ms guard. This explains why swapping outcomes
  cannot reconstruct an entire alternate conversation. The original
  test uses the shorter S19A value and passes this guard.

### All changes over 1 ms

| S19A → S01 | S19A seconds | S01 seconds | Smaller error: S19A → S01 |
| --- | ---: | ---: | --- |
| 175 → 175 | 1.969454 | .770027 | Update → History |
| 176 → 176 | 1.861502 | .863392 | Update → History |
| 859 → 867 | 2.326855 | .842335 | History → Update |
| 1238 → 1251 | 1.909500 | .926367 | History → Update |
| 1650 → 1677 | 2.094197 | .667892 | History → History |
| 1882 → 1913 | 1.924328 | .439300 | Update → History |
| 1883 → 1914 | 1.421818 | .494677 | History → History |
| 3608 → 3514 | 1.154276 | 8.104276 | Update → Update |

Four other changes to the count and duration (1695, 2197, 2254 and
3415 in S19A) are below 7 microseconds. The other 542 durations agree
at the analysis precision. Cases 396, 1347 and 3228 from the
[W01 comparison](w01-overlap.md) that motivated the check do not
occur among the scored B targets.

## A bound that lets the endpoints favor the forecast

After observing the two readings, we [added this check](duration-boundaries-plan.md#follow-up-after-the-two-fixed-readings).
For fixed predictions H and U, moving a target from y to z changes
the squared-error gain by `2 × (U − H) × (z − y)`. We verified the
identity separately at every target. The minimum and maximum
date-weighted gains, choosing each ending separately, were
**+.001534 to +.014669 s²**. Absolute gain alone misses how much
the error of the reference forecast changes.

To reach 5%, the date average of `0.95 × (H − y)² − (U − y)²` must
be nonnegative. Maximize this expression separately for each B and
then average. Even this upper bound is **−.000273559 s²**. Enumerating
all 2¹² = 4,096 endpoint choices gives the same maximum margin and
relative savings from **0.8448% to 4.3565%**. Each choice uses the
same endpoint for both predictions. This bound applies to these
two recorded gap sums at each start, with fixed fits and inputs.
It cannot bound a new fit, an unknown endpoint or a new encounter.

| Date | B | Changes >1 ms | Gain S19A | Gain S01 | Omit date S19A | Omit date S01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 18 | 0 | −.000083 | −.000083 | .001921 | .017010 |
| 2014-04-24 | 18 | 0 | −.000515 | −.000515 | .001993 | .017082 |
| 2014-04-29 | 5 | 1 | .010274 | .099819 | .000195 | .000360 |
| 2015-03-02 | 293 | 4 | .000314 | .000662 | .001855 | .016886 |
| 2015-03-19 | 47 | 0 | .000956 | .000956 | .001748 | .016837 |
| 2015-03-26 | 113 | 3 | −.000585 | .000057 | .002005 | .016987 |
| 2015-03-31 | 60 | 0 | .001082 | .001082 | .001727 | .016816 |

Omission here changes only the evaluation average. Leaving out the
five-target date matters more than leaving out the largest. These are
dependence checks on seven reused dates. None supplies independent
evidence that a recipient heard the opening. The role assignment,
recorder paths, missing calls and shared activity remain uncertainties.
The next decisive observation is a continuous independently attributed
sequence with a clock at the recipient, including enough follow-up to
check the last click.

## Reproduce

Use the pinned CSVs in [S01](../SOURCES.md#s01-dominica-dialogues)
(Sharma et al., Project CETI and Dominica Sperm Whale Project, 2024,
`7228c8e`) and [S19A](../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant, 2026, `aab40e2`). Standalone
CSV permissions are unclear; link to the originals. Keep both files
under an external directory `D`. Tested with Python 3.14 and NumPy
2.4.4. Both hashes are checked. No audio or other downloads needed.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/duration_boundaries.py \
  "$D/sperm-whale-dialogues.csv" \
  "$D/dswp-2014-2016-retagged-maor-2025.csv" --details
```

Of 2,461 S19A rows, set aside 101 initial starts, 1,258 same-side
starts, 76 late, 76 without adequate history, 20 in invalid or
disputed windows, 19 possible collisions and 357 without a timely
opening. Of 2,983 links across the development views, all 554 scored
B starts have complete counterparts. Onset alone gives 2,980 links,
the same 554 targets and the same results. Shifting by ±30 s gives
zero links. We use integer nanoseconds following #151.

`screen` records each S19A line and decision. `case` gives tag, B,
P, A, B role, S19A seconds, three predictions, S01 line and seconds.
`refit` gives link method, outcome table, S19A target and all three
predictions. Without `--details` look for
`combinations 4096 saving % range 0.844833 4.356500 reach 5% 0`.

A second local calculation used SQL window functions, decimal
arithmetic and unstandardized normal equations with a variance penalty
on each slope. It matched every screen, both sets of 554 predictions
within 10⁻¹² s, the five changes in winner, P margin failure and
all bounds by direct enumeration. This checks arithmetic on the same
observations.
