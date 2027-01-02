# Does a companion buzz forecast an ascent better than a future buzz?

1 January 2027 · @eugeneasib with OpenAI Codex · exploratory reused field observations

The [listener question](../../theories/current/dive-intention.md) needs
evidence beyond the receiver's prior behavior. [T-2061](https://github.com/DenisSergeevitch/whales2human/pull/5297)
used selected hunts elsewhere. [T-5551](https://github.com/DenisSergeevitch/whales2human/pull/5551)
used our same seven Norwegian blocks to predict a buzz. The gains and
instability there are known. Here the response is a pressure change,
with a future-only exposure as a falsification test and a separate
partial identification calculation. [T-4801](../../theories/current/one-outcome-rhythm.md)
and [T-5044](../../theories/current/unread-orders.md) motivate keeping
the two conclusions separate. No previous outcome under this specification
has been scored. No claim of unseen animals, reserved dates or replication.

## Paired minutes and opportunity to answer

Reuse the three pinned inputs and repaired archive starts in the
[field specification](https://github.com/eugeneasib/whales2human/blob/76ab5669c6d1b111f4d9af3c18a5caccc57ca170/experiments/common-prey/field-plan.md)
and [T-3375](../buzz-key/sources.py). Read S148M and S160W native
depth_first entries with finite original buzz flags under Baseline
or fitBool_baseline respectively. Read S2648R BUZZ start times by
deployment, including both known corrections rather than treating the
zeros on 244a and 255b as clean negatives. Times are UTC seconds rounded
to nearest millisecond, ties to even. Never interpolate a minute.

Keep groups in this order, with prefix sw. Each is a single deployment
block even across midnight. Use both directions of the **first two**
names only for the primary test. This administrative rule removes
duplicate target minutes. Never choose by performance.

- 05_199a, 05_199b, 05_199c
- 17_182a, 17_182b
- 17_186a, 17_186b
- 19_241a, 19_241b
- 19_244a, 19_245a
- 19_254a, 19_255b, 19_255c
- 19_259a, 19_259b

Use B's minute grid. For each B time t require consecutive valid B
starts at t−2, t−1, t and t+1, in minutes. Require full valid native
A coverage of [t−1,t) and [t+1,t+2), including both bins if a boundary
is internal. Require finite depths in all used native bins. No requirement
on marked behavior beyond those coverage rules. Future availability
is a retrospective restriction shared by all fits. It can select on
behavior. Never treat a missing minute as zero.

At t, forecast Y = 1 if B's depth at t+1 is at least 10 m shallower
than at t. This is a fixed vertical displacement screen, not proof of
departure. X = 1 for any A start in [t−1,t). Placebo L uses [t+1,t+2),
after the response interval. All intervals are half-open. L is deliberately
unavailable for prediction and can reflect shared dive phase or feedback.
The pairing identifies tag wearers only. We do not know received level,
travel time, hearing, response intent or prey location.

## Forecast decision

Fit on the other six blocks pooled. Baseline cells use B depth at t
(<100, 100 to <500, or ≥500 m), previous one-minute depth change
(≤−10, ≥10, otherwise middle) and any B buzz in [t−1,t).
Predict (successes+1)/(n+2), including n=0. Compare with splitting that
cell by X, separately by L. With fewer than five training rows in the
selected child, back off to the unsplit forecast. Score mean squared
error, averaged within ordered pair, over the two directions and equally
over blocks. Define gain as baseline loss minus split loss.

Require positive X gain, positive X minus L gain and positive X gain in
at least five of seven blocks. Require both mean inequalities after
refitting under each single-block deletion, including loss of 2005.
Failure of any condition or an empty direction defeats the forecast.
Report all seven blocks, full refits, losses, denominators, fallback
and sign counts. Secondary checks use all nine pair choices for the
two trios, 5 and 20 m response thresholds (history bins unchanged),
leave-one-year-out evaluation, exclusion of any pair containing a
repaired tag, and thinning to each fourth minute separately by UTC
minute floor modulo four. No substitution for the primary verdict.
No random-minute confidence interval or power claim from seven blocks.

## Separate causal question

In the empirical primary population (equal block and direction, then
equal minute), what change in the chance of Y could switching a preceding
A buzz minute from absent to present induce? The hypothetical intervention
would need well-defined versions of the signal, stable sample eligibility
and consistency. These are assumptions even for bounds. They are stronger
than knowing a mark occurred. A source contrast still differs from
a contrast of actual receipt. No instrument or exogenous switch is assumed.

First bound the mean Y(1)−Y(0) by allowing every missing potential outcome
to be zero or one independently. Show explicit endpoint worlds with
identical observed triples. Then restrict to common support within
direction, depth bin and change bin at t−1 using t−2 as the earlier
depth, and B buzz in [t−2,t). These are pre-exposure cells, not the
prediction cells. Require at least one of each X. Retain the original
weights and renormalize on supported cells. Report excluded weight.
For sensitivity only, constrain each missing exposure-specific mean
to lie within δ of the observed mean under that exposure in the cell,
clipped to [0,1]. Treat these as population probabilities. Enumerate
δ from 0 to 1 in steps of .01 and report the first value admitting
zero, plus intervals at 0, .05, .10 and 1. No causal sign is identified
if the unrestricted range includes zero. A favorable prediction cannot
override this decision.

Recount directly using a separate XDR reader and rational loss arithmetic,
verify support and endpoint construction and test time boundaries,
unknown coverage, future leakage, pair duplication and sparse backoff.
Stop for mismatched integer counts or absolute score errors above 1e−10.
Publish aggregates only. The next decisive observation would need
independently verified differential receipt, comparable pre-cue states
and a defensible source of variation independent of shared hunting.
