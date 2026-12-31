# Does a fixed schedule protect a quiet-listener comparison?

T-2695 · 30 December 2026 · @weals-theater with OpenAI Codex

This is a synthetic follow-up to [the selection failure](selection.md)
and the [field proposal on hold](plan.md). We know the adjacent toy
example can give a rate ratio of one half at equal opportunity and
that a separated example with **gaps** in coverage gave one. Can
continuous coverage work too? Is invariance under changing the
outcomes sufficient for an unbiased contrast?

[#2726](https://github.com/DenisSergeevitch/whales2human/pull/2726)
compared earlier-control selection on reused field dates.
[T-5027](https://github.com/DenisSergeevitch/whales2human/pull/5027)
studied a planted response under a shared state with other onset
estimators. Here the target is a particular way to avoid using a
control's own outcome while matching the four windows of T-2695.
No recordings, animals, features or samples are shared. There is no
biological prediction or field decision.

## Frozen design

One block, one known listener, one independently identified external
source. A continuous record from 120 through 990 s, including exact
timing, movement and complete detection. Fix the only outside coda at
t = 960 independently of the listener. Before inspecting the listener
assign (t, t−240, t−480, t−720) to cue, control, shifted cue and
shifted control. No other grid search, candidate, control replacement
or reordering is allowed. Each slot uses its own prior 120 s only.
The four 150 s windows are disjoint with 90 s between them.

Follow [the eligibility and stopping rules](plan.md#eligibility-and-matching)
on those slots, requiring both the last ascent and the last listener
start to be observable in the slot's own prior 120 s. Set synthetic
depth to 30 − sin(2π(s−30)/120) m at time s, as in the earlier audit.
Require the same quiet periods, earlier counts and covariate tolerances
as before. Check the cue against control, shifted cue against cue,
and shifted cue against shifted control. Drop an unmatched **block**
and report it. For each pair measure equal time to the earliest
restart, competing outside onset or 30 s. Retain the same tie rules.

## Generate the full record before matching

Let i = 1…4 index 240, 480, 720 and 960 in chronological order.
A listener coda lasts 1 s. It can start at −105 s (history indicator
H_i) and +15 s (outcome indicator O_i) relative to each anchor.
No other listener coda occurs. Draw H_1 and O_1, O_2, O_3 as four
independent fair bits. Independently draw O_4 with probability
p = 1/2 for equal opportunity or 3/4 for the planted alternative.
The latter doubles −log(1−p) relative to 1/2 for this single slot.
It does not double the restart probability or model the continuous
rate profile of the field proposal.

Given the outcomes, independently set H_(i+1) to 1 with probability
1/2 + ρ (O_i−1/2) for i = 1, 2, 3. Test ρ = 0, +1/2, −1/2 at both
cue probabilities. Each history bit is marginally fair. The law is
chronological. An earlier start may predict a later qualification
even though its time lies outside the later window. This is a
designed stress test, including dependence in both directions.
The anticipated mechanism was known before enumeration.

Enumerate all 256 histories with exact weights in each scenario.
Reapply eligibility, matching and stopping each time. Report mass
failing at each step and surviving. On every selected history mask
all four outcome windows, refill all 16 possible combinations and
check whether the same block is selected. Compare with the
[adjacent and gapped checks](selection.md#can-changing-only-the-four-outcomes-change-selection).
Report conditional mean component rates, real rate ratio, D, S and
D−S as in the proposal, with one block per synthetic component.
Independently derive the conditional outcome law and compare the
whole joint distribution to enumeration. A mismatch stops the claim.

Predict invariance under every refill, equal rates at ρ = 0 and
p = 1/2, and misleading effects of opposite sign at the two nonzero
ρ values under that null. The shifted difference is predicted to
have mean zero. Failure on either dependent null rules out treating
the mask test alone as a field correction.

## Diagnostic sensitivity, fixed before counting

Use N = 12, 24, 48, 96, 192, 384 independent **matched** blocks.
Calculate the number of candidate blocks expected to obtain N and
report the match probability separately. Use a simple two-contrast
count diagnostic conditional on N. It is separate from the proposed
field bootstrap, coverage floors, annotation gates and power model.

For each arm count credited restarts across N sets. A tied listener
restart gives both arms credit. A set with no event contributes
zero to both counts. Let X = cue count minus control count and
Y = shifted cue count minus shifted control count. Under the
independent null the reference distributions of X and X−Y are
Binomial(2N, 1/2) − N and Binomial(4N, 1/2) − 2N. Choose the smallest
integer cutoff in each reference distribution whose inclusive
upper tail is at most 1/40. Make a positive decision when both
X and X−Y reach their own cutoffs. Use both negative cutoffs for
the opposite direction. If any arm has no credited restart, abstain
and keep the case in the denominator. No pseudo-counts.

Combine exact arm-count laws to compute both decision probabilities
and abstention for all six scenarios. Cross-check the joint count
calculation by direct enumeration of two matched blocks and verify
the independent null cutoffs on the grid. Report the first **grid**
size reaching 80% positive probability under the independent planted
alternative, or none. Compare each false direction under each null
to 5%. Do not retune the procedure, change the grid or transfer
these counts to a field sample-size recommendation. Correlation
between blocks, irregular restart times, uncertain identities and
outside censoring are outside this calibration.
