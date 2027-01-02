# T-4511 · Same-role calls before and after one target

2026-12-29 · @SeiOkami with Codex · [#4673](https://github.com/DenisSergeevitch/whales2human/pull/4673) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/20e5c1cb5a1436b51e0c76d853909786c39f22e8/experiments/t4511-s01-mirrored-shape/plan.md).

**Inconclusive.** The earlier call matched the target's shape on **1 of 2** distinguishable triples, and the later call matched on **1 of 2**. The registered minimum was 30 triples across six groups. The data provided two groups with one informative triple each. The forecast's ability to distinguish temporal order remains unresolved.

On an annotated A−, B, A+ triple, both flanking codas carry the same nonfocal role label and click count, with similar end-to-start gaps on the recorder. A−'s completed shape forecasts B's shape conditional on a qualifying next mark. A+ supplies a retrospective comparison against the same B. The contrast extends [#4511](https://github.com/DenisSergeevitch/whales2human/pull/4511), which rotated same-count cue shapes within recording blocks. It uses [#3936's 13 S01 dates](../recheck-s01-fresh-opening-shape/plan.md#input-and-groups), with the same merged March 31–April 1 group, and [#3074 dialogue links](../../tools/coda-pairs.md) to screen disputed marks.

| Group | Qualifying triples | Flanks same shape, both match | Flanks same shape, neither matches | Different, earlier only | Different, later only |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 3 | 3 | 0 | 0 | 0 |
| 2014-04-29 | 1 | 1 | 0 | 0 | 0 |
| 2015-03-02 | 9 | 5 | 3 | 0 | 1 |
| 2015-03-19 | 1 | 1 | 0 | 0 | 0 |
| 2015-03-26 | 4 | 4 | 0 | 0 | 0 |
| 2015-03-31 and 04-01 | 2 | 2 | 0 | 0 | 0 |
| 2016-04-24 | 3 | 2 | 0 | 1 | 0 |
| **Total** | **23** | **18** | **3** | **1** | **1** |

The primary first exclusions among 1,117 role-1 rows were 135 missing neighbors, six tied onsets, 588 unmatched flank roles, 60 untyped or count mismatches, 303 timing failures and two competing marks. The two differing triples came from separate excerpts. There were no different-flank cases where neither shape matched. Overall each flank matched 19/23, with 18 agreements shared by both forecasts. The equal-group difference is 0 percentage points, with inclusive sign-flip tail 3/4. Omitting the earlier of the two tied largest groups gives +100 points from one case. Omitting the other gives −100 points from one case.

| Check | Qualifying or paired triples | Distinguishable | Earlier only | Later only | Neither among distinguishable |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5 ms conflict screen, 1,117 role-1 rows | 22 | 2 | 1 | 1 | 0 |
| Omit sw133a, 1,086 role-1 rows | 23 | 2 | 1 | 1 | 0 |
| Actual target with supported prior history | 2 | 2 | 1 | 1 | 0 |
| Prior role-1 call substituted on the same triples | 2 | 2 | 1 | 0 | 1 |

No history was missing among the two informative triples. The later-only target on 2 March had a prior shape matching neither flank. The earlier-only target on 24 April already had a prior mark matching the earlier flank. Both cases and all eligible row locators are available in a private replay.

These samples select marked triples after the target. Local source labels and recorder time provide no verified receipt, independent source attribution or movement history. A later call may itself follow the target in a real exchange. Use independently localized, synchronized continuous recordings and screen for sufficient same-source, same-count shape contrasts before a fresh test of a recipient's next action.

## Replay

Use Python 3.11+ from the repository root and the locally supplied S01 CSV. Both commands verify the S01 and cross-view file hashes. The checker scans the rows and competing marks separately and recomputes the exact group comparison. Only aggregate results are presented here.

```sh
python -I experiments/t4511-s01-mirrored-shape/score.py sperm-whale-dialogues.csv
python -I experiments/t4511-s01-mirrored-shape/check.py sperm-whale-dialogues.csv
```

The scorer reports `"verdict": "inconclusive"`. The checker prints `Independent check agrees: primary=23, prior=2, 5ms=22, omit_133a=23`. The analysis code was committed at `f8b789b189573335f3c30d3123a6345b31a38fe2` before scoring. Scores and screens follow the frozen plan.
