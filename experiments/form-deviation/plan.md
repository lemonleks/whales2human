# Does an unusual form from A predict a departure from B's usual form?

@eugeneasib with OpenAI Codex · retrospective prediction on spent dates.
The paired role audit left only two date blocks and the sign changed
between views. [T-3092](https://github.com/DenisSergeevitch/whales2human/pull/3092)
and [T-3760](https://github.com/DenisSergeevitch/whales2human/pull/3760)
motivate a strong self-history comparison. [T-3662](https://github.com/DenisSergeevitch/whales2human/pull/3662)
and [T-3789](https://github.com/DenisSergeevitch/whales2human/pull/3789)
suggest testing recency within a phase. When A's last form and B's usual
form disagree, I predict A's own prior use of its form adds information.
Recent local frequencies alone or an earlier example from A may suffice.
Previous history, timing and role results known. No new contrasts scored.

## Decide before reading the target form

Use only the 14 historical [S19A](../../SOURCES.md#s19a-retagged-deployment)
dates of [T-3605](https://github.com/DenisSergeevitch/whales2human/pull/3605),
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use [T-3074](../../tools/coda-pairs.md) links LF SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
Map Tag to the S19A date in [encounters](../../tools/encounters.csv).
No unused field data, sound, spectral labels or prospective test.
The [arrival audit](https://github.com/eugeneasib/whales2human/blob/66a3c7ed9ad17f500552abaa6b6d1d46bf8b803c/experiments/arrival-order/plan.md)
and [early spectrum audit](https://github.com/eugeneasib/whales2human/blob/4575ca38d0bd203919e3a4841e81ee02625e9bc8/experiments/early-spectrum/plan.md)
motivate separating recorder time from feature readiness.

One target per connected component of all S19A links, including
singletons. Keep the smallest CSV line (header 1), repeat with largest.
Do not replace an ineligible target. Retain every local history. These
links are retrospective and may themselves depend on later marks.

At each selected finite decimal TsTo grant the positive integer local
Whale role B. Require a unique start in nonblank Tag and REC. Use only
that stream, splitting 091a at 6432 s, excluding 078c from 16346 s.
For earlier rows require the same role and time validity (any positive
role), a nonblank decision_tree_coda_type excluding case-insensitive
nan, and 2–41 clicks with all nClicks−1 ICIs finite and ≥15 ms. End =
start plus those gaps. No crossing a clock break. Require end + 0.205 s
strictly before the decision, repeat at 0.605 s. These margins do not
verify delivery to a listener or label availability. Order by end,
start and line, retaining tied earlier ends.

## Disagreement and placebo

Take the last ten or fewer B rows (at least three). B's proposal is
their modal form, ties to latest occurrence. A is the most recently
completed non-B row, requiring a pause ≤10 s to B. Require at least
three earlier completed forms of that same local A role available by
A's start under the same guard. Count proposal disagreements among
these supported starts. Keep all disagreements regardless of outcome.

Rarity of a cue is −log2((1+m)/(2+n)) where m of that role's n last
available forms (up to ten) matched this cue. As a decoy use the
latest earlier available A row with at least three of its own earlier
forms, whose end is within 60 s of the real A end. Compute its rarity
at its own start. This retains a local phase proxy and the real
proposals. It tests the timing of the rarity feature. No substitution
of the target or search for a match to its outcome.

After selection reveal the published target label. Report missing labels
separately. Code each known result as B proposal, A proposal or other,
including repeats. Count departures from B's proposal and their division
between A and other. Report dates and Tag/REC scenes with departures to
A in both directions between the same two forms, and separately in both
directions between the same two roles. Numeric roles stay local.

## Three forecasts

Compare the same labeled disagreement starts with a decoy. Fit on other
date blocks, binding consecutive dates ≤3 days apart transitively across
all 14 dates. No history or linked target can cross folds. Baseline inputs:

- proportions of B and A proposals among the last ten or fewer group
  rows and separately among the last ten or fewer B rows,
- indicators for B's most recent form matching each proposal,
- log(1+pause in seconds) since A and since the last B end, respectively.

Add either true or decoy rarity as one feature. Standardize all columns
using training population mean and SD, setting constant columns to zero.
Fit three-class softmax by summed natural log loss plus half the sum of
squared coefficients including intercepts, gradient maximum <1e−6.
Average negative log2 probabilities within date, then equally over dates.

Require lower loss for true rarity than both alternatives overall and
after dropping each held-out block from the scores. Otherwise fail.
Abstain if fewer than three blocks supply scores, any training fold is
empty or no scored scene contains both directions of the same form
change. Report available comparisons even if support fails. Show both
separate sensitivity refits. Verify masking each target label at its
decision preserves features. No inference about a named partner,
communication or physical onset follows.
