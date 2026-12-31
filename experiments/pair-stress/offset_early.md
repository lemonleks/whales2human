# A line fitted four hours earlier favours the shifted marks

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

**Post hoc.** We already knew the [15 local alternatives](cap.md#targeted-5-ms-alternative)
and the [offset comparison](offset-plan.md) when trying this check.
The [T-3278 follow-up by @ivanbaluta](../../theories/current/coda-clock-transfer.md)
([#4365](https://github.com/DenisSergeevitch/whales2human/pull/4365))
predicted differences in arrival time between tags from earlier
recordings. Applied here, its line misses A0/B0 by 222.212 ms
and A1/B0 by 0.258 ms. Across all 15 shifted pairs its largest
error is 3.402 ms rounded up.

## What information enters the line?

Use original [S19A](../../SOURCES.md#s19a-retagged-deployment),
31 March 2015, sw090a/b. Follow [the earlier plan](../coda-clock-transfer/plan.md)
and [its code](../coda-clock-transfer/run.py). Within each REC group
retain 4–41 clicks with a nonnegative start and every required gap
at least 15 ms. Require equal counts and corresponding gaps within
2 ms. Keep only links unique in both directions. Fit A start minus
B start by least squares on B start with an intercept, using only
35 pairs from group 001 and 48 from 002. Also try holding the median
difference in 002 or both groups fixed.

The target is in 004. Its first marks come over 14,404 s after the
last eligible early mark on each tag. None of 2164, 2165 or 2452
entered any of the 175 links of #4365, even in evaluation. The
earlier authors reported the same-day trend before this comparison.
Training has no target rows. The [main offset check](offset_check.md)
admits all these early A rows to its search pool, though its B
calibration rows are in 004. Both analyses reuse the same receivers,
encounter and annotations. No independent date tests the prediction.

## Which partners also fit?

Extend the onset prediction to each of the first 15 B marks on
2452. Compare the predicted A time to every one of 1,840 printed
A marks in the original deployment. For each row use TsTo, then add
successive positive ICIs up to nClicks or the first missing or
nonpositive gap. Keep duplicate marks, with no neighbour veto.
The intended partner of B ordinal j is ordinal j+1 on 2164,
starting at zero. Every other A mark is a rival. Count every
pair within each limit inclusive, allowing multiple hits per mark.

Use 100 ms from #4365 and an exploratory 5 ms tolerance motivated
by the earlier local alternative. Here 5 ms measures absolute
error from the prediction. No window is fitted on 004.

| Earlier fit | A0/B0 error, ms | A1/B0 error, ms | Shifted / rival pairs at 5 ms | Shifted / rival pairs at 100 ms |
| --- | ---: | ---: | ---: | ---: |
| Line | 222.212 | 0.258 | 15 / 0 | 15 / 22 |
| Hold 002 | 308.950 | 86.480 | 0 / 6 | 15 / 24 |
| Hold 001 and 002 | 311.900 | 89.430 | 0 / 4 | 15 / 24 |

At 100 ms the line admits another partner for 12 of 15 B marks,
though B0 still has only A1. Omit each eligible early B recording
in turn from the fitted pairs, including one with no links. Across
all ten refits A0/B0 misses by at least 220.233 ms. All 15 shifted
pairs stay within 4.116 ms with no rival at 5 ms. See the
[per-fit counts](offset_early.txt). The result depends on the
tolerance and model. The chosen alternatives used the target
itself, and arrival differences can include path changes. Neither
direct propagation nor physical click identity follows.

## Replay

Use D from the [main replay](README.md#replay). The only data
file needed here is `s19a.csv`, retagged by Assayag, Gero,
Paradise and Diamant (2026) from DSWP recordings. Separate table
terms unclear. No source rows included. Inspect [the pinned
helper](https://github.com/DenisSergeevitch/whales2human/blob/1c785e59f506f334f1600d5b87a2951601a38cfd/experiments/coda-clock-transfer/run.py)
before use. The [script](offset_early.py) verifies both SHA-256
digests and uses exact fractions for each decision. From the
repository root, with Python 3.12, run

```bash
set -eo pipefail
E=experiments/pair-stress
python3 -IB "$E/offset_early.py" "$D" experiments/coda-clock-transfer/run.py | diff -u "$E/offset_early.txt" -
```
