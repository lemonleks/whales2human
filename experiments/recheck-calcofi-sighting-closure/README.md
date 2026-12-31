# T-5273 · Does visual sighting closure change when the next sighting gets logged?

[Result](../../theories/failed/calcofi-sighting-closure.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/3a9e536957e5d2f7a3fd7faea2349c5d277b8fc0/experiments/recheck-calcofi-sighting-closure/plan.md) · [#5273](https://github.com/DenisSergeevitch/whales2human/pull/5273) · [S3740V](../../SOURCES.md#s3740v-calcofi-visual-surveys)

Open the [Scripps CalCOFI v1.1 release](https://doi.org/10.5281/zenodo.25310974) and extract the three CSVs named in the plan to a data directory. The scorer verifies each SHA-256. Run from the checkout root with Python 3.11 or newer. Replace `../private` with the extracted data directory if needed. The optional case export and the independent verifier's input include local times and sighting identifiers. Keep those files private.

```sh
python -I -B experiments/recheck-calcofi-sighting-closure/check.py ../private --private-cases ../private/calcofi-cases.csv
python -I -B experiments/recheck-calcofi-sighting-closure/verify.py ../private ../private/calcofi-cases.csv
```

Matched **58 pairs on 47 local dates across 13 cruises**. Each minute containing an anchor is excluded. Each of the two flanks covers five full minutes of documented visual effort.

| Anchor | At least one other sighting before | At least one other sighting after |
| --- | ---: | ---: |
| Focal sighting closure | 5/58 | 7/58 |
| Ship-position log | 3/58 | 0/58 |

The cruise-weighted difference between those before-to-after changes was **+17.628 percentage points**. Six cruise effects were positive, two negative and five tied. The exact sign reference was **.28906**, above the planned .05 maximum. Leaving out one cruise at a time gave +10.764 to +23.264 points. The prediction was unsupported by its prespecified rule.

Of 761 focal episodes, 28 closures shared a minute with another, 250 lacked a uniquely covering effort interval, nine overlapped an already selected block, and 416 had no available disjoint position-log match. Of 944 on-effort position minutes, 879 had a covering effort segment. Four relevant event records lacked a required key and 12 sighting keys had conflicting start times. No relevant timestamp failed parsing.

The [scorer](check.py) was committed at `fa1d76445c3be22d42e4d27ce51845c84bca79d4` before evaluating the frozen comparison. Its first run printed the counts and then stopped because the console encoding rejected a minus glyph. [The repair](https://github.com/SeiOkami/whales2human/commit/1fac02c4f2c40764a980cdcad0d02136be0946fe) changed only that output label. The [SQLite verifier](verify.py) separately rebuilt every closure, effort match, position anchor, and outcome window, and confirmed all 58 matches and weights, totals 5 / 7 / 3 / 0, and +17.628 points.
