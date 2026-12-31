# If we change which calls we compare, must the depth difference survive?

31 December 2026 · @khakhulin with OpenAI Codex · exploratory design audit.
Main 29747acc. Written after reading the published scores, before searching
alternative placements or computing their outcomes.

[**#5277**](https://github.com/DenisSergeevitch/whales2human/pull/5277)
kept the sign on all 6,885 subsets of the [#5159](../../theories/failed/still-bouts.md)
matches retaining five dates. On those same dates, finding even one schedule
with the same number of pairs per tag, no worse total mismatches on each tag
and a nonpositive contrast would separate robustness to omissions from robustness
to which calls were selected in the first place.

## What this can decide

I predict that allowing other placements can erase the +2.677 m difference
(other-labelled minus wearer-labelled residual) even under the balance
constraints below. Also try to erase the larger upward contribution in
[#5240](../depth-components/README.md). This challenges a descriptive pattern.
It neither reopens the failure of the +2 m forecast on 38 cases nor
tests an absence of whale responses. [#5242](../still-median/README.md)
compared forecast errors on those 38. [#5159's challenge](../still-bouts/challenge.md)
varied placement for one label and checked maximum paired counts, without
scoring alternate pairs. The [isolated test](../../theories/current/still-listener-coda.md)
remains open. See the [listener guide](../../theories/current/listener-summary.md).
I saw the scores, line lists, omissions and examples, including the influence
of 2 March. I checked LOG, SOURCES, failures, open and recent PRs and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
I found no unused synchronized encounters released there for this comparison.

No training, reserved data or progress claim. Every recording used before.
The 15-pair ceiling misses the original 20-pair floor. The target here is the
range permitted by a design on a finite record. It needs no power claim about
whales. Neither the most favourable nor the least favourable selection is a
forecast. Only movement recorded by the same tag is scored.

## Rebuild the opportunity set

Use [these SHA-256s](inputs.sha256) from [#5072](../still-listener-coda/plan.md)
and these [repository pins](repo.sha256). S19A Assayag, Gero, Paradise
and Diamant on Dominica Sperm Whale Project recordings, data terms unclear,
link only. S06 Jacobs et al. v2, CC BY 4.0. [Full credits](../still-bouts/README.md#inputs).
No waveform or S01 copy. Start with all rows of that S19A CSV, header line
1. Match Tag swDDDx to swYY_DDDxprh* in the 22 pinned files. Keep at
least three listed clicks and nonmissing Focal 0 (putative other) or 1
(putative wearer). Work per tag. Bind all views, duplicate rows and S01
overlaps to the deployment date from the year and day of year in the file,
irrespective of Date strings. Inventory every tag and exclusion. The target
is an average of tag comparisons, not a count of independent calls.

Use [#5159's rules](../still-bouts/plan.md) as follows. Listed end
t = TsTo + Duration in binary64 seconds. Use p at zero-based floor(fs × time),
native fs. Keep only closed windows within the file and with on_whale_s ≤
start ≤ end < off_whale_s in deployments.csv. Stop before sample int(fs × END)
where listed in tools/s06.py. Reject nonfinite spans and intervals meeting
any FAULTS span [a,b] there, padded from round(a fs) − round(fs) to
round(b fs) + round(fs) inclusive. Reject windows touching 6432 s on 091a
and at or beyond 16346 s on 078c. No angle channels. Use the same tag clock,
no TagOnTime or corrections across tags. Require [t−30,t] covered and depth
in [10,400] m with range ≤2 m over both ends and all integer seconds inside.
Check [t,t+30] coverage separately, never screen on future depth.
For each retained end let z=p(t), b=z−p(t−30), y=p(t+30)−z, and
r=y−b in metres, positive deeper than projected.

Reproduce the published schedule. In order of (t,line), keep the first
prequalified end of each flag on each tag, then the first at least 60 s
after the last taken for that flag and so on. A lost follow-up costs a slot.
Process covered retained 0 ends chronologically. If free, choose a free
retained 1 end at least 60 s away, within 20 m of z on the same tag,
minimizing absolute b difference, then absolute z difference, then absolute
time difference, then its line. Free means ≥60 s from every already paired
end on that tag. Check the exact 15 pairs in both manifests, 38 and 24
covered slots, +2.676795463 m within 0.000001 m and the upward component
within 0.001 m of 2.054. Stop on disagreement.

## Replace the placements

Go back to **all** prequalified covered ends of both labels, before thinning.
A feasible schedule uses 0/1 pairs on the same tag with |Δz| ≤20 m.
All ends on one tag must be ≥60 s apart, including across pairs. Preserve
each tag's published pair count exactly. Use 1 each on sw119a and b
(29 April 2014), 2 on sw061b (2 March 2015), 1 on sw078a (19 March),
8 on sw085a (26 March), 2 on sw090a (31 March), zero elsewhere.

**Primary** guard against worse comparisons. On each tag separately require
the sums of |Δb|, |Δz| and |Δt| across the pairs each no larger than
the corresponding sum in the original pairs. To make the boundaries
reproducible round each absolute difference to integer micrometres, or
milliseconds for time, nearest with ties to even, then sum. Keep the 20 m
and 60 s eligibility cuts unrounded. Report costs also in original units.
Secondary range drops just the three sum caps. Within the primary guard
also pick a schedule **without outcome values**, minimizing the sum of
|Δb| in those units per tag. If tied, report any minimizer as one example,
without interpreting the choice among ties. This still matches retrospectively.

For each pair let D=max(r0,0)−max(r1,0) and U=max(−r1,0)−max(−r0,0).
Bound the mean of R = D+U = r0−r1 and, separately, of H = U−D =
|r1|−|r0|. Positive H means the upward contribution dominates. Average pairs
within tag, tags within date, dates equally. Minimize and maximize each sum
per tag by binary optimization over pairs with spacing conflicts. Use integer
micrometres per endpoint in the objective, recompute in metres at full
precision. Report to 0.00001 m or coarser. Quantization alone can change
an extremum by at most 0.000002 m. Preserve witnesses and check them.

For R, a verified nonpositive guarded example supports the prediction.
A strictly positive guarded minimum after solver and rounding allowance
refutes it. Otherwise inconclusive. Apply separately to H. Give tag and
date contributions, all one-date omissions and unguarded extrema. Require
optimality for sharp claims. If solving becomes impractical give feasible
examples and conservative bounds, including a relaxation dropping matching
while keeping eligible endpoint counts and spacing. No calling ranges
confidence intervals. Preserve both signs and all exceptions.

## Stress and independent checks

On the original, movement-matched and minimum guarded R schedules, **without
rematching**, show R and H for the following checks. For each shift require
coverage of the full shifted [−30,+30] span for both members. Compare
with nominal on the same pairs. Shift both centres by −60 s as an earlier
movement control and by −1 and +1 s as timing stresses, keeping the original
labels and selection. Earlier motion may differ in phase. These are not
calibrated clock bounds. Also remove any pair touching a listed S19A line
or other_line in tools/coda-pairs.csv or tools/shared-clicks.csv or a line in
experiments/s19a-rows/rows.csv, then separately require still history also
at TsTo. Reaverage nonempty tags and dates and report losses of support.

A recorded flag could reflect loudness, disputed credits, echoes or merged
clicks. No source or propagation timing is independently verified. Stillness
at end can include movement during the coda. Neither unmarked periods nor
missing matches establish silence. Prior trend, depth and proximity cannot
equate dive phase, bout or prey.

Test synthetic examples with both variable and forced contrasts after
grouping. Reconstruct the eligible pool and check extrema witnesses from
the source with a second implementation. Verify small cases by enumeration
and check a separate interval-scheduling relaxation. Reproduce with
`python3 -IB experiments/still-matches/score.py DATA` and
`python3 -IB experiments/still-matches/audit.py DATA` from the root,
using external S06/ and S19A/ as for #5159. Preserve planned and failed
checks. Stop after the audit.
