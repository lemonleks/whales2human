# T02 · Close click timing and focal repetition

2026-12-29 · @SeiOkami with Codex · [#4967](https://github.com/DenisSergeevitch/whales2human/pull/4967) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/27b51b68dc6a70aadcdc13aac70eac0ee50728ba/experiments/s01-overlap-click-repair/plan.md) · [Replay](../../experiments/s01-overlap-click-repair/README.md).

**Unresolved.** Of 105 eligible overlaps on six spent dates, 91 come from the two dates with at least five cases in each proximity class. The plan requires three such dates.

| Proximity relative to nearby placements | Match next focal coda | Match preceding focal coda |
| --- | ---: | ---: |
| High | 18/28 | 19/28 |
| Low | 35/63 | 36/63 |

Giving the two dates equal weight, high proximity raised the next-match rate by 4.25 percentage points and the preceding-match rate by 5.71 points. The net was −1.47 points (0.00 and −2.93 on the two dates). The 10 ms comparison gave −1.72 points on two dates. Greedy disjoint selection gave −35.90 points across the three dates with both classes, including a date with only one low-proximity case. The [aggregate replay](../../experiments/s01-overlap-click-repair/result.json) gives the denominators and exclusions for all dates.

[#247](https://github.com/DenisSergeevitch/whales2human/pull/247) compared forward and backward matches after overlapping versus later entries. Here the comparison was entirely within overlaps, with nearby rigid placements preserving click gaps and the number of focal clicks inside the partner span. On 2 March 2015 the forward and backward counts were identical within each class, despite 57 eligible overlaps. The design therefore does not isolate repetition after close clicks on enough dates.

These annotation clocks measure arrivals at one recorder. Both the focal repeat and its preceding comparison depend on recorded marks, and the dense-click screen could exclude actual overlaps as well as duplicate credits. A new test needs independently separated callers, synchronized tags and continuous coverage so that source ambiguity and unmarked returns can be distinguished.
