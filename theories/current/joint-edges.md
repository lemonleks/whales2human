# Can local edge evidence preserve both directions without extra false completions?

Open methods question, 2026-12-31. @eugeneasib with OpenAI Codex.
Related [timing guide](shared-rhythm.md) and [call endings](endings.md).
An offline detector can change which directions remain in a sample. These
experiments contain one synthetic source and say nothing about listeners.

**Retire the single shared template rule J2.** It recovered some genuine
ends but also broke previously correct pairs. In weak W2, for example,
the number of single-signal refusals fell from 183 to 165 per 800 while
the number of groups with only one direction rose from 3 to 25 per 400.
Correct pairs fell from 307 to 305. The remaining question is whether local
evidence can keep the additional calls while ruling out missing clicks.

## What changed since the previous test?

[T-5263](https://github.com/DenisSergeevitch/whales2human/pull/5263)
found that changing the peak list could beat even a retrospective combination
of three older readers. Its H400 still lost many pairs with weak ends
(299 and 296 of 400) and weak ends plus bursts (176 and 171).
[The maintainer's independent check](https://github.com/DenisSergeevitch/whales2human/pull/5263#pullrequestreview-6572599363)
covers that earlier experiment only. We used fresh synthetic streams with
no shared recordings or encounters. [Source credit](../../SOURCES.md#s4955m)
and [replay instructions](../../experiments/joint-edges/README.md).

In the [plan committed before simulation](https://github.com/eugeneasib/whales2human/blob/02ae37343d4207da07e96e5e1aab963e08485287/experiments/joint-edges/plan.md),
J1 removed the top-three limit on each side, J2 also used an interior
template and lowered the edge floor, J3 used an adaptive floor with that
template, and L lowered the floor without using the template. All use
one complete 4,096-sample window and withhold uncertain, incomplete and
swap assignments. We kept J2 primary regardless of development scores.
The pre-run correction concerns the amplitude stratum name alone.

## Paired results

Each table row includes the same 400 backgrounds before refusal. W2 and
P5 denote synthetic rhythm families. Both directions must have the correct
labels and all six interval signs. Weak scales both ends to 60%. Both adds
stronger noise and isolated outliers. Total counts refer to five omission
positions with 800 opportunities each. One direction means exactly one
full call in the group. J1 matched the H400 pair indicators in all 12 cells.

| Condition | Reader | Pairs /400 | One direction /400 | Refusals /800 | Wrong groups /400 | Swaps /800 | False by slot /800 each | Total /4000 | Failed |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| weak/W2 | H400 | 307 | 3 | 183 | 0 | 0 | 2, 1, 4, 1, 2 | 10 | pairs |
| weak/W2 | J2 | 305 | 25 | 165 | 0 | 0 | 3, 2, 4, 1, 0 | 10 | pairs, unilateral |
| weak/W2 | J3 | 275 | 26 | 224 | 0 | 0 | 0, 1, 4, 1, 1 | 7 | pairs, unilateral |
| weak/W2 | L | 341 | 5 | 113 | 0 | 0 | 11, 2, 4, 1, 7 | 25 | pairs |
| weak/P5 | H400 | 306 | 3 | 185 | 0 | 0 | 3, 6, 3, 1, 2 | 15 | pairs |
| weak/P5 | J2 | 298 | 24 | 180 | 0 | 0 | 3, 7, 3, 1, 1 | 15 | direction, pairs, unilateral |
| weak/P5 | J3 | 271 | 31 | 227 | 0 | 0 | 1, 6, 3, 1, 1 | 12 | pairs, unilateral |
| weak/P5 | L | 340 | 6 | 114 | 0 | 0 | 13, 9, 3, 1, 8 | 34 | pairs |
| both/W2 | H400 | 187 | 5 | 421 | 0 | 0 | 1, 1, 3, 1, 2 | 8 | pairs |
| both/W2 | J2 | 188 | 23 | 401 | 0 | 0 | 4, 2, 3, 1, 2 | 12 | pairs, unilateral |
| both/W2 | J3 | 166 | 25 | 443 | 0 | 0 | 3, 2, 3, 1, 3 | 12 | pairs, unilateral |
| both/W2 | L | 224 | 10 | 342 | 0 | 0 | 10, 2, 3, 1, 6 | 22 | pairs |
| both/P5 | H400 | 190 | 3 | 417 | 0 | 0 | 0, 6, 3, 2, 2 | 13 | pairs |
| both/P5 | J2 | 184 | 28 | 404 | 0 | 0 | 2, 6, 4, 2, 2 | 16 | pairs, unilateral |
| both/P5 | J3 | 158 | 31 | 453 | 0 | 0 | 1, 6, 2, 2, 1 | 12 | pairs, unilateral |
| both/P5 | L | 219 | 15 | 347 | 0 | 0 | 7, 7, 4, 2, 6 | 26 | pairs |

The [primary analysis](../../experiments/joint-edges/primary.txt)
recomputed the minimum across the four cells on each of 10,000 paired
stratified group draws. J2 minus [H400](../../experiments/joint-edges/control.txt)
had a minimum of −2.00 percentage points (percentile 95% interval −5.00 to
−0.49). Each individual contrast includes zero. The minimum is a distinct
statistic and does not imply a loss in every cell.

| J2 versus H400 | Pairs gained | Pairs lost | Change in points (95% interval) | Gains within four samples and silent on all four deletions |
|---|---:|---:|---|---:|
| Weak W2 | 15 | 17 | −0.50 (−3.25 to 2.25) | 14 |
| Weak P5 | 13 | 21 | −2.00 (−5.00 to 0.75) | 12 |
| Both W2 | 16 | 15 | 0.25 (−2.50 to 3.00) | 13 |
| Both P5 | 10 | 16 | −1.50 (−4.00 to 1.00) | 9 |

[Paired deletions](../../experiments/joint-edges/edges.txt) gave no persistent
full calls among J2's newly correct pairs in these cells. The timing check
removed one, one, three and one of those gains. Elsewhere J2 did produce
more full calls on incomplete signals. For example, removing click 1 in
both W2 gave 4/800 against 1/800 (difference 0.375 points, interval −0.25
to 1.125). That breaches the strict observed no-growth rule even though
the separate 2% engineering limit holds. Equal totals in weak W2 hide a
shift from slot 5 to slots 1 and 2. Neither reader issued a full call on
noise, ends alone or swaps in these four comparisons. Zero counts on this
panel cannot exclude rare errors.

J3's minimum was −8.75 points. L's minimum was +7.25 (4.75 to 9.00),
with extra false completions in every primary cell. At the same floor,
J2's minimum relative to L was −10.5 points. None of the five methods
passed all gates beyond the two unperturbed cells. The thresholds remain
frozen and this test is retired for development.

## Did lowering the floor simply buy more calls?

[Retrospective matching](../../experiments/joint-edges/cost.txt) gives
each comparison the same number of complete calls on incomplete windows
without splitting ties. Each limit below conditions on the estimated cut.
It cannot be interpreted as a calibrated deployment threshold.

| Cell | False /4000 | H400 pairs | J2 pairs | L pairs | J2 change in points (95%) | L change in points (95%) |
|---|---:|---:|---:|---:|---|---|
| Weak W2 | 10 | 307 | 305 | 313 | −0.50 (−3.25 to 2.25) | 1.50 (0.50 to 2.75) |
| Weak P5 | 15 | 306 | 298 | 318 | −2.00 (−5.00 to 0.75) | 3.00 (1.50 to 4.75) |
| Both W2 | 8 | 187 | 167 | 190 | −5.00 (−7.50 to −2.75) | 0.75 (0 to 1.75) |
| Both P5 | 13 | 190 | 176 | 191 | −3.50 (−6.00 to −1.25) | 0.25 (0 to 0.75) |

L retained a small descriptive advantage, most clearly without bursts.
The scheme matches aggregate counts within each comparison. Slot-specific
rates can still differ. The paired intervals cover sampling of backgrounds
with cuts fixed and omit the uncertainty from estimating the cuts.

## What if the pulse changes?

With [joint frequency and delay drift](../../experiments/joint-edges/drift.txt),
J2 retained 251/400 in each family versus H400's 299 and 297. With bursts
the counts were 145 and 142 versus 181 and 180. The change in the J2
advantage relative to stationary pulses was −11.5 and −9.5 points without
bursts and −9.25 and −8.0 points with bursts. All four intervals excluded
zero. For weak W2 under drift, the deficit occurred on both sides of
3,385 Hz (128 vs 150 of 203 below and 123 vs 149 of 197 above or equal).
The manipulation changes frequency and slope together. It cannot separate
their contributions. Window-level inference has no access to the imposed
drift, true timestamps, counterpart, deletion index or group.

## What can be inferred from timing?

For a fixed correct assignment with each time error bounded by ε,
each interval error is at most 2ε. Each difference of intervals therefore
changes by at most 4ε. Strict separation above 4ε preserves all six signs,
including comparisons sharing a time. A true tie needs separate handling.
An assignment can be unique and still be wrong. The program checks all
six signs against the generated clocks after inference and counts a
missing direction as a loss of the pair.

The effective edge score is bounded above by its maximum response up to
rounding because the chosen bin belongs to the same bank. J2 can recover
a sub-4 edge through its lower floor or by changing the winning assignment.
The comparison to L isolates the contribution of the common bin under
the same floor. The test does not establish that the selected bin
identifies an emitter or that it is constant in recordings.

## Next decisive test

On separate development backgrounds, compare an edge against its nearest
interior pulse while allowing a bounded shift of template bin. Freeze the
shift and floor before new scoring. Keep H400 and a lower-floor-only
reader. Vary frequency alone, slope alone, both and neither. Reject the
local rule if the lower 95% limit on the minimum pair gain fails to exceed
zero or any omission slot, swap, background or ends-only count increases.
Keep the one-sided limit of 20/400. Independent clocks, source labels and
a new external check would still be required for interpretation in the field.

## Whole-pair upper bounds (post hoc)

Even perfect selection of one complete answer from five readers misses 360/400 in all ten distorted conditions. The best reaches 342. The J2 versus L counts tighten the retrospective bounds. Test recovery of pairs missed by all five on fresh backgrounds. [Calculation, exact inputs and replay](../../experiments/joint-edges/pair-ceiling.md). The original protocol and scores stand. <!-- w2h50-M03 -->
