# T-338 · S01/S19A segmentation check

23 December 2026, corrected 24 December 2026 · [#1960](https://github.com/DenisSergeevitch/whales2human/pull/1960) · @SeiOkami with OpenAI Codex

The [frozen plan](plan.md) tests whether coda-row boundaries change the
T-338 within-rhythm shape forecast on shared Dominica annotations. This is
an exploratory reanalysis of the seven T-338 development date groups. It
does not add biological observations.

## Inputs and replay

Inputs were checked against [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues (`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`),
S01 historical codas (`53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`),
and [S19A](../../SOURCES.md#s19a-retagged-deployment)
(`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
Only `106a`, `114b`, `119b`, `061b`, `078a`, `085a`, and `090b` supply
forecast cases. Same-date annotations on other tags enter only the frozen
credit checks. The historical center uses S01 exact-five split codas on 71
dates: `31.961858, 63.245397, 82.674628` percent.

Run from the repository root with the source files outside the checkout:
Python 3.11+ standard library only.

```sh
python3 -I experiments/within_rhythm_boundary_s25.py "$D" --details
python3 -I experiments/within_rhythm_boundary_s25_check.py "$D"
```

`$D/S01/sperm-whale-dialogues.csv`, `$D/S01/DominicaCodas.csv`, and
`$D/dswp-2014-2016-retagged-maor-2025.csv` are required. The first script
uses nanosecond-rounded decimal gaps; the independent checker parses the
decimal strings separately and rounds with decimal half-even. Both fail on
any source hash mismatch. Row locators count the CSV header as row 1.

## Result and correction

The original 23 December implementation selected 97 S01 and 99 S19A disjoint
triads. The 64 exact-REC pairs gave identical Repeat, Local and Copy losses
of **9.543187, 12.674921 and 8.794503**. Two issues raised in
[review](https://github.com/DenisSergeevitch/whales2human/pull/1960#pullrequestreview-6488402458)
qualify that result. The correction is dated 24 December 2026.

**The five-click cap hid 13 fused openings.** Both readers stopped at click
five of each S19A row, although the opening of an S01 row can align to a
later click in an earlier-starting S19A row. The corrected event map still
compares the first five source clicks and now searches every positive click
mark in the target row, retaining the planned 1 ms tolerance and exact
REC. Of 1,394 mapped S01 openings, 1,381 begin at the matched S19A onset
and 13 are inside earlier-starting S19A rows. All 1,382 mapped openings in
the reverse direction begin at the matched S01 onset. No uniquely mapped
first-five window spans multiple target rows in either direction.

| Tag | S01 opening row → S19A owner row |
| --- | --- |
| 061b | 177 → 175, 178 → 176, 297 → 293, 401 → 396, 402 → 396 |
| 078a | 1355 → 1340, 1363 → 1347 |
| 085a | 1678 → 1650, 1782 → 1753, 1783 → 1753, 1915 → 1882, 1916 → 1883 |
| 090b | 2487 → 2452 |

S01 openings 401 and 402 start at clicks 18 and 36 of S19A row 396. None
of the 13 S01 openings or their S19A owner rows appears in a scored triad.
The S01 credit screen requires a unique same-role S19A row on the same tag
with matching onset and first four intervals, each within 1 ms. All 13
fused openings fail this screen. The screen excludes these changed-boundary
cases by design, so stable paired losses cannot estimate the effect of
changing a boundary.

### S01 triads excluded by the credit screen

The S01 split-history credit screen removed these nine P/A/B triads before
the clash and copy-risk checks. Eight failed to match an S19A prefix. Each
has a nearby same-tag, same-role S19A row with a gap below 0.01 ms among its
first four intervals. For example, S01 row 1723 fails the prefix comparison
with S19A row 1695. The remaining triad fails the two-tag duplicate check.
None of the nine triads contains a fused opening.

| S01 P/A/B rows | S01 rows failing credit | Reason |
| --- | --- | --- |
| 182/183/184 | 184 | No matching prefix at S19A row 182. That row has two sub-0.01 ms gaps. |
| 785/786/787 | 786 | No matching prefix at S19A row 779. |
| 1389/1396/1397 | 1396 | No matching prefix at S19A row 1379. |
| 1721/1722/1723 | 1723 | No matching prefix at S19A row 1695. |
| 1726/1725/1727 | 1727 | No matching prefix at S19A row 1699. |
| 1727/1728/1729 | 1727 | No matching prefix at S19A row 1699. |
| 2384/2383/2385 | 2384, 2385 | Two-tag duplicates of S01 rows 2098 and 2099, respectively. |
| 3319/3320/3321 | 3321 | No matching prefix at S19A row 3415. |
| 3321/3322/3323 | 3321 | No matching prefix at S19A row 3415. |

The [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/1960#pullrequestreview-6488978649)
asked for these exclusions to be listed separately.

**Recording labels hid 32 same-event pairs on 2 March 2015.** The S01 clip
labels `sw061b003` and `sw061b004` correspond to `sw061b00` in S19A for 28
and four recovered triads, respectively. The review comparison pairs rows
by tag, role, onset and first four intervals, with a unique match in both
directions and a 1 ms limit on each timing difference. All three calls in
an eligible triad must match in order. Native selection still uses each
view's own recording groups. Re-pairing the original 97/99 selected triads
recovers **96 of 97** S01 trials. Repeat beats Copy by **0.119550** on that
sample. The lone unpaired S01 trial has P/A/B rows 2341/2342/2343 and a
corresponding S19A row triple 2307/2308/2309 absent from the historical
non-overlap selection.

Retaining all S19A marks also changes native eligibility. In
`sw090b001_3269`, click two of row 2304 is within 2 ms of click seven of
row 2305. The existing clash screen now rejects the P/A/B triad
2304/2306/2307. Greedy non-overlap then keeps 2307/2308/2309 and drops
2309/2310/2311 because it shares row 2309. These are the two removed
triads and the one added triad. The S19A native count becomes 98. The S01
count remains 97. Onset-and-interval pairing of the full-mark cohorts
recovers 97 paired triads. Copy's loss is 0.017109 below Repeat's on this
sample. Restoring the 31 March pair changes that date’s mean enough to reverse
the sign.

| Cohort | Cases / dates | Repeat | Local | Copy |
| --- | ---: | ---: | ---: | ---: |
| Original exact-REC pairs, prefix-limited S19A | 64 / 6 | 9.543187 | 12.674921 | 8.794503 |
| Same original cohorts, paired by onset and intervals | 96 / 6 | 5.620372 | 8.534311 | 5.739922 |
| Full marks, exact-REC pairs | 65 / 6 | 9.607662 | 12.974150 | 8.722319 |
| Full marks, paired by onset and intervals | 97 / 6 | 5.684847 | 8.833541 | 5.667738 |
| Full marks, native S01 | 97 / 6 | 5.684847 | 8.833541 | 5.667738 |
| Full marks, native S19A | 98 / 6 | 5.621127 | 8.773833 | 5.623286 |

Loss is averaged across three normalized positions, then across triads
within each date and equally across dates. Each paired summary agrees
between S01 and S19A. The wider pairing and full-mark results concern the
same reused data. The contribution of split or fused annotation boundaries
to T-338's wider 138-case result remains unresolved.

## Independent recount and audit trail

The independent Decimal reader reproduced the 71-date center, 13 fused S01
windows and zero fused windows represented by scored rows on either side.
It recovered 97/98 full-mark native trials, 65 full-mark exact-REC pairs,
96 cross-REC-capable pairs among the historical cohorts and 97 among the
full-mark cohorts. The paired losses agree to six decimals. The dated
correction supersedes the zero-fuse statement in the original
[implementation audit](plan.md#23-december-2026--post-score-implementation-audit).

Two preliminary implementation mistakes were corrected before the final
recount: the first pass included regular-history trials; another pass
limited retrospective credit screens to the seven primary tags. The
[plan's dated audit note](plan.md#23-december-2026--post-score-implementation-audit)
records those intermediate counts. The final implementation applies
split-only histories, checks credit using all annotations from the seven
dates, and selects opportunities only from the seven planned primary tags.

The S01 table is link-only because the dataset has no identified separate
license from the CC BY 4.0 article. S19A repository terms name Apache 2.0
and MIT, but dataset terms are unclear. This report contains only derived
aggregate results. No identity, hearing, causal, or translation claim is
made.
