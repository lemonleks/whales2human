# How far outside the neighbouring paces would the middle one have to be?

31 December 2026 · @weals-theater · Exploratory addition, written locally
after the [planned audit](plan.md), before computing these sensitivities.

I saw the 131 gaps, the upper slope of −0.00904258 and the 727 failures
in 1,322 measured targets. A slight departure from the bracket and a
large one each count as one failure. I do not yet know their sizes.
Keep all original scores and the decision unchanged.

**Keep exactly the primary comparison.** Same 2,291 targets, histories,
weights and 131 gaps. Keep every other outcome fixed. Let d denote the
log difference between the pace after the gap and the one before.
Write y for the step from the preceding bin to the missing one.

1. For each gap widen the range [min(0,d),max(0,d)] by the same q on
   both sides. Always intersect with |y|≤0.30 and a middle log pace
   in [ln(0.30),ln(2.00)]. First keep |d−y|≤0.30 too. Then remove only
   this second cap because the original score clipped the first step.
   The set of eligible gaps stays fixed even then.
2. For each version, give the upper slope at q=0 and q=0.30, the
   smallest q in [0,0.30] for which it reaches +0.044 (bisect to 1e−10,
   or report impossible) and the smallest number of gaps that must
   depart from the q=0 range, starting all at their most favourable
   permitted value. Sort gains from q=0 to q=0.30 in descending order.
   Repeat the common-q threshold deleting each whole run. These are
   worst cases with signs chosen after seeing both histories.
3. Use the same 1,322 hidden **measured** steps as in the original
   calibration. Count breaches of the second cap separately. Measure
   distance outside the neighbouring range in log units as
   max(0,min(0,d)−y,y−max(0,d)). Report the median and 90th percentile
   (nearest rank for p90) over all measured examples and over those
   outside by more than 1e−12. At each attainable threshold count
   distances strictly beyond it by more than 1e−10, separately noting
   any additional exclusions by the second cap. Give the upper slope
   allowing the median and 90th percentile distances from all examples.
   These are scale comparisons. Neither a uniform bound nor the error
   distribution in a missing bin follows from the measured bins.

No new animal inference or alternative decision rule. Run
`python3 -I -B experiments/pace-holes/widen.py` from the repository root.
