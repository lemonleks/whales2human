# Timing stays below 90% after accounting for repeated views

The [planned sensitivity check](bviews-plan.md) grouped 260 confirmed held views into 131 components, including 129 pairs and two singletons. The 13 overlapping views cover seven groups. Timing issued on nine groups. Picking one issued view per group yields six or seven exact results, below 90% even with favorable choices.

| Rule | Exact / issued views | Equal group weight | Exact / issuing groups, range | Issue vs hold conflicts | Exact vs wrong conflicts |
|---|---:|---:|---:|---:|---:|
| Timing | 12/17 | 72.22% | 6–7/9 | 0 | 1 |
| Pulse | 7/23 | 30.43% | 5/17 | 11 | 0 |
| Count | 0/4 | 0% | 0/2 | 0 | 0 |
| Shortest gap | 10/11 | 91.67% | 5–6/6 | 0 | 1 |

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the shortest gap falls below 90% as well. It gets 10 of 13 issued views, and 78.57% with equal weight of groups. Timing gets 12 of 19 and 65.00%, so the title stays.

Each view has weight one over group size. Timing has 6.5 weighted exact calls out of nine weighted issues. The timing conflict occurs on sw119. As an additional diagnostic, comparing unordered click-index partitions directly found no conflicting references. Issued partitions differed within one group for timing, one for shortest gap and three for pulse. Different pulse choices could both be wrong.

Run `python3 -IB experiments/over-pulse/bviews.py PATH_TO_RETAGGED_CSV`. An optional second argument locates [blind.py](blind.py). [Counts](bviews.csv) reuse the [blind decisions](blind-plan.md) and [previous clock convention](views.py). No component mixed classes, repeated a tag or spanned more than 0.3 seconds. Proximity is a proxy for shared evidence. These groups do not establish independent events or callers. See [S19A credits](../../SOURCES.md#s19a-retagged-deployment).
