# Can matching on the past alone repair this synthetic failure?

T-2695 · 30 December 2026 · @weals-theater with OpenAI Codex

Written after the [fixed schedule](fixed.md) results. We know about
both false directions and the loss of sensitivity. This is an attempt
to remove one mechanism. It changes the question from comparison
within one listener to comparison **between independent records**.
It is a synthetic diagnostic only. No field test, data access, playback
or collection is proposed.

## Commit before the new calculations

Retain the [fixed histories](fixed-plan.md), six laws, outcomes, exact
weights, arm order and count diagnostic. Give each of the four arms
an independent record. Use only its **terminal** opportunity at 960 s.
Only the cue arm has an outside onset. All earlier listener outcomes
are fair. Use a 3/4 terminal probability only on the planted cue,
1/2 on every other arm. In particular the history at 855 still depends
on the restart at 735. Require that the terminal slot passes its own
120 s history and the same quiet, covariate and coverage checks.
No requirement on any other window, future or matched set. All
qualifying histories have the same measured covariates in the model.

Compare one preassigned quartet (drop it if any arm fails) with four
ordered streams of independent records. In each stream take the first
eligible record, then start after it for the next set. No look ahead,
replacement or reuse. Report acceptance and expected independent
records consumed per matched set for both. Check first success within
the first four records against the limiting conditional law. Give
expected records for each N on the earlier grid. Record counts and
exposure are synthetic costs only.

Enumerate all 256 histories per arm and multiply the conditional
laws. Compare with analytic probabilities for all 16 selected outcomes.
Retain the pair stops, abstention and both cutoffs without tuning.
Report the rate ratio, D, S, D−S and both decision probabilities on
the same grid. Predict removal of the serial-selection distortion
under both signs of ρ, with the same power as the independent law.
Use the same 5% per false direction and 80% planted thresholds. Stop
on disagreement. Do not treat the fourth arm as a time shift of the
same listener. Both extra arms are now reference controls.

## Rival explanation

Prespecify a no-effect mimic. An unobserved binary state Z in the
terminal window alone raises the chance of a restart from 1/4 to
1. In a record with a cue, Z is high with probability 2/3. In every
other arm it is high with probability 1/3. Earlier records, outcomes,
histories and matching are independent of Z except for this arm
composition. Specify a joint law that generates state **before** cue
status with marginal cue probability 1/4. Conditional on state,
cue status has no effect. Marginalize Z and compare every observed
history, including failures, to the planted law. Give the largest
absolute probability discrepancy. If they agree exactly, the new
comparison cannot identify a causal response even in principle in
this pair of models. This construction was chosen for that purpose.
