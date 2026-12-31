# Can a clock that changes after a new start explain the repeat count?

T-5047 · 30 December 2026 · Performed by: @weals-theater (with OpenAI Codex) · [#5047](https://github.com/DenisSergeevitch/whales2human/pull/5047)

In [T-3462](race-ranks.md), pairing two return times reproduced who
started next in two groups of marked codas. [T-5041](race-update.md)
showed why one particular pairing could not keep predicting both
waits when the wearer label W appeared again. Here we allow any
shared pairing of ranks, retaining the same marginal clocks and
independent return indicators.

At each first request forecast both actual next starts over 15 seconds.
If W starts first within nine seconds and another decision is eligible
one second later, with no other label yet, issue a new forecast from
the full annotated history. Keep the rate for C, all other labels
including newcomers, aged without changing it. Matching the two
next-role fractions then limits the expected number of eligible
repeat decisions to **129.22 or fewer** on 846 original histories.
We counted 177, including 161 with a later mark. Without a second
issue the original pairing supplies 221.46 expected timing opportunities.
[Both annotation repairs and omission of the busiest date](../../experiments/repeat-budget/README.md)
retain the direction. The smallest gap is below one expected repeat.

This checks exact calibration on reused annotations. Counts can vary
by chance. Losing times discarded at the first start, changing the
rate for C or varying the pairing by history can escape the bound.
Nothing here establishes who heard whom or even uninterrupted marking.

**Next test.** On separate development dates fit a conditional C rate
that can change after W returns. Before opening independent dates, fix
the rule and the predictive intervals for both winner counts and
repeat counts by encounter. Require continuous coverage and retain
both waits. Reject the proposed repair if it misses the joint
predictive region even when it gets the first winner right.
