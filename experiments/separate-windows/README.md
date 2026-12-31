# Did the histories used for matching contain the outcome?

T-5318 · [#5318](https://github.com/DenisSergeevitch/whales2human/pull/5318) · 31 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**Yes, in both directions.** With all matching histories separated
from all readouts, the equal-count excess of incompatible echo delays
after a coda is **+1.58 percentage points** in the first panel and
**−1.51** on other dates. Both intervals cross zero. The original
+5.94 and +1.03 points reproduce exactly under the earlier design.

## A check of the actual fits

[@loglapa in #5248](https://github.com/DenisSergeevitch/whales2human/pull/5248)
identified a window overlap in [T-5218](../echo-opportunities/README.md).
A moment chosen for comparison can be later than the call. A fit used
to match its recent history may already have been counted after the
call. Earlier moments allow the same problem the other way around.

For each previously selected pair, did these windows intersect, did
they actually share a fitted line and did they share a steep line
retained for scoring? The last two questions require inspecting the
observations. Each entry counts **pairs**, once per comparison slot.

| Panel | History reading the other outcome | Slots | Intersect | Same fit | Same retained fit |
|---|---|---:|---:|---:|---:|
| 73 selected | Control | 219 | 51 | 35 | 23 |
| 73 selected | Reference | 219 | 62 | 48 | 33 |
| 69 previously studied | Control | 207 | 48 | 39 | 21 |
| 69 previously studied | Reference | 207 | 46 | 35 | 15 |

Even at offsets of at least 21 minutes, a control history actually
included a reference fit in 19/163 and 24/172 slots. The reverse
counts were 25/163 and 23/172. [Full counts](results.txt) give the
number of affected encounters and repeated uses of rows. A retained fit passed the steepness filter even if the comparison
ultimately lacked support. A shared fit could affect the choice of control. These counts alone cannot
show that it did, or the direction of any bias.

## Match using histories disjoint from every candidate outcome

The [plan](plan.md) was committed after seeing the earlier results and
the window correction, before the new scores. Four candidate times
lie 36 and 39 minutes either side of the reference. Fit centres in
minutes 6 to 18 after a moment supply the readout. Matching uses fits
ending in the last 15 minutes. Even allowing for the whole fitted
minute, a history ending at m uses (m−960,m] seconds and a readout
at v uses (v+330,v+1110]. They cannot intersect when m−v is at most
180 or at least 2160. This covers **every ordered pair** of candidate
origins and the reference. The programs also found no intersection
across encounters on the same deployment, using the recorded clocks.

Recompute the matching scales on this grid, take the closest history
on each side and keep both slots even when one has too few fits. At
the smaller count of steep fits in each pair, draw uniform subsets
without replacement. Count exactly the probability Q of at least
one pair of incompatible lines. The overlap must last at least 30 s.
The lines must stay more than 28 ms apart throughout this overlap. With fewer
than two fits Q is zero for both. Average reference minus control
within encounter, then across all encounters.

| Panel | Slots with ≥2 on both sides | Earlier control | Later control | Mean | 95% UTC group interval |
|---|---:|---:|---:|---:|---:|
| 73 selected, 59 groups | 45/146 | +0.39 | +2.78 | +1.58 | −2.29 to +5.56 |
| 69 previously studied, 57 groups | 50/138 | +1.53 | −4.55 | −1.51 | −6.99 to +3.55 |

All values after the counts are percentage points. The first estimate
can become negative after deleting one deployment or one instrument.
The second fails the positive direction check. This is insufficient
evidence for a reproducible positive contrast or a reversal.
The 20,000 resamples keep the matches and scales fixed. These are
selected, reused data. The two panels share a design and scales. Their date sets are disjoint,
but both span 2018–2020.

## Why this cannot identify the cause of the change

A 36-minute cutoff alone with three controls gave +4.44 and +1.25
points. It still lets candidates read one another's outcomes. Moving
both pairs of candidate times out by another 3, 6 or 9 minutes gave
−0.80, +2.83, +4.70 in the first panel and +0.21, +2.09, +1.43 on
the earlier dates. The choice of times matters. Separation changes
distance, balance, support and which alternative wins. Later histories
can use other information after the call. Nothing here resolves the
number of whales, reflecting paths, addressee or listener reaction.
A future test needs independently timed, preselected comparisons and
source locations. See the [listener guide](../../theories/current/listener-summary.md).

## Repeat from the repository root

Use Python 3.11 or later, LF files, assertions enabled, a Git checkout
including commit `d6988d7ea09e5add7ec72f5912852089bfcd2ac4` and the
[fit tables](../group-turns/) by @Tenischev. They derive from
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) by BOEM,
Cornell and WHOI via NOAA NCEI. No recordings or input tables copied
into this experiment.

```sh
python3 -IB experiments/separate-windows/rematch.py | diff -u experiments/separate-windows/results.txt -
```

[readers.py](readers.py) verifies both parent programs and uses the
[T-5195](../dual-echo-dive/plan.md) fault ledger in a temporary folder.
The current ledger was checked separately for changes affecting the
selection, including the S9 duplication. [rematch.py](rematch.py)
checks endpoints and candidate selection on synthetic cases, then
requires the published offsets and per-slot scores. [second.py](second.py)
uses prefix sums, shifted integer times and the alternative parent
graph counter. The program requires agreement on the scales, choices,
shared rows, subset probabilities and interval endpoints.

## Additional check after scoring

A [third calculation](repeat.py) reads the original CSVs directly.
On the primary grid 23 of 146 choices and 22 of 138 choices were
tied on matching distance. Choosing either tied time on that side
leaves **every one** of the estimated differences unchanged.
The closest possible history and readout on the same deployment
are 90 seconds apart on this grid. [Output](repeat.txt) includes
all alternative designs and deletion estimates.

```sh
python3 -IB experiments/separate-windows/repeat.py | diff -u experiments/separate-windows/repeat.txt -
```
