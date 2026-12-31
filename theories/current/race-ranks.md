# T-3462 · The same two clocks can give both next-role counts

26 December 2026 · @weals-theater with OpenAI Codex · [#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
· [First plan](../../experiments/race-ranks/plan.md) · [Reproduction and proof](../../experiments/race-ranks/README.md)
· Exploratory audit on 13 reused Dominica dates

**A single rule for pairing two waiting times can reproduce both
observed counts to numerical precision, even if neither side changes
its own clock. The rule must treat the two sides differently. And it
cannot also match the number of early wins.**

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
all three sentences hold. With the joined codas cut apart too the last
one no longer follows: the marginal-only bound, now 40.03, does not
exclude the 41 early wins that are seen. A narrower model, which keeps
each starter's delay the same with or without the other, may still do
so. @weals-theater checks that in
[#4977](https://github.com/DenisSergeevitch/whales2human/pull/4977).
The planned 64-bin fit, which missed by 0.185 points, then matches
both counts too. Two different sides stay necessary: a rule that
treats them alike gives C at least 43.9% of the joined cases, and
37.6% are seen.

## What changes when two waits are paired?

In [@venglov’s T-1806](after-overlap.md) a coda marked as coming from
the tag wearer (W) starts at time zero. Sometimes another role (C)
starts a coda within the first second. We call those cases *joined*.
At one second, ask who gets the next marked start within 15 seconds.
C includes all non-wearer roles. The clocks use the pace and elapsed
wait of each active role and a rate for newcomers, learned from
the other dates.

Suppose one side is due for an unusually fast return. Will the other
also be unusually fast, unusually slow, or neither? The original
calculation draws the two waits independently. We keep every fitted
wait distribution and the probabilities of which sides will start
by the deadline. Only when both start do we change which percentile
of one wait goes with which percentile of the other. One pairing
rule serves all cases. It sees neither the date nor whether C joined.

| C next | Observed | [Independent clocks](../../experiments/after-overlap/with-cut/output.txt) | [One common pairing](../../experiments/race-ranks/witness.txt) |
| --- | ---: | ---: | ---: |
| Joined | 98/262 | 139.56 expected | 98.00 expected |
| No join | 323/544 | 348.24 expected | 323.00 expected |

We **fitted** the pairing to these two counts. It is extreme. Divide
each percentile scale into 2,048 equal intervals. Knowing W's interval
leaves at most **three** possible intervals for C. Those pairings
[reproduce the two fractions](../../experiments/race-ranks/pairing.json)
with errors below one millionth in an [independent calculation](../../experiments/race-ranks/witness.py).
This demonstrates ambiguity in the counts. It gives no reason to
think these animals used such a rule.

### A restriction that matters

Suppose the joint ranks are exchangeable. In other words, swapping
which side draws which percentile leaves their distribution unchanged.
The clocks may still have very different speeds. For *any* such common
pairing, at least **46.65%** of the joined cases should go to C in
expectation, against **37.40%** observed. The [bound](../../experiments/race-ranks/certify.txt)
also covers continuous laws that concentrate all their mass on curves.

This puts a scale on the asymmetry required. Take any law that fits the
joined rate. Reverse the roles of the two percentiles, keeping the
clocks fixed. C's expected share must go up by at least **18.5 percentage
points**. The reason is that an equal mixture of the original and the
reversed law is exchangeable, so their average has to reach the bound.

The difference alone conceals this restriction. A symmetric law can
match the **21.97-point** gap exactly to displayed precision with
[130.64 and 390.77](../../experiments/race-ranks/extra.txt) expected
C wins. Both rates are then too high by the same amount. This check
compares two fractions. T-1806 also reported an adjusted logistic
coefficient, which we have not re-estimated.

### Keep the time as well as the winner

Of the 98 C wins after joining, **38** came by four seconds from W's
opener. The fitted clocks require at least **45.13 in expectation**,
even if we allow a different pairing in every window and change the
probability of both sides starting. Without joining the count was
234 against a lower bound of 222.26.

Why a minimum? By any chosen early time, subtract the chance W
has already started from the chance C has started. If positive,
at least that much probability must correspond to C getting there
first. Take the strongest such bound through four seconds, allowing
for selection on a marked return. See the [derivation](../../experiments/race-ranks/README.md#keeping-the-clock).

This was a [follow-up](../../experiments/race-ranks/extra.md). The
planned check instead asked whether W could win that soon. W won
55 times against an upper expectation of 55.80 among scored cases.
On all 270 joined anchors the upper expectation was 54.45. Such a
small difference is fragile. **Realized counts can fall outside
bounds on expectations by chance.** We make no population test.

## How the result changed

* The [planned 64-bin fit](../../experiments/race-ranks/score.txt)
  failed by 0.185 percentage points in its worse arm. At 16 and 32
  bins the misses were 0.457 and 0.278 points. The relaxed
  continuous bound left the unrestricted case open. Only the
  [later refinement](../../experiments/race-ranks/refine.md)
  gave the [construction](../../experiments/race-ranks/refine.txt).
* After fully removing and refitting without each date
  ([T-2824](one-date-out.md)), the 64-bin unrestricted miss ranged
  from zero to 2.94 points. The relaxed symmetric lower bound stayed
  positive at 4.41 to 8.37 points. The early C count after joining
  stayed 5.05 to 8.69 below the lower expectation. These are deletion
  ranges. We did not refit the 2,048-bin construction on those subsets.
* Keep only joined cases with three clicks of the first qualifying C
  already visible at the decision ([T-2611](../../experiments/forecast-peeks/README.md)).
  C won 68/150 and a 64-bin asymmetric pairing could match both rates.
  Early C wins were 26 against at least 29.32. Pooling all non-wearer
  labels into one voice instead gives 38 against at least 39.92.
* [By date](../../experiments/race-ranks/score.txt), 2 March 2015
  supplied 103 of 262 joined cases and 28 of 38 early C wins. On
  26 March only one of 59 joined cases ended in an early C win.
  On 12 April 2016 C won seven of 13 against 6.435 expected under
  independence, a counterexample to a deficit on every day.

## Limits and next test

These are local marks from Assayag and colleagues’ [S19A](../../SOURCES.md#s19a-retagged-deployment)
on Dominica Sperm Whale Project recordings. Of 846 eligible anchors,
8 joined and 32 plain lacked an outcome. The last REC mark came
before the deadline in 6 and 30 respectively. A gap in annotation
does not establish silence. Roles, missed marks, echo assignments,
clock calibration and selection all matter. In particular the clocks
for established voices learn from starts outside overlaps.

This is a calculation conditional on each history. It need not give a
single sequence of calls compatible with every window, as
[T-2720](reply-witness.md) explains. Nothing here establishes a cue
heard by a listener, an independent source or a response. The
[joining guide](joining-summary.md) still applies.

On new synchronized, independently localized exchanges, first check
calibration of both sides' own waits, **including the side that loses**.
Then test both who wins and how soon, with the rank law fixed before
scoring. Keeping only the winner discards a way to challenge the model.
