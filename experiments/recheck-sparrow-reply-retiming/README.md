# Java sparrow reply retiming

T-2815 follow-up · @SeiOkami · [#5282](https://github.com/DenisSergeevitch/whales2human/pull/5282) · [result and next test](../../theories/current/sparrow-reply-retiming.md) · [frozen plan](plan.md)

## Replay

Put the two original [S2815J](../../SOURCES.md#s2815j-java-sparrows-alone-and-face-to-face) CSVs in an off-tree input folder. The commands below use the private sibling folder from the research worktree. Substitute the folder in both commands for a regular checkout. Standard-library Python 3.10 or later, with no downloads at runtime. The source checksums are in [plan.md](plan.md#source-and-clock). Event-level output is for private verification.

```sh
python -I -B -X utf8 experiments/recheck-sparrow-reply-retiming/score.py --input-dir ../private --cases ../private/cases.tsv --failures ../private/exclusions.tsv
python -I -B -X utf8 experiments/recheck-sparrow-reply-retiming/check.py --input-dir ../private --cases ../private/cases.tsv --failures ../private/exclusions.tsv
```

## Results

The committed scorer first passed constructed cases in which a cue advances one start, adds a start, or leaves the count unchanged. Both pinned CSVs matched. All 180 block names resolved and no rows failed the interval and identity checks. Thirty-two of 60 face-to-face blocks met the two-bird, ten-short-call entry criterion. The scorer records every coverage exclusion, direction and dyad, all bird omissions and the number of future A starts separately from eligibility.

| Cue clock | Eligible | Matched | Dyads | 0.30 s contrast | 5 s contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recorded | 3,486 | 639 | 14 | −0.005008 | −0.084903 |
| A clock −10 ms | 3,483 | 639 | 14 | −0.002776 | −0.084750 |
| A clock +10 ms | 3,484 | 639 | 14 | −0.006000 | −0.084903 |
| Solo ghost | 2,496 | 1,280 | 13 | −0.004808 | −0.058324 |

Contrasts are calls per anchor averaged first by direction and session, then by dyad. In the nominal two-bird run, 54 of 4,123 candidate ends were at an edge, 311 had a competing A sound, 28 caught B already sounding, and 244 lacked B history. Of 3,486 eligible, 2,578 lacked shams on both sides, 87 lacked the earlier sham only, and 182 lacked the later sham only. Mean real-minus-sham differences in the three B timing features were +0.064, −0.004 and −0.008 s. Differences in A and B preceding five-second activity were −0.009 and +0.007 marked starts.

Every one-bird omission retained at least 192 matched anchors. The early contrast also stayed negative without the largest dyad (−0.005393, 482 anchors). Later A calls remained part of the shared situation. At least one began in the five-second windows of 242 real, 592 earlier sham and 299 later sham opportunities. The later deficit in the solo control and this imbalance both limit interpretation of the late contrast. The solo early gate passed. The registered verdict is **early excess unresolved**.

### Where the quick replies went

A post hoc coverage recount used the same 0.30 s horizon and asked only whether B had any short start. Among 3,486 eligible ends, 551 (15.8%) had one. All 551 were excluded by the two-sided match. Of the 2,578 ends with neither sham, 501 had a quick start. Of the 87 lacking only the earlier sham, 16 did. Of the 182 lacking only the later sham, 34 did. This is selection against the phenomenon the comparison needs to measure, before any five-second interpretation.

## Independent recount

The checker does not import the scorer. It rebuilds cue eligibility and selected sham profiles from the CSVs, counts outcomes by direct interval scans, recomputes exact rational weights and inspects match ranking exhaustively on 984 source-line-selected eligible anchors, including unmatched cases. It recovered all 3,197 selected anchors and 12,582 excluded cases across the real, solo and two shifted-clock replays. The real and solo scores, both shifted scores and each bird omission agree to six decimals. Expect `VERDICT early excess unresolved` and `INDEPENDENT CHECK PASS`.

In the private case TSV, the cue line counts the CSV header as line 1. End columns are integer microseconds from the block start; sham ends are on B's clock. The three early and three late integers count real, earlier sham and later sham receiver starts. The weight is the exact share of the global contrast, including the within-direction phase average for solo cases. The exclusion TSV gives the first failed screen for each unscored candidate. Neither TSV is included in the repository.
