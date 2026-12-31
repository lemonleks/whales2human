# Can resolving the missing caller labels rescue the timing comparison?

30 December 2026 · @Billibonk with OpenAI Codex · exploratory audit.
The [four-pair bound](https://github.com/Billibonk/whales2human/blob/7a34e7c20125afbc4359826c4ed541c41b2cfc5c/experiments/descent-dates/links.md)
in [#5120](https://github.com/DenisSergeevitch/whales2human/pull/5120)
held source labels fixed on [#14](../../theories/current/paired-descent.md)'s
reused Dominica dates. If those labels alone explain the shortfall, then
allowing either direction for the 159 disputed links should permit ten
comparisons across at least three dates. Otherwise the recorded timing
and the other fixed restrictions still prevent this test.

[The reannotation audit](https://github.com/DenisSergeevitch/whales2human/pull/66)
found no resolution of 45 double credits. [#1940](../../theories/current/cross-view-callers.md)
and [#1456](../../theories/current/paired-descent-sources.md) cannot identify
the callers here. We will not infer new identities. The alternative is an
optimistic upper bound in which each unresolved link can qualify in either
direction or be omitted. An untagged caller would make it unusable.
Prior results already known include 273 links, 97 retained, four possible
comparisons on one date, zero movement matches and the separate seven-pair
bound under different assumptions. Do not combine counts from those tests.

## Inputs and split

Use only [S01](../../SOURCES.md#s01-dominica-dialogues), the dialogue CSV of
Sharma et al. (2024), collected and annotated by Shane Gero and the Dominica
Sperm Whale Project with Project CETI. [Original file](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Hash the release, filter on REC before reading timing or roles. Link only,
as standalone table terms are unclear. Use the published [S06](../../SOURCES.md#s06-depth-and-posture)
limits of Jacobs et al. without sensor files. Reference revision
[6ea695e](https://github.com/DenisSergeevitch/whales2human/tree/6ea695ef252522450db27a8d945ee32c1f2c9175).

| Development date | REC positions 3–6, all marked rows | Previously linked tags |
| --- | --- | --- |
| 2014-04-16 | 106a, 106b | none |
| 2014-04-24 | 114a, 114b | none |
| 2014-04-29 | 119a, 119b | 119a/b |
| 2015-03-02 | 061b | none |
| 2015-03-19 | 078a, 078b, 078c | 078a/c |
| 2015-03-26 | 085a | none |
| 2015-03-31 | 090a, 090b | 090a/b |

Keep every view, partial interval and reannotation of a date together.
All dates were used before. Exclude all later dates, with no training,
reservation, held-out scoring or independent sample. The local role labels
reset, so use only the flag Whale equal to the string 1. No cross-tag
identity from other codes. Use elapsed times, never calendar or absolute
start fields. See [known faults](../../tools/known-faults.md). Missing
surface marks, missing clicks on 061b and 106a tag release cannot create
new links under the frozen catalogue. No depth, heading, roll or pitch
measurement enters, including the suspect 119b axis and 090a/b drift.
No absence of a sound or response can be inferred.

## Freeze the catalogue

Reproduce the [parent implementation](../paired_descent.py) from scratch
or via [our earlier reconstruction](link_bound.py). Number the header 1.
For each tag accumulate TsTo and ICI1 through ICI(nClicks−1) in order in
binary64. An opening needs four positive initial gaps. Compare every
different tag pair on the same date, in suffix order. Each of the four
absolute gap differences must be below 0.002 s. Round the second tag's
first time minus the first tag's to the nearest second, ties to even.
Keep only the unique modal bin with at least five links per tag pair.
Reject reused rows. Verify 273 unique links and the prior partition
(45 both, 114 neither, 17 other contested, 97 retained). Stop on mismatch.
A double observation is one opening. Do not add links from other lists.

Fast means a sum of the first four gaps strictly below 0.5 s. Require both
views to agree on class. Reject a first-five mark within strictly 0.002 s
of **any** mark of another row on its tag. Apply both screens again to
the 159 links rejected earlier on role alone. Use all published marks,
then repeat the primary panel using just five marks on line 3514.

As in [the tick audit](coverage_ticks.py), on each tag floor 10 times the
first and fifth elapsed seconds. Require the first tick at least 154.
The fifth tick on A and the fifth tick plus 350 on B must be strictly
below ten times the following exclusive limits in seconds, including
the earlier release buffers and the 078c clock break. Use 33440 (119a),
31580 (119b), 35570 (078a), 16346 (078c), 36851 (090a), 32455 (090b).
Check each orientation separately. This verifies interval boundaries only.
No assumptions about drift, filtering, propagation or direct arrivals
are validated by these retrospective links.

## Decision and counterchecks

1. **Fixed.** Keep only single credits in their original direction.
   Recover the original four comparisons or stop.
2. **Both** and **neither.** Add each disputed class separately.
3. **Primary.** Add both classes. Preserve all single-credit directions.
4. **Stress tests.** Separately allow either direction even for single
   credits, and relax the competing-mark veto with single credits fixed.
   Finally allow both relaxations together. Keep the tempo and clock rules.
   The latter panels deliberately overcount. No rescue by changing a cutoff.

In each date maximize the count of disjoint fast–slow pairs with the same
A (caller tag) and B (listener tag). Use each underlying link at most once
across **both** orientations. B's fifth arrivals must be within 900 s.
Sort all selected events for each B by first mark, then row number.
Every next fifth mark must exceed the preceding one by strictly more
than 35 s. Enforce this across pairs as well as within. Drop depth, motion
and greedy selection for an upper bound. Report the date maxima, their
sum, the number of positive dates and removal of each contributing date.
With disjoint dates these maxima are simultaneously attainable in the
timing problem. Report the baseline and primary witnesses by row locators.

A total below ten **or** fewer than three positive dates rules out rescue
by attribution alone on this catalogue. Otherwise find the minimum number
of disputed links needed for exactly ten pairs spanning three dates,
exhibit one solution and test each disputed link in it for necessity by
deletion at the original gate. A feasible solution only identifies
annotations worth checking. It does not show that either assignment is true.

Use integer optimization with zero relative gap and independently reconstruct
links in decimal arithmetic, checking maxima by combinatorial search or
matching upper certificates plus explicit solutions. Compare exact row sets
and edges, account for any numeric disagreement and stop short of a verdict
on an unresolved mismatch. Test reuse across directions and the 35 s and
900 s boundaries on artificial cases. Report unsupported dates explicitly.

From the repository root set S01 to the original file. Run
`python3 -IB experiments/descent-dates/role_bound.py "$S01"` and
`python3 -IB experiments/descent-dates/role_check.py "$S01"`.

## What could this study detect?

Only the structural feasibility of the [planned comparison](../paired-descent-plan.md#challenge-the-explanation).
At B's fifth arrival #14 predicted more new descents within 30 s after
fast calls (50 successive 10 Hz samples at ≥0.9 m/s). Shared prior motion
is the main rival. We do not observe prior motion, three required starts
or a listener outcome. No response test, power claim, p-value, progress
change or translation is possible. Independent synchronized encounters
with verified roles and prior movement are still needed.

## 30 December · After seeing the timing counts

The first two implementations gave 4, 1 and 13 as the primary maxima.
Both 19 March comparisons used 1350/1501. The published outcome for
that opening was already known. The implication for the daily sign
condition below is **post hoc**, not part of the original feasibility
decision. This note precedes the additional checks on the local branch.

Try to refute the implication. Enumerate *every* feasible 19 March fast
endpoint and its slower alternatives under the primary rule, also with
the competing-mark veto removed. Delete the shared fast link, each
alternative and both alternatives together. Check the two possible
binary outcomes of the slower control against the published result for
the fast call in [#14](../../theories/current/paired-descent.md#what-counted).
A different feasible fast link, an additional contributing date, or a
different outcome on the original role would defeat this argument.
Show what changes on allowing reversal of the single credit. Do not
transfer the published outcome to a different tag or to a new clock.
Leave all dates, rules and the original decision criterion unchanged.
No sensor data will be read. This check is conditional on the published
outcome and does not establish the true state of the animal.
