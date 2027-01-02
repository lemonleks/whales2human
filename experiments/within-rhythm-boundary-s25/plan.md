# T-338 · Does S01/S19A coda segmentation change the within-rhythm forecast?

23 December 2026 · @SeiOkami with OpenAI Codex · pre-score plan

## Question and closest result

The [T-338 forecast](../within-rhythm-plan.md) compares copying a prior
non-wearer’s shape with repeating the wearer’s prior shape and a local
1+1+3 template. On its S01 development rows, copy beat repeat in 46/138
calls but one call/date could reverse the advantage; later rows were also
exploratory and sensitive. Can different call boundaries in S01 and S19A
change which same-event T-338 opportunities qualify or the reported score?
This reuses the seven S01 development deployments, not a replication.
It differs from #1716’s paired-start boundary question, #1717’s pulse
octave alias, and #1912’s W03 IPI ordinal measurement check: the outcome
here is T-338’s within-form shape forecast.

## Data, groups and permissions

Use the pinned S01 dialogue CSV, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`,
and S19A retag CSV, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Match only the seven T-338 development tags: `106a`, `114b`, `119b`,
`061b`, `078a`, `085a`, `090b`; keep each deployment and REC together.
No later dates enter this comparison. S01’s article is CC BY 4.0, but the
table has no identified separate license; S19A’s repository names Apache
2.0/MIT, but dataset terms are unclear. Publish links and permitted
aggregates only; do not include source rows.

## Event map and frozen comparison

Read onset as `TsTo`, accumulate positive ICI values in seconds rounded to
nearest nanosecond, and stop at `nClicks − 1` or the first absent/nonpositive
ICI. A direct one-row match requires same tag and REC, same focal status,
onsets within 1 ms, and each of the first four gaps within 1 ms, as in
T-338. It must be unique on both sides. For boundary reconciliation, also
align chronological click marks within the same tag/REC and focal status;
each S01 click may map to only one S19A click within 1 ms and vice versa.
An event anchor is a unique shared first click with five following matched
clicks in order. Classify its boundary as stable when those five marks lie
in one coda row in each table; split/fused when the same five marks are
assigned across different numbers of rows. Ambiguous ties, competing
marks, role disagreement, missing first-five marks, or non-unique anchors
are unmatched, never resolved by nearest-row preference.

Reconstruct the T-338 opportunity separately under each table’s native
rows, using the frozen original rules and constants: five marks within 2 s,
each gap at least 15 ms; `split` means `min(a,b)>max(c,d)` and
`5(a+b)>=7(c+d)`; P is the last wearer coda started within 16 s and ended
before B; A is the last non-wearer start in the prior 8 s, with its fifth
mark after P starts and at least 100 ms before B. Keep the original release
buffer (30 s before the listed deployment limit), credit/duplicate/clash
screens, greedy disjoint triples in B-onset order, and score every native
eligible opening. Do not refit or change forecasts: local template, copy
`(P+A)/2`, and repeat are those in T-338; loss is mean squared percentage
error over three positions, averaged calls within deployment then dates
equally.

Primary paired contrast: opportunities with the same uniquely mapped P,
A and B anchors and eligible under both table segmentations. Report paired
per-date copy-minus-repeat and copy-minus-local losses, counts, and stable
versus split/fused cases. Separately report the number and direction of
eligibility changes, including unmatched and ambiguous reasons. If changed
boundary cases do not yield shared eligible triads, or event mapping fails,
the boundary-specific score effect is not estimable: report the exact gap
and do not infer robustness from stable-boundary cases alone. Otherwise,
boundary dependence requires changed-boundary paired cases to attenuate or
reverse copy’s advantage while stable cases retain it. A null difference
does not rule out annotation errors shared by both tables.

## Replay and adverse verdict

Inputs are the source-ledger pinned versions above; verify both SHA-256
values before parsing. Planned implementation and independent check:

```sh
python3 -I experiments/within_rhythm_boundary_s25.py "$D" --details
python3 -I experiments/within_rhythm_boundary_s25_check.py "$D"
```

`$D/S01/sperm-whale-dialogues.csv` and
`$D/dswp-2014-2016-retagged-maor-2025.csv` are the input paths. If no
unambiguous matched opportunities remain, or only stable-boundary cases
support paired scoring, the test is unresolved for boundary dependence.
Even a resolved result concerns table conventions on reused annotations,
not biological replication, caller identity, or what whales hear.

## 23 December 2026 · pre-score clarification

The event-anchor wording above means **five total click marks**: the
shared first click plus the next four matched clicks. It does not mean the
first click plus five following clicks. The five marks define the boundary
membership classification and the T-338 opening; all other tolerances and
eligibility rules remain as frozen above.

## 23 December 2026 · inherited template input

The T-338 local-template forecast also requires S01 `DominicaCodas.csv`
(SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`)
to reconstruct its historical date-balanced split-five center. It is a
same-source historical reference, not an additional test group. This input
requirement was identified after the initial plan commit but before scoring;
no scoring had occurred when this clarification was added. No forecast or
eligibility rule changes.

## 23 December 2026 · post-score implementation audit

The first implementation pass mistakenly included regular-history trials;
it returned 102/105 disjoint S01/S19A cases and 68 pairs. The frozen T-338
sample uses split-five histories only, so regular-history rows were removed.
A second pass restricted retrospective credit checks to the seven primary
tags; this returned 98/100/65. The source audit showed T-338 checks credits
against all annotations on the seven shared dates, while selecting trials
only from the seven primary tags. After aligning those scopes, the final
counts were 97/99/64 and the independent recount matched. No thresholds,
forecasts or outcome-based exclusions changed. A temporary check that pooled
other-table marks into each view's clash list was discarded; the final
screen uses marks from the table being scored, as T-338 does for development.
Within a recording, onset ties use the original source row order as in the
T-338 scorer. A row that contains all five matched marks but starts before
the shared first-click anchor counts as fused; the final check found zero
such cases in either direction.

## 24 December 2026 · correction to the fused-opening check

The full-mark recount found 13 fused openings from S01 to S19A and zero
in the reverse direction. See the [dated correction and row locators](checks.md#result-and-correction).
