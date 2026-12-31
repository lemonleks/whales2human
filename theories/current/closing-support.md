# Which closing-gap comparisons could resolve a 100 ms advantage?

[T-998](https://github.com/DenisSergeevitch/whales2human/pull/998)
· @weals-theater with OpenAI Codex · exploratory, 21 December 2026
· [Plan and replay](../../experiments/closing-support/)

**Within the same recording identifier, all 2,704 matchings that clear
the sample floor save at most 32.18 ms.** Across recordings on the same
tag, the original 142.58 ms lead can even change sign by processing
alarms in a different order. Neither exercise identifies a response.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this stays with
every click listed once. With the joined codas cut apart too there are
17 pairs instead of 15 on the same five dates, and it no longer follows.
Then 392,994 matchings within one recording clear the floor, they save
−127 to +895 ms, and 354,830 of them save more than 100 ms. The matching
with most pairs saves 392 ms instead of 24. The original lead of 142.58
ms becomes 448 ms and keeps its sign in every processing order (164 to
660 ms). These are the same few cases under another table. They do not
show which matching is right.

## What was already known

[#501](https://github.com/DenisSergeevitch/whales2human/pull/501)
by @AlexVolkov31 compares a W01 opening with a peer reaching the same
click without a long gap. At the first ≥100 ms interval ending at click
nine or later, does the other local side start sooner? Cap both waits
at two seconds. Average peer minus alarm within date, then equally
over dates. [#510](https://github.com/DenisSergeevitch/whales2human/pull/510)
asks if the first subsequent series switches sides. @siriusfreak's
reviews already identify sparse discordance, six cross-recording
matches and the p-value limit on four dates. This check changes the
entire allocation and asks which limits survive **every** admissible
allocation. [#574](https://github.com/DenisSergeevitch/whales2human/pull/574)
uses a different outcome and [#833](https://github.com/DenisSergeevitch/whales2human/pull/833)
studies recorder choice for W01. No new W01 count or Pacific result.

[Sharma et al., DSWP and Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues)
supply starts, intervals and local roles. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
supply a retrospective agreement screen and social units. Both reuse
recordings. A wearer label versus pooled other labels does not identify
a listener. A later mark through the horizon does not establish continuous
coverage. The cap means no qualifying annotated start by then.
Shared context, the additional time spent inside the alarm gap,
grouping, echoes and travel delay can all affect interpretation.

## Reproduction and expansion

At the [#501 revision](https://github.com/AlexVolkov31/whales2human/blob/4e4c73531a3a73c95ae1fdf3235ec7c705ea7ce1/experiments/closing_entry.py)
3,083 of 3,840 rows fall on the selected tags. Exclude 349 cross-view
matches and 238 lacking unique agreement. A blank focal label cannot
verify agreement. Development gives 88 eligible openings and 59 alarms.
Eight served as a peer, 17 overlapped an ongoing opposite call, two
lacked coverage, two had uncertain successors and 15 lacked a peer.
The six spent later dates give ten openings, six alarms, two ongoing,
three uncovered and one unmatched. **No later edge**, even before
excluding used rows. Do not treat this as a failed replication.

Require same tag and side, pace within 10 ms and elapsed time before
the gap within 100 ms. Preserve full-row credit and follow-up checks.
The original greedy replay gives the same 15 pairs on four dates,
12 tied at both caps. The 100 ms reaction floor retains the same gain.
Peer minus alarm is +129.275 and +546.325 ms on 404/415 and 407/410
in one stretch, and +990.4833 ms on 1760/1701 across recordings.
The [#510 frozen list](https://github.com/AlexVolkov31/whales2human/blob/d2b52a445e7ad7af6f1b627d191fb20eb12c8e1e/experiments/floor-after-gap-plan.md)
also gives the known 3 vs 2 switches, a 12.5 point equal-date gain.
The only separating switch uses 1760/1701.

Build all 129 directed matches on 35 distinct comparison rows before
the greedy step. Each row can be used just once in either role. Counts
below are combinatorial, with no probability assigned to a matching.
Extrema stress sensitivity. There is no selection of a new predictor.

| Allowed matches | Pairs | Distinct allocations | Wait gain, ms | Switch gain, points |
| --- | ---: | ---: | ---: | ---: |
| Original per-date totals 9/2/1/3 | 15 | 1,165,508,640 | −196.62 to +275.67 | −9.72 to +23.61 |
| Same totals, preserve greedy peer priority | 15 | orders can coincide | −141.50 to +275.67 | −6.94 to +23.61 |
| Maximum possible 11/2/1/3 | 17 | 12,627,840 | −161.35 to +204.68 | −7.20 to +19.32 |
| Same REC, ≥10 pairs and ≥3 dates | 10–11 | 2,704 | +5.39 to +32.17 | 0 |
| Same REC, maximum | 11 | 288 | +24.13 | 0 |

[All bounds](../../experiments/closing-support/ranges.csv)
· [witnesses including order](../../experiments/closing-support/witnesses.csv)
· [date counts](../../experiments/closing-support/dates.csv).
Minimum total matching cost at the original sizes gives +187.14 ms.
For a counterexample, start instead with alarms 50, 2, 328, 51,
121, 123, 883 and 119. The lowest-cost available peer for 2 then
becomes 407. The full order in the negative priority witness gives
−141.50 ms. The parent's actual order is fixed.

Only 061b and 085a have **any** positive edge. 090a ties and 106a
can only tie or hurt. For any assignment, leave positive dates
unchanged and flip any subset of nonpositive dates. None reduces
the observed sum. Thus the one-sided sign-flip tail is at least
**1/4**, attained by the original list. No rematching can meet .05.
The same-REC restriction leaves just four edges with unequal waits,
all between 404 or 407 and 410 or 415. Dropping 061b removes the
entire local contrast. That restriction is a new control for common
conditions. REC boundaries are not independent encounters.

**Two further checks.** A shared clock 100 ms after the preceding
click preserves switches on every edge using the original eligibility.
Five edges would have an ongoing opposite series on this clock, none
in the frozen list. Separately all ten 106a edges occur past W02's
suspected release cutoff ([S06](../../SOURCES.md#s06-depth-and-posture)).
Removing them leaves 119 edges and 12 original pairs. The priority
range still crosses zero (−20.07 to +367.55 ms). Same-REC capacity
falls to nine, below the ten-pair floor.
[Release sensitivity](../../experiments/closing-support/guard-ranges.csv).
The flag is a precaution. There is no matching flag for 090a.

## How much independent observation might help?

Unequal-size moments on the 15 original differences give within-date
SD 262 ms and between-date SD 132 ms. Omitting one date at a time
gives between SD 0–171 ms after truncation. Removing 085a reduces
the mean to 25.02 ms. Treating A (061b and 106a), U and F as three
social groups gives within and between SD 253 and 206 ms.
This diagnostic pools pairs within a unit. The design below instead
balances visits within a unit.
[Estimates including negative variances](../../experiments/closing-support/variance.csv).
These few reused blocks cannot pin down independent variability or
how often an hour yields a valid match.

Assume one potential pair per live hour after 15 minutes of setup
per visit, a shared gamma rate with CV 1 and no travel cost. Optimistic
visits are independent with 5% whole loss, 85% pair retention and
30% unequal waits. Conservative visits come in twos per group with
20% loss, 60% retention and 20% unequal waits. Signs share a group
draw 20% or 60% of the time. A stress model concentrates all unequal
waits in one third of groups with 80% of signs following the group draw. Compare new groups using all matched
pairs, including ties. **100 ms** is the parent's useful boundary.
A positive detection at that boundary need not establish a benefit
above it.

At 384 h in the conservative model, a one-sided group Student test
detects a positive difference in 92.4%, 90.7% and 85.2% of simulations
at that boundary. For one-hour visits detection is 5.2%, 42.7% and
100% at zero, 50 and 150 ms respectively. The chance of mistakenly
ruling out a real 100 ms effect is too high. A separate 50,000-run
check gives 6.53%, 6.89% and 7.40% against a 6% screening limit.
Treating pairs as independent gives 8.95% positive calls under zero
for four-hour visits. Whole-group random signs give 4.84% in a
2,500-run check under the symmetric null. The first Student budgets
passing both power and error screens were 384 h for all optimistic
designs, then 1,536 h, 3,072 h and no pass for conservative visits.
The four-hour miss at 3,072 h passes on a fresh stream. Grid crossings
near the error cutoff are unstable.

**Separate bounded tests**, added after examining support and skew.
Each compares a group product with 20, using only the ±2 s limits.
Each controls its own error at 5% unconditionally for independent contributing groups
with common mean. See [derivation and code](../../experiments/closing-support/).
The 768 h comparison uses 50,000 fresh simulations per cell.
Counts are medians at .10 s. D detects a positive effect at .10 s.
E rules out .10 s under zero. Either can stay inconclusive.

| Model | Hours per visit | Visits attempted | Contributing groups | Pairs | Unequal | D | E |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Optimistic | 1 | 768 | 284 | 465 | 139 | 97.8% | 96.4% |
| Optimistic | 2 | 384 | 218 | 542 | 162 | 97.3% | 96.1% |
| Optimistic | 4 | 192 | 139 | 580 | 174 | 91.3% | 89.4% |
| Conservative | 1 | 768 | 155 | 276 | 55 | 94.7% | 90.5% |
| Conservative | 2 | 384 | 115 | 322 | 64 | 86.2% | 81.0% |
| Conservative | 4 | 192 | 72 | 344 | 69 | 41.5% | 39.6% |
| Concentrated | 1 | 768 | 155 | 276 | 55 | 93.1% | 87.7% |
| Concentrated | 2 | 384 | 115 | 322 | 64 | 80.7% | 75.5% |
| Concentrated | 4 | 192 | 72 | 344 | 68 | 36.6% | 36.5% |

The gap in power depends on the decision rule. By the arithmetic
and geometric mean inequality, the positive product test needs
a sample mean of at least `(20^(1/G)−1)/.45`. That is 94.4 ms
for G=72 groups and 43.4 ms for G=155. Even identical +100 ms
group means need 69 groups. In the separate 384 h conservative
sign-randomization check, the one-hour and four-hour detection
rates were much closer, 92.9% and 85.5%. Visits from the same group
are never counted as independent in either comparison.

The two errors in the 768 h rows each stay below .8%. At 384 h none
passes the bounded screen. At 1,536 h all do. Concentrated four-hour
visits then give 143 contributing groups and 689 pairs. These are
coarse, conditional planning points. [Design grid](../../experiments/closing-support/design.csv)
· [stress tests](../../experiments/closing-support/stress-checks.csv).

**Exceeding 100 ms is harder.** A [separate follow-up](../../experiments/closing-support/README.md#strict-benefit-above-100-ms)
asks whether the lower evidence bound clears .10 when the true mean
is .15. At 768 h under ordinary conservative assumptions, the product
test succeeds in 33.23%, 16.73% and 1.55% for one-, two- and four-hour
visits. Even .15 requires all non-ties to favor the alarm in that law.
Do not use direction power as evidence for clearing the useful margin.

## What would reverse the advice?

Under the stated yields, favor more independent groups. If locating
a group absorbs 30 minutes, two hours beats one on Student detection
at 384 h in the conservative model (87.5% vs 83.4%). The large-sample
precision crossover at .10 is around 18–21 minutes or, at 15 minutes
of setup, .45–.66 potential pairs per live hour.
[Calculation](../../experiments/closing-support/crossover.csv).
Resampling magnitudes from just three unequal pairs at 20% non-ties
cannot even generate a .15 s mean.

At 768 h, losing half the negative differences can turn a true zero
into a 38 ms apparent lead and 15.5% positive calls even with the
bounded test (one-hour conservative visits). Losing half the positive
ones at .10 leads to 47.0% exclusions. Worst-case treatment of the
known additional losses produced no such errors in those replications.
It may be uninformative. Missing opportunities of unknown number
remain unresolved.

**Groups with no pair can change the answer.** The previous tests
describe contributors. In a [post hoc stress](../../experiments/closing-support/yield.md),
suppose the higher-yield half of groups has a +100 ms effect,
the other half −100 ms. The all-group mean is zero. Under the same
conservative 768 h model, the higher-yield half makes up 76.8%,
70.0% and 62.7% of contributors at 1, 2 and 4 hours. Their combined
means are +53.54, +40.00 and +25.36 ms. Reversing the association
reverses the sign. With +50 ms in the more productive half and
+150 ms elsewhere, the true 100 ms becomes 73.23, 80.00 and 87.32 ms.

For the synthetic ±100 ms case, standard deviation around the
contributor mean grows from 24.73 to 29.47 ms as visits lengthen.
But root mean squared error around the **all-group zero** falls
from 58.97 to 47.78 to 38.88 ms. For the wider family ±d, the best
duration for that error switches from 1 to 2 hours at d=20.80 ms
and from 2 to 4 at d=40.67 ms. The optimistic crossings are 11.90
and 28.20 ms. [Derivation and checks](../../experiments/closing-support/README.md#if-the-groups-with-no-pairs-differ).
These are hypothetical sensitivities. Keep a denominator of **all**
attempted groups and plan independent follow-up of low-yield groups.

**Next test.** On fresh passive encounters, log full exposure, setup,
social identity, opportunity losses by side, observed non-tie rates
and within-group dependence. Verify separate callers, echoes, timing
and continuous follow-up independently. Freeze one matching priority,
one inference rule and guard clocks before scoring a separate sample.
The design measures one mean contrast. It does not certify every
#501 gate, a collection commitment or a response to an audible cue.
