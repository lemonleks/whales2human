# T-2695 · Does a verified coda predict a quiet listener's next call?

**Field hypothesis untested. Selection check failed on synthetic histories.** No candidate event outcomes have been inspected or scored. A data partner, new synchronized records, and permission remain unconfirmed.

## Hypothesis

After at least 60 seconds of listener quiet and 30 seconds of outside quiet, does a verified arrival from a known caller predict a higher listener restart rate per second than a matched control at the same time since the anchor? The earlier 30-second risk comparison was withdrawn after review. Outside calls can end cue follow-up earlier than control follow-up even at identical restart rates.

## How this differs from earlier tests

- [T-465 / #465](https://github.com/DenisSergeevitch/whales2human/pull/465) models a wearer's start after another voice's coda while accounting for the wearer's own calling cycle, using S19A.
- [T-737 / #737](https://github.com/DenisSergeevitch/whales2human/pull/737) reported [959 wearer starts on S19A](wearer-join.md) and a hazard ratio of 2.54 in the second after another voice began. The [May 2018 S04 tags](may-wearer-join.md) were the transfer check. The parent result was exploratory. [T-929 / #929](https://github.com/DenisSergeevitch/whales2human/pull/929) studies short post-coda timing and reuses S19A and the 2018 S04 records.
- [T-1493 / #1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) asked whether a silent listener moved harder after a coda; movement was its outcome, not vocal restart.
- [T-2256 / #2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) tested a pause in already steady calling on S08. [T-2637 / #2637](https://github.com/DenisSergeevitch/whales2human/pull/2637) compared same-coda repetition with and without another call. These do not test a quiet listener's own first coda after a known caller's verified arrival.
- [T-1667 / #1667](https://github.com/DenisSergeevitch/whales2human/pull/1667) and [T-2642 / #2642](https://github.com/DenisSergeevitch/whales2human/pull/2642) use movement outcomes on reused Dominica records. [T-2691 / #2691](https://github.com/DenisSergeevitch/whales2human/pull/2691) proposes a sustained-dive outcome. [T-2693 / #2693](https://github.com/DenisSergeevitch/whales2human/pull/2693) motivates endpoint-specific power assessment.

## What went wrong before field scoring

A restart 15 seconds after a control can double as a required prior start 105 seconds before the cue. In a [synthetic test](../../experiments/quiet-listener-restart/selection.md) of equal independent restart opportunities, the earlier control always restarted in the matched sets. The real window did so half the time. Common exposure was 15 s. A separated control gave a rate ratio of one. Replacing just the four outcomes and repeating selection changed the match for every adjacent context under at least one replacement.

Keep both directional decisions on hold. A revised design must show that its selection does not depend on the candidate outcomes and pass a full-history simulation including unsuccessful matches. The example leaves the biological question open.

## Original proposed test and screening floors

The [revised plan](../../experiments/quiet-listener-restart/plan.md) matches listener, encounter, prior calling and movement before looking at outcomes. It requires verified direct arrival, a validated onset screen and the same quiet history in all windows. Stop both members of a pair at the first listener restart or next outside coda in either window, or at 30 seconds. An outside call ends exposure even if it comes from the initiating caller. Divide starts by common seconds at risk. Apply the same estimator to matched shifted anchors.

Group all encounters connected by date, encounter or any identified individual in either role. Use whole components for splitting, equal weighting, simulation and bootstrap. Require at least 18 contributing components (six development and twelve held out), 30 real pairs overall and at least 12 held out. Each real pair needs its own shifted comparison.

For any revised selection, before evaluation, simulate the complete decision under unequal outside-call schedules. Require at least 80% support when the real cue doubles the restart rate and at most 5% false decisions in each direction under equal rates. Support requires the lower bounds of both 95% component-bootstrap intervals to exceed zero, for the real paired rate difference and its excess over the shifted difference.

Equal observation time cannot exclude informative censoring from shared group state. This comparison concerns starts during joint follow-up only. It cannot establish hearing, causation or a 30-second restart probability.

Exclude S08 encounters used by #2256, all S19A/S06 records used by #465/#737/#929/#1493/#1667/#2642, May 2018 S04 and any other records used by #737 or #929 from both splits.

## What the synthetic checks rule out

A [fixed schedule](../../experiments/quiet-listener-restart/fixed.md) separates every history from every scored outcome. Even then, an earlier restart can predict whether a later slot qualifies. All masked outcomes can be replaced without changing the match, while the selected rate ratio is 2 or 2/3 under equal opportunities. The shifted difference stays zero.

[Scoring only the final window in independent records](../../experiments/quiet-listener-restart/past.md) removes this selection effect under the specified laws. It gives up within-listener matching. A latent state can reproduce all observed histories of the planted increase, even the rejected ones, without a cue effect. The count calibration does not establish field power or identify a listener response.

## Evidence and next step

No eligible new encounter or outcome is available. The leads in [data request #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) remain pending; no data partner, permitted access, or delivery is confirmed. Require the revised design above and new permitted synchronized recordings and independently supported identities. Stop if any identity, arrival, coverage, or power gate fails. No discovery or progress check changes.

Owner: @weals-theater · [#2695](https://github.com/DenisSergeevitch/whales2human/pull/2695)
