# Can a repeatable reply delay distinguish an answer from a shared clock?

T-1268 · @Billibonk with OpenAI Codex · 30 December 2026 · methods audit
on selected paths of main at `708a099a8c3ae82e702b1253929d56ac0bfc5bbb`.
Frozen before opening the S19A rows for this question or computing scores.

## Why this test

[The question guide](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question)
and [the pause review](../../theories/current/pause-summary.md#where-we-stop)
close the two-second pause question on these recordings. We make **no new
test of whale responses**. I have read the results of [#1268](../../theories/current/shared-pause.md),
[#1447](../../theories/failed/pause-phase.md), [#1455](../../theories/failed/personal-pause.md),
[#2649](../../theories/current/switch-distribution.md), the row changes in
[#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592#issuecomment-8192674462)
and the public plan and results of [#5104](https://github.com/DenisSergeevitch/whales2human/pull/5104).
The last study planted replies around one chosen delay per simulation.
Here the delay differs **between exchanges**. We use only the same 14
spent dates for a count of label patterns. At a fixed pooled distribution
of pauses, moving the last delay between exchanges should change local
prediction error. A shift in the first voice's last call should separate
a follower from a steady clock, but a common shift could fool that test.

[Trio pacing](../../theories/current/trio-metronome.md) concerns order,
[tempo following](../../theories/current/tempo-following.md) concerns coda shape
and [#4801](../../theories/current/one-outcome-rhythm.md) considers two rhythms
and a dive. Here the control is a second voice's own period, the target a start
time, and the proposed extra measurement a separate, earlier common time cue.
The prior T01 audit [#5120](https://github.com/DenisSergeevitch/whales2human/pull/5120)
overlaps the dates, not the outcome. No new data request in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) is needed.

## Synthetic test fixed in integer milliseconds

One independent exchange has six calls ABABAB, each lasting 500. A and B
are constructed roles on a single clock with zero propagation time. At the
end of A3 predict B3's start within the next 2000, conditional on that
alternation. No attempt to forecast whether B calls at all.

- A starts at 0, 3000 and 6000 + X. B starts at 500 + G and 3500 + G,
  then at 6500 + G + Z + E. G is 300 or 1500 with equal probability,
  two of the delays in #5104. These bracket different synthetic tempos.
  X is −100 or +100 equally. E is −200, 0, +200 with probabilities
  1/4, 1/2, 1/4. These round numbers make clock drift distinguishable
  from an error twice its size. They are illustrative, without a biological fit.
- A response moves B3 by X with probability q, else zero. Use q = 0
  (steady), 1/4, 1/2 (primary) and 1. Draw G, X, response indicator and
  E independently. A common cause instead schedules the same shift of B3
  with the same probability **without using A**. Couple the draws across
  mechanisms. In that case alone a perfect independent marker at 5500 + X
  reveals C = X on shifted trials. Otherwise C = 0 (marker at 5500).
  The marker precedes A3. This is a hypothetical measurement assumption.
- Compare absolute errors of A3 end + 900 (midpoint), A3 end + the
  previous A2-end to B2-start gap, and B2 + (B2 − B1). Verify ordering,
  bounds, and that changing B3 leaves forecasts unchanged. For the pooled
  foil pair both G values at identical X, E and response indicator and
  swap only their last B starts. Check every pooled adjacent end-to-start
  gap as a multiset and the local and midpoint losses, also at q = 1/2.
  Prediction 1 requires identical multisets, unchanged midpoint error
  and a strict increase in mean local error on swapping. This is an
  invariance check on pooled gaps, not a replay of the slide null of #2649.

## What could this study detect?

At A3's end freeze the sign of X = A3 − (2 A2 − A1). Let Y be B3's
start minus the own-period prediction. A same-sign product XY > 0
is a win, negative a loss, zero an abstention. With a marker use
(X − C)(Y − C) instead. Also stress a marker that independently misses
1/5 of nonzero C values, substituting zero, without false detections.
Compare the two mechanisms at q = 1/2 including the perfect and missed
marker. Any coupled six-call mismatch or any difference in the unadjusted
decisions refutes the proposed observational equivalence. A common cause
with no response counts as a false alarm for any response interpretation.

For each set of n independent trials discard ties **only inside** the
one-sided exact fair-sign tail. Reject if the probability of at least as
many wins given non-ties is ≤ 1/20. Zero non-ties is unsupported.
Integrate over the full distribution of wins, losses and ties, including
unsupported draws. Use exact enumeration and binomial sums, no seed.
Errors, input mismatches or failed cross-checks halt interpretation.
Use 14 trials (a generous one per date), 80 (prospective design) and
the number of dates with a complete pattern below, also minus the date
with most complete patterns, earliest ISO date on ties. For q = 1/2
look for the first n from 1 through 300 attaining 80% detection and
report its predecessor. Do not assume monotone power.

Prediction 2 requires ≥80% detection at 80 under half following, ≤5%
under a steady clock, and ≤5% for a half-shifted common clock with a
perfect marker. Otherwise the design fails this target. Report the
unadjusted and missed-marker risks even on failure. A half share matches
a primary stress in #5104. One quarter checks a smaller effect. No claim
of adequate sensitivity on old dates. No level or discovery change.

## How many archived label sequences even have this form?

Use only [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project recordings retagged by Assayag, Gero, Paradise and
Diamant, [pinned table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
and the [tag date key](../galapagos-ocean/extensions/dominica/deployments.csv)
SHA-256 `17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304`.
Link only. No separate dataset licence identified. No source rows shipped.

Use the [#2649 plan](../switch-distribution-plan.md) all-pause reconstruction.
Keep all views of each date together, including S01 and S06 overlaps
in the [register](../../tools/encounters.csv). The dates are 16, 24 and
29 April 2014, 2, 19, 26 and 31 March, 1, 7 and 10 April 2015, 12 and
24 April and 12 and 13 May 2016. No training, reserved sample or test
of recorded pause lengths. Families can recur. A date count is a design
scenario only.

1. Require 3,933 rows, all durations >0.010 and click counts ≥2.
   Trim Whale. Remove blanks or Focal outside 0.0 and 1.0, then starts
   at or beyond these tag seconds (sw prefix omitted). 061b 26800,
   078a 35570, 085a 34230, 090b 32455, 106a 30625, 106b 32145,
   114b 23360, 119a 33440, 119b 31590. Other tags have no cut.
2. Within Tag and REC sort by decimal TsTo then CSV line. Remove both
   ends of every adjacent start difference ≤0.010 s and break there.
   Break before starts more than 10 s apart or before an overlap of
   adjacent calls (step < preceding Duration). Keep maximal runs of
   four or more. Require 291 runs, 1049 fourth and later starts and
   415 label switches there. Per date take the tag with most such starts
   including repeats, last tag lexically on ties. Require 848 starts
   and 356 switches overall. No alternative choice if support is low.
3. Per chosen run take the first five consecutive marks ABABA with
   A distinct from B within a single nonblank trimmed Bout. Do not
   search again after inspecting the sixth. Count the next mark as
   complete if same Bout and role B, otherwise separate missing (end of
   run or Bout) from another role. List all dates including zeros,
   with run, prefix, completion and exclusion counts. Report the same
   counts dropping the busiest date. These are structural slots only.
   No lag, response, or no-response is scored on these recordings.

[Known faults](../../tools/known-faults.md) and #4592 apply. Use the
original rows solely for comparability. Missing surface calls, echoes,
shared or omitted clicks, joined rows, gaps in 091a or 078c and uncertain
release times can all change eligibility. Use tag time within a recorder
only, no alignment to sensors, clock correction or time of day. Date
comes from the key. Restrict role numbers to the Bout. Focal is only a
completeness field, never an identity. Disputed credits, loudness and
pulse intervals establish no source. No inference of silence, reception
or verified attachment. No supplied notebook or PR code will run.

## Reproduction

From the repository root, point F to the pinned external CSV. Use
`python3 -IB experiments/reply-clocks/score.py "$F"` and
`python3 -IB experiments/reply-clocks/check.py "$F"`. Rebuild slots
separately and check the exact rates using another counting method.
Report all differences and retain the original thresholds.
