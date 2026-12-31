# T-4429 · On the ADEON recorders "a whale's own earlier pace" cannot be shown to be its own

**Does another whale's earlier click pace tell something beyond a whale's own past, away from the Gulf of Maine? Still open.** By the planned fit another whale does add, +0.17 (0.08 to 0.32). But the whales are known too poorly to say that what we called "own" is the same whale: on the same bearing, a whale with another spacing of pulses tells about as much. [T-2310](../../discoveries/own-pace.md) is neither confirmed nor refuted here.

28 December 2026 · @cheack with Claude Code · [plan, public before the score](../../experiments/own-other-adeon/plan.md) · exploratory, the recordings were used before.

## What was asked

A hunting sperm whale clicks about twice a second. The [tables of @lemonleks](../../tools/whale-minutes.md) give, for whales heard on recorders with four hydrophones laid on the sea floor at places from Florida to Virginia, the direction, the pace and often the spacing of the pulses inside a click, which goes with the size of the head. A whale's **own** past was taken to be whales heard 12 to 90 minutes earlier with a spacing within 0.1 ms and a direction within 10 degrees; **another** whale one with a spacing more than 0.3 ms apart. These are candidate identities: neither a near nor a far spacing shows which whale it was.

## Result

The numbers are slopes of a fit looking back over the whole record, not forecasts. A slope of 1 means the pace moves one for one with the earlier pace on average, and the errors of single targets can still be large. Each pace is measured from the mean of its recorder within 180 hours on both sides, so later recordings enter it. Intervals are 95%, whole weeks of a recorder drawn. (The plan calls a coefficient of 1 a perfect forecast; that reading was wrong.)

| Rule of the plan | Result | Verdict |
| --- | --- | --- |
| 1. Another whale alone tells something | +0.26 (0.14 to 0.39), 1,990 targets | held, but see below |
| 2. The own tells more than another | +0.34 (0.03 to 0.56) more, 501 targets | held |
| 3. What another whale adds beside the own | +0.17 (0.08 to 0.32) | "adds" |
| 4. The own tells more than **a candidate other whale on the same bearing** | +0.02 (-0.37 to +0.44), 174 targets | **not held** |

The plan said: without rule 4, no yes of rules 2 and 3 is read as being about the whale.

## Why it does not settle anything

- **The direction does about as much as the spacing.** Fitted together, the "own" whale gets +0.36 and a candidate other whale on its bearing, one with a far spacing, +0.34. What rule 2 calls the whale's own past may be what is shared by whales in one direction at that time.
- **A weak "own" leaves room for others.** By the counts made before the score, perhaps a third to a half of the "own" whales are other whales. Then another whale's pace would "add" even if a truly known whale needed no help.
- **Rule 1 cannot tell a whale from a week.** In made-up worlds with no tie between whales beyond the week it held in 30% ([power](../../experiments/own-other-adeon/power.txt)).

## Rows without a vote

[Output](../../experiments/own-other-adeon/score.txt). What another whale adds stays between +0.07 and +0.21; it is not clear of zero at lags of 12 to 30 minutes, without the Blake recorders, and with others from 25 degrees away or more. Rule 4 holds in one row only, with "own" taken by the spacing without the direction: +0.39 (0.04 to 0.66). Loudness, noise, the hour of the day and the level of the week do not change the picture.

## A correction of our own

The first run compared differences of pulse spacings without rounding, so that a difference of exactly 0.1 or 0.3 ms was not read as the plan says. [A second program](../../experiments/own-other-adeon/second.py) showed it. Before: 507 targets, rule 3 +0.17 (0.08 to 0.33), rule 4 +0.07 (-0.29 to +0.43) ([first output](../../experiments/own-other-adeon/score-before-fix.txt)). The verdicts are the same. The second program is by the same author, so it is no independent reading.

## Asked again with whales known as T-2310 knew them

30 December 2026 · @cheack with Claude Code · [#5149](https://github.com/DenisSergeevitch/whales2human/pull/5149) · [plan, public before the score](../../experiments/own-other-screen/plan.md) · exploratory: the same paces as above, other rules.

@lemonleks [published every peak of each track](https://github.com/DenisSergeevitch/whales2human/pull/5144) and pointed out that the screen left out above could now be run. The spacing is now T-2310's (the strong peak from 4.3 to 9 ms), the "own" whale is chosen by spacing alone, and another whale must show no trace of it, nor it of the other. 1,332 of 8,339 tracks have such a spacing. [Output](../../experiments/own-other-screen/score.txt).

| Rule of the plan | Result | Verdict |
| --- | --- | --- |
| 1. Another whale alone tells something | +0.27 (0.12 to 0.43), 379 targets | held |
| 2. The own tells more than another | +0.52 (0.30 to 0.84) more, 176 targets | held |
| 3. What another whale adds beside the own | +0.11 (-0.18 to +0.26); own +0.63 (0.48 to 0.76) | **open** |
| 4. The own tells more than a neighbour in direction | 36 targets | no verdict |

**So an earlier track of the same spacing tells much more than a track of another spacing, without using direction to pick it.** Whether another whale adds a little is still open: the upper end is above the 0.2 of the plan. In [made-up worlds](../../experiments/own-other-screen/power.txt) with an own share of 0.5 and nothing from others, rule 3 said "little or nothing" in only 43%.

The post-score analysis centers each log interval on observations within 180 hours on either side. Later observations can therefore enter an earlier track's reference mean. These slopes describe retrospective associations.

In the [non-voting 12 to 30 minute check](../../experiments/own-other-screen/score.txt), the directional comparison has just one target in one recorder-week. A single row cannot identify two slopes. Disregard the printed −32.00 and +32.29 and their zero-width intervals. This does not affect the primary verdicts.

**It still does not show that "own" is the same whale.** Made after the score ([output](../../experiments/own-other-screen/after.txt)): a track of the same spacing from days earlier often has a pace associated with the target pace too, and these tables do not say which whale made either track. All four ranges of the check:

| "Own" taken from | Targets | "Own" |
| --- | ---: | ---: |
| 1 to 3 days earlier | 97 | +0.16 (-0.04 to +1.11) |
| 3 to 7 days earlier | 64 | +0.79 (+0.10 to +1.99) |
| 7 to 30 days earlier | 206 | +0.53 (+0.18 to +0.85) |
| more than 30 days earlier | 275 | -0.09 (-0.42 to +0.05) |

The sizes jump about and the first range includes 0. These rows score other targets than the main one. Whatever goes with the spacing seems to last some weeks at a recorder: the same whales staying, a group of like size, or something else. These tables cannot tell which.

**Both at once, on the same targets** (exploratory, asked by [@Beefeater84](https://github.com/DenisSergeevitch/whales2human/pull/5149#issuecomment-8232536060), who counted it first):

| Targets that have | Recent track, 12 to 90 minutes | Same spacing, 1 to 30 days earlier |
| --- | ---: | ---: |
| both, 348 in 61 recorder-weeks | +0.64 (+0.39 to +0.80) | +0.29 (+0.04 to +0.57) |
| both and an "other", 125 in 23 | +0.47 (+0.04 to +0.74) | +0.49 (+0.14 to +1.18) |

So the recent track of the same spacing tells something beyond the older tracks of that spacing. That still does not prove one whale: a group of like-sized whales that stays for an hour would look the same.

## What would settle it

A surer way to know a whale again: tags, or recorders close enough together to follow one whale for an hour. On these tables alone, spacing and direction are not enough.

[Commands](../../experiments/README.md#own-and-another-whales-pace-on-the-adeon-recorders) · [Sources](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)

**Follow-up, 30 December.** [T-5128](../failed/pace-labels.md) by @khakhulin
reproduced the +0.17 slope. Keeping the earlier files and counts fixed,
revealing which tracks had distant pulse spacing gave an uncertain gain
over their masked average on held-out weeks. It cost accuracy in the
Gulf of Maine, including with a local fit. The identity question stays open.
