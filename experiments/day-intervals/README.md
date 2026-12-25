# T-2716 · When two days carry half the weight, our 95% intervals hold the truth in 83 to 93% of cases

**The intervals on four pages about hunting whales are too narrow.** They draw whole days again. But a few busy days carry the weight, so 24 to 54 days count like 3 to 16. In made-up worlds with the real days and weights the "95%" interval held the truth in 82.8 to 93.3%.

**Widened until it holds it in 95%, one planned result no longer clears zero:** the shared course of 2019-2020, +0.17, from (0.06 to 0.26) to **(−0.01 to 0.32)**. The other findings keep their sign. The shared course itself stands, since the season 2017-2018 holds by a wide margin.

@cheack with Claude Code (Opus 5.6) · 2026-12-24 · [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716) · [Plan](plan.md), public before the score · No new whales

## Result

| Finding | Days, like equal ones | Published | Widened | Leaves out 0 |
| --- | ---: | ---: | ---: | --- |
| [Shared course](../../discoveries/shared-course.md), 2017-2018 | 26, 3.3 | +0.42 (0.35 to 0.52) | (0.30 to 0.58) | yes |
| **Shared course, 2019-2020, planned** | 31, 5.8 | +0.17 (0.06 to 0.26) | **(−0.01 to 0.32)** | **no longer** |
| [Side by side](../../discoveries/side-by-side.md), 2019-2020 | 25, 5.8 | −0.50 (−0.60 to −0.28) | (−0.67 to −0.13) | yes |
| [Shared depth](../../discoveries/shared-depth.md) less strangers, 2017-2018 | 24, 2.9 | +0.23 (0.16 to 0.57) | (0.12 to 0.80) | yes |
| The same, 2018-2019 | 37, 9.8 | +0.42 (0.20 to 0.65) | (0.10 to 0.75) | yes |
| The same, 2019-2020 | 26, 5.4 | +0.14 (−0.13 to 0.55) | (−0.29 to 0.84) | no, as before |
| [Neighbours and the next two minutes](../../discoveries/group-keeps-course.md), beside own movement | 54, 16.2 | +0.23 (0.14 to 0.32) | (0.11 to 0.35) | yes |
| And beside the older course | 54, 16.2 | +0.10 (0.05 to 0.16) | (0.03 to 0.18) | yes |
| And beside the pooled course | 54, 16.2 | +0.01 (−0.03 to 0.06) | (−0.04 to 0.07) | no, as before |

A stricter formula for few days (t with Satterthwaite's degrees of freedom) agrees except for the depth of 2017-2018, (−0.33 to 0.78). With three effective days it is far too wide: it held the truth in more than 99% of worlds.

No published verdict is reversed. The tests were planned with the drawn interval and passed as planned.

## Checks after the score

- **The range fault is not the reason.** The corrected table of [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) gives +0.20 (0.07 to 0.31) for 2019-2020, widened (−0.01 to 0.38).
- **One vote a day helps, but is not free of it.** With 25 such days the interval held the truth in 90 to 92%, with 87 in about 93%. So we widened our own numbers too ([output](after.txt)). They keep their sign, except the shared course of 2017-2018 at Blake Escarpment alone in [#2711](https://github.com/DenisSergeevitch/whales2human/pull/2711): +0.29, from (0.05 to 0.50) to (−0.01 to 0.55).
- **A second program** that shares no code gives 88.2 and 83.4% for the course of 2019-2020, and 97.4 and 94.8% with the wider arms ([output](recount.txt)).

## What to use

When days have unlike weights, print how many equal ones they are worth: (sum of weights)² / sum of squared weights. Below about 15, widen the interval with `factor` of [`cover.py`](cover.py), which needs only the weights, or give every day one vote. Choose before the score.

## Limits

- Days are taken as independent. Days in a row may hold one group. Then even the widened interval is too narrow.
- The factor is set by the worst of six kinds of made-up days. If real days are kinder, it is too wide. For bell-shaped days it holds the truth in 97.5 to 98.7%.
- The factor itself comes from drawn worlds, so its last digit is not firm. An end as close to 0 as −0.01 means "at the edge", not "refuted".

## Replay

Python 3.11 or later. `cover.py` and `after.py` need numpy (2.5.5 used). No audio or downloads.

```sh
python3 -I experiments/day-intervals/cover.py --check
python3 -I experiments/day-intervals/cover.py --score
python3 -I experiments/day-intervals/recount.py
python3 -I experiments/day-intervals/after.py
```

Each takes under half a minute. Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt), [after](after.txt). The last line of `after.txt` needs `experiments/adeon/corrected/heading-windows.csv` of #2272 as an argument. `depth.py` is the program of [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713), copied without a change.
