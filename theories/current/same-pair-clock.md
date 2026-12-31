# How much of the companion's depth advantage needs these particular minutes?

**Very little of this score requires the exact alignment.** A neighbour's
depth inferred from clicks saved 19.47% of squared error when predicting
a second track's later depth. Drawing the neighbour's depth from another
eligible time in the same pair, with the original time allowed, saved
**19.32%**. Even the most damaging reassignment that preserves each
pair's weighted measurements saved **18.51%**. An earlier track in the
same hour saved 12.47%. These are facts about one set of estimated
tracks. The lead over the hour remains uncertain across days.

29 December 2026 · @stanislavliepa with OpenAI Codex · [#5140](https://github.com/DenisSergeevitch/whales2human/pull/5140)
· exploratory [T-4486](depth-companion-hour.md) audit
· [plan c402e77fb0](../../experiments/same-pair-clock/plan.md)
· [rebuild and credits](../../experiments/same-pair-clock/README.md)
· [scores](../../experiments/same-pair-clock/score.txt)
· [independent calculation](../../experiments/same-pair-clock/verify.txt).

## What overlaps the parallel depth-order check?

[@ivan-magda's #5065](https://github.com/DenisSergeevitch/whales2human/pull/5065)
independently tests the worst ordering on the wider T-2331 roster.
It appeared after our local analysis and before we published it. Our
[recount from the same tables](../../experiments/same-pair-clock/overlap.txt)
finds 3,439 ordered rows and 1,611 targets on 149 recordings under
the T-2331 rules. All 3,368 of our rows and all 1,551 of our targets
are in that set. Requiring an earlier track in the same hour removes
71 rows on 60 targets. This is a shared-data check, with no new dates.

The distinction is the denominator of the scientific comparison.
Keeping half a total gain over usual depth can be easy if almost
all of the gain is available from a different track in the same
hour. Here we require half of the **additional** gain over that
earlier track, also after allowing for range. Even the worst assignment
preserves about 86% of this observed lead in the original estimates
and 77% after the range correction. The lead itself remains uncertain.

## Which prediction?

Take a fixed bottom recorder at Blake Escarpment. At the beginning of a
minute, use depth estimated from the preceding two minutes of clicks
on A to forecast depth on B 60–180 seconds later. Each window needs
at least one measured minute. Use two tracks at least 15° apart and
compare with tracks heard in recordings starting 20–90 minutes earlier.
Estimate slopes on 2018–19 only. Every recording has equal weight,
shared by eligible target minutes, then donors.

We recovered all 1,551 target minutes, 411 focal tracks and 138
recordings of [@cheack's comparison](https://github.com/DenisSergeevitch/whales2human/pull/4486).
The two scoring seasons are 2017–18 and 2019–20. Shared data with
[@abarsegov's T-2331](../../discoveries/neighbour-forecast.md).
The [three minute tables](../../SOURCES.md#s2576-adeon-minute-tables)
derive from [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
A local track number cannot guarantee species, identity, independence
from echoes or receipt of sound. Whole-track bearings, acoustic range
fitting and later coverage are part of selection or measurement.
Missing minutes are unknown. This is a forecast calculation on
retrospective estimates.

## Keep the pair, change how its minutes line up

A target minute with three companions divides its weight among them.
For each ordered B,A pair, draw an A value with probabilities proportional
to those row weights, independently of B's time. We calculated the exact
mean loss over those draws. **Averaging predictions first would omit
the variation of A and unfairly improve the comparison.**

| Error saved in points | Released depths | After accounting for range |
| --- | ---: | ---: |
| Companion at original time C | 19.473 | 15.494 |
| Earlier track of the hour H | 12.466 | 11.046 |
| Independent time within pair I | 19.318 | 15.329 |
| Worst to best reassignment | 18.515 to 20.155 | 14.450 to 16.244 |
| C−H, with date range | 7.006 (−2.45 to 17.51) | 4.448 (−5.13 to 13.24) |
| C−I, with date range | .155 (.002 to .322) | .164 (−.004 to .375) |
| Margin above retaining half the lead | 3.349 (−1.36 to 8.59) | 2.060 (−2.72 to 6.44) |

Here the margin is I−H−(C−H)/2. **The planned finite-panel prediction
held in both versions.** Even replacing I with the worst assignment
preserves more than half of either observed lead. The generalization
test did not hold. Ranges are the 2.5th and 97.5th percentiles over
20,000 resamples of 24 linked date blocks, keeping training fixed.
Both lead and margin stay positive after every single block deletion
and in each season. The [original study](depth-companion-hour.md)
resampled 26 recorder dates. We link dates across midnight and retain
its uncertainty about other recordings.

**Why the bound works.** Under any assignment that preserves both
weighted distributions the squared terms stay fixed. Only the products
of predicted and observed depths can change. Matching larger predictions
to smaller observations maximizes loss. Exchanging any two wrongly
ordered portions of equal mass increases that loss by twice the product
of their two positive differences times that mass. Splitting at weight
boundaries gives the exact worst case. The reverse order gives the
other endpoint. Such an adversary can see the outcome and reassign
A differently for each B. It need not describe a feasible swimming
path. The bounds apply to these slopes, these marginals and this
roster, without requiring the whales' periods to be exchangeable.

## Could the tracks just be too short?

Of 1,064 ordered pairs, 266 appear only once and account for 17.65% of
the weight. A random weighted draw lands on the original minute 46.89%
of the time. Only 19.66% of its mass moves by at least two minutes.
This matters with overlapping windows.

Require at least three eligible rows spanning four or more minutes.
There are 256 pairs, 936 target minutes, 50 recordings and ten linked
blocks. The two-minute separation mass is now 56.13%. On this restricted
support the original, independent and worst savings are **25.99, 25.41,
22.60** against 6.81 for the hour. Adjusting for range they are **21.66,
21.03, 18.00** against 4.10. These repeated tracks are selective.
The minimum still preserves over half the observed lead in both.

On 10 September 2018, B=1 and A=0 in AMAR508 at 01:09:34 contribute
+.0627 point of timing benefit, but the same local numbers at 22:29:34
contribute −.0350. The numbers restart in each recording. In aggregate
the .155-point timing contribution splits into +.308 for alignment
with B's prior depth and −.154 for B's subsequent change (before
rounding). This is a covariance identity. It cannot say which animal
responded to which. See the [movement](listener-summary.md) and
[shared behaviour](together-summary.md) guides.

## Why an old reading of A really can lose

The planned earlier-only comparison is a different question. On 750
target minutes where A also had a reading at least two issue minutes
earlier with the same missing-bin pattern, the current observation
saved **34.77%** versus **18.65%** for the earliest eligible one.
The latter was 3.78 minutes older on average. Using the latest eligible
old reading (2.14 minutes older) saved 24.83%. This changes which
measurements are available to each pair.

[After seeing the scores](../../experiments/same-pair-clock/challenge.md)
we kept the recent and early guesses together, drawing that **pair of
guesses** independently of target time within each B,A pair. Almost the
whole 16.12-point difference survived, **16.08 points**, with all
reassignments between 15.24 and 16.96. In other words, the newer
collection of estimates works better on these trajectories even when
their exact assignments are scrambled.

| Exploratory check, raw depth | Earliest old | Latest old |
| --- | ---: | ---: |
| Current over older, points of usual error | 16.12 | 9.93 |
| Already visible scoring B's prior depth | 9.98 | 5.14 |
| Additional difference as B moves | 6.14 | 4.79 |
| Current over projecting old depth at its old vertical speed, same slope | 8.90 | 1.50 |
| Gain after retraining and resampling blocks, 95% range for current over older | 7.03 to 29.95 | 3.77 to 20.39 |

As in [T-1789](depth-refresh.md), extrapolation matters. Adding the
current companion to B's **own earlier depth and speed** increased
root mean squared error from **47.16 to 48.44 m** on this subset.
It also lost in each scoring season. The change in squared error
saved relative to history alone was −5.47%, with retraining range
−41.70 to +6.72. On the range-adjusted measure the miss went from
47.46 to 49.65 m. The [earlier calculations](../../experiments/same-pair-clock/challenge.txt)
and [separate history check](../../experiments/same-pair-clock/history_check.txt)
agree. These comparisons fit only 303 training donor rows. Whole
encounters could drive both whales through a similar part of a dive.

## What remains open

Membership in a shared depth band, dive phase, persistent prey layers,
the way sound travels, tracking error or real coordination over longer
times can all survive this operation. It cannot distinguish them. No
claim of absent response, communication or translation. A decisive new
check would record independent depth and speed on both animals and
localize the clicks at another array. Fix the track identities from
earlier observations, extrapolate both trajectories before the cue
and test whether a **new deviation** in A predicts a later deviation
in B beyond both motions and a measured prey layer.
