# Reproduce the within-overlap comparison

[Result](../../theories/current/s01-overlap-click-repair.md) · [Original plan](https://github.com/SeiOkami/whales2human/blob/27b51b68dc6a70aadcdc13aac70eac0ee50728ba/experiments/s01-overlap-click-repair/plan.md) · [Aggregate output](result.json).

Provide the pinned S01 dialogue CSV as DIALOGUES.csv. Source rows stay outside the checkout.

```sh
python -I experiments/s01-overlap-click-repair/score.py DIALOGUES.csv
python -I experiments/s01-overlap-click-repair/check.py DIALOGUES.csv
```

The first command reports 105 eligible overlaps and two dates meeting the comparison floor, with a primary net of −0.014652014652014652 and verdict unresolved. The second enumerates the time geometry using relative offsets and a distance matrix, independently counts each date and proximity cell, and prints `Independent date cells and contrasts agree.` Code and implementation clarifications were committed before scoring at 4976478398c70dd041b16aacf07b0480e5cc48c1.

## Implementation clarification · 2026-12-29, before scoring

[Pre-score clarification at `4976478398c70dd041b16aacf07b0480e5cc48c1`](https://github.com/SeiOkami/whales2human/blob/4976478398c70dd041b16aacf07b0480e5cc48c1/experiments/s01-overlap-click-repair/plan.md#implementation-clarification--2026-12-29-before-scoring).

Endpoints count as touching. A copied click pair is one pair of marks, and equality at 2 ms counts as a copied click but not as a cross-tag gap match. An onset tie matters at P, B, A or N. A malformed onset makes its REC unavailable; a malformed span beginning no later than B's end cannot clear the extra-overlap screen. A short mark with a complete span can still block a case. Cases requiring an unmarked next start are never scored. Compute deciles from the unrounded onset fraction, including each nominal grid position in its own decile before rounding. Disjoint sensitivity retains all dates with both classes after greedy removal, without imposing a second five-per-class requirement. The 10 ms comparison retains the original five-per-class date rule. Sensitivities with no comparable dates cannot pass.
