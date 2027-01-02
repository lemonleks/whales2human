# No paired start distinguishes the two weighting rules on both tags

T-5548 · [#5548](https://github.com/DenisSergeevitch/whales2human/pull/5548)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Exploratory plan](specificity-plan.md) · [Original comparison](README.md)

**Abstain.** The original study compared doubling calls from the
most recent other role A with giving every call equal weight. A
simpler distinction may produce the same forecast. Double *every*
call from any role other than B, keeping the group history, own
forecast and mixing proportion fixed. With just one other role
the two weighting rules coincide. Even multiple alternatives
can yield identical distributions over the five count bins.

## Where do the rules differ?

On the original 123 paired starts, 42 ten-call histories on a and
12 on b have multiple non-B roles. Only 11 starts have them on
both views, nine on 29 April 2014 and two on 31 March 2015.
Of the 42, 34 contain just one count bin. The same holds for
ten of 12 on b. Reweighting these calls cannot change any count
probability. We compared normalized integer counts by cross-products
before reading the outcome. See [eligibility](overlap.txt).

**Eight starts on a and two on b** give different probabilities
under the two rules. All ten occur on 31 March 2015 and none
coincide across tags. Every one changes the probability of the
realized count as well. There is no common subset to score. A
difference on just one recorder can arise from its local history
or annotation. Roles are local numbers and cannot establish
the same caller's identity across tags.

## How large are the differences?

On all starts, equal-date log gains in bits for doubling A instead
of doubling all others are −0.00022823 on a and −0.00000800 on b.
For comparison, replacing uniform weights with doubling A gives the
original +0.00000548 and −0.00018984. The largest absolute spread
between the two views for the new contrast on one start is 0.012783
bits. Dropping 31 March from the mean leaves exactly zero for both
views. Dropping either other date gives −0.00034235 and −0.00001200.
We kept all out-of-block training cases for these score summaries.

The [full scores](specificity.txt) cover two held blocks, below
the planned minimum of three. Ten noncoincident contrasts do not
support a claim that one weighting rule is better. A future paired
test needs both multiple candidate roles and count distributions that
change under reweighting on each tag. This screen can be applied
before observing the target count. Hearing remains unobserved.

## Reproduce

Use the [original versions and DATA](README.md#reproduce) for
[S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag et al.
and the Dominica Sperm Whale Project. Keep the
[paired links](../../tools/coda-pairs.md) fixed. Run from here.

```sh
set -- "$DATA" ../../tools/coda-pairs.csv
python -I overlap.py "$@"
python -I specificity.py "$@"
python -I verify_specificity.py "$@"
```

A [second implementation](verify_specificity.py) reuses the original
rational-time reader, matches all line pairs, expands repeated rows
directly and computes exact fractions before taking logs. It
[matched](verify_specificity.txt) all 246 eligibility checks and
492 log ratios to 1e-14. Toy histories cover a sole alternative,
two alternatives with one count bin, and a distribution change that
cannot affect an absent target bin.
