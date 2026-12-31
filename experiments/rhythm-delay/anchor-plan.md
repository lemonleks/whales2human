# T-5118 · Does re-estimating the anchors explain the swap errors?

30 December 2026 · @eugeneasib with OpenAI Codex · [Study](https://github.com/DenisSergeevitch/whales2human/pull/5118)

This development diagnostic follows the [earlier comparison](https://github.com/eugeneasib/whales2human/blob/84932189bb565f0b021233344b4bd9ac909b1c64/theories/current/rhythm-delay.md#nearest-versus-third-on-a-new-panel) at 84932189bb565f0b021233344b4bd9ac909b1c64. Base c41aa5f52478b4842a2a00a5db3aecbd8fe4ab75. Upstream checked at 26537f3b42a6ae776be4d55dd05fb5488e3223e5. At 4 ms deleting competing pulse 5 gave 50 false swapped orders versus four after deleting pulse 3 per 1,000. One accepted start coincided with the competing onset. The earlier panel is spent.

**Prediction.** After removing competitor pulse 5, restoring D2's original onset and duration will reduce erroneous acceptance of swaps more at 4 than at 8 ms. An alternative is that the local support, beam choice or unique assignment changes without a decisive change of timing. This is a paired perturbation of a synthetic reader after a complete window. No caller, recipient, behavior, recording, response forecast or biological inference. No new classifier is tested.

## Development only

Keep the [original plan](plan.md) for all signal, screen and decision constants and [one-pulse edits](third-plan.md) from the version above. Reuse [S4955M](../../SOURCES.md#s4955m) and the frozen D2 calibration under repository MIT terms. Independent PCG64([key+j,i]) as before with six streams j=0…5, key 45183071 for 12 implementation checks and 75193031 for 500 new development backgrounds, i starting at zero. No overlap with prior panels. This gives 250 backgrounds per target level and 1,000 opportunities per swap contrast at the earlier resolution. A two-point change corresponds to 20 windows. Keep all views of each background together, including refusals. All generated cases here are reserved for development. No calibration or final comparison on them.

Use P5, 202 ms, both orders, 4 and 8 ms competing delays. For each missing position k=4,5 use target-free, endpoints only, complete forward and reverse, the same two missing k, and the same two with gaps 2 and 3 swapped before jitter. Compare intact mixture (full), removal of competing pulse 3 (third) and removal of competing pulse k. Remove only that competing pulse for each physical edit, including on complete targets and controls. Verify by direct synthesis. Count the same complete, swap and negative controls once per physical edit. Include pure noise without target or competitor once per background.

## Four readings of the same edited signal

Full and third use unchanged D2. For the deletion of k, always use the beam and initial tie check found by the free endpoint search on that edited waveform. Compare:

- **free** — ordinary D2, including its free span and final start among the three candidates.
- **start** — only substitute the final start from D2 on that exact window before competitor deletion. The corresponding pre-edit omission still lacks the target click. Do not substitute any signal or true timing.
- **span** — only substitute the original estimated duration in samples. Recompute all span-dependent quantities, including the three candidates, projection, screen and final start.
- **both** — substitute both estimates from the pre-edit window.

The donor is D2's final maximizing start before thresholding and its endpoint span, even on a refusal. Refuse a transfer if its donor has a tied joint endpoint or final start score. For a fixed start keep the projected screen over the ordinary best three candidates for the selected duration. Then evaluate the fixed start directly even if outside this shortlist. No second choice. Refuse if start + span exceeds 4050. Use the same three interior votes, D2 cuts, peak ties and one-to-one assignment rule throughout. Compare the same two signal implementations, including at the boundary, and verify that free matches unmodified D2. Stop on any mismatch. The locks are diagnostic and require access to another version of the mixture.

## Decision and checks

Count a false label whenever any full label is issued on a swap or omission. For deletion of competing pulse 5 calculate the two-order average of free minus both swap indicators within each background. The sole primary estimate is that reduction at 4 ms minus that at 8 ms. Require at least 2 percentage points and a positive lower two-sided 95% limit. An upper limit below 2 points weighs against the proposed size. Other failures are inconclusive. The margin matches the earlier swap budget. Use 10,000 paired background resamples within level, PCG64(70531891), successive 10000 by 250 arrays of integers 0…249 for even and odd indices, linear 2.5% and 97.5% quantiles. Report the two reductions, stratum means and leave-one-background range. All other contrasts are descriptive. A zero empirical interval cannot establish equivalence.

Tabulate forward and reverse errors on omissions and swaps, false labels on pure noise, target-free mixtures and endpoint controls. Count all complete pairs with both correct, only forward, only reverse, either incorrect first, or both refused. Correct requires the right form and all six pairwise signs of the four gaps including equality. Show gross losses and gains relative to free, window refusals and paired changes of false reports. For pulse 5 show timing changes and errors added and removed with one lock at a time. Flag coverage below 90%, either false rate above 2%, complete-window issuance imbalance above two points, or either negative control above 1% in any cell. These proposed engineering limits cannot establish a working method here. Hold the older diagnostics fixed for historical comparisons. No search for new cutoffs or selection on this panel.

## Reproduction

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3, assertions enabled, from experiments/rhythm-delay. Run python -B anchor.py check then python -B anchor.py dev. For each split run python -B anchor_check.py anchor-dev.npz anchor-dev-limits.txt > anchor-dev-independent.txt then python -B anchor_score.py dev, replacing dev by check for the checks. Use UTF-8 output. Keep arrays local. Publish code and summaries only.
