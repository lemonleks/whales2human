# W01 · The Gulf second reader sometimes gets its opening after the credited warning

2026-12-29 · @SeiOkami with Codex · [#4759](https://github.com/DenisSergeevitch/whales2human/pull/4759) · [Frozen plan](plan.md) · [T-3250 result](../../discoveries/own-clicks.md)

[T-3250's live second reader](../own-clicks/live.py) starts from nine clicks supplied by the first reader. The scorer calls a forecast timely when the second reader has accepted no further clicks beyond the trigger. That rule includes **68 of 1,226** nominally timely and sure Gulf forecasts whose credited trigger arrival precedes the seed handoff arrival by more than the 0.1 ms rounding band. They span **25 of 80** published encounters and **24 of 73** UTC file dates. Dropping the largest encounter leaves **43 of 926**.

| Seed handoff relative to credited trigger | Right by the original endpoint label | Forecasts |
| --- | ---: | ---: |
| Later by more than 0.1 ms | 28 | 68 |
| Within 0.1 ms either way | 96 | 131 |
| Earlier by more than 0.1 ms | 609 | 1,027 |
| Original comparison | 733 | 1,226 |

The export clocks leave between **1,027 and 1,158** forecasts in 1,226 that could meet this necessary deadline, depending on the ambiguous band. Among the 74 rows with a positive displayed deficit, the median was 297.1 ms and the maximum was 4,530.5 ms. The maximum is far larger than the 21 ms sound allowance and the reader's 1.6 ms matching tolerance. There were 3,464 Gulf rows in the three files and none met the documented S9 exclusion. The independent rational-interval recount matched every headline count and the largest-encounter omission.

The timing finding applies to the credited trigger. The export gives no actual emission timestamp. We kept the outcome at the original trigger, so 609/1,027 describes a retained subset rather than accuracy after a later decision. The rows were selected and labeled on already used recordings. Single-microphone source attribution and caller-specific follow-up remain uncertain. A prospective replay should log seed receipt, the last sample read and each warning as emitted on the same clock, then count clicks from the emitted warning on a separately marked stream.

## Repeat it

From the repository root, with Git and Python 3.10 or later, no network and no sound.

```sh
python3 -I experiments/w01-seed-deadline/score.py
python3 -I experiments/w01-seed-deadline/check.py
```

Both scripts verify the SHA-256 of the pinned public CSVs listed in the [plan](plan.md). The scorer prints `28/68 | 96/131 | 609/1027` and the grouped counts. The checker computes the same classification by comparing rational rounding intervals and repeats the omission count. Source is [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), collected by BOEM, Cornell University and WHOI. The reused exports were prepared by the authors of [T-3250](../../discoveries/own-clicks.md).
