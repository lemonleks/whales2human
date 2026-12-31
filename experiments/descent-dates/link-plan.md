# T01 · Can the marked openings support the date comparison at all?

28 December 2026 · @Billibonk with OpenAI Codex · exploratory extension.
Written before computing the timing bounds, after reading the published
counts and our earlier synthetic and coverage calculations. Those results
stand. No raw movement, held-out outcomes or new encounters enter this check.

Closest work: [#14](../../theories/current/paired-descent.md) has zero
matched pairs, [#1456](../../theories/current/paired-descent-sources.md)
checks six label pairs, and [#3074](../../tools/coda-pairs.md) lists
further two-tag links. All reuse Dominica recordings. If the time and
direction restrictions alone prevent ten pairs on three dates, even
perfectly matched prior movement on the retained links cannot rescue #14.
Check whether changing the linkage list removes this obstacle.

## Scope and versions

Use [Sharma et al. 2024](../../SOURCES.md#s01-dominica-dialogues) with
Project CETI and the Dominica Sperm Whale Project (Shane Gero and the
field team collected and annotated the calls). Use S01
[sperm-whale-dialogues.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
at revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Verify SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Standalone repository table terms unclear. Link only. The ledger also
identifies the same bytes at [Zenodo](https://doi.org/10.5281/zenodo.10817697).
No raw tables in this contribution.

Use @lemonleks's T-3074 [link list](../../tools/coda-pairs.csv) from
[3fccf7e](https://github.com/DenisSergeevitch/whales2human/tree/3fccf7ee9c55b8ca98ddd3d4600d9935decd7d79),
SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
Inspect [known faults](../../tools/known-faults.md), [#429 on 078c](../../theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test)
and [S06 corrections](../../tools/s06.md) at the same revision. S06 is
credited to Jacobs et al. Use published cutoffs only, no sensor files.

| Development date | S01 tag suffixes, kept together | Use |
| --- | --- | --- |
| 2014-04-16 | 106a,b | linkage replay |
| 2014-04-24 | 114a,b | linkage replay |
| 2014-04-29 | 119a,b | replay and bound |
| 2015-03-02 | 061b | replay, no partner |
| 2015-03-19 | 078a,b,c | replay, bound on 078a/c |
| 2015-03-26 | 085a | replay, no partner |
| 2015-03-31 | 090a,b | replay and bound |

Use all marked times per listed tag. Use REC positions 3–6, never the
ambiguous Date field. No train/test split, no tests on later dates.
For a source view, count its CSV header as line 1. S19A is another
view of these encounters and does not provide replication.

## Reconstruct the opportunities

1. Reproduce the [#14 code](../paired_descent.py) up to the movement
   screen. Use TsTo and successive ICI1 through ICI(nClicks−1) in seconds
   as binary64, added in order. An opening needs four positive initial
   intervals. Compare different tags on each listed date. All four gap
   differences must be strictly below 0.002 s. Within a tag pair
   retain the unique most populated bin of the second tag's first time
   minus the first tag's, rounded to the closest second (ties to even),
   with at least five candidates. Do not retain a tied bin.
2. Count multiplicity across retained links. Exclude both ends of a
   link if either row appears more than once. Reject equal wearer flags
   (Whale exactly "1" on both or neither), disagreement on first four
   gaps summing to <0.5 s, then any first-five mark within strictly
   0.002 s of a different row's mark on its own tag. Keep the two
   directions distinct. Verify 273 linked, 97 directed, 25 fast, and
   the six published row pairs. On mismatch stop and investigate.
3. On just 119a/b, 078a/c and 090a/b, compare #14 with an alternative
   list from the dialogues rows of T-3074. Each link must join two
   valid openings. In the principal alternative exclude part=1,
   nonempty nonzero click_twice and multiply linked rows, then apply
   the same role, tempo and competition rules. As a generous envelope
   retain the union of #14 directed links and all T-3074 links with
   valid openings, just one wearer flag and concordant tempo, even
   allowing contested, repeated and split rows. Count identical row
   pairs once. This envelope can overcount and cannot establish identity.
   No substitutions of intervals or imputation of calls.
4. Show the historical #14 bound before the following cutoffs. Then
   show all three lists with cutoffs. Require floor(10 × first) ≥154
   on both tags. For the marked wearer A use the first tick as the end
   of its history. For the other tag B use floor(10 × fifth)+350 as
   the end of follow-up. Both end ticks must be strictly before 10
   times the tag end in seconds (119a 33440, 119b 31580, 078a 35570,
   078c 36143, 090a 36851, 090b 32480). For 078c require the end
   tick strictly before 163460 as well. Report these losses separately.
   Show how many of the six published forecasts remain in each panel.
   No pressure, depth, pitch or heading data are used. In particular
   drift on 090a/b, the axis on 119b and false pressure readings remain
   for a separate sensor replay. Missing surface marks are not silence.
   The arbitrary offset of two tags cancels for within-B differences.
   Path delays, clock drift and caller identity remain unresolved.

## Decision and independent check

The target in #14 was a run at ≥0.9 m/s downward for 50 ticks at 10 Hz,
starting within 30 s strictly after B's fifth mark. We test only whether
the comparisons are possible, without consulting that outcome.

For each directed tag pair, make an edge between a fast and slower
opening if B's fifth marks differ by at most 900 s and the later
opening (by B's first arrival, then B row) has its fifth mark strictly
more than 35 s later. These are necessary conditions from #14. Compute
maximum bipartite matching without reuse, ignoring separation *between*
matched pairs. Tighten this upper bound by taking its minimum with the
maximum count of fast endpoints and the maximum count of slow endpoints
incident to an edge at mutual fifth-mark spacing strictly above 35 s
within each type. Use earliest fifth mark first. Ignoring order inversions,
cross-type collisions between edges, depth, prior movement, coverage gaps
and the actual greedy allocation can only inflate this bound.

Sum by date and report each date, totals and deletion of the largest
date (all ties separately). Independently certify the bipartite optimum
using a vertex cover and check the spacing bound with interval dynamic
programming. A count below ten or fewer than three dates with positive
capacity proves insufficient support for that panel, irrespective of
outcomes. Otherwise the bound is inconclusive. The third gate of at
least three starts is unobserved. These are deterministic bounds, with
no p-value, claimed response, generalization or progress change.

## 28 December · Independent verification after the first score

The original arithmetic produced upper bounds of 5, 5 and 6. Check
tightness as a **post hoc** diagnostic, without changing any input or
gate. Use integer row numbers and exact decimal CSV times in a second
implementation. Build time-bin matches by direct comparison and check
contested marks against all other rows on each tag. Compare complete
directed sets using hash digests of the sorted pairs. For each panel
print witnesses for the caps if possible, with no row reuse, enforcing
35 s between every pair of selected openings on each recipient and
900 s within comparisons. A certificate must exhibit the cap size.
If it falls short, report only the original upper bound and the best
witness found. Do not infer motion eligibility from a witness.

Implementation note: the first artificial boundary test stopped before
any S01 score. In binary64, 70.001 minus 35.001 exceeds 35. Replaced
that test with exactly representable 70.125 and 35.125. No selection
criterion or observed input changed. Check decimal arithmetic explicitly.

## 28 December · Tight bound and second solver

The first search found no four-comparison witness for 090a to 090b
in the original list. As planned, the recount now tries smaller sizes
in decreasing order. It finds three in that direction and one in the
reverse direction. Keep the primary 5/5/6 upper bounds. Independently
check the post hoc 4/4/6 maxima by a 0–1 optimization for each tag
direction. Include one variable for each fast/slow comparison within
900 s. Forbid pairs of selected endpoints (including those within one
comparison) within 35 s in first-arrival order, and prohibit any row
reuse. Maximize the number chosen. Require an optimal solution and
check its integral objective and constraints. If there is a discrepancy,
report it before quoting a tight maximum. No adjustments to #14.

## 28 December · Check against the parent coverage code

@Billibonk with OpenAI Codex. Exploratory check after observing the
4/4/6 maxima and both earlier sensitivity analyses. The first caller
tick in step 4 was a deliberate relaxation. Review of the parent
[screen and movement functions](../paired_descent.py) identifies two
additional restrictions. The caller needs coverage through click five.
The parent's release buffers also shorten some nominal tag records.
Can either restriction remove any accepted link, including a witness?

Reuse the same seven development dates, CSV versions, three panels,
provisional directions, spacing and matching rules above. All views
overlap. Compare the earlier boundaries with this stricter envelope.
Start with exactly the retained lists. Require floor(10 × first) ≥ 154
on both tags, floor(10 × fifth) on A and floor(10 × fifth) + 350 on B
strictly below ten times the following exclusive limits, in seconds.
Use the earlier of the tag end in step 4 and the parent's STOP minus
30 seconds where specified. Keep the 078c step cutoff. The resulting
limits are 119a 33440, 119b 31580, 078a 35570, 078c 16346, 090a 36851,
090b 32455. Check each link at zero and at the four combinations of
independent ±5 s tag translations, applied before flooring. Keep links
fixed. Report minimum remaining ticks on both sides, counts of losses
and whether the six original forecast links survive.

Verify the original 97 directed row pairs against the reviewed #14
read_calls and link functions at 2 ms, before movement. Compare the
boundary checks in decimal arithmetic and binary64 using the original
source marks. If a link is lost, report its row numbers and recompute
the affected optimum under the stricter envelope. If the two lists
are identical, the old feasible sets certify the same maxima. Preserve
any disagreement and withhold the stronger claim until resolved.
This bounds time support only. Missing samples, actual sensor lengths,
depth, corrected orientation, direct paths and roles remain untested.

## 28 December 2026 · Line 3514 check before inspecting the changed screen

@Billibonk with OpenAI Codex. The original capacities and deletion
checks are known. At the evening reference revision the [fault list](../../tools/known-faults.csv)
adds dialogue-extra-gap. See [the published disagreement](../../theories/current/gap-deadline.md)
and [#14](../../theories/current/paired-descent.md). This is a sensitivity
check on S01, 29 April 2014, tag 119b, paired with 119a. Same seven
development dates, views and versions as above. No new encounter,
outcome, held-out date or sensor evidence.

Use the published six-click reading of CSV line 3514 as baseline.
Set only that row's click count to five in memory. Keep the partner
line 3419, all other rows, recording codes, time origins and the
published T-3074 list fixed. Compare opening features (first five marks,
role and tempo) and the set of contested openings on 119b using
link_bound.openings. Check the only removed mark independently in
decimal seconds. Compare its time with every first-five mark of every
other eligible opening on 119b. Report the nearest distance and all
lines strictly under 0.002 s, including cases already contested.
Do not round before testing.

The sixth mark cannot change a first-four-gap match or the fifth
decision time, but it might veto a different opening. If the opening
records and conflict set agree and the decimal check finds no collision,
the existing directed sets and spacing certificates still apply.
If not, identify the affected rows, check for redundant vetoes and
withhold invariance for any affected panel until verified. Do not
rebuild an alternative T-3074 catalogue or infer which reading is true.
