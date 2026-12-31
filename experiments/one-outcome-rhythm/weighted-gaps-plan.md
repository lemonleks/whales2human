# Do missing follow-ups carry the same weight for both rhythms?

30 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods audit

[The earlier design](../../theories/current/one-outcome-rhythm.md) in [#4801](https://github.com/DenisSergeevitch/whales2human/pull/4801) had complete follow-up. [#5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) varies knowledge of the rhythm labels. Here the labels are known. Can the weight of the groups missing **each** outcome change which contrasts the data permit? No encounters or outcomes are shared with either study. The distinguishing evidence is the link between the prespecified group weights and missing outcomes by rhythm.

## What was known

This is a constructed counterexample, not an unseen empirical prediction. We knew the two studies above, [#4522](https://github.com/DenisSergeevitch/whales2human/pull/4522) on repeated wearers, [#4545](https://github.com/DenisSergeevitch/whales2human/pull/4545) on recording reuse and [#1994](https://github.com/DenisSergeevitch/whales2human/pull/1994) on selective loss. Earlier local synthetic checks covered missing pairs, joint eligibility across four settings and weight concentration. We chose the example analytically to challenge sufficiency of the counts. Commit this specification before running the new enumeration. No data downloads, field interventions, fit, tuning, held-out recordings or progress claim.

## Frozen comparison

Two fictional independent components H and L each contain four prespecified pairs. Each pair consists of different encounters, one with each rhythm. The same participants can recur within a component. No source, participant, recording, annotation, encounter or derivative crosses components. In any application link those, including role reversals and excluded intermediaries, before filtering. Keep development, calibration and both tests disjoint. Abstain if this split, eligibility, weights or the matching are unresolved.

The settings, in order, are quiet/level, quiet/down, active/level and active/down. They label the environment and the intended recipient's preceding motion. A and B are distinct known fictional sender and recipient. B is at the surface with no dive in progress. At first arrival at B (time zero), the assigned five-pulse series has gaps 100, 200, 300, 400 ms (+) or the reverse (−). Assignment, source, arrival and membership are fixed by construction. The binary outcome is a new dive start in (0,10] seconds, including starts before the series ends. Each encounter has just one assigned rhythm and one outcome, known or unknown. Neither signal detection nor follow-up determines inclusion. This is a finite descriptive contrast, not a forecast or causal effect. A shared cause of sound and movement remains possible.

Give each setting weight 1/4 inside its component. H has weight h and L has 1−h, fixed before outcomes. Average the four differences (+ outcome minus − outcome) within each component, then take the weighted sum. Every unknown binary outcome can vary freely. Report the exact minimum and maximum across completions. No sampling interval or biological threshold is inferred.

## Tests and failure rules

- Primary example: h = 3/4. In setting 1, each component has one unknown outcome. In A it is + in H and − in L. In B it is − in H and + in L. The observed partners are 0. In settings 2 and 3, L has (+,−) = (1,0). All other known outcomes are 0. Compare unweighted counts of 0, 1 and unknown by setting and sign, missing counts per component, total missing weight by setting, sum of squared component weights and weighted known contribution (unknowns provisionally set to 0). All must match. We expect the lower endpoint to be strictly positive in A and below zero in B. A zero endpoint is inconclusive. The rival is that the shared summaries fix both limits.
- Sensitivity: repeat A and B at h = 1/2, 2/3, 3/4, 4/5 and 9/10. Compare lower endpoints strictly to 0 and to +1/20 (an illustrative five percentage points). At equal weights expect identical intervals. Also drop H, renormalize L to 1 and show both intervals as a different target.
- For each of those five weights enumerate all 3^4 settings of the four outcomes in setting 1 (H+, H−, L+, L− each 0, 1 or unknown), keeping the rest fixed. Bucket by the shared summaries above separately within each weight. Report the number of tables, distinct buckets, buckets admitting different bounds, and buckets straddling a decision (some but not all lower endpoints strictly above the stated margin). Compare with the same buckets augmented by missing weight for each sign. These frequencies depend on the constructed grid.
- Independently enumerate all binary completions per table. Compare their extrema to the weighted known contribution minus the missing negative weight and plus the missing positive weight, using encounter weights (component weight / 4). Fractions must agree exactly. No augmented bucket may be ambiguous. A missing assigned pair is a design gap, never two missing outcomes. Reject absent pairs, unknown assignments, duplicate encounters and unnormalized weights in separate input checks. Retain all assigned pairs with missing outcomes, including double failures.
- A mismatch, a changed shared summary in the primary example, a failed input guard, or failure of either directional prediction above defeats the corresponding claim. Preserve failures. No estimates of a listener response or of its absence. New independent groups and defensible source, movement, timing, assignment and observation mechanisms would be needed for transfer.

Reproduce from the repository root with Python 3.11+ and the standard library only.

```sh
python3 -IB experiments/one-outcome-rhythm/weighted_gaps.py
```
