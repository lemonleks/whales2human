# Did the 150 ms filter hide a better match in file 27?

T-2648 · @ivanbaluta · [#5082](https://github.com/DenisSergeevitch/whales2human/pull/5082) · 30 December 2026 · exploratory audit
· [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/863606a5e2f5394f7b436abe9559148d3ce273c6/experiments/early-filter/plan.md)
· [Code](../../experiments/early-filter/audit.py) · [Counts](../../experiments/early-filter/results.txt)

**The filter kept all 896 tag marks in the ten-minute window.**
It could not have discarded a closer tag partner for any of the
24-25 early matches. The boat side did lose eight marks. Two of
those fell near a tag mark, both outside the early group.

## Why check the filter?

In [#4620](../../experiments/boat-2015/README.md#a-match-23-minutes-into-a-dive),
boat file 27 matched tag 090c about 23 minutes into a dive.
[The review](https://github.com/DenisSergeevitch/whales2human/pull/4620#pullrequestreview-6550969130)
and [#5081](https://github.com/ivanbaluta/whales2human/blob/58f3fc631b30beb8f561fb9e983774ae8b132869/experiments/timing-bands/README.md)
found two groups. Of 101 retained boat marks, 46 fit the tag times
within 3 ms and 24 or 25 appeared 21-38 ms early on the tag. Both
groups alternate within 84 seconds. This is one reused encounter
on 31 March 2015, shared with file 29 and the
[camera comparison](../current/tag-names.md). We knew those counts.

The [matcher](../../experiments/five-dives/match.py) keeps the first
mark and skips subsequent marks less than 150 rounded milliseconds
from the last one kept. For example, a tag mark 30 ms early could
cause a second mark right on time to be skipped. To explain most
early marks this way requires at least 13 replacements.

## No discarded tag partners

We kept the two optimal shift intervals from #5081 and its scale
of 0.99985. For each early match we checked every time skipped
after its retained tag partner up to the next retained mark.
We counted a match once per band, however many candidates it had.
The center is within 3 ms of the fitted time. The controls have the
same width and centers 10 ms earlier and later. All three bands lie
entirely inside the period the filter would skip.

| Fixed comparison | Early marks | Any skip after the partner | Earlier control | Center | Later control |
| --- | ---: | ---: | ---: | ---: | ---: |
| First interval, midpoint | 24 | 0 | 0 | 0 | 0 |
| First interval, all shifts | 24-25 | 0 | 0 | 0 | 0 |
| Second interval, all shifts | 24 | 0 | 0 | 0 | 0 |

At the first midpoint the four elapsed quarters had 5, 10, 0 and
9 early marks. None had a replacement. Checking every boundary and
one point in each open stretch took five probes in the first
interval and three in the second. These are sensitivity checks on
the same data. Here we can account for every row directly. The 896
listed times are all distinct and all were retained. The controls
therefore cannot estimate a chance rate for matches.

## What the boat filter did remove

After the tag result, we [recorded a separate check](https://github.com/ivanbaluta/whales2human/blob/9285b1fce237f280e74078b62d6c7e6672cdcc1b/experiments/early-filter/plan.md#30-december-2026---check-the-boat-side-separately)
before pairing the discarded boat marks. All 109 distinct boat
times passed the 180 s limit. Thinning kept 101. We compared all
eight excluded times with all 896 tag marks at the same fits.

**Two of the eight fell within 3 ms of some tag mark at every fit.**
Zero fell in any of the three bands for the early tag partners.
The two other coincidences cannot establish that we found extra
clicks from the same whale. We did not add them to the original 46
or fit a new line.

This rules out our 150 ms filter as a way of hiding closer
partners for this early group at the fixed fits. We cannot tell what the original
detectors or annotators may have missed. The next useful check is
an independent reading of first arrivals in the two recordings,
[requested through the project](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8207292697).
There is no caller assignment or listener prediction.

## Replay

Run from the repository root with Python 3.12.10 and NumPy 2.2.6.
The [plan](../../experiments/early-filter/plan.md) records the
selection and exact intervals. Set `D` to a directory outside the
checkout with two files.

- `S120/IPI_dataset.xlsx` from [Mevorach et al., Project CETI and DSWP](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx), [S120](../../SOURCES.md#s120-dominica-pulse-intervals), workbook 547f93d.
- `S429C/clall.txt` from [Tiago A. Marques's supplement](../../experiments/click-imprint/README.md#inputs-and-commands) via f35af43, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Credit the field and annotation teams.

The [2015 selection](../../experiments/boat-2015/check.py) verifies
both files and the two tables in the checkout by SHA-256. These are
[dive bounds](../../experiments/labels-use/dives.csv) from Jacobs et al.
([S06](../../SOURCES.md#s06-depth-and-posture), v2, CC BY 4.0) and
[wear limits](../../experiments/behaviour-labels/deployments.csv) from
@yesetsissenov ([S1821W](../../SOURCES.md#s1821w-wear-estimates)).
Separate terms for the workbook, click list and wear file are unclear.
Use locally. Only aggregate counts are included.

```sh
python3 -I experiments/early-filter/test_audit.py
python3 -I experiments/early-filter/audit.py "$D"
```

Expect eight synthetic tests, 896 of 896 tag times kept,
`majority explanation: rejected` and two boat times with a core
candidate outside the early group. In the [output](../../experiments/early-filter/results.txt)
L, C and R are earlier, center and later. Excess is C minus the
larger control. The four final tag columns count cases in only one
of each pair of bands.

A second implementation read the workbook and click list directly
with the Python standard library. It selected the next eligible time
by binary search and checked the intervals independently. Both
implementations agreed on all eight probes, the quarterly counts
and the 7,168 boat comparisons per probe. No manual steps or checkout
of #5081 are needed.
