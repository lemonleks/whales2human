# The same 79 matches can give zero or 43 in the gap

[T-5232](https://github.com/DenisSergeevitch/whales2human/pull/5232) · 31 December 2026
· Performed by: @weals-theater (with OpenAI Codex)

**A clock set outside an interval need not predict what matches
inside it.** For a tag and a boat file on 31 March 2015, fourteen
settings tied at 79 of 193 outside marks. They matched between
4 and 43 of 110 inside. With continuous scale and shift, all counts
from **0 to 43** are possible at the very same 79 outside pairs.
The planned transfer failed. The exact range is a later calculation.

[First plan](https://github.com/weals-theater/whales2human/commit/3a89d7f27192aacd8623f1437d0031369dde4e4a)
· [Scores](results.txt) · [Gap plan after seeing those scores](https://github.com/weals-theater/whales2human/commit/841281bc51bfc6d9d2732a18866eb5e19629cb53)
· [Gap results](gap.txt) · [Independent count](independent.txt)
· [Continuous search](#could-rounding-create-the-range)

## Why look at this interval?

[#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)
needs two checks on tags 090a and 090b verified as common direct
arrivals. Could pulse estimates from a boat point to a recording
for inspection? We withheld both checks and the disputed rows.
Tag C (090c) supplies a third timeline, not another copy of the
target labels. No audio here. A repeated rhythm, echoes, missed
detections or motion relative to a hydrophone can affect the timing.

[#4620](https://github.com/DenisSergeevitch/whales2human/pull/4620)
used **first-click** recordings. [#5081](https://github.com/DenisSergeevitch/whales2human/pull/5081)
found alternating timing bands in file 27. Here we use **systematic**
recordings and keep close boat marks. Of twelve files on that date,
only 104802 repeated marks across both sections (113 in common).
See [#772](https://github.com/DenisSergeevitch/whales2human/pull/772)
on this overlap. We do not pool the sections. This is one reused day,
not a transfer to new whales. See the [caller guide](../../theories/current/click-maker.md).

## What the other marks tell us

Time zero is the earlier check, separately on each tag. Exclude
−20 to +30 seconds inclusive and use up to two minutes on either
side, keeping A and B within the named recording groups. C uses
the camera origin from A. Tag times outside the gap are thinned to
40 ms or more. In tag seconds the comparison is

    predicted time = (1 + r / 1,000,000) × boat time − d

The [plan](plan.md) gives all origins and inclusion rules. Search
81 rates from −4000 through +4000 ppm and every millisecond of
shift from zero through the final boat mark. Count a hit at ±10 ms,
with one vote per tag mark. No boat detection can cover two retained
marks. Pick the smallest absolute rate adjustment, then the lower
signed rate and finally the smallest shift. This measures agreement,
not oscillator drift. Motion and changing propagation are confounded
with timekeeping.

The camera convention from #4620 points to D15_20150331_195623
after subtracting three hours from the filename. Reading the filename
literally against the tag origins, with one hour added to B per
[#4543](https://github.com/DenisSergeevitch/whales2human/pull/4543),
instead suggests D15_20150331_165950. We carried both readings.

| View | Outside before / after | 195623 hits | Same file reversed | Best other file, either order | 165950 hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, S19A | 0 / 136 | 19 | 18 | 21 | 17 |
| B, S19A | 0 / 138 | 20 | 19 | 22 | 17 |
| C, S429C | 190 / 3 | 79 | 29 | 27 | 22 |

**Abstain on all three.** Each lacks the required ten marks on one
side and none reaches 60% overall. In C, 77/190 before and 2/3 after
fit at −200 ppm and d=97.170 s. Only 55 fit at fixed scale. The
apparent camera lead of 42.42 s resembles the 43.512 and 40.330 s
reported for other files on this day. It does not calibrate A or B.
A detection list need not be a complete record of the sounds present.

## What happened inside the gap?

After seeing the outside scores we fixed a [second test](gap.md).
Holding the chosen C setting gave **4/110** in the gap, all in the
last ten seconds. At ±3 and ±30 ms it gave 0 and 44. At ±10 ms
the best of 279 whole-second shifts scored 11, as did the best
of 280 reversals. The other fitted file and orientation combinations
gave at most eight. The 60% and 20 percentage point margin rules
both failed. No control distribution here corrects for choosing C.

The [independent calculation](independent.py) enumerated all ties.
Every one matches the same 79 external pairs. Do not read the
extreme shifts in [gap.txt](gap.txt) as a list of ties for one rate.

| Rate | Equally good shifts in ms | Inside counts in ascending shift order |
| ---: | --- | --- |
| −300 ppm | 97167 through 97174 | 43 for each of eight settings |
| −200 ppm | 97170 through 97175 | 4, 11, 14, 19, 31, 35 |

## Could rounding create the range?

**Post hoc.** We first asked whether the 79 pairs could persist
without the millisecond grid ([question](continuous.md)). Then
we allowed replacement pairs as well. The search is over one
affine transformation for the entire interval, not independent
shifts for each click. The calculation is exact for the decimal
inputs described below. It does not bound time-varying paths.

At unrounded ±10 ms two examples suffice to show the ambiguity.

| Rate | Shift in seconds | Outside | Inside |
| ---: | ---: | ---: | ---: |
| −150 ppm | 97.174 | 79 | 0 |
| −290 ppm | 97.171 | 79 | 43 |

Here is how to check that those endpoints are sharp.

1. [Bound all possible assignments](envelope.py) in the original
   rate range, using continuous shifts from zero to the last boat
   time. For each 100 ppm strip and each tag and boat pair, take
   the full interval of shifts at which they could match. Its ends
   follow from the two extreme rates since boat times are positive.
   Rounding input times to microseconds adds at most
   0.5 × (1 + 1.004) microseconds of error. Enlarge by two.
   Count all edges touching each 1 ms shift cell. Even counting
   several edges per mark, [only 25 cells](envelope.txt) can
   contain 79 hits. Their union supplies exactly the same 79 edges.
   Thus a higher score or an alternative set of 79 is impossible.
2. [Keep unrounded times](continuous.py). Every outside pair
   bounds the shift between two straight lines in the rate.
   All lower bounds must lie below all upper bounds. This leaves
   rates from about −358.702 to −137.293 ppm and shifts between
   97.166441 and 97.175252 s. These are projections. Rate and
   shift cannot be chosen independently inside those ranges.
3. Intersect each inside candidate with this region. Sweep through
   every rate at which two boundary lines cross and one point between
   each consecutive crossing. The order of endpoints is fixed
   in each open interval. Count distinct tag marks at shift endpoints
   and in the open intervals between them. Include starts before
   dropping ends at equality. Use exact fractions. The [counts](continuous.txt)
   span **every integer from 0 to 43**. Expanding the outside
   tolerance to 11 ms to include both rounding errors still gives
   0 to 43 inside at 10 ms. We chose simple interior examples after
   finding the extrema. Another implementation clipped the region
   directly and found the same extrema.

**Could another clock reach 66/110 by ignoring the outside marks?**
Even that easier test fails. In a final check we gave each of the
twelve files its own unrestricted shift and kept only the ±4000 ppm
rate bound. Within each 100 ppm slice sort the enlarged intervals
for the inside pairs as in step 1. At each start count all starts
through it minus ends strictly before it. That count includes every
possible hit, even if it double counts some tag marks and even if
different hits need different rates within the slice. Its peak is
43 for 195623, attained at the second example above. For every other
file it is at most 40 ([bounds](envelope.txt)). Thus **195623 is
distinguishable** by the best score, yet it cannot supply the planned
coverage. The list of detections alone limits the test.

## Did either boat file verify the checks on A and B?

No. In each view use click 13 of the earlier row and click 1 of
the later row. There are 14 + 15 marks. S19A line 1 is the header.
At the settings selected outside the gap, neither file recovered
either position at 10 ms. Freeing the shift illustrates why two
close marks would be weak evidence even if found.

| File | View and lines | Boat pairs fitting both positions | Best total when both required |
| --- | --- | ---: | ---: |
| 195623 | A 2163, 2166 | 21 | 5/29 |
| 195623 | B 2451, 2453 | 20 | 5/29 |
| 165950 | A 2163, 2166 | 11 | 3/29 |
| 165950 | B 2451, 2453 | 19 | 4/29 |

This last calculation uses a **single free translation**, no rate
change, ±5 ms per mark, ordered matches and no reuse. The two required
edges restrict the translation to an interval. Check its start and
every new edge onset within it. Removing an edge cannot raise a
maximum. Between required positions the earliest feasible assignment
leaves the most room for later ones. The independent replay uses
dynamic programming instead.

With the C rate held at −200 ppm and a separate ±5 s allowance
around the predicted start for each tag there were zero compatible
pairs at ±5 ms per mark. These are diagnostic widths, not physical
limits. The camera origins alone put the A and B examples about
0.68 s apart. A clock on C cannot remove that uncertainty.
The [failed rule](../../theories/failed/boat-clock.md) leaves
the two direct paths unverified. No listener or caller is inferred.

### What if the two required matches can also change the clock rate?

**Post hoc sensitivity check.** Keep both required positions and
±5 ms per mark. Now allow one free translation and one continuous
rate for all 29 marks, with neither time rounded to the 0.1 µs grid.
Again use scaled boat time minus shift. As a diagnostic, ask for 18
of 29 including both positions, six ahead of all other files and
all reversals, in both views at the same rate limit. The two views
share the encounter.

Each entry gives the number of possible ordered boat pairs for the
two positions, then the best count out of 29 when both are required.

| File and view | Zero rate change | Up to ±200 ppm | Up to ±4000 ppm |
| --- | ---: | ---: | ---: |
| 195623 A | 21 / 5 | 25 / 6 | 106 / 6 |
| 195623 B | 20 / 5 | 23 / 5 | 108 / 6 |
| 165950 A | 11 / 3 | 16 / 4 | 84 / 6 |
| 165950 B | 19 / 4 | 24 / 5 | 86 / 6 |

Allowing a rate change adds many possible pairs. Even so, **no file
in either direction fits more than seven marks**. Another file,
115913, reaches seven in each view at the widest limit. A reversal
preserves the set of two-point spacings, so the pair count alone
cannot tell the direction. This result concerns detection lists,
not whether the hydrophone received the clicks.

[First calculation](affine.py) · [All scores](affine.txt)
· [Independent calculation](sweep.py) · [All scores by rate](sweep.txt)

For each possible partner of the first position, measure time
relative to that detection. The allowed translations for a hit
lie between two straight lines in the rate. A feasible collection
of hits has a closed, bounded intersection, so some vertex retains
all of them, even if the intersection is a single point. Check
every such vertex including both rate limits. Count distinct tag
marks. They are over 10 ms apart so one detection cannot serve two.
Check the winners directly against the complete detection list.
The second implementation fixes both partners, moves to each
lower boundary in turn and sweeps the compatible intervals of
rates there. Starts precede ends at exact contacts. All 144
combinations of view, file, direction and rate limit agree.

## Replay and credit

Python 3.12, NumPy 2.3.5, openpyxl 3.1.5. Use the original filenames
or point the three arguments at local copies. From the repository root,
with E and the input paths set as below, run without optimization.
No network or manual alignment is used.

```sh
E=experiments/boat-clock
set -- "$D/IPI_dataset.xlsx" "$D/s19a.csv" "$D/clall.txt"
python3 -IB "$E/test_clock.py"
python3 -IB "$E/check.py" "$@" | diff -u "$E/results.txt" -
for f in gap independent continuous envelope affine sweep
do
  python3 -IB "$E/$f.py" "$@" | diff -u "$E/$f.txt" -
done
```

[Independent implementation](independent.py) and [output](independent.txt).
Codex agents used separate bit masks for C and ordered dynamic programming
for both required marks. They reproduced both files, both C directions,
the fourteen ties and the forced totals. This checks the analysis on
the same data. A separate analyst tried the two required rows alone
and withheld those results until after the outside fit. There is no
independent encounter.

[check.py](check.py) pins all three SHA-256 values. Workbook times
are decimal strings of openpyxl cell values. We round the final
millisecond times to nearest with even ties. Parsing the stored XML
decimals directly changed the fixed-rate A score for control file
205819 from 18 to 19 and the upper search limit in 115913 by 1 ms.
Neither target file's decision changed. The two continuous examples
also hold with the source XML decimals.

* [S120](../../SOURCES.md#s120-dominica-pulse-intervals), Mevorach
  et al., [paper](https://doi.org/10.1038/s41598-025-23733-1) and
  [Project CETI workbook](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx).
  Gero and Mevorach collected observations. Use detection times
  on sheet F&U, not pulse spacings. Unfiltered detections can
  include echoes and unrelated clicks. Raw recordings are by request.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, [original coda table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Use original order and individual gaps outside the disputed rows.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques and the contributing tag teams,
  [cue rate supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377).
  Use sss on sw15_090c. These are event times, not raw receiver data.

Credit the Dominica Sperm Whale Project for field work. Separate
data permissions are unclear. No input tables or sound are included.
