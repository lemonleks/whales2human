# Do all nine scores leave the same limitation?

30 December 2026 · [#5148](https://github.com/DenisSergeevitch/whales2human/pull/5148) · [T-4992](../../theories/current/joint-rescue.md) · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT

The [development calculation](https://github.com/eugeneasib/whales2human/blob/cb686c8d2c0010eeda1fbf6546a92389aee15141/experiments/joint-rescue/noise-budget.md#could-a-different-two-score-rule-do-enough) already gave a ceiling of 652 weak hits for rules restricted to two scores at a time. We know the outcomes in the original comparison and the two-score audit. This follow-up tests the remaining possibility that a combination of **all nine** scores can escape that bound. The extra coordinates could distinguish weak targets from backgrounds that outrank them on a pair. This is a finite post hoc diagnostic with no new test or claim of transfer.

Use exactly the development array, digest, cell order, eligibility and score order in [the previous plan](noise-bound-plan.md). No final split. Each of the 16 cells contains 500 weak targets, 1,000 backgrounds including 500 weak-pair backgrounds, with groups and offsets retained. Allow a different deterministic coordinatewise nondecreasing function of all nine scores in each cell. Keep ties together. Require at most ten alarms on all backgrounds and at most five on weak-pair backgrounds per cell. Every eligible target counts, no refusals. Drop strong-target and other hit-retention constraints to favor the rule.

## Bound before calculation

Connect target i to background j when all nine scores of j are at least the corresponding scores of i. Accepting i then forces an alarm on j. A matching to M distinct backgrounds means at most 500 − M + 10 hits, as at most ten matched targets can be accepted. Count only matched **targets** once. Also match against weak-pair backgrounds alone with limit five.

To account for several targets sharing a forced alarm, allow each background r slots with r in {1, 2, 4, 8, 16}, separately for each of the two background pools. A target still has one slot. If M targets are assigned, any rule can detect at most 500 − M + r times the pool's alarm limit, capped at 500. Use the tightest valid bound per cell. Report the simpler distinct-background bound as well. A matching is a counting device, not a choice of detector, background sample or operating point.

Sum the cell bounds. The known C baseline missed 7,932 of 8,000 weak views. If the sum falls below 2,448 hits, exclude a 30% reduction for this class on these same scenes. Otherwise this diagnostic is inconclusive. A bound need not be attainable. No uncertainty interval over new scenes. No conclusions on nonmonotone rules, changed features, new recordings or population performance.

## Controls

Verify score digest and exact ties. Check each assignment directly against its coordinates and capacity. Confirm matching sizes independently. Compare with exhaustive tiny assignments including equal rows, shared alarms and no edges. Check that the bound in every cell covers the previously feasible optimum over pairs. A failure invalidates this diagnostic. Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0, running `python -IB noise_matching.py DIR` after the [development step](noise-budget.md#reproduction-and-limits). Keep arrays private.
