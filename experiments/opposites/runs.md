# Pair 6 after removing the copied click list

2 January 2027 (JST) · [T-5520](https://github.com/DenisSergeevitch/whales2human/pull/5520#discussion_r5117454601) · @gulldan with OpenAI Codex · [Review plan](review.md) · [Day counts](runs.txt)

**The strict interval still includes zero.** The [original score](results.txt) counted a copied list as a separate day. In the same [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) of Tiago A. Marques and the tag teams, 122,617 of 135,228 distinct times on sw19_243a lie within 2 ms of a sw19_241a time (90.7%). Strict and inclusive comparisons agree. Shifting the first list by +0.31, −0.47 and +1.13 seconds gives 9,314, 10,152 and 8,920 matches (7.0% on average), following [T-2964](../buzz-marks/lists.py).

| Lists and resampling groups | Tags | Groups scored | Mean exponent − 1 | 95% interval | Strict interval | Without sw15_078 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 139 | 102 | +.038 | +.007 to +.070 | −.002 to +.080 | +.041 |
| Omit sw19_243a | 138 | 101 | +.039 | +.008 to +.070 | −.004 to +.080 | +.041 |
| Omit sw19_243a and group by calendar date | 138 | 100 | +.039 | +.007 to +.071 | −.003 to +.083 | +.041 |

Remove the whole sw19_243a list before forming intervals, retaining sw19_241a. This removes 48 qualifying runs of 7,461 intervals in total. The corrected sample contains 10,740 runs spanning 1,876,872 intervals. The original grouping drops one final letter per tag. This separates sw16_134ad in Dominica from sw16_134a and b in Norway on the same date ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). Grouping by the first eight characters joins just these two groups. Of the 100 contributing dates, 64 give a positive value and 36 a negative one. Of 138 tags, 84 have exponents above 1.

## Replay and read the table

With a local copy of the [pinned file](inputs.sha256) run from the repository root

```sh
uv run --no-project --python 3.13 --with numpy==2.5.5 --with scipy==1.18.1 python -I experiments/opposites/runs.py clall.txt
```

[The script](runs.py) checks SHA-256 before reading the click times. The [first plan](plan.md) specifies the seven window lengths for [Peng et al.'s method](../../SOURCES.md#s5520j-detrended-fluctuation-analysis). Keep repeated times and sort within tag. Split at every interval outside 0.2–2.5 s inclusive. Center and cumulatively sum each retained run separately, discard incomplete trailing windows at each scale and fit one line per complete window. Pool squared residuals over points within each tag and scale. Average the tag exponents with equal weight. Resample groups as in the [review plan](review.md), retaining all tags together, with percentile bounds at 2.5 and 97.5, then 2.5/6 and 100−2.5/6. Drop the first group in sorted order among those with the most eligible tags for the last column.

In [runs.txt](runs.txt) the day key gives the two-digit year and day of year after the prefix. Use the original rows except sw19_243 for the corrected sample. For the calendar check also replace both sw16_134 rows with the single combined row at the end. Each interval goes in one column, in order

- `gap_out` falls outside the allowed range.
- `short_gaps` belong to runs shorter than 128 intervals.
- `failed_gaps` survive both screens on tags with fewer than 1,000 such intervals.
- `used_gaps` enter the qualifying runs. `NA` means no tag qualified that day.

These are lists from mixed deployments, including [sonar exposures](../unlisted-tags/README.md) and two tags on the same whale (sw19_248a/b). Gaps can reflect missed clicks. The [simulations](after.txt) show why a positive value cannot distinguish a random walk from a regulated pace. This correction offers no independent evidence about a listener.
