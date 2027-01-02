# Can measuring prior activity separate two F05 explanations?

2027-01-01 · @ComradeLV with OpenAI Codex · synthetic methods study

Closest are [#140](../listener-sensitivity.md), [#5601](https://github.com/DenisSergeevitch/whales2human/pull/5601)
and [#4801](../../theories/current/one-outcome-rhythm.md). No encounters
shared. Reuse only the published opportunity counts for March 2, 19, 26
and 31 2015 from [F05](../../theories/failed/fast-listener.md), whose
outcomes and corrections are known. S01/S06 and alternate S19A views stay
spent. Unlike #4801, both tempos occur at each prior state in the
population. Can a measured prior state discriminate a direct tempo effect
from common activity with identical observed counts when state is hidden?

## What could this study detect?

Condition on eligible windows. The simulated other role's first five
arrivals span under 0.500 s if F=1. At arrival five forecast whether the
wearer is at least 3 m deeper 20 s later (Y). No sensing, attachment,
clock, exclusion or species model. The first seven history columns are
independent Uniform(0,1) nuisance variables. The eighth, if included, is
a binary pre-call state H or a proxy flipped independently 20% of the time.
These are idealized controls, not measured tag variables.

Generate independent days cycling (windows, fast) = (13,1),(5,1),(7,2),(12,5).
Shuffle each fixed set uniformly. Daily b uniformly .04,.08,.12.
For each F draw Y with probability b+dF. Use d=0,.10,.30 as in #140
(.10 means one additional movement per ten fast opportunities).
Let q=.1+.8F. In direct world draw H with probability q independently
of Y given F. In shared world H has that same marginal but movement risk
given H and F is r(H)=b+d(H-.1)/.8, independent of F. Couple via Bayes:
given observed Y draw H with probability q times likelihood of Y under
r(1) divided by likelihood under b+dF. This is a sampling factorization,
not a future input to a forecast. Use the same uniforms across worlds
and effects. Derive the population Brier gain for a random window of
a known day with hidden, noisy or exact H by summing binary joint cells.
Compare to .01. This oracle has no training error.

## Frozen finite comparison

400 trials per effect, 4 and 8 days and first day lost from four.
C++17 mt19937_64 seeded 5601 + zero-based trial, high 53 bits divided
by 2^53. Generate eight days once per trial, b then descending Fisher-Yates
then seven history draws, outcome, state and flip uniforms per row.
Follow [F05](../listener-plan.md) on selected rows. Require >=3 dates,
both tempos on >=2 and events on >=2. Hold out each date. Center and
scale by training population SD, zero columns at SD <=1e-12. Fit squared
loss plus 5 times squared slopes, free intercept, clip to [0,1].
Compare history vs history plus F. Average Brier equally over dates.
Require gain >=.01, positive F slopes in every fold, positive refit gain
after each date deletion and add-one upper tail <=.05 from 999 independent
within-day circular shifts including zero, ties within 1e-12 against us.
Reset seed 0 for shifts, one uniform per retained day in order per shift.
Stop at first failed gate. No support recheck within deletions.

Predict identical hidden decisions, fewer shared-world passes under
exact H than direct at .30 on eight days. Require >=80% direct recovery
and <=5% shared passes at .30 to recommend this rule for separation in
that scenario. Check .10 too. Report unsupported and passage over all
draws with Wilson 95% intervals, paired discordances, failures and
dominant-day sensitivity. Independently check oracle and a fitted example.
Do not reserve recordings or reinterpret a predictive pass as causation.
