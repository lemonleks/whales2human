# T-357 · Does a shorter reply invite a slower repeat?

**Inconclusive.** The short-reply group had no slow repeat in 21
development returns or two later returns. The equal-count group had
two in 35 and one in 12 respectively. No local matched pair survived.
We never reached the planned test of whether a subsequent matching
reply predicts a change of rhythm.

[PR #357](https://github.com/DenisSergeevitch/whales2human/pull/357) ·
[T02](shared-rhythm.md) · @ildarshidullin-png with OpenAI Codex.
Codex designed the comparison, ran it, investigated the missing
contrasts and independently implemented the selection and scoring.
The [plan](https://github.com/ildarshidullin-png/whales2human/commit/ba588564b980ba67aab6baa949c9d0ac58e35c88)
was public before this analysis. All recordings had been seen. This
is exploratory. The criteria below remained fixed.

## Why require two predictions?

If a reply with fewer clicks prompts a restatement, the first voice
might reproduce the same pattern with wider spacing. If the other
voice then matches that pattern, the first might move on. An ordinary
repeated rhythm can also slow down, particularly after a fast opening.
A fifth turn lets us test whether an apparent completion goes beyond
a simple return to normal speed.

[#302](https://github.com/DenisSergeevitch/whales2human/pull/302)
compared brief and longer interventions by absolute duration.
[#257](https://github.com/DenisSergeevitch/whales2human/pull/257)
examined type copying. Here “shorter” means **fewer clicks than the
preceding series**. This proxy cannot establish truncation, confusion,
clarity, receipt or communicative intent.

1. At the last marked click of B0 in consecutive A0 B0 A1, predict a
   slow repeat by A1 more often after shorter B0 than equal-count B0.
   A repeat preserves count and the distribution of time across gaps.
   Divide gaps by their sum and take half the sum of absolute differences
   between the two vectors. Require ≤0.10. A slow repeat also takes
   ≥10% longer with no decrease in the shortest gap.
2. Only following a shorter B0 and a slow repeat A1, extend the sequence
   by B1 A2. At B1's marked end, predict that A2 switches away from A1
   more often if B1 matched A1 than if B1 differed. Both match and
   switch use the same count and shape rule regardless of speed.
   A missing A2 cannot count as a switch.

The [filters](../../experiments/clarification-repeat/plan.md) require
each series to have ≥3 marked clicks and each pause to be 0.1–10 s.
No intervening starts are skipped. The forecasts condition on observed
returns. Identifying a complete boundary requires retrospective annotation.
We screen competing pulses within 2 ms and potential cross-role copies,
which could also exclude genuine close matches. The 250 ms lead check
cannot bound propagation time without source locations.

## Counts before matching

Each cell gives slow repeats / eligible three-turn sequences. Counts for
longer replies are a specificity check. Dates sharing recordings stay
together. No parameters were learned.

| Date | Fewer | Equal | More |
|---|---:|---:|---:|
| 2014-04-16 | 0/1 | — | — |
| 2014-04-24 | — | 0/4 | — |
| 2014-04-29 | — | 0/1 | — |
| 2015-03-02 | 0/18 | 2/17 | — |
| 2015-03-19 | 0/2 | 0/4 | — |
| 2015-03-26 | — | 0/8 | 0/1 |
| 2015-03-31 | — | 0/1 | — |
| **Development** | **0/21** | **2/35** | **0/1** |
| 2015-04-01 | — | 1/9 | — |
| 2015-04-07 | 0/1 | 0/2 | — |
| 2015-04-10 | — | 0/1 | — |
| 2016-04-12 | 0/1 | — | — |
| 2016-04-24 | — | — | 0/3 |
| 2016-05-12 | — | — | — |
| 2016-05-13 | — | — | 0/1 |
| **Later replay** | **0/2** | **1/12** | **0/4** |

Repeats at any speed were 11/21, 31/35 and 1/1 on development and
0/2, 12/12 and 4/4 later, respectively. No repeat met the symmetric
speedup rule. Removing 2 March leaves only three shorter replies and
no slow repeats in either development group. Omitting 1 April removes
the only later hit. Treating overlapping windows as independent trials
would overstate the evidence.

**Where the comparison failed.** Of 21 shorter cases, 13 had an equal
control in the same REC and A role, five also matched A's initial
count, four had A durations within a factor of 1.20 and zero were
also within 60 seconds by B's end. On replay one of two had a local
control and neither matched the count. No pair reached the disjoint
row requirement. The date-averaged paired difference and its omission
range are undefined. The minimum per step was 20 pairs on four dates
including five pairs with different outcomes. Neither a positive nor
a negative verdict on that comparison is justified.

The 250 ms lead check left 20 shorter and 30 equal on development,
2 and 7 later. Greedy disjoint windows left 16 and 29, then 2 and 7.
Shifting cue labels one place within segment, role and prior count
changed two development labels and none later. These checks and the
longer-versus-equal comparison all yielded zero matched pairs.

## Three examples and the missing fifth turn

* In [S19A](../../SOURCES.md#s19a-retagged-deployment) rows 3231–3233,
  a nine-click series returned after five clicks. Its duration grew
  from 357 to 400 ms and the shortest gap widened, but the normalized
  difference was 0.1085. This near miss stays a miss. Rows 64–66
  preserve shape after a shorter reply but speed up slightly.
* Rows 340–342 and 508–510 were slow repeats after equal counts.
  One sequence lost the required B role, the other failed the final
  pause criterion. Neither began with a shorter reply.
* Rows 2671–2675 on 1 April 2015 form the **only** full sequence
  after any slow repeat. There are five clicks throughout. A's durations
  were 337, 371 and 335 ms. B1 matched, and A2 kept A1's form despite
  speeding back up. Both B calls have a possible other-tag wearer
  match. This example falls outside step two because B0 was equal.
  It illustrates why a speed change alone cannot show stopping.

## Coverage and source uncertainty

| Successive stage | Development | Later | Birth |
|---|---:|---:|---:|
| Segments / series / marked clicks | 99 / 2423 / 13938 | 50 / 483 / 2717 | 17 / 5731 / 31367 |
| Usable A0 | 691 | 163 | 5185 |
| Usable A0 B0 | 210 | 51 | 988 |
| Next start missing | 2 | 5 | 1 |
| Wrong returning role | 64 | 9 | 720 |
| Failed return pause | 84 | 18 | 267 |
| Other return exclusions | 3 | 1 | 0 |
| Scored triples | 57 | 18 | 0 |
| Slow repeats after any B0 | 2 | 1 | 0 |
| Five turns after any slow repeat | 0 | 1 | 0 |
| Eligible step two | 0 | 0 | 0 |

Use [Assayag, Gero, Paradise and Diamant's S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging of Dominica Sperm Whale Project observations. A is the
putative wearer. B uses the same nonwearer Whale label in one REC.
Only one tag per date contributes cases. Other tags screen disputed A
credits or flag B by same-day, same-count gap agreement within 2 ms.
Only 1/35 and 8/12 equal-count B0s, and no shorter or longer B0s, had
such a flag. Coincidental matches and uncertain source paths remain
possible. The repository has an Apache 2.0 license, with no separate
dataset license assumed.

[Aluma et al. S05](../../SOURCES.md#s05-birth-encounter), Project CETI,
the Dominica Sperm Whale Project and the Haifa annotation team, is
one encounter on 8 July 2023. Use SegmentWhale within Recording only.
Article CC BY-NC-ND 4.0. No input files are included.

A post hoc check of the birth explains the zero. Of 1,274 complete
consecutive A B A triples before the other quality screens, none had
both pauses nonnegative. The largest of their smaller pauses was
−0.020 ms, too close to zero to infer physical overlap reliably.
Conversely, ignoring role requirements, 2,232 complete triples passed
both pause limits. Their label orders were AAA 1,607, ABB 621 and AAB
four. After scoring, we reproduced the [T-88 correction](../failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test).
At nanosecond rounding with touching endpoints counted as overlaps,
timing alone reconstructs all 5,731 `SegmentWhale` labels. This
explains why strict alternation is absent under the pause screen.
The birth zero provides no evidence about animals taking turns.
See [T-129](role-free.md) on the risks of timing-dependent labels.

## Human clarification control

The [human control](../../experiments/recheck-clarification-recurrence/README.md) by @SeiOkami with OpenAI Codex in [#5178](https://github.com/DenisSergeevitch/whales2human/pull/5178) compared annotated clarifications and plain replies in Map Task dialogues. It found one matched pair, against 30 required. The test does not estimate whether the timing rule distinguishes these reply types.

## Reproduce

Set `S19` to the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged `dswp-2014-2016-retagged-maor-2025.csv` and `S05` to the [S05](../../SOURCES.md#s05-birth-encounter) original `Haifa_annotations.csv`, both outside the tree. Python 3.14.7 standard library.

```sh
F=experiments/clarification-repeat
python3 -I experiments/birth_labels.py "$S05"
python3 -I "$F/repair.py" "$S19" "$S05" --details
python3 -I "$F/check.py" "$S19" "$S05"
```

[Analysis](../../experiments/clarification-repeat/repair.py) checks
the file digests, prints all exclusion counts, and lists source rows
including headers with `--details`. The built-in synthetic check
exercises successful matching and both fifth-turn outcomes separately
from observations. [Independent check](../../experiments/clarification-repeat/check.py)
reselects from the original CSVs, measures shared normalized gap mass
(≥90%) and reproduces all three observed slow repeats and zero primary
pairs. It also reports the birth timing diagnostic.

A decisive follow-up requires continuous recordings of independently
localized alternating voices on new dates, with both B0 counts close
in time after comparable A openings and enough observed A2s in both
B1 conditions. Check the boundaries against waveforms before scoring.
