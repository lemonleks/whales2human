# T-2276 · Does the latest switch bring forward the next listed wearer coda?

**Inconclusive.** Two A–B–A and five B–A–A sequences reached the decision on three previously studied dates. The two forms shared one tag and excerpt, but no specific A/B role pair there. There were no eligible matches, against a requirement of 15 matched pairs with a focal successor on both sides across at least four dates. Six of seven eligible landmarks had a non-focal successor within five seconds. The remaining successor was outside the horizon.

2026-12-23 · @SeiOkami with OpenAI Codex · [PR #2276](https://github.com/DenisSergeevitch/whales2human/pull/2276) · [Frozen plan](../../experiments/final-nonfocal-switch/plan.md) · [Plan commit](https://github.com/SeiOkami/whales2human/commit/e6abcfdec0fe45e8d98dbf04bca6e372a9c091ee)

## Where the comparison stopped

The final role A and the multiplicities of A and B are identical in both sequences. Only A–B–A switches at the last coda. We asked whether, at 100 ms after the final click, a switch forecasts a faster listed wearer start after matching on local cue timing, the earlier marks from A and B and the wearer's own clock. A fast start would have occurred within a further 1.5 s, and the primary timing comparison required both successors to be focal and within 5 s. Matching used only information available at the landmark, with a retrospective cross-view credit check.

Of 3,041 rows on the 14 canonical views, 23 were invalid including ten tied rows, and 56 had possibly disputed focal credit. These categories can overlap. There were no blank excerpts or unorderable excerpts on the canonical views. There were 157 rows on excluded sw133b.

| First reason for exclusion or eligibility | A–B–A | B–A–A |
| --- | ---: | ---: |
| Consecutive patterns in onset order | 325 | 121 |
| Invalid cue marks | 9 | 2 |
| Clearance, gap or prefix span | 232 | 80 |
| Earlier coda still marked ongoing | 25 | 9 |
| Immediate mark at or before decision | 15 | 4 |
| Required focal history unavailable | 42 | 21 |
| Eligible | 2 | 5 |

The [review recount](https://github.com/DenisSergeevitch/whales2human/pull/2276#pullrequestreview-6489264438) split the combined gap and span row. Overlap between cue marks or a gap under 100 ms excluded 212 of 325 A–B–A patterns and 53 of 121 B–A–A patterns. The remaining 20 and 27 exclusions in that row came from a gap over 5 s or a prefix span over 15 s. The short-gap screen alone removed more opportunities than the later wearer-history gate, which excluded 42 and 21, respectively.

The five opportunities on 2015-03-02 gave both forms, two A–B–A and three B–A–A. 2015-03-19 and 2014-04-16 each gave one B–A–A. Deleting 2015-03-02 would leave two opportunities of the repeat form and no switch. No pair passed the exact role requirement before numerical calipers or the disjointness screen. The tighter elapsed-clock comparison also had zero pairs. There is no timing contrast, interval, date swap statistic or bound on a matched contrast when there are no matched opportunities.

All eligible cases are listed below. The row locators count the header as line 1. The last column refers to the immediate next marked start in the same excerpt.

| Date | Form | Cue lines | Next line and category |
| --- | --- | --- | --- |
| 2014-04-16 | B–A–A | 3254–3256 | 3257, non-focal |
| 2015-03-02 | B–A–A | 550–552 | 553, non-focal |
| 2015-03-02 | B–A–A | 620–622 | 623, non-focal |
| 2015-03-02 | A–B–A | 911–913 | 914, non-focal |
| 2015-03-02 | B–A–A | 916–918 | 919, non-focal |
| 2015-03-02 | A–B–A | 1015–1017 | 1018, beyond five seconds |
| 2015-03-19 | B–A–A | 1427–1429 | 1430, non-focal |

## Coverage and replay

We reused the hash-verified [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) of Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. There are no new encounters. The position of a marked switch can be affected by missed or inconsistently assigned calls, especially where annotation near the surface is incomplete. Timing on the wearer's recorder leaves direct arrival, hearing and shared activity unresolved. The next test needs continuous recordings with independently localized callers, a measured recipient, and both local orders from the same two other callers on multiple independent dates.

From the repository root, use Python 3.11 or newer and the pinned source from the plan. Verified on Python 3.11.9, which runs the standard-library implementation. Replace `<retag.csv>` with the source file path.

```sh
python -I experiments/final-nonfocal-switch/run.py <retag.csv>
python -I experiments/final-nonfocal-switch/check.py <retag.csv>
```

OpenAI Codex wrote the plan, scorer and separate rational-arithmetic recount. The independent recount agrees on all selection counts, seven eligible locators and successor categories, and zero pairs in both passes. The scorer reproduced the same seven cues after removing all marks after each decision with the credit screen held fixed. The rules did not change after scoring. A post-score support summary counts mixed tag, excerpt and role strata to identify where matching stopped. No source rows are redistributed.
