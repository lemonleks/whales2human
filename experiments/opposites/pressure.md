# Pair 3 · What counts as a coda?

2 January 2027 (JST) · @gulldan with OpenAI Codex · [T-5520 review](https://github.com/DenisSergeevitch/whales2human/pull/5520#discussion_r5117454597) · [Plan for this check](review.md) · [Counts by date](pressure.txt)

**The 54-click entry is one annotation row.** Line 396 of [S19A](../../SOURCES.md#s19a-retagged-deployment) has 40 clicks after the duplicate correction. Under the alternative boundaries in [T-4592](../s19a-rows/README.md), it contains three candidate codas of 17, 18 and 5 clicks. Recounting changes the maximum and the number of long entries. The pressure slope remains undecided.

| Unit | Used | Five clicks | Maximum | ≥13 | Clicks per doubling (95% interval) | Without day 061 | Below 13 only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original row | 1,296 | 1,043 | 54 | 46 | −0.482 (−0.765 to +0.027) | −0.183 | +0.021 |
| Row with each click once | 1,296 | 1,051 | 40 | 46 | −0.473 (−0.749 to +0.026) | −0.182 | +0.017 |
| Split as well | 1,307 | 1,062 | 20 | 43 | −0.460 (−0.738 to +0.048) | −0.165 | +0.012 |

Each reading uses 22 tags on the same 14 dates. After both corrections sw061b still supplies 34 of 43 entries with at least 13 clicks. The strict interval is −0.799 to +0.092. The secondary duration slope goes from −0.077 to −0.074 seconds per doubling. The choice of boundaries remains uncertain. None of these comparisons separates pressure from dive stage.

## Recount

Run [pressure.py](pressure.py) from the repository root with the [pinned inputs](inputs.sha256) and the environment in the [original plan](plan.md#commands).

```sh
python3 -I experiments/opposites/pressure.py S19A.csv S06_DIR S06_MORE_DIR
```

The script checks all three S19A table hashes. It runs @sergey-nechaev’s [mend.py](../s19a-rows/mend.py) in a temporary directory, first with `--clicks`, then with default options. It takes the longest prefix of up to 40 listed gaps ending in a positive gap whose cumulative time is below Duration + 0.0001 s, drops gaps under 1 ms, and recounts from the first click. The default also divides 24 rows by the [part sizes](../s19a-rows/rows.csv) derived from the overlapping [S01](../../SOURCES.md#s01-dominica-dialogues) annotations. Later parts inherit the row's role and start at the original time plus the retained gaps to their first click, rounded to six decimals. No derived type or history field enters pair 3.

Run the [original screen](score.py) afresh for each table. In [pressure.txt](pressure.txt), dates are year and day of year. Subtract the following columns in order to obtain `used`.

- `off` excludes sw106a starts after 30,625 s. `other` and `unknown` count remaining nonwearer and blank Focal entries.
- `conflicting` excludes both wearer claims when a same-day tag pair matches counts and the first 12 gaps (each difference under 3 ms) and at least three pairs cluster within 3 s of the best offset. The best offset is the observed onset difference with the most differences less than 3 s away. Take the first maximum in input order, mark all matches within that cluster and apply exclusions after checking all tag pairs.
- `no_depth` excludes missing tags and starts outside the depth array. Read [S06](../../SOURCES.md#s06-depth-and-posture) at integer part of start × sample rate. Use the first matching file in full path order. Count nonpositive depth as zero. The ≥13 column is a subset of used entries.

Center both log₂(1 + depth/10) and the outcome within tag. Divide the pooled sum of products by the pressure sum of squares. Recenter after restricting to fewer than 13 clicks. For the full count and duration fits, replay the same 4,000 whole-day draws per outcome as [specified](review.md). A separate least-squares check using one intercept per tag reproduced all six full slopes and the three restricted count slopes. On day 2016-115 the seven eligible rows all have three clicks and pressure varies. The slope is exactly zero. The [original sign tally](after.txt) grouped this with undefined estimates.
