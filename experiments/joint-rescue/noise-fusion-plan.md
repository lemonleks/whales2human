# Can disagreement among the same nine scores rescue weak targets?

30 December 2026 · [#5148](https://github.com/DenisSergeevitch/whales2human/pull/5148) · [T-4992](../../theories/current/joint-rescue.md) · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT

The [nine-score bound](https://github.com/eugeneasib/whales2human/blob/85b45cf8763c9f1030dc4c9b6cd1b0ea91cfb982/experiments/joint-rescue/noise-budget.md#what-if-all-nine-scores-can-vote) leaves open the possibility that a high score, in context, can signal interference. Compare one learner G allowed to use such reversals with its increasing counterpart M and the original control C. The rival explanation is that the nine scores contain little separable evidence at this alarm budget. We know the earlier calibration, development and check summaries, including the failure at equal cost. This is exploratory development after those results. Keep the check split closed. No parameter sweep or new claim of validation.

## Data and split

Use only the synthetic calibration and development scores of the [original plan](noise-budget-plan.md) with its single-window decision at 256 ms, four offsets, two arms and both panels. Each window contributes one binary decision. The nine inputs in order are global F0 through F3, R, E and conditional F0, R, E. No group, strength, offset, panel, arm or matched background as an input. All scores and scales are frozen. Use Windows x64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3 and threadpoolctl 3.6.0 with one numerical thread. Check the C-order float64 SHA-256 digests before fitting.

- Calibration backgrounds 322000–323999, `5ffca32681802ebd7704b8a89a0c4c92996cf3e5f2051f146d9f20a0de2c443c`.
- Development 400000–400999, `49f7959b168f98d80a63c011b3d0cfe7ece605bd4c9807789f6431bac2b5863c`.

Fold = index modulo five. Hold out entire indices together in both panels, including all arms, offsets and paired target and background windows. Train on **weak pairs only** from the other four folds to focus on joint failures, with equal weights, in panel, arm, increasing index, background then target, offset order. Each training set has 800 panel-index groups and 12,800 windows. Evaluate once per held-out view on both strengths. No refit on the full sample.

## Fit and controls

Use scikit-learn HistGradientBoostingClassifier with log loss, learning rate 0.08, 32 iterations, at most seven leaves, minimum 100 samples per leaf, L2 regularization 1, early stopping off, random state 705 and remaining defaults. G is unconstrained. M changes only monotonic_cst to nine +1 values. P is a negative control like G with training labels swapped within pairs by one fair coin per (panel, index), shared over arms, offsets and fits. Generate the 2 × 1,000 swap mask once with NumPy default_rng(706).integers(0, 2, (2, 1000)). Test labels stay unchanged. One randomization is a diagnostic only.

Use decision_function for each fit. Before scoring its held-out fold, take the largest of the 16 cell-specific 11th highest calibration scores. Score strictly above it, counting ties negative. One threshold per fit for all cells, at most 10/2,000 alarms each in calibration. Pool the five held-out folds. Reproduce C (larger global F0 and R) at 68 weak hits and five alarms and single global F0 at 92 hits and 14 alarms with their original cuts. Also compare G against M, C and F0 at equal cost. For each pair raise the cut on each method's score minus its own calibration threshold to the greatest common attainable pooled background count at or below both actual counts. Use the smallest nonnegative increment reaching that count. Never split ties. These retrospective comparisons cannot supply new thresholds.

## What could this study detect?

Use the original screen for G versus C. Require at least 30% relative reduction of 7,932 misses on 8,000 weak views (at least 2,448 hits) and a positive lower two-sided 95% bound. Require 100% coverage, no net loss in weak or strong hits in any of 16 cells, and both methods at most 1% alarms overall and in each cell for all and weak backgrounds (10/1,000 and 5/500 per cell). A zero-hit cell fails sensitivity. Include any refusals as misses. Stop on missing, nonfinite or inconsistent inputs. Reject a recommendation on any failure, or if P also reaches the 30% target. To attribute an advantage to allowing reversals also require more weak hits than M at matched cost. No tuning after failure.

Report totals, cell counts and paired gains and losses for weak, strong and background decisions, including the equal-cost comparisons. Check strict thresholds, fold membership, counts and ties with separate code. Compute descriptive intervals for relative reduction versus C with 2,000 paired bootstrap draws, NumPy default_rng(707), resampling whole panel-index groups within panel, fold and parity while retaining all views. At zero baseline report absolute change only. Condition on fitted scores and thresholds. Training sets overlap. The earlier finite bound assumed one common monotone decision per cell and need not bound five different fold rules. Failure would exclude this recipe only. No alarms per hour, transfer, biological or field inference.

From this directory use the original `noise_budget.py prepare DIR` and `noise_budget.py dev DIR` commands if needed. Run `python -IB noise_fusion.py DIR`. Keep all arrays private. Record any discrepancy before rerunning.
