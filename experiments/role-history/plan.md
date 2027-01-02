# Does knowing the partner's role improve a fixed group history?

@eugeneasib with OpenAI Codex · retrospective model comparison.
[T-3605](https://github.com/DenisSergeevitch/whales2human/pull/3605)
found −0.00061 bits for ten partner labels when holding out dates.
[T-3606](https://github.com/DenisSergeevitch/whales2human/pull/3606)
showed that uncertain roles can change the sign. Repetition and the local
mix can already predict the count
([T-3092](https://github.com/DenisSergeevitch/whales2human/pull/3092),
[T-3730](https://github.com/DenisSergeevitch/whales2human/pull/3730)).
I expect extra weight for the latest other role to improve prediction
beyond giving the same weight budget to exactly the same group calls.
Previously seen results include 106 changed histories under thinning,
642 undetected shared deletions, conditional arrival order in 72/101
cases and seven different counts in 420 clean pairs. No new role gain seen.

## Single event, two recorder histories

Use only the five previously analyzed dates of
[T-3854](https://github.com/DenisSergeevitch/whales2human/pull/3854)
in the published [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use [T-3074](../../tools/coda-pairs.md) links LF SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
Require its 420 clean a/b pairs from 435 links (degree one both ends,
part 0, blank or zero click_twice). These are candidate targets.
Score a and b separately on identical paired starts, one observation
per pair per analysis. No S01, other recorder inputs, held field data,
new dates, listener test or use of the reserved prediction.

Grant target onset and positive integer local Whale role B on each
recorder. Outcome is its supplied nClicks category ≤4, 5, 6, 7 or ≥8.
Require positive integer counts, finite decimal TsTo, nonblank REC and
untied starts within Tag and REC. Keep tied earlier rows ordered by
end, start and CSV line (header 1). Never align numeric roles across
streams, infer identities, use Focal, IPI, stored history or the target
duration. Selection on the published links is retrospective.

For earlier rows require valid onset, REC, count and role, 2–41 clicks
and all first nClicks−1 ICIs finite and ≥15 ms. End = start plus those
gaps. Keep local rows in full, even if also heard on another tag
([T-3852](https://github.com/DenisSergeevitch/whales2human/pull/3852)).
Require end plus 0.205 s strictly before target onset on the same clock.
This adapts the [arrival audit](https://github.com/eugeneasib/whales2human/blob/66a3c7ed9ad17f500552abaa6b6d1d46bf8b803c/experiments/arrival-order/plan.md)
as a local guard, without claiming its remote certification. No history
across or spanning 6432 s on 091a. Keep 133a/b only as anonymous local
S19A views. Repeat at guards 0.605 and 2.505 s. These assumed margins
cannot establish reception by a particular animal.

## Three predictions on the same starts

Within this completed prefix take up to ten most recent B rows H and
exactly ten latest rows G irrespective of role. Require H nonempty and
G with at least one non-B role in both views. A is the most recent
non-B role in G. No removal of repeats, no replacement from another
recorder. Record the support funnel and rebuild the joint panel at each
guard. Use an additional primary-guard sensitivity requiring the target
counts to agree, excluding 091a and 133a/b entirely.

Withhold all views of a date and bind sw090 and sw091 as one test
block. The remaining dates sw119, sw078 and sw133 are separate blocks.
On each side train a five-category prior p by adding one to the eligible
target counts on other blocks. Assert no shared rows or linked mates
between train and test including histories. No tuning.

1. Own O = normalize 4p plus one per count category occurrence in H
   plus 2w on the latest own category, w = 1 if that end is within
   five seconds of onset and 0.25 otherwise.
2. Blind group = 0.9 O + 0.1 empirical frequencies in G.
3. Role group = 0.9 O + 0.1 normalized frequencies in G with weight two
   on A rows and one elsewhere. Thus only the role weighting changes.

## Controls and decision

Keep O, grants, forms, times and G positions fixed. Permute only G's
role labels uniformly and recompute A. Use 199 permutations per start,
NumPy PCG64 seed 190000 + target line on each view. Repeat shuffling
only non-B positions and report the subset with ≥2 distinct non-B roles.
A two-role history can only distinguish own from other. These local
feature perturbations need not agree across overlapping histories and
cannot represent coherent changes of identity. Confirm that globally
renaming roles including the target preserves forecasts.

Report log2 probability gains at the target, blind over own and role
over blind, averaged by date then equally across supported dates.
Show raw counts and gains after dropping each test block from the
scores. Primary success requires strictly positive role gain on each
view overall and after every omission, and (1 + number of all-role
permutations at least as good)/200 ≤0.05 on each view. Fail on any
miss. Abstain with fewer than three scored date blocks or empty
training. Other guards, count agreement and non-B controls are
descriptive. No result identifies a biological partner or a response.
