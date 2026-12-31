# Does a second clock rule out the repairs that rescue the opening forecast?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

Closest is [T-3445](../../theories/current/turn-consensus.md) on the same
five Dominica dates. If the [two moving delays](../../theories/current/path-count.md)
exclude every winning answer key allowed by two extra edits, the second
clock can veto the rescue which label agreement alone allowed.

I read the published 116-window losses, 63 edits and two-edit reversal
on May 12, [T-759](../../theories/current/braided-paths.md)'s three
overlaps, the March path counts and [T-3790](../../theories/current/alternation-cost.md)'s
bad onset links before this plan. No scores under the combination yet.
[#3867](https://github.com/DenisSergeevitch/whales2human/pull/3867)
asks whether whole role numbers survive linked overlaps. Here assignments
may change per series, but must be coherent throughout an excerpt.
[T-3606](../../theories/current/role-envelope.md) excludes these paired
dates. See [joint starts](../../theories/current/joining-summary.md).
No new test batch, training, power or progress claim. This can settle
a constraint on a published score, not exclude a biological response.

## Reconstruct the question

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP recordings,
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026) retagging
at aab40e2, and @lemonleks' [#3074](../../tools/coda-pairs.md) links.
Check SHA-256 respectively
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
and 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.
Separate data terms unclear, link only. All views including overlapping
S01, S06 and reannotations stay spent together. No dates from text fields.
Use [T-3445's window rules](../turn-consensus/plan.md):

* From all S19A links (header line 1), keep both endpoints degree one
  within each tag pair. Use the pair with most survivors per day, breaking
  ties by ascending tag names. sw119a/b 2014-04-29, sw078a/c 2015-03-19
  (exclude other views), sw090a/b 2015-03-31, sw091a/b 2015-04-01 and
  sw133a/b 2016-05-12. March 31 and April 1 may share animals, so also
  omit both together. Use all intervals within each intersection of
  (Tag, REC, Bout) on both sides. Reset labels and paths at every block.
* Sort links by left TsTo then line. Take sliding triples U,V,W also
  consecutive in that order among **all** local rows on both sides
  sorted the same way, no tied start at any of the six rows. Require on
  each clock 0 < V−U ≤ 7 s and 0 < W−V ≤ 4 s at onset, U and V each
  nClicks ≥ 2 with positive finite ICI1 and second mark strictly before
  next onset. Use decimal seconds. Require the two views to agree on a
  strict ordering of U and V opening gaps. Predict the position U if V
  is slower, V otherwise, separately at V click two on each recorder.
  Check invariance of the positional guess to a changed future and a
  W exactly at the issue time (abstain on scoring that boundary).
  Compare W's assigned stream with the chosen stream. Same U,V means a
  tie against either fixed choice. U is the potential returning listener,
  V the candidate cue. Neither is known to have heard the other.
* Keep the original panel for comparison, including its possible errors.
  W matching, horizon, coverage and answer keys are retrospective. Never
  use a delay, a label, a third click or a future outcome to make the
  guess. This is conditional on a listed next start. Missing annotations,
  especially at the surface, say nothing about silence. No waveform,
  sample rate, direct peak, filter delay, attachment or calibrated clock
  available here. Do not use Focal, IPI, body axes or double wearer claims.

## Timing constraints independent of the forecast score

Rebuild marks from TsTo adding finite positive ICI1 onward up to nClicks
or the first invalid gap. As a guard against #3790 use a link for timing
only if both lists complete with equal counts ≥3, every gap ≥15 ms and
corresponding gaps within 2 ms inclusive (#3074 usual screen). Use all
other links as unconstrained positions. No constraints across or touching
[1019.2,1023.2] on 119b or 6432 on 091a, or at/after 16346 on 078c
([clock gaps](../recheck-interior-gap-covariance/plan.md),
[known faults](../../tools/known-faults.csv)). Mask such marks, compare
only within the same clock segment. Use [T-3335](../path-count/plan.md):
match elapsed offsets from first marks within 1 ms inclusive, unique
both ways. Drop pairs with either mark within 1 ms of any other row's
mark anywhere on that tag. Require ≥3 remaining pairs per series.
Count exclusions. With times A,B in seconds define t=(A+B)/2, y=B−A.
A shared path requires for every two points

    abs(y1−y2) ≤ 0.006 abs(t1−t2) + 0.002 seconds.

This allows ±0.5 ms per mark and 6 ms/s including clock drift, with
unknown constant offset. The lower envelope construction in T-3335
makes this sufficient for a lag curve, not a physical trajectory.
Fail the two-curve model in a block for internal violations or an odd
cycle. Otherwise force series with any violating cross-pair to opposite
colors. No overlap, alternation, response timing or voice prior in the
graph. List conflicts by source lines, same local number on each side,
whether adjacent, touching a scored triple, and survival after removing
any one paired mark (require two left), doubling both allowances, and
using only matched ordinals ≥3 on both sides (require two). Report the
score for each graph, plus no edges. An echo, displaced click, missing
direct path or wrong match could defeat any veto. The links use complete
timing, so this cannot independently test synchrony.

## One answer per position

Allow at most two unnamed streams per block, even in a block with many
numbers. Compare each binary history to the local Whale strings on each
side separately. Map at most one distinct original number free to each
color on each view, no number to both. Pay one per view and position
that does not match. Minimize over mappings and histories **before**
asking about the forecast. This differs from #3445 which allowed more
than two streams. Keep non-window positions. Compute with and without
the lag constraints, on identical feasible blocks. If a block fails,
withhold a full-panel verdict and show only common support. Compare:

1. All minimum-cost histories.
2. Up to two further edits total across all blocks, as in
   [the published rescue](../turn-consensus/extra.md).
3. Any compatible binary history, ignoring labels.

Count rule hits minus always U (primary, the stronger published rival).
Also compute separately versus always V and a local history control:
use the previous linked position T's opening instead of V's against U
on the left, predicting U if T is slower, otherwise V. Default to U
when T is missing, has no valid second mark strictly before U or ties.
This retains the listener opening and local pace but removes V's new
gap. Report the exact min and max separately for each comparison.
Do not combine separate maxima as if jointly attained. Sum hits within
each date, divide by that date's windows and average supported dates
equally. Also pool, remove each date, both adjacent dates and both
singletons (recompute with full extra budget on retained dates).
These are sensitivity ranges, not confidence intervals.

Primary prediction: with two extra edits, best equal-date gain against U
is positive without constraints and ≤0 with them. A surviving positive
gain disproves the veto. If binary restriction alone prevents a positive
gain the proposed test has no contrast. No coverage means undecided.
Show the winning or nearest counterexample with source locators, also
check whether one history can beat both fixed guesses. Challenge shared
marks by separately omitting scored triples containing any same-tag
mark within 1 ms of another row, leaving graph and repair costs fixed.
Report raw label guesses, losses and disagreements. Recount the decisive
optimum independently, verify feasibility and score of witnesses from
source, and test on small exhaustive examples. No cutoffs fitted.

Run from root with Python 3.11+:
`python3 -I experiments/turn-paths/score.py /path/to/retag.csv`,
then `python3 -I experiments/turn-paths/check.py /path/to/retag.csv`.

### Implementation notes before scoring · 28 December

The single-deletion graph keeps an edge if no one matched mark deletion
removes all its violations, tested per edge. A tail is a subset of a
primary eligible link. "Touching" means either endpoint is in a scored
triple. The shared-mark triple check scans all reconstructed marks across
the deployment. When maximizing against U, break ties by higher gain
against V, reporting both on that witness. If this witness fails to beat
both, check existence separately. Show fractions as rounded percentage
points, retain exact arithmetic for decisions. Reuse the reviewed
[T-3445 panel code](../turn-consensus/windows.py) for the first pass,
and reconstruct windows independently for the second.
