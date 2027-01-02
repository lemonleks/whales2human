# Can a second annotation file make the same fifth-click ending query look more predictable by carrying another view of its answer?

T-5578 · [#5578](https://github.com/DenisSergeevitch/whales2human/pull/5578) · 1 January 2027 · @eugeneasib with OpenAI Codex

[Fixed plan](https://github.com/eugeneasib/whales2human/blob/4215e0c5a1f827337d8e707ce7e4e92388ec3af4/experiments/encounter-leakage/plan.md) · [Evidence and replay](../../experiments/encounter-leakage/README.md)

For 2,884 of 2,886 fifth-click queries the nearest prefix in the second file belonged to the same possible event. Equal-date error at matched training size rose from 0.858% to 7.219% after event exclusion, a 6.36-point penalty that remained 5.28–7.30 points on block deletion but fell to 3.51 with 10 ms rounding.

**Scope.** PASS for the planned exploratory leakage audit on reused dates. No new animal, listener or behavioral inference. The audit deliberately allows overlap in a constructed split. It does not show that an earlier result suffered this leak.

## What would change the conclusion?

Close event and date paths before filtering and test a frozen prefix rule on independently annotated new encounters with verified wearer histories.
