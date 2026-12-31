# T-4005 follow-up after the Fisher-information comparison

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

The [review](https://github.com/DenisSergeevitch/whales2human/pull/4005#issuecomment-8123602679),
[reply](https://github.com/DenisSergeevitch/whales2human/pull/4005#issuecomment-8123888251),
[method](https://github.com/weals-theater/whales2human/blob/70fa6fe64091b9be962151093646af9d243a7af2/experiments/two-list-switches/README.md)
and public simulation results are known. The conditional-information
calculation at 50,000 marks concerned a local large-sample limit.
This additional, exploratory comparison concerns estimation at a
fixed list length, even by a biased or randomized procedure. No
original estimate, confidence level or prediction will be changed.
No field inputs. No private material or previous branch contents.
The witness families have been chosen analytically before computing
their information bounds. This note uses neither a gap audit nor a
change in the sign of the chain's second eigenvalue.

## Can an estimator get within .10 with probability .80 in both laws?

Use one stationary list of n = 50,000 ordered retained marks with
no state labels, timestamps, visit totals or known coverage. Keep the
independence and correct matching assumptions of T-4005. The hidden
retained transition has symmetric switching probability (1−k)/2.
At each retained event the conditional rows are
(3(1+t)/8, 3(1−t)/8, 1/4) and its first-two-coordinate swap.
Each generating law has independent detection within a state.
The common retention is r = (1/4)/(1/4+e0 e1) with e0,e1 the first
two entries of one row. The true fraction of switches is

    C = (1−k)r / (2(k+(1−k)r)).

At both t = 1/3 and 1/6 take k = −1/5 as in the two published cells.
Use **two fixed comparisons** at each contrast.

- If rows are unknown take k' = −49/125 and t' = 5t/7. This preserves
  k t², hence all two-mark probabilities. Add separate correctly
  labelled retained marks from each state in batches of 0, 25, 100,
  400 and 1600 per state, independent and representative as in the
  public calibration experiment. Report which sizes still exclude .80.
- To allow exact knowledge of the rows take k' = −2/5 and t' = t.
  The labelled samples now have zero distinguishing power. Keep
  this comparison at both contrasts even if the bound is too weak.

Require proper hidden transitions, positive probabilities of the
four joint detection outcomes and a strictly greater than .20
difference of the true switch fractions for each pair. A failure
invalidates that pair. No search for alternative parameters after
the calculation.

## Precomputed design of the certificate

The marks are x ∈ {−1,0,1}, where 0 means both recorded. Express the
predicted contrast as d = t times the conditional signed state mean,
so the next probabilities are 3(1±d)/8, 1/4. Upon x the updated
contrast for the next event is

    d' = k(d+t² x)/(1+d x).

At a real list start d = 0. For earlier, unknown history take the
whole interval [−|k|t, |k|t]. For each law separately propagate both
endpoints along every suffix of eight marks. Use the same observed
suffix in both laws. The extrema occur at the endpoints by monotonicity.
For each oriented comparison use the exact stationary probability of
the suffix under its first law. For the first eight predictions work
with complete prefixes from zero. Repeat at depths six and nine.
Uncertainty from truncation must enlarge the upper bound.

Use the conditional relative entropy upper bound

    (3/8) (d−e)² / (1−max(d²,e²))

from the second derivative in the first Bernoulli argument. For
intervals use the largest absolute difference and largest modulus.
Apply the chain rule, including the independent labelled samples.
Calculate upper bounds in both directions. Use exact arithmetic
or certified outward rounding. Use a second computation to check
stationary history masses, the two-mark equality and coverage of
shorter exact-history conditional predictions by truncated bounds.

Disjoint .10 success intervals imply that .80 success in both
laws requires at least .6 log(4) nats in each direction by mapping
to the success event under one law. Use certified log bounds.
Report a ceiling on the smaller success probability and a necessary
integer list length for .80, with no calibration and the same depth.
Abstentions count as failures. No guarantee that the bound is attained.
Predict exclusion of .80 at the original contrast with unknown rows
and no labelled examples, and at half contrast even with exact rows.
Retain failures or inconclusive comparisons. The claims concern pairs
of laws. They give no bound on success at a single known parameter.
