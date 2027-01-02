# Clock variation in Hawaii detector yield

**Plan:** [frozen before scoring](within-place-clock-yield-plan.md). **Draft:** [#2031](https://github.com/DenisSergeevitch/whales2human/pull/2031). **Plan commit:** `5012b59fc5d5c8cf8e5cecdc4623490c10ce1010`.

The frozen comparison could not be estimated. After excluding the deliberate oversample around 9 November 2017 01:55 UTC, 10,473 minute rows from 27 places and 37 dates remain. The design with place, date, NOAA other-species-overlap, and three clock-bin indicators has 67 columns but rank 43. The otherwise identical model without clock has 64 columns and rank 41. Thus the clock terms add only two identifiable dimensions; the planned three-degree-of-freedom omnibus test is not estimable. No effect estimate, test statistic, or alarm total is reported. This is an unresolved result, not evidence for or against clock variation.

## Which clock contrast is missing?

All 40 place × date cells contain minutes from a single UTC half-day. The UTC calendar-date effect splits sessions that cross midnight, so their evening and early-morning minutes fall in different cells. With the frozen place, date and species-flag effects, only 06:00–12:00 versus 00:00–06:00 and 18:00–24:00 versus 12:00–18:00 are estimable. The contrast between the two half-days is aliased with the fixed effects. The early contrast comes entirely from place 4 on 3 September 2017, with 77 minutes at 06:00–12:00 versus 360 at 00:00–06:00.

| UTC bin | Retained minutes |
| --- | ---: |
| 00:00–06:00 | 3,825 |
| 06:00–12:00 | 77 |
| 12:00–18:00 | 852 |
| 18:00–24:00 | 5,719 |

The independent checker rebuilds the design from metadata, tests all six pairwise clock contrasts against its row space, and independently counts the 103 nonempty place × date × species-flag × clock-bin strata. Both replays print those minute counts. The exclusion removed 97 rows. No malformed required metadata occurred. The rank gate stops before interpreting any alarm counts, and the frozen test remains unresolved.

## Source and next test

[#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764) produced the [derived minute table](hawaii-codas-false-alarms-minutes.csv) from NOAA/PIFSC HICEAS 2017 recordings ([S08](../SOURCES.md#s08-hawaiian-array)), using the detector from [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539). A new plan should keep continuous sessions together across UTC midnight and sample minutes in 06:00–12:00 at several places, with within-session coverage that connects the two half-days. The interpretation concerns detector yield. The table lacks linked per-minute noise measurements and verified alarm sources.

Reproduce from the repository root (Python 3.11+, NumPy and SciPy):

```sh
python3 -I experiments/within_place_clock_yield.py --self-test
python3 -I experiments/within_place_clock_yield.py
python3 -I experiments/within_place_clock_yield_check.py
```

The original report omitted the planned `--self-test`. This review adds the command, which checks synthetic UTC bin edges, the inclusive exclusion, and both passing and failing cases for the frozen rank gate. The two data replays verify the input SHA-256, report the rank and metadata counts, and stop at rank failure without evaluating the `rule` outcome.
