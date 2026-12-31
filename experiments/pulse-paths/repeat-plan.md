# Can the second peak itself be a surface copy?

T-5046 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory follow-up on the same [S09](../../SOURCES.md#s09-whalesonic)
data after [the first prediction](plan.md) failed. The [results](results.txt)
are known. There are 77 pairs in two groups on Dec 29 and three on Jan 11,
none on Jan 2. The original odd-rank Rec-B prediction has four held-out
clicks with concordant peaks at L = 2τ, two on each supported date.
The plus and minus shifts have one and zero. Reversing ranks also
gave two per supported date. No middle or 4τ window completes a
sequence under the planned rules. Before this extension the actual L,
edge changes and individual geometry of those hits have not been
examined. The [power check](ceiling.txt) is known. It precludes the
stricter rejection at τ, but a longer lag could permit it.

## What changes

In the same groups, with the same withheld clicks, test **only the
anchor and the peak at L**, using all original height, angle,
alternative-lag, timing, closure and W ≤2 rules. Apply the original
geometry with i = 0, j = 2 at the two top receivers. Give the results
for both error budgets. Require failure of the necessary inequality
at both buoys, by >10⁻⁹ s each. Keep the station separation at the
anchor and each station's own observed lag. Give L in milliseconds,
the maximum W at each station and the smaller rejection margin in
microseconds for each hit, without coordinates or arrival times.
A nonpositive margin or an ineligible range remains unresolved.

**Prediction.** At least one original held-out hit at L per supported
date will exclude a single specular surface copy even at the wider
errors, with more such hits in total than each phase shift. Any
failure defeats this prediction. The four opportunities are already
selected for small W. This tests compatibility with a stated physical
model, with no statistical population claim.

Use the same two phase shifts. Shift the L window by +τ/2 or −τ/2
with all other settings and the nominal L fixed. Use the observed
shifted separation in the bound. Report separately without geometry
since rejection power changes with lag. Report the same comparisons
when exchanging training and validation ranks. As a receiver check
repeat each run obtaining L from A instead of B on the training
ranks. Count groups in which both give L within 0.12 ms. Show
abstentions, training-direction differences and both dates. No
substitution of the most concordant analysis.

## Could other pairs give the same hits?

[T-768](../../theories/current/pulse-portability.md) found nearby
substitutes can retain agreement. Within each group keep its L,
both receivers and the validation marks fixed. For each buoy
record whether the anchor and L peak on that mark meet the original
local conditions, including W ≤2. Count simultaneous success at
the original correspondence, then rotate A's vector over every
nonzero circular shift in that group. Report observed and mean
rotated successes, and sums across groups. No geometry on broken
matches. These deliberately break correspondence within the same
training environment. They have no exchangeability guarantee.
As a separate control score each group's validation clicks with
every *other* defined L from the same date, receiver choice and
rank split. Keep all constraints except geometry. Average counts
over donor groups within each target group, then sum. Report targets
with no alternative rather than filling a zero. These checks address
the specificity of a repeated peak to the matched time and training
group. They cannot tell an animal's identity.

[T-5045](https://github.com/DenisSergeevitch/whales2human/pull/5045)
predicts an arrival from a single pressure front and assumed vertical
orientation. Here the estimated delay comes from other clicks. The
two-buoy bound does not use absolute heading. Even a successful
exclusion still permits other paths, a wrong cross-buoy link, a
different emitter, earlier hidden arrivals or a shorter pulse train
with weak intermediate peaks. The failure at τ stands.
