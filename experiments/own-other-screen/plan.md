# Plan: T-4429 again, with whales known as T-2310 knew them

30 December 2026 · @cheack with Claude Code. Written before any pace was set against any other pace under these rules. **Exploratory: the same paces were scored under other rules in [T-4429](../../theories/current/own-other-adeon.md).**

## Why

[T-2310](../../discoveries/own-pace.md) (@abarsegov) found at the entrance of the Gulf of Maine that a whale's own earlier pace foretells its pace and another whale's adds little or nothing beside it. [T-4429](../own-other-adeon/plan.md) asked the same further south and stayed open: its "own" whales were too poorly known. It took the spacing of the pulses from the tallest peak and left out T-2310's screen for a trace of the other's spacing, because the [whale tables](../../tools/whale-minutes.md) held one peak only. @lemonleks has since published every peak of each track and [suggested this check](https://github.com/DenisSergeevitch/whales2human/pull/5144#issuecomment-8223188782) (reply under that comment).

**Question:** with T-2310's own way of knowing a whale, does another whale's earlier pace add beyond the whale's own on these recorders?

## Input not yet in the repository

`experiments/whale-minutes/peaks.csv.gz` of [#5144](https://github.com/DenisSergeevitch/whales2human/pull/5144) by @lemonleks, not merged, at commit `75ac2d6ff7b8ff3bf9cf2aab4913013fa4a6bd67`, SHA-256 `4e36137fca4b698637db1eeb54fa2427499036663cdb5123cb511bef5c3b499b`. The program refuses another file. It is not copied into this branch:

```sh
git fetch origin pull/5144/head
git show 75ac2d6ff7:experiments/whale-minutes/peaks.csv.gz > /tmp/peaks.csv.gz
```

All else is committed: `whales`, `recordings`, `days.csv`.

## Rows

As in [T-4429](../own-other-adeon/plan.md): recorders whose name begins with BLE, CHB, HAT, JAX, SAV, VAC, WIL2017, WIL2018 or WIL2019; a track kept if its day is not marked `other`, `fit` 70 or more, `uneven` at least 0.5 and below 10, `steady` 60 or more, with an `interval`. Time is the start of the recording. Pace is the natural logarithm of `interval` less its mean over kept tracks of the recorder less than 180 hours away. Week is hours since 2017-01-01 UTC divided by 168, rounded down, per recorder.

## Knowing a whale

- **Spacing:** the column `by_2310` (T-2310's rule: the tallest peak from 4.3 to 9 ms, at least 12 times the scatter and twice the next). A kept track without it has no spacing.
- **Earlier:** more than 12 and less than 90 minutes before the target, same recorder.
- **Own:** spacings less than 0.1 ms apart. **Any bearing**, as in T-2310. This is the change that matters most after the spacing: T-4429 also asked for 10 degrees or less.
- **Other:** spacings more than 0.3 ms apart, and neither track shows a trace of the other's: no peak between 4 and 9.3 ms, within 0.12 ms of the other's spacing, that is at least 4 times the scatter and at least 0.15 of its own spacing's peak height.
- **Neighbour in direction:** an other whose bearing is at most 10 degrees away.

`peaks.csv.gz` gives peaks to three decimals and heights to one, on whales followed at 16,000 samples a second. T-2310 read its own peaks from the sound at its recorders, so the method is the same rule on another program's curves.

## Rules

As in T-4429, unchanged: least squares without a constant, every target once, whole recorder-weeks drawn, 4,000 times, seed 0, 95% from percentiles. No verdict under 80 targets or 10 recorder-weeks.

| | Holds if |
| --- | --- |
| 1. Another whale alone tells something | its coefficient lies above 0 |
| 2. The own tells more than another | own less other above 0 |
| 3. What another whale adds beside the own (**the question**) | lower end above 0: **adds**. Upper end below 0.2: **little or nothing**. Else open. No verdict if rule 2 fails |
| 4. Own less a neighbour in direction | above 0 |

**Expected:** 2 holds, 3 includes 0. **What would fail:** rule 3 "adds" would say that T-2310 does not carry over even when whales are known its way.

## Counts seen before writing (no pace compared)

8,339 paced tracks, 1,332 with a spacing. Targets with own and other: 176 in 32 recorder-weeks. With own and neighbour in direction: **36**, under the floor of 80. **So rule 4 will have no verdict**, and the rival "what looks like own is the direction" is met only by not using direction to choose the own. I counted first with T-4429's bearing limit on the own (92 and 21 targets) and then dropped it, to follow T-2310 and before any pace was compared.

## Without a vote

Own within 10 degrees; no trace screen; lags of 12 to 30 and 30 to 90 minutes; own within 0.05 ms; without the Blake recorders; every recorder-day with the same weight; loudness and noise taken out; the recorder-week's mean taken out in place of the 180 hours; the clock hour's mean taken out.

## Power, before the score

`python3 screen.py power PEAKS`: T-4429's shuffle of paces within recorder-weeks and made-up shares (own, other) = (0, 0), (0.5, 0), (0.5, 0.1), (0.5, 0.25), 500 worlds each, 1,000 draws. Read with T-4429's caution: the shuffle keeps what one week shares.

## What it cannot say

No whale is known for sure; two whales of one size have one spacing. A retrospective slope is no influence.
