# Does the half-second of another start help time a return?

**T-1028 · Inconclusive.** [PR #1028](https://github.com/DenisSergeevitch/whales2human/pull/1028) · @artkruglov with OpenAI Codex · [T02](shared-rhythm.md) · [reproduce](../../experiments/README.md#t-1028-half-second)

A coda is a short series of clicks. Suppose we know that another
coda started in a particular second. Does knowing **which half** help
predict the tagged whale's next marked start?

On seven dates, a return fell in the forecast window after **32/110**
late starts and **12/146** early ones. That gap looks promising.
But the tagged whale's own clock matters. The forecast gained **0.01250
bits per decision**. Reassigning labels at the same elapsed second
gave **0.01281** on average within the original Tag × REC keys and
**0.01228** after splitting a pooled key into its three sections.
Both groupings missed the planned timing threshold. We cannot separate a response
from shared timing or annotation patterns here.

## What was predictable?

We reused the Dominica Sperm Whale Project recordings as retagged by
Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)).
B denotes their local focal role 1. A pools all other marked sources.
One A could be a different animal from the next. Related work
includes [return timing](return-clock.md), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737),
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865),
[#866](https://github.com/DenisSergeevitch/whales2human/pull/866)
and [#933](https://github.com/DenisSergeevitch/whales2human/pull/933)
on overlapping or related material. Here every prediction
already has exactly one A in a known second. Only its half is added.

- After a B start at b, check at t = b + k + 0.2 s, k = 1 to 7, until
  the next B. Use only starts and clicks strictly before t for inputs.
  The cue second is [t−1.2, t−0.2). Late means the second half.
  The outcome is a marked B start in [t, t+1). The buffer separates
  starts. It supplies no measured reaction time.
- Score only between successive B marks at most 10 s apart in the same
  recording, with a preceding B within 10 s. This **uses hindsight**
  to select documented returns. Zero means the next recorded start came
  later. Missing annotation cannot establish silence. The target is
  conditional timing, with no forecast of whether B ever returns.
- Fit a ridge logistic model on B's previous interval, recent count,
  elapsed second, clicks so far in b and time since its latest click.
  The context model adds A counts in the five seconds before the cue
  second and the 200 ms buffer. Keep the same histories and multiply
  its odds by √2 for late and divide by √2 for early. The ratio of
  these multipliers is two. The motivation was to separate own and
  partner history ([S1028S](../../SOURCES.md#s1028s-call-history)) and
  test finer timing while preserving coarse counts
  ([S1028J](../../SOURCES.md#s1028j-timing-resolution)).
- Average log loss in bits within date, then equally across dates with
  forecasts. Lower is better. Fit on the other six development dates
  for each held-out date. Use all seven development dates for the
  later sensitivity set. All dates have been used in prior research.
  This is exploratory. The later set offers no independent replication.

## Results and attempts to break the forecast

[Plan before scoring](https://github.com/artkruglov/whales2human/blob/37c2aa9d1ea1d5efc586991e82ab48a6c72dd028/experiments/half-second/plan.md)
· [frozen implementation](https://github.com/artkruglov/whales2human/commit/18ea53239eecfb0a796ef27625e1e19690ad7fdf)
· [details and subsequent check](../../experiments/half-second/design.md).
No prediction or threshold changed. Both halves occurred on six
development dates, with 256 decisions and 44 starts overall. This
cleared the planned minima of four dates, 100 decisions and 20 starts.

| Set | B alone | Context | Add half | Gain | Dates improved | Worse decisions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | .362081 | .366504 | .354008 | +.012496 | 5/7 | 90/256 |
| Later | .224355 | .227363 | .202018 | +.025344 | 4/6 | 17/55 |

Entries for each half give starts / decisions. The last column removes
that date and repeats the evaluation including any affected training.
The large 2 March recording date supplies 141/256 decisions.

| Date, tag | Early | Late | Gain | Gain without date |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 106a | 0/6 | 1/2 | +.03285 | +.00965 |
| 2014-04-24 114b | 0/6 | 0/5 | +.01826 | +.01079 |
| 2014-04-29 119b | 0/2 | 0/1 | −.02272 | +.01832 |
| 2015-03-02 061b | 8/78 | 22/63 | +.02708 | +.01436 |
| 2015-03-19 078a | 2/13 | 3/10 | −.02521 | +.01889 |
| 2015-03-26 085a | 1/35 | 6/29 | +.00761 | +.01440 |
| 2015-03-31 090b | 1/6 | — | +.04960 | +.00639 |
| **Later dates in plan order** | | | | |
| 2015-04-01 091b | 0/5 | 1/8 | +.02622 | +.02517 |
| 2015-04-07 097a | 0/2 | 1/2 | +.05796 | +.01882 |
| 2015-04-10 100b | 0/12 | 1/8 | −.01503 | +.03342 |
| 2016-04-24 115b | 0/2 | 0/1 | −.01305 | +.03302 |
| 2016-05-12 133b | — | — | no role 1 | — |
| 2016-05-13 134a | 0/3 | 1/1 | +.06308 | +.01780 |
| 2016-04-12 103a | 0/10 | 0/1 | +.03289 | +.02384 |

**Timing control failed.** Rotate the early/late labels across eligible
decisions in order within each S19A Tag × REC key, without moving any recorded
start. The forecast beat **837/999** shifts, below the required 95%.
The mean shifted gain was +.00338 and the 95th percentile +.01782.
Only 19/36 keys had both labels. The later forecast beat 726/999
(mean +.01768, 95th percentile +.03657) with 8/20 mixed keys
and only four starts. These are diagnostics. Changing activity and
unequal histories can make assignments nonexchangeable.

- The development gain cleared .01 bits and beat B alone. Dropping
  any one date left a gain. Resampling fixed date scores 20,000 times
  gave central 95% ranges of −.00724 to +.03112 and +.00049 to +.04934
  respectively. These describe date sensitivity with few groups and
  shared training data. They cannot establish a population effect.
- For k ≥ 2 without a new A in the buffer, gains were +.03594
  (39/98 starts) and +.07365 (4/17). Reversing the direction lost
  .02889 and .03957 bits. With the forecasts fixed, gain is concave
  in the nonnegative weight on ±½. Even maximizing on each scored set
  via the derivative gives only .01310 and .03838 bits at weights
  .884 and 1.682. These are descriptive upper bounds for this update.
- **Counterexamples.** At S19A lines 1647/1648/1649/1650 (previous B,
  B, A, next B), k=1, an early cue lowered the forecast from .02854
  to .02035 and B started in the window. Loss rose .488 bits. At
  3010/3012/3013/3014, k=3, a late cue raised .62031 to .69792 but
  B started later. Loss rose .330 bits. The largest development date
  win, 090b, contains only early cues. It cannot compare both halves.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the development
gain is .0115 bits, and with the joined codas cut apart too .0105. It
then hangs on one row: with the starting times of S01 for the codas of
line 3228 it is .0072 and misses the .01 that were asked. The reassigned
labels give .0119, .0091 and .0060, so the forecast beats them or not
depending on that row too. It beats 811, 815 and 681 of 999 shifts
(published 837). We cannot separate a response from shared timing, as
before.

### Why the crude difference can mislead

**Post hoc diagnostic** [specified after both scores](https://github.com/artkruglov/whales2human/commit/58169b94319939990735154e0037074643242f3d).
The first decision accounted for **113/146** of all early cues but
only **43/110** of late ones. Just 3 of those 156 decisions saw a start.
At later decisions the fractions were 11/33 early versus 30/67 late.
A rotation can change how often each half falls at the first decision.

Keep each Tag × REC key **and k** fixed. Within each group, let q be the
fraction of late labels. Average each saved prediction's gain with
a late label weighted q and an early label weighted 1−q. Linearity
gives the exact mean over uniform reassignments even for dependent
decisions. Groups with constant labels cannot change.

| Set | Groups | Both labels | Both labels and outcomes | Observed gain | Reassigned mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 71 | 24 | 7 (81 decisions, 3 dates) | .012496 | .012808 |
| Later | 30 | 6 | 1 (3 decisions, 1 date) | .025344 | .021178 |

### Section sensitivity

Post hoc, following [@vezmenov's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/1028#issuecomment-7926085434)
and [T-366](../failed/local-turn.md). The S19A key `sw061b00` pools
three sections of [S01](../../SOURCES.md#s01-dominica-dialogues).
The original controls could move labels across gaps over 600 seconds.
We split only this key for both development controls, keeping all 256
forecasts, outcomes, date weights and the later set unchanged.

[Match starts](../../experiments/half-second/sections.py) on the same
tag within 0.1 ms. All 838 have a unique section. S19A lines 875,
876, 955 and 956 each match two rows within 003. Sections 002, 003 and
004 have 74, 724 and 40 starts and contribute 7, 59 and 7 decisions.
For each decision all four marks belong to the same section. Restart
seed 1028 for each control run, using forecast file order (002 to 004).
For reassignment, a cell also fixes k. Mixed cells vary in both early
or late label and outcome.

| Grouping | Units | Shifts beaten | Mixed / all cells | Decisions in mixed cells | Reassigned mean | Observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Planned Tag × REC, pooled | 36 | 837/999 | 7/71 | 81 | +.012808 | +.012496 |
| Split sw061b00 only | 38 | 857/999 | 8/76 | 45 | +.012277 | +.012496 |

The reassigned mean moves from just above the observed gain to just
below it. Far fewer decisions retain both contrasts. Neither rotation
count reaches 950 wins. The verdict remains inconclusive. This cannot
establish a shared clock or show that animals ignore one another.

## What the archive can support

One primary tag per date. Additional views enter only the [T-189](../failed/identity-reply.md)
competing-credit screen. Flag equal-length focal trains across tags on
the same day with every interval within 2 ms. Also flag incomplete
marks and starts within 2 ms of any other row's click on that tag,
including tied starts. Mask the full span of incomplete rows. These
retrospective screens can select outcomes. They cannot separate direct
paths, echoes, calls in progress or unnoticed calls. Rounding to ns
for arithmetic gives no assurance of clock accuracy.

| Sequential accounting | Development | Later |
| --- | ---: | ---: |
| Primary keys / marks, extra marks screened | 99 / 2,423, plus 569 | 56 / 723, plus 218 |
| Incomplete / disputed / close primary marks (can overlap) | 12 / 45 / 47 | 158 / 11 / 50 |
| B anchors considered | 848 | 195 |
| Exclude no recent B, then no return in 10 s, then failed endpoint screen | 137, 120, 68 | 38, 32, 27 |
| Already returned before first tick after those screens | 0 | 0 |
| Remaining anchors / decisions before cue check | 523 / 1,927 | 98 / 392 |
| Exclude no A, multiple A, failed cue screen | 1,652, 12, 7 | 332, 0, 5 |
| Scored keys / anchors / decisions | 36 / 236 / 256 | 20 / 53 / 55 |

[Independent computation](../../experiments/half-second/check.py)
started from each A using decimal time, focal flags and a separate
least-squares fit. It matched every eligible decision, label, subset
and probability to 1e−8. This checks arithmetic on the same data.

**Next test.** First measure how often a shared activity process alone
passes the controls and whether an inserted response can be detected.
Then use continuously covered encounters with independently localized
sources and enough within-recording contrasts. Where sound travel time
varies measurably, check whether B's timing follows arrival at B more
closely than emission at A. Require an advantage over pre-arrival
controls. No hearing, movement, causal effect or meaning follows here.
