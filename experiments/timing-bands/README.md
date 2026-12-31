# Can one timing step explain file 27?

[T-2648](../../theories/current/click-maker.md) · @ivanbaluta · [#5081](https://github.com/DenisSergeevitch/whales2human/pull/5081) · 30 December 2026 · exploratory
· [Plan before recounting](https://github.com/ivanbaluta/whales2human/blob/0f5cad82732f851bcaa860dc7642c871e53c0460/experiments/timing-bands/plan.md)
· [Output](results.txt)

**The two groups alternate 27 times in 84 seconds.** If one clock had jumped
once and stayed there, we should see one group followed by the other.
Even the best cut misclassifies 22 of 70 marks. The [plan](plan.md)
allowed two. All equally good timing fits fail this test.

## Which marks?

[The review of #4620](https://github.com/DenisSergeevitch/whales2human/pull/4620#pullrequestreview-6550969130)
by @YevgeniyMovsesov reported two groups in a match found
[23 minutes into a dive](../boat-2015/README.md#a-match-23-minutes-into-a-dive).
We knew the scores and band limits. We used the same boat marks
([S120](../../SOURCES.md#s120-dominica-pulse-intervals)) and tag times
([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)).
This is one selected encounter on 31 March 2015, shared with file 29 and
the [camera comparison](../../theories/current/tag-names.md). No new date
or whale tests the pattern here.

We kept the 101 first-click marks in file 27 after thinning. We used
the original seconds, 161 scales and a continuous shift within each
of 260 windows. Every tag-minus-scaled-boat time gives an interval
of shifts that would match it. Count the most intervals covering one
point. Thinning prevents a mark from contributing twice. Refit for
each tolerance and again after reversing the order of the boat gaps.

| Tolerance | 090c window starting 1,200 s into the dive | Best of 259 other windows | Best reversal in 260 |
| ---: | ---: | ---: | ---: |
| 30 ms | 77 | 39 | 39 |
| 15 ms | 68 | 27 | 28 |
| 3 ms | 46 | 13 | 13 |

All nine counts agree with the review. The earlier unrounded search
on a coarser grid gave 76 and 61 at 30 and 15 ms. The 3 ms fit here
defines the line for the following test. It does not qualify a new
link under the original 60% rule. We did not repeat the reviewer's
separate search over the whole tag record.

## A single change fails

Measure tag time minus fitted boat time. The fitted scale is 0.99985
and the shift is 211.983202315 s from the window start. Of 101 marks,
46 fell within 3 ms, 24 were 21-38 ms early and two were 21-38 ms late.
The other 29 fell outside all three bands. The strongest other forward
window (078a) gave 13, 2 and 2. The best reversal (090a) gave 13, 2 and 5.
The [output](results.txt) gives the elapsed quarters for each control.

Keep the core and the larger side, in boat order. Calling all 70 marks
core misses 24. Trying both orders and all 71 cuts reduces this to 22.
That removes 8.3% of the errors against a target of at least 90%.

**How to recover the 25 early marks in the review.** Two intervals of shifts
fit 46 core marks at the same scale. We used the midpoint of the first.
Moving the shift forward by about 2.65 microseconds within it reaches the
boundary where a 25th mark enters the early band. The count depends on the chosen fit.
The clock precision is unknown. Across both intervals,
including every label boundary and the open stretches between them,
there are 24-25 early marks, 25-27 transitions and always 22 errors.
We cannot tell which shift the reviewer used.

## Leaving time out

Divide the 83.999875 s span into equal quarters. For each row, fit on
the other three quarters and apply that line unchanged to the omitted
marks. Entries in triples are core, early and late.

| Quarter | Marks | Full fit | Core in training | Omitted quarter |
| --- | ---: | --- | ---: | --- |
| First | 20 | 11 / 5 / 0 | 37 of 81 | 7 / 6 / 0 |
| Second | 25 | 13 / 10 / 0 | 36 of 76 | 5 / 10 / 0 |
| Third | 19 | 5 / 0 / 2 | 41 of 82 | 5 / 0 / 2 |
| Last | 37 | 17 / 9 / 0 | 30 of 64 | 16 / 8 / 0 |

Only 33 marks land in the core when their quarter is omitted. The
second quarter drops from 13 to five. The third has no early marks
even in the full fit. The quarters share training data. With one
encounter we cannot estimate uncertainty across whales or dates.

The cut tests one persistent step on this fitted line. Repeated
timing errors, different propagation paths, annotation choices and
accidental pairings remain possible. Without waveforms we cannot
separate them or tell who clicked. No listener action was predicted.
A useful next check would compare the two bands with independently
marked arrivals in the same audio.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6.
Set `D` to a directory outside the checkout with these two files.

- `S120/IPI_dataset.xlsx` from [Mevorach et al., Project CETI and DSWP](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx) at 547f93d.
- `S429C/clall.txt` from [Tiago A. Marques's supplement](../click-imprint/README.md#inputs-and-commands) via f35af43. Credit the field and annotation teams.

The [matcher](../five-dives/match.py) verifies SHA-256 including the
[dive bounds](../labels-use/dives.csv) from Jacobs et al.
([S06](../../SOURCES.md#s06-depth-and-posture), v2, CC BY 4.0)
and [wear limits](../behaviour-labels/deployments.csv) from @yesetsissenov
([S1821W](../../SOURCES.md#s1821w-wear-estimates)). Separate terms
for the workbook, click list and wear file are unclear. Use locally.
No source rows are included.

```sh
python3 -I experiments/boat-2015/test_check.py
python3 -I experiments/timing-bands/test_bands.py
python3 -I experiments/timing-bands/bands.py "$D"
```

Expect 10 and 9 tests, then the [counts and fits](results.txt)
ending with four omissions. No manual fit choices. Two tests in
the earlier suite loaded the other `followup.py` from `five-dives`
in a full checkout. We changed only the test import order there.
The [selection code](../boat-2015/check.py) is unchanged.

A second implementation used the same selection functions and a
separate search over widths of sorted offset blocks. It agreed on
all nine maxima, both optimal shift intervals, the split errors and
each omitted-quarter count. This checks the calculation on shared
inputs. The tests also count matches directly at every feasible
interval start on a small synthetic example.
