# When a repaired pair list changes nine physical tests

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

This is one exploratory robustness study on the 31 March 2015 sw090a/b
encounter. [T-5049](https://github.com/DenisSergeevitch/whales2human/pull/5049)
tests the catalogue and the transfer of paired indices after
[T-4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
It found 228 pairs after click repair but 237 when rebuilding links
after the full split. The old coefficients can fail on the longer
list. The added first pair of lines 2164 and 2452 falls outside the
catalogue's timing gate. Preliminary scores, including some deletion
checks, were already seen by the transfer team and motivated the
comparisons below. A first diagnostic found the T-3387 relaxation
empty, a change in the T-3389 count and sensitivity of T-3437
to a single deletion. This study asks which physical statements
actually fail, using necessary inequalities and checked constructions.

## One comparison across nine studies

Use the original second exchange, click-only, both full repairs and
controls in the [T-5049 plan](https://github.com/weals-theater/whales2human/blob/f262e4e1cd0dedb66502ea088df360a7a79071b3/experiments/click-transport/plan.md).
Use the 156 first-exchange pairs as a selector control. Both full
repairs mean new links from each table and the same elapsed-time
selector on the repaired lists. Keep the original series and mark
data for each selected list, changing membership only after selection.
Each index is zero based before any deletion. A one-pair mask removes
both readings from the physical tests. The index 13 mask is chosen
after the discrepancy. Compare against each deletion 14 through
21. Use the same per-study settings and check the original scores
first. State what each proof permits. A changed value, a changed
feasibility decision and failure of a previous numerical example
are three different outcomes. Require an actual feasible construction
for any new existence claim and a necessary bound for any exclusion.
A failure of search leaves the question open.

These are individual sensitivity tests, with no new encounter,
forecast, verified emitter, listener or behavior. No mark is
discarded by recommendation. A physical contradiction can come
from assumptions on timing, clocks, propagation, movement or
from pairing marks that have no common emission.

## Three tests of proximity to the tag

Use the exact signed [T-3489](../focal-radius/plan.md) clock, speed,
acceleration, radii and simultaneous separation of at most 20 m.
On each version compute the largest single, speed and chord
bounds with direct arrivals. Use the stated 0.5 ms, the 1 ms
variant and the extra B clock allowance 0.15 ms. Include the
one-sided check where B can be late, and the effect of omitting
the series containing 2186. Evaluate direct receiver separation
before interpreting a lower bound on source distance. A contradiction
even with free emissions rules out the model regardless of radius.

For [T-3495](../attached-source/plan.md) use the same clock and
separation cap, the two primary direct and one-echo cases and
the role-specific constraints of the parent study. Check fixed
and translated examples at their stated settings. For
[T-3808](../axis-tolerance/plan.md) use the same capped separation
and its exact five-metre displacement, with both senses of the
recorded proxy. Distinguish a timing failure before the proxy
is used from a failure forced by the posture measurements.
For all three compare unchanged witnesses with mapped coefficients
where indices moved. Repeat under both split clocks. Keep all
pressure, timing, kinematics and source rules for positive results.
Check the exclusion inequalities in a separate implementation.
Report unresolved margins instead of extrapolating from old fits.

Prediction for this part after seeing the direct bound above
318 m at rank 13. All nine single omissions except 13 should
still rule out every direct 20 m example and any example changing
only the path of line 2186. Deleting 13 should recover the
old strict radius exclusion and at least one explicit old
construction in each study. Retain any failures. As an extra
sensitivity, freeze the entire two-tag selection except for
the single link 2164/2452. Use only mutually unique pairs inside
the catalogue's own best 5 ms window there, subject to the same
neighbor veto, and report the resulting time offsets, separation
screen and any change in the radius bounds. This targeted alternative
was selected with knowledge of the 15 possible edges. Agreement
with one constraint does not verify a replacement.

The following two modules spell out the remaining tests. They
share the same data, designation of the suspect index and limits.

## Which two-tag exclusions depend on the nine newly selected pairs?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

This is an exploratory quantitative check after
[T-5049](https://github.com/DenisSergeevitch/whales2human/pull/5049).
I know the published numbers, its new counts and the concern with rank
13, including failures of some original witnesses, the one-edge timing
problem and the slow T-3389 verification. The following comparisons
were specified before making new calculations here. No fresh date or
behavioral prediction. Failure of a transplanted witness need not
refute the corresponding claim.

### Frozen panels

Use the T-5049 selector on the original S19A, clicks-only and both full
T-4592 split tables. Verify pins, both tags and identities. Keep original
exchange 1 (156) and exchange 2 (226) as reference checks. On exchange 2
compare click repair (228) and both 237-pair clocks. Track the nine new
pairs by both-endpoint correspondence to the 228. They must be split
ranks 13–21 inclusive, zero based. Treat 13 as outcome-selected.

For each full clock keep all 237, then omit each of those nine separately.
Also omit all nine together as a control. Do not rematch or relabel
during selection and do not trim either catalogue pool when omitting a
pair. Drop the corresponding two readings only from the inputs to the
tests. T-3437 still allows its own additional free loss per receiver.
Count a linked series only if at least one of its selected pairs remains.
Include a compact check on the 236-pair panel under each of the eight
further omissions if tractable. Reuse exact calculation only on identical
test inputs. Never use one clock in place of the other.

### Tests

1. [T-3387](../direct-coverage/plan.md). Use S06 p and fs as specified.
   Compute the minimum number of missing **tag arrivals** in the
   pairwise direct-arrival relaxation. Primary 5 m/s, 0.5 ms each,
   no widening, all marked alternatives available. Repeat at 10 m/s,
   with 1 ms earlier widening of the own window, and with other
   retained marks unavailable, in all combinations. A disjoint pair
   of allowable emission-increment intervals even with both full
   physical windows defeats the relaxation altogether. In that case
   report infeasible and a pair obstruction, never a numerical missing
   count. Otherwise require an upper assignment tested on all pairs
   and a lower proof from disjoint free conflicts or exact branching.
2. [T-3389](../ray-curvature/plan.md). Keep links fixed. For speeds
   5 and 10 m/s, respective acceleration bounds 2 and 10 m/s² and
   both 0.5 and 1 ms compute exact speed and speed-plus-curvature
   deletion numbers, separately for pairs and for entire linked series.
   Use the original 500 m range floor only for curvature. Check if 13
   belongs to every optimum when present. Recompute every pair and
   strictly ordered triple using integer comparisons after integrating
   the derivative limit. Validate against a second exact calculation.
   A deletion induces a subfamily of the original conflicts. Restrict
   before collapsing by series. Remove supersets and use disjoint
   conflicts or exact branching to certify minima. For a vertex with
   more distinct pair neighbors than an attained deletion count, avoiding
   that vertex costs more than deleting it. This can certify a mandatory
   deletion without brute force on the whole connected component.
   Optional derivative-knot search is outside these scores.
3. [T-3437](../clock-free-ray/plan.md). Erase links, sort each list
   independently, allow the source and both receivers to move.
   Compare the exact sharp speed infima with no loss and with up to
   one additional arbitrary omission on each list. Primary µ = 0.5 ms,
   free positive clock slope and 10 m/s. Repeat at 1 ms and q = 1.
   Use [the published envelope](../clock-free-ray/envelope.md).
   Check disjoint time boxes. Bound each omission choice by a subset
   of its exact constraints. Progressively add extremal rank pairs
   of the current best relaxation or eliminate regions of the
   omission grid by exact inequalities. Match the global lower
   bound with a complete all-increments witness at the chosen optimum.
   Flag tied contacts or unresolved infima. The separate k-through-12
   search and shared-series timing variants are outside this test.

### Decisions and verification

Require reproduction of original controls before interpretation.
For the second exchange the primary original figures are 8 missing
arrivals, 10 paired departures under curvature and 20.591 m/s with
one loss and free clock. Distinguish recovery of these values from
the weaker conditions of a positive finite missing count, at least
two necessary fixed-ray departures and moving-source exclusion above
10 m/s. A formally impossible all-missing relaxation is a different
conclusion. Compare each deletion with its corresponding full panel,
the 228 control and the other eight omissions. Repeat under both
split clocks. Give calculation time and a local offline replay.
Check boundary equality, small exact cases, synthetic deletions and
independent lower/upper agreement. If any gap remains, give
bounds with the missing check. Do not export source readings,
animal identifiers, raw inputs or event times.

## Can a newly admitted pair defeat three different acoustic models?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory consequence of [#5049](https://github.com/DenisSergeevitch/whales2human/pull/5049).
The full 237 retained pairs, a first-first mark at zero-based index 13
outside the catalogue gate, its fixed-clock direct separation bound
above 318 m, and failures of transferred witnesses are already known.
The earlier studies used 226. The index-13 deletion is outcome-selected.
We have yet to compute the comparisons below. These are constraints
on table entries from one reused date. They cannot validate the links
or establish a true caller or path.

### Fixed input and controls

Use the shared selection above of sw15_090a/b in S19A with
[the T-4592 repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592),
[S06 pressure](../../SOURCES.md#s06-depth-and-posture) and the same
fixed clock where required. Use original header-inclusive line keys
2092/2377 and 2173/2460. Check the 156 and 226 original pairs and
the clicks-only 228 second pairs before both full 237 versions. A
first-exchange positive control is required. Use both accumulated
and S01 starts. Require identity transport by both chart times to
agree with original lineage. Keep retained ranks fixed before
deletion. In each 237 list delete index 13 alone, then each of
the **other eight** additions relative to clicks-only separately.
Leave all other links, measurements and indices fixed. Whole-link
omissions, where requested below, act after matching and veto.
No repair of the suspect mark, anonymous relabelling of clocks or
addition of data. Stop on input mismatch.

### Three conditional tests

* [T-3461](../direct-worlds/plan.md). Keep the published affine clock.
  Count all unordered direct one-source interval conflicts at both
  local timing budgets, give the largest gap, and test whole-link
  deletions. Check the separation floor for direct paths even with
  arbitrary emitters. For reflected paths the image excess at a
  receiver is at most twice its depth. Use upper depth from S06
  with the published timing, pressure and speed allowances to test
  whether one pair can still exclude separation up to 40 m with
  different ray labels. Check whether any conflict is inside a
  single series and whether their graph, with and without the
  required span overlaps, allows two row labels. Graph colouring
  alone supplies no trajectory.
* [T-3379](../smooth-source/plan.md). Recompute all fixed-ray
  violations at 5 and 10 m/s and the maximum excess. For one
  stationary source even with arbitrary ray changes, compare
  signed interarrival differences across tags, allowing the
  greatest path change at either tag between two marks. A
  reflected/direct switch is bounded by the distance to the
  mirrored receiver, at most sqrt((V(|T|+1 ms))²+4 Z_i Z_j)
  with conservative depth caps. Also test the full T-3444
  relaxation below when it contains this model. Recompute the
  midpoint clock for each mask. Distinguish it from a transported
  fixed offset.
* [T-3444](../emission-schedule/plan.md). Keep the stated C, U, V,
  pressure caps, drift, labels and ties. First seek two-mark
  exclusions allowing **both orders, all 16 joint label pairs,
  and copies**. Count unordered pairs where no branch survives
  even at zero floor and report any height of contradiction.
  For such an obstruction verify disjoint emission intervals by
  integer inequalities independently, even without latent delay
  constraints. Test 17.173325 ms, the 10 ms positive control and
  each whole-link omission. If feasible, try to bracket the
  largest .001 ms floor by the published two-mark upper bounds
  and a complete explicit schedule with both latent delays.
  A lost positive control on a changed input is itself a result
  to explain. It cannot validate a new biological interpretation.

### Positive witnesses and decision

Do not infer impossibility from failed transported coefficients.
For potentially feasible masks first retain the old physical tracks,
sources, planes, quartet assignments, pressure windows as determined
by the new marks, and all mapped old ray choices. Enumerate admissible
ray choices for the new marks. Use a fresh rational proposal if
necessary. Require all original checks on any claimed witness,
including pressure, motion, range, emission signs and ordering
where applicable. Preserve the separate T-3461 third-source test.
For T-3444 try the transferred order and labels with new marks
initially direct. A positive schedule needs every difference
constraint. An exact local contradiction is sufficient for
exclusion. A failed search or an unavailable verification leaves
that question open. Compare against separate implementations or
exact integer substitutions at decisive inequalities.

**Prediction.** The 237-pair lists defeat all three published
explanation types under their respective budgets, even allowing
reflections, with an obstruction surviving every individual
deletion of the other eight. Removing only index 13 should
restore at least one prior geometric witness or feasible schedule.
Give per-study verdicts and unresolved limits even if this fails.
The comparison does not justify deleting a measurement for future
use. It may instead indicate a failed pairing or physical premise.
