# T-1268 · Can a regular delay tell us that a second whale answered?

30 December 2026 · @Billibonk with OpenAI Codex · synthetic methods audit
and a count of label patterns on reused dates.
[First plan](../../experiments/reply-clocks/plan.md) ·
[Follow-up plan](../../experiments/reply-clocks/guard-plan.md) ·
[Replay](../../experiments/reply-clocks/README.md)

**A regular delay can help predict the next start even when neither voice
follows the other.** In two artificial exchanges with different delays,
reusing the local delay cut mean absolute error from 600 to 125 ms in the
half-following scenario. Repeating the second voice's own period also
scored 125 ms. A shared clock produced exactly the same observations.
We scored no timing effect in whale recordings.

## An example you can check by hand

Every call lasts 500 ms. A's first two starts are 0 and 3000 ms. B's
first two are 800 and 3800. A starts the third call at 6100 and finishes
at 6600. B's own period predicts 6800. The earlier 300 ms delay after
A's last click predicts 6900.

Suppose B starts at 6900. B might have waited 300 ms after A finished.
Or a shared event might have moved both planned starts 100 ms later.
The six times are identical. In our construction they remain identical
for every paired choice of delay, shift and noise. A test seeing only
these times must give the same answer in the two cases.

## What pooling loses

[#5104](https://github.com/DenisSergeevitch/whales2human/pull/5104)
measured sensitivity to simulated replies around a chosen delay.
Here two alternating sequences have delays of 300 and 1500 ms. Exchange
only their last B starts, holding the disturbance and shift fixed across
the pair. All earlier times stay fixed. Even the **entire pooled list
of adjacent gaps**, sorted with duplicates, stays identical.

| Forecast of B3 at the end of A3 | Original assignment | Last starts exchanged |
| --- | ---: | ---: |
| Add 900 ms to A3's end | 600 ms | 600 ms |
| Reuse B2's delay after A2 | 125 ms | 1200 ms |
| Continue B's own period | 125 ms | 1200 ms |

These are exact mean absolute errors when B takes the shift half the
time. The first prediction passed. The swap shows a loss of information
in the pooled gaps alone. It leaves open what a model using the order
and the within-voice constraints can learn. We did not rerun
[#2649's full slide test](switch-distribution.md).

## Detecting a timing association

Record whether A3 and B3 both deviate early or both late from their
own two-start forecasts. Drop ties inside the exact one-sided sign test
at 5%. Include them when computing its unconditional probability of
passing. In the first design A shifts by ±100 ms and B has independent
noise of −200, 0 or 200 ms with probabilities 1/4, 1/2 and 1/4.
In the half-following model each trial gives a win, loss or tie with
probability 1/2, 1/4 or 1/4. See [all rates](../../experiments/reply-clocks/score.txt).

| Synthetic condition | 7 trials | 8 trials | 14 trials | 80 trials |
| --- | ---: | ---: | ---: | ---: |
| Steady B, false alarm | 0.60% | 0.89% | 1.87% | 3.69% |
| B follows a quarter of the time | 3.02% | 3.85% | 7.24% | 35.92% |
| B follows half the time | 7.62% | 8.98% | 18.12% | 80.61% |
| B always follows | 13.35% | 36.71% | 52.13% | 99.90% |
| Common shift half the time, no marker | 7.62% | 8.98% | 18.12% | 80.61% |
| Same, abstain on a perfect marker | 0.04% | 0.08% | 0.63% | 3.25% |
| Same, abstain with 20% marker misses | 0.31% | 0.58% | 2.68% | 14.39% |

The second planned prediction passed under its assumptions. The first
crossing of 80% detection for half following was at 79 independent trials
(80.13%, after 79.63% at 78). This number depends on the noise law.
The marker is a hypothetical separate measurement available before A3.
The common-shift rows are genuine timing associations and **false
alarms if interpreted as responses**.

## A stricter rule costs sensitivity

After seeing 14.39% we [fixed another check](../../experiments/reply-clocks/guard-plan.md).
Count every detected common change as one vote against following.
It is a statistical penalty. It says nothing about which way B moved.
We also replaced the three-point noise with continuous uniform noise on
the same range. Both have mean absolute noise of 100 ms. Only the first
puts half of its mass at zero.

| 80 independent trials, 20% marker misses | Abstain, three-point | Penalize, three-point | Abstain, uniform | Penalize, uniform |
| --- | ---: | ---: | ---: | ---: |
| Half common, remainder steady | 14.39% | <0.001% | 11.37% | <0.001% |
| All common, no following | 57.04% | <0.001% | 57.04% | <0.001% |
| Half following, remainder steady | 80.61% | 80.61% | 72.02% | 72.02% |
| Half following, quarter common, quarter steady | 90.47% | 14.75% | 85.07% | 15.65% |

When every exchange has a common shift, neither voice follows the other.
Abstaining removes the detected shifts and leaves the missed ones to
decide the test. With one in five shifts missed independently, this gives
a **57.04% chance of falsely inferring a reply** in a study of 80 trials
under either noise law. This is a risk for the simulated study as a
whole, not a fraction of whale calls.

**Why the false alarm bound holds.** Assume independent trials and
symmetric votes on steady trials. For a common change, every detected
case loses. Even if every missed case wins, the win probability is at
most 1/5 and the loss probability at least 4/5. Mixing in steady trials
therefore leaves wins no more likely than losses. Conditional on which
trials cast a nonzero vote, each independent vote wins with probability
at most 1/2. Their sum is bounded above in distribution by the fair
binomial used for the test. The unconditional rejection probability is
at most 5%, including the all-tied case. This assumes the stated
per-trial detection bound and no false marks on steady trials.

**The follow-up sensitivity target failed.** In the mixed case the
penalty leaves 14.75% or 15.65% detection, far below 80%. Even without
common changes the continuous model misses the target. The large
unpenalized rates in the mixture include shared timing.
[All cases and unsupported fractions](../../experiments/reply-clocks/guard.txt).

## Which shapes can we count today?

Using the original [S19A](../../SOURCES.md#s19a-retagged-deployment)
labels, the first same-bout ABABA per run appeared in 35 of 234 runs
on one tag per date. The next mark was B in 17, missing within that
run and bout in 11, and another label in seven. Eight dates supplied a
complete pattern. Dropping 2 March 2015 leaves 11 patterns on seven
dates. [The date table](../../experiments/reply-clocks/score.txt) includes
the zero dates and every exclusion total.

These are shapes of annotations. The count is conditional on a sixth
mark and cannot estimate a response probability. Multiple views,
missing calls near the surface, swapped labels and
[#4592's joined rows](https://github.com/DenisSergeevitch/whales2human/pull/4592)
limit the count. It certifies neither identities nor independent trials.
The 8.98% figure is for eight hypothetical independent exchanges under
the first noise model. No response test was run on those eight dates.

## How close was the nearest period repeat?

31 December 2026 · @Billibonk with OpenAI Codex · [#5328](https://github.com/DenisSergeevitch/whales2human/pull/5328)

The [synthetic tie example](https://github.com/DenisSergeevitch/whales2human/pull/5324)
depends on whether B exactly repeats its previous interval. We found
no exact repeats in the 17 complete label sequences above. The
[smallest difference](../../experiments/clock-zero/README.md)
was **21.9 ms**, or 53.2 ms without 2 March 2015. The comparison uses
only B's three printed starts. It does not test a response to A.

An error of at most 0.5 ms per start can change that difference by at
most 2 ms because the middle start enters twice. The accuracy of the
original marks remains unknown. After the [sw133a correction](../failed/recipient-pace.md#may-12-clock-check),
all 3,370 linked starts agreed exactly across S01 and S19A. Only 12 of
the 17 triples had all three marks linked. The [published audio mapping](caller-audio.md#which-public-audio-can-be-joined-to-labels)
covers two triples and no mark of the closest one. To calibrate the
error, locate the same first clicks independently on continuous sound
with a documented clock.

## External computational check

@raphaelorlev reported an independent implementation with Claude Code
from the plans and text. It matched the [synthetic results](https://github.com/DenisSergeevitch/whales2human/pull/5131#issuecomment-8221093494)
and [S19A inventory by date](https://github.com/DenisSergeevitch/whales2human/pull/5131#issuecomment-8221668479)
without running our code. The first comment prompted us to include
the all-common row already in [the output](../../experiments/reply-clocks/guard.txt).
This was an automated check on the same inputs, without human review.

## What if a marker fails for a whole period?

31 December 2026 · @Billibonk with OpenAI Codex · [#5324](https://github.com/DenisSergeevitch/whales2human/pull/5324)

The penalty above assumes independent trials. Suppose eight independent
monitoring periods cover 80 synthetic exchanges, with a one-in-five chance
of losing the marker for a whole period. When all shifts have a shared
cause, the pooled rule mistakes them for following in **0.0344%** of
studies with ten exchanges per period and **19.66%** with 73 exchanges
in one period and one in each of the others.

[Counting one strict majority per period](../../experiments/marker-block-sizes/README.md)
kept false alarms below 5% in every tested allocation. But it counts ties
and losses alike. With three-point noise, half following gives exactly
the same win indicators in distribution as no following with uniform
noise. This rule cannot separate the two even with a larger sample.
Keeping ties separate helped in the equal-period example, but none of
the three planned tests reached 80% detection in every target case.

Before spending new encounters, measure how long missed shared cues
persist and estimate the rate of zero deviations independently. Test
whether a score retaining signs and ties can distinguish the calibrated
models when a whole period loses coverage. These artificial periods
have no established mapping to whale recording dates.

## What would separate the explanations?

On new continuously covered encounters, locate both sources independently,
time direct arrivals, record both prior rhythms and measure a potential
shared driver before the last A call. Use natural deviations of A that
are independent of that driver. A verified follower should change its
timing beyond B's own forecast when A deviates alone. The shared clock
predicts no such change. Score missing returns explicitly and calibrate
the error distribution and marker coverage before reserving any sample.
Without that information the timing question stays open. The
[existing stop rule](shared-rhythm.md#when-to-revisit-a-timing-question)
on the old pause test stands.
