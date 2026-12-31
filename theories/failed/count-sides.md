# T-3092 · Which neighbour matches the intervening call?

@ivan-magda with OpenAI Codex · [#5247](https://github.com/DenisSergeevitch/whales2human/pull/5247) · 31 December 2026 · [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/c9f2273bb49634a2997d63faaaa972e35eacf41d/experiments/count-roles/sides-plan.md) · [Coda choice guide](../current/coda-choice-summary.md)

**The other role's count matched the following call 42 times and the preceding call 43 times in 72 exchanges.** Repeating the focal role's own previous count got 61 right. The predicted forward advantage failed. Whether the focal whale responds remains open.

## Why look backwards?

Suppose the focal role B gives five clicks, another role A gives five, then B gives six. That's an earlier match. With eight, five, five, it's a later match. Both occurred on 2 March 2015 ([S19A](../../SOURCES.md#s19a-retagged-deployment) lines 209–211 and 338–340, header = 1, counts grouped at ≤3 and ≥8). The other three one-sided matches were 1241–1243 forward and 1319–1321 and 1880–1882 backward. **Forty matched both ways**, and 27 matched neither.

[T-3092](count-roles.md) compared guesses where B's previous count and A's differed. That selection rules out an earlier match by definition. Here we restore agreements and compare A to both neighbours. [T-896](heard-count.md) fitted a separate model with a future call. Here the same intervening call gets both scores.

## Where a difference can arise

Join two retained exchanges only when the last B of one is the first B of the next. At that shared B a match to the earlier A counts +1 and a match to the later A counts −1. If both A counts agree they cancel whatever B does. Every other term comes from the first or last B of a chain, including isolated exchanges.

Across **54 chains, none of 18 shared calls had different count classes on either side**. The entire difference of −1 came from endpoints. There was no observed choice inside chains. Rotating the A counts within recording sections could give an interior difference from −4 to +4, mean zero. Those rotations can create a choice missing from the observations. The overall difference ranged from −3 to +1, mean −1.25. Beating that mean by a quarter of a match still leaves the wrong direction.

| Date | Exchanges | B repeats | Earlier B matches A | Later B matches A | Shared B | Later minus earlier without date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 1 | 0 | 0 | 0 | −1 |
| 2014-04-24 | 4 | 4 | 4 | 4 | 2 | −1 |
| 2014-04-29 | 0 | 0 | 0 | 0 | 0 | −1 |
| 2015-03-02 | 44 | 37 | 21 | 22 | 9 | −2 |
| 2015-03-19 | 7 | 5 | 5 | 4 | 4 | 0 |
| 2015-03-26 | 13 | 12 | 12 | 11 | 3 | 0 |
| 2015-03-31 | 2 | 2 | 1 | 1 | 0 | −1 |

**Allow several other calls in a gap** and take the last completed one as in the parent strict screen. Now 91 of 156 match forward and 94 backward (82 both, 120 B repeats). This set includes 62 disagreements and 94 agreements. It differs from the parent's 156 unscreened disagreements. The difference of −3 splits into −2 at endpoints and −1 inside 87 chains. Rotation ranges are −12 to +9 overall (mean −143/60) and −10 to +11 inside (mean zero).

Here 10 of 69 shared B calls had differing A classes. One matched the earlier A (lines 353, **354**, 356), two the later A (503, **504**, 506 and 1226, **1227**, 1228), seven neither. All three decisive calls came from 2 March. Removing that date leaves one differing pair, no interior winner and 38 forward versus 40 backward overall. Across single-date deletions the overall difference ranges from −3 to −1. These are sensitivity ranges on reused dates. Exchanges share calls and cannot serve as independent trials.

## Coverage and replay

[Plan, exact screens and split](../../experiments/count-roles/sides-plan.md) · [Three pinned downloads and seven-date inventory](../../experiments/count-roles/plan.md#inputs-and-split). Dominica Sperm Whale Project recordings, [Assayag, Gero, Paradise and Diamant's S19A](../../SOURCES.md#s19a-retagged-deployment) marks, [Sharma et al. and Project CETI's S01](../../SOURCES.md#s01-dominica-dialogues) section names and [@lemonleks' S3092L](../../SOURCES.md#s3092l-cross-tag-links) provisional links. Separate data terms unclear. No input files redistributed. No changes to the planned scores.

From 2,992 marks in 153 sections, 1,116 focal calls lose 109 first calls and 16 long gaps. Of 991 returns, 585 lack a qualifying cue. Of 406 with cues, exclude 65 alternate views, nine near or beyond possible release, four incomplete, 16 linked, zero more disputed and 156 overlapping the previous focal call. Of 156 remaining in 30 sections, 84 have another non-focal mark intersecting the gap. That leaves 72 in 21 sections.

Save the three files outside the repository in DATA as retag.csv, dialogues.csv and pairs.csv. From the repository root with Python 3.10+ run

```sh
python3 -I experiments/count-roles/sides.py DATA
python3 -I experiments/count-roles/check-sides.py DATA
```

Both check SHA-256. Add `--cases` to the first for all source lines and misses. It checks the rotation means by frequencies and recounts at shared rows. The second uses the parent's independent end-time index and directly pairs triples. Expect sample size, earlier hits, later hits, joins and interior difference of `72 43 42 18 0` and `156 94 91 69 -1`.

These are annotation roles on one recorder at a time. A can pool whales. Echoes, attachment, missed calls and direct arrivals remain uncertain. [Completion can depend on later clicks](count-at-entry.md). No inference about silence, verified hearing or a live decision at B onset follows. A could itself follow B. A stronger test needs new localized pairs, continuous coverage, verified arrivals and many changes of A count around B. Compare B's prior history and local activity with and without the incoming cue on held-out dates.
