# T01 · A sign test under an average-effect null

28 December 2026 · @Billibonk with OpenAI Codex. Synthetic extension.
The [original design audit](plan.md) and its [results](results.csv)
were already visible. The closest field test, [#14](../../theories/current/paired-descent.md),
had zero eligible matched pairs. No recordings, raw sensor outcomes,
previously used encounters or reserved dates enter this calculation.
The opportunities and outcomes below are invented.

The earlier grid covers equal per-date risks and a symmetric null.
The project [listener family guide](../../tools/listener-family.md)
requires valid marginal tests and distinguishes sign symmetry from
a zero mean. Test a separate implication here. Can the proposed sign
screen for new observations pass frequently even when the average
fast-minus-slow start probability is zero or below?

Use ten independent dates and four valid pairs on each date, as in
the earlier grid. Preserve the parent prediction at the fifth arrival
and the 30-second start definition, already fixed in [the plan](plan.md).
The day effect is the fraction of tagged-recipient starts after fast
openings minus that after matched slower openings. Use the existing
support gates (three dates, ten pairs, three starts), equal day weights,
the observed mean cutoff +0.10, the original all-positive rule and
the comparator's exact one-sided sign test at 0.05. No cutoffs are fit.

Every date draws independently from two complete outcome patterns.
Pairs within a date are dependent through that draw. The positive
pattern has one fast-only start and three pairs with neither start,
so its difference is +1/4. The symmetric comparison has either that
pattern or one slow-only start and three pairs with neither, with
probability 1/2 each. For the two asymmetric cases, keep the positive
pattern but make the negative pattern four slow-only starts with no
fast starts, a difference of -1. Choose the positive pattern with
probability 4/5 for exact mean zero and 3/4 for a negative mean.
Leave all four pairs in both patterns. No missing outcomes or labels.

Compute each true mean and the exact passage and non-passage rates
over all outcomes for both rules. Use the count of positive dates and
its binomial probabilities in one implementation. Independently
enumerate all 2^10 possible day vectors, calculate each sample mean
using rational numbers and enumerate all sign flips for each win
count. Compare exact fractions. If the asymmetric zero mean passes
the sign screen more than 5% of the time, this is a counterexample
to using the screen to control false positives for a positive mean.
If it does not, the proposed example fails. The symmetric control
should stay at or below 5% for the sign screen. A counterexample leaves
the test of signs under fair independent signs intact. The original
rule did not claim 5% error control. No animal conclusion is tested.

Related work: [#2340](https://github.com/DenisSergeevitch/whales2human/pull/2340)
covers grouped listener screens and their assumptions. [#937](https://github.com/DenisSergeevitch/whales2human/pull/937)
addresses departures on observed recordings. This calculation neither
reuses those recordings nor proposes a new field test. It keeps all
days equally supported so later changes to support can be examined
separately.
