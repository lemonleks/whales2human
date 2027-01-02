# Can correlated click-count errors make neighboring codas predictable?

@eugeneasib with OpenAI Codex · exploratory measurement control.
[T-3592](https://github.com/DenisSergeevitch/whales2human/pull/3592)
warns against collapsing repeats after shuffling. Local mixtures matter
in [T-3807](https://github.com/DenisSergeevitch/whales2human/pull/3807).
[T-3852](https://github.com/DenisSergeevitch/whales2human/pull/3852)
found 106 changed histories and [T-3854](https://github.com/DenisSergeevitch/whales2human/pull/3854)
missed all 642 shared deletions. Here the rows stay fixed. Following the
consistency concern of [T-3779](https://github.com/DenisSergeevitch/whales2human/pull/3779),
change a count once for every transition using that event. Earlier
results, headers, faults and link inventories known. No new contrasts
scored. I expect the observed pattern of disagreements to generate more
predictability than individually relocating the same discrepancies.
Local repertoire alone or genuine serial dependence could also do so.

## Fix the units

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
and [T-3074 links](../../tools/coda-pairs.csv) LF SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
Use T-3854's five spent a/b dates, sw119, sw078, sw090, sw091, sw133.
Require 435 S19A a/b links and 420 clean ones (degree one at both ends
in that graph, part 0 and blank or zero click_twice). One clean pair
is one unit. Validate tag, line (header 1) and positive integer click
counts against the link fields. Show count disagreement also on all
links, with repeats and part links explicitly included only there.

Within Tag and REC order **all** rows by decimal TsTo then line. Count
disagreements among clean units by date and separately on each recorder
by mean gap (Duration/(nClicks−1) below 100 ms vs ≥100 ms), overlap
(positive intersection with another listed interval in that stream),
and position (first, interior, last or singleton in REC). Show unknowns.
No cross-tag clock subtraction. Ignore roles, histories, Focal and type.
Require untied starts for both views of any transition endpoint and
strict adjacency in the same order within a single REC on each tag.
Keep repeats, split at every broken link. Construct maximal chains
with at least two positions. No fictitious edges over unknowns.

## Retrospective score

Form = click count binned ≤4, 5, 6, 7, ≥8. Fit on other dates with
31 March and 1 April 2015 excluded jointly. Using all training edges,
predict the second form from its marginal frequencies or frequencies
conditional on the previous form, adding 0.5 to each of five cells in
either case. Gain = marginal minus conditional natural log loss, average
within date then equally over supported dates. Score views a (primary)
and b separately. Report each date and means dropping each test block.
One sequence per simulation, all transition counts refit each time.

## Paired simulations

Use 1,000 trials per scenario. Sort chains by date, a REC, first a
start and line. For zero-based trial i, NumPy PCG64 seed 189000+i.
Within each chain independently draw counts with replacement from the
empirical b counts of **all** clean links in its b REC. This grants
the local repertoire retrospectively. Also generate a dependent control
from those same draws, copying the preceding resulting count with
probability 0.25 at every noninitial slot. Show both without errors.

For each truth apply the observed signed a minus b differences at the
fixed chain positions. This treats b as an illustrative reference.
It does not identify which recorder erred. At invisible shared fractions
0 (primary), .02, .05, .10 and .20, also alter that fraction of otherwise
agreeing chain slots per date, rounding half up. Split consecutive
agreeing stretches into chunks of three from the left with any remainder
as its own chunk. Shuffle chunks uniformly within date, take up to budget
from each in order, truncate the final chunk and assign one fair ±1
shift per selected chunk, common to both hypothetical recordings.
For the isolated-error comparison randomly permute the combined signed
shifts including zeros across that date's slots. Keep the exact same
number and sizes of edits. If a shift would give fewer than one click,
reverse its sign. Use identical edits for both truths. Assert unchanged
disagreement counts in the common-shift construction and equal raw edit
counts in the two placements. Report adjacent edited pairs, observed
discrepancy magnitudes, placement gains, paired differences, 5th,
50th and 95th percentiles (linear), and fractions reaching observed a.

## Decision

Require positive observed a gain, at least 5% of independent simulations
with the visible pattern reaching it, and strictly positive median
paired advantage over relocated errors at zero shared fraction. Else
fail, or abstain with fewer than three scored blocks, no visible errors
in chains or a clean dependent median no larger than the independent
median. Show invisible errors as sensitivity only. These conditional
examples cannot estimate shared error rates, classify genuine exchanges
or establish communication or its absence.
