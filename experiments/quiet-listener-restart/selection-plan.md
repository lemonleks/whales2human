# Does matching select the control's own restart?

T-2695 · 30 December 2026 · @weals-theater with OpenAI Codex

Synthetic audit of the [revised proposal](plan.md) at
[61c70fc7](https://github.com/weals-theater/whales2human/blob/61c70fc7c5b87414d34d6e202bb4b8617b5dd269/experiments/quiet-listener-restart/plan.md).
No field records, recordings, candidate outcomes or reservations.
This checks selection before the [equal-exposure comparison](plan.md#equal-follow-up-at-the-same-elapsed-time).
It leaves the maintainer's [independent exponential example](https://github.com/DenisSergeevitch/whales2human/pull/2695#pullrequestreview-6500080437)
intact. That example starts with an already selected pair.

## Concern known before the calculation

Let c be a control exactly 120 s before the real cue t. If the last
listener start before t was 105 s earlier, it was at c+15. This can
put part of the control outcome inside the real cue's matching
history. A control restart could therefore be more likely than a cue
restart even under a common background law. Matching age within 10 s
and matching counts in [−120,−60) are already in the proposal.
The earlier-control rule protects the real outcome. Does it protect
the earlier outcome too?

The example was chosen to expose this mechanism. We expect a negative
real-minus-control contrast and a negative excess over the shifted
contrast in the adjacent construction below. Both should vanish in a
separated control construction and when outcome windows are redrawn
independently after selection. Any contradiction in the exact recount
stops that claim. This is an existence test, with no prediction of the
size or direction of bias in the ocean.

## Full histories before matching

One synthetic component has one listener, one distinguishable caller,
one encounter and one real outside onset. The external schedule is
fixed independently of listener starts. Every marked coda lasts one
second, intervals half open. Timing and direct arrivals are known
exactly. There are no echoes, other outside events or unknown links.
Use seconds. For each of the following two designs define four times q.

1. **Adjacent.** q = 240, 360, 480, 600. The entire interval
   [120,630] is covered. The outside coda starts at 600.
2. **Separated negative control.** q = 240, 480, 720, 960. In the same
   encounter only the four intervals [q−120,q+30] have usable audio
   and movement. The outside coda starts at 960. No observations are
   inferred across gaps. This changes coverage and spacing as a
   diagnostic. It is not a proposed field estimator.

At every distinct scheduled time in the union of q−105 and q+15,
generate one independent Bernoulli(p) listener start. A coincident
slot is **one draw**, never regenerated for another window. There are
no other listener starts. Primary p = 1/2. Repeat at 1/4 and 3/4.
Also repeat the half-probability case with every successful start
independently displaced by −1 or +1 s with equal probability. This
checks whether the result needs exact restart ties. Before selection
the restart opportunity in each of the four windows has the same law,
independent of the outside coda. These finite synthetic histories are
deliberately simple. They impose neither a continuous Poisson process
nor a model of whale calling.

Use depth 30 − sin(2π(t−30)/120) metres on covered intervals, upward
crossings of 30 m at 30 + 120k, and mean vertical speed from the
10 s depth difference divided by 10. All q have identical depth,
speed and time since ascent. Use only a crossing and a last start
inside the current continuously observed segment. Coverage is decided
before generating starts. No other cue is tried in the encounter.

## Re-run the proposal, including failed matches

Enumerate all histories with their exact probabilities. Do not feed
preselected quadruples to the primary calculation. The grid begins
at 120 and proceeds by 1 s. Apply the proposal's full [eligibility and
matching rules](plan.md#eligibility-and-matching) to the real cue,
its nearest earlier eligible control, the first eligible shifted anchor
with an available control and its nearest earlier eligible control.
A control has no listener or outside onset at its own zero. Check
coverage through +30 and back to −120, 60 s of listener quiet and 30 s
of outside quiet, including calls crossing either left boundary. Match
depth within 5 m, prior mean vertical speed within 0.10 m/s, time
since ascent within 60 s, time since last listener onset within 10 s
and equal listener counts in [−120,−60). Match a shifted anchor to
the real one and to its own control. Reserve the real control first.
Try shifts 120, 240, 360, 480, 600 s in order, without wrapping. Keep
all selected anchors at least 120 s apart. Release an unmatched set
without changing the first control choice. Report the probability of
each failure stage and of a complete match.

For each real or shifted pair stop both members at the first listener
restart or outside onset in either member in (0,30], or 30 s. Exclude
the initiating coda. Credit only listener restarts at the stopping
time, including ties across arms. A competing outside onset tied for
first overrides both. Report counts and shared exposure. Check the
30 s boundary, simultaneous restarts, outside ties and early outside
censoring on separate deterministic examples. Do not turn an
unobserved future into a negative.

## Quantities and checks

For matched histories compute the conditional mean of each component
rate (credited indicator divided by that pair's shared time), D for
real cue minus control, S for shifted cue minus its control, and D−S.
Give the ratio of mean real arm rates when defined. Weight components
equally, without replacing the expectation of a rate by a ratio of
expectations. Separately redraw the four post-anchor listener slots
independently from the same known law while holding selected anchors
fixed. Reapply the same stopping rule. This oracle contrast isolates
what conditioning on a completed match can omit. It does not reproduce
the proposal's fitted exponential simulation.

Independently derive which histories can supply four eligible anchors
from coverage, spacing, preceding starts and the age tolerance. Recount
the contrasts directly from that condition, checking the greedy grid
search, exact event probabilities, individual rate expectations and
ties. Check the specific adjacent example with starts at 135, 255, 375,
495 and with or without 615. The possibility of forced control
selection in that example is already known.

As an illustration of the consequence for the decision **conditional
on matching**, take 36 independent matched primary adjacent components,
one set each, with identities and dates distinct. A split independent
of the draws leaves 12 development and 24 held out. Under the
analytically verified primary law enumerate the held-out composition by
its binomial probability. Compute the probability that both upper
97.5th percentiles of D and D−S are negative under the exact distribution
of whole-component bootstrap draws of size 24. Use the smallest quantile
with cumulative mass at least 0.975. Any all-zero arm prevents a decision
and remains in the denominator. Report this ideal-bootstrap diagnostic
separately from the proposal's finite 10,000 draws. It is **not** the
false-decision probability for the full protocol. No calibration gate
is assumed to pass.

If the adjacent null is distorted, require a pre-outcome revision of
the feasibility gate before any field scoring. A suitable calibration
must regenerate linked histories, repeat matching and stopping, and
include failed selections. A successful separated toy example alone
cannot authorize a new estimator. No field evidence, hearing, cause,
identity or progress claim follows from this exercise.
