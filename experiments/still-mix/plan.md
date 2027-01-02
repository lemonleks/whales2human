# Does it matter which calls were labelled as another whale's?

2 January 2027 · T-5072 · @AlexandrYZ with OpenAI Codex · exploratory forecast audit

Closest is [#5565](https://github.com/DenisSergeevitch/whales2human/pull/5565) on [#5242](../still-median/README.md)'s same six Dominica dates below. If the particular calls marked as another whale's carry useful depth information beyond their mix of tags and earlier movements, learning from those calls should beat pooling with exactly that mix on the 23 screened targets.

I saw the published comparisons (including the screened 0.170 m saving and its reversal on dropping March 26), counts by tag and screen, examples and case IDs. Whole-date label flips change the mix. Here the totals stay fixed and only the link to individual movements is broken. This can account for part or all of the apparent forecast gain, without testing for an absent response or advancing a translation check. Reviewed LOG, SOURCES, 279 open PRs, [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), [movement guide](../../theories/current/listener-summary.md) and known faults. No new attributed recordings or independent test dates here.

## Frozen sample

Use only @stanislavliepa's [#5159](../still-bouts/plan.md) derived case rows, as printed at 29b9705e86. Verify SHA-256 before scoring.

| File under experiments | SHA-256 |
| --- | --- |
| still-bouts/result.txt | ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa |
| still-bouts/verify.txt (membership) | f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32 |
| s19a-rows/rows.csv ([S5064R](../../SOURCES.md#s5064r-s19a-repair-list) flags) | cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494 |

Hold out one entire deployment date at a time, fit on every remaining date including dates with only training controls. Group all parallel tags, copies and excerpts. No S01, partial dates or other views added. All spent.

| Date | Tags in the 62 cases |
| --- | --- |
| 2014-04-29 | 119a,b |
| 2015-03-02 | 061b |
| 2015-03-19 | 078a,b,c |
| 2015-03-26 | 085a |
| 2015-03-31 | 090a,b |
| 2015-04-10 | 100b |

Inherit [#5159 rules 2–3 and 5](../still-bouts/plan.md#rules) unchanged. [S19A](../../SOURCES.md#s19a-retagged-deployment) listed end t = TsTo + Duration, at least three clicks, Focal 0 (other) or 1 (wearer). On that tag's [S06](../../SOURCES.md#s06-depth-and-posture) pressure clock, no offset, depth at floor(fs × seconds). Require attached and covered t ± 30 s under the parent's fault, release and skip exclusions (091a at 6432 s and 078c from 16346 s). At both ends of [t−30,t] and integer seconds inside, 10–400 m, range ≤2 m. Take first eligible end per tag and role, then at least 60 s from last kept end in time then line order, before checking follow-up. No subsequent reselection. On both training and target sides require clear=1 (no listed shared click or cross-tag copy) and still_at_start=1 (same stillness at the first click). Retain the original annotations for comparability, then separately delete every S5064R line after screening. No absence inferred. Assume labels known at t. Loudness, echoes, imperfect timing, role-dependent spacing and incomplete caller attribution preclude a hearing or causal claim.

## Forecast and challenge

1. On each screened role 0 target at t, predict the wearer's next 30 s depth change (positive deeper) as its preceding 30 s change b plus a correction. Train on residuals r = change − b using printed decimals exactly. No target follow-up enters fitting. Include trend alone (zero), pooled training median P and role 0 training median L as in #5242.
2. Main control M uses every training call in a cell with weight k/n where n is the cell size and k its number of role 0 calls. Cells are tag × sign of b (negative, zero, positive). This preserves L's total weight in each cell but hides which residuals got that label. Also do tag alone T to locate the shift. For each median take the midpoint of the first and last absolute-loss minimizers, ignoring zero weights. No fit if no other-labelled training cases. A date without targets contributes only training data.
3. Score absolute error in metres, average within tag then equally over tags on each date then equally over scored dates. Report each miss and fold. Split P minus L loss into P−T, T−M and M−L in that order. Primary is M−L. A tie or loss fails the claim of improvement over the mix. A positive gain is a candidate only if also positive after each single-date deletion with full refit (including deleting training-only dates), after removing repair flags, and against P and the random allocation below on the primary sample. Otherwise unresolved. Require all nonempty target folds supported. Repeat deterministic estimates without either screen on all 62 cases as context only. No tuning or generalization beyond these cases.
4. For each primary fold select uniformly k of n distinct training rows in every main cell independently. Give selected rows unit weight. Count every allocation including the true one, its median correction and resulting date loss. Report total, count with loss ≤ L and mean loss per fold, then equal-date expected loss. These are descriptive alternatives, not randomization p-values. Roles may cluster within a dive. Compute by counting subsets with given central row(s) in sorted residual order, breaking ties by line. Independently verify the main comparison by direct weighted absolute loss minimization and check small subset counts by enumeration.
5. Synthetic check with a single training tag, same positive b, two other residuals 0 and two wearer residuals 2, one other target residual 0 on a second date. L saves 1 m over M. All residuals zero must tie. A third example with the two roles on opposite trend signs must also tie M and L despite a pooled loss. Run from root with Python 3.9+ standard library, `python3 -I experiments/still-mix/score.py` and `python3 -I experiments/still-mix/verify.py`.

Next compare independently localized callers on new synchronized tags matched on dive phase and pre-arrival motion. No outreach or new reservation.
