# T-2642 · How large an effect of one whale's call on another's next move can still be hiding?

**It depends on the act.** Many tests here ended with "not shown". We asked what size of effect the open recordings still allow after a coda, a short group of clicks used as a call.

| What another whale does after a coda | As often as in like moments without a call | It may still be up to | Planned verdict |
| --- | ---: | ---: | --- |
| **Goes down** from the surface, within 2 min | 0.09 times (1 dive, 6 expected) | 0.7 times | a doubling is excluded, **but see below** |
| **Turns sharply**, within 30 s | 1.2 to 2.5 times | 3.5 times | five times is excluded, a doubling is not |
| **Swims harder**, within 30 s | 1.6 to 3.6 times | 5.3 times | the recordings cannot tell |
| **Comes up** from depth, within 2 min | no estimate | no limit | the recordings cannot tell |

**What to believe now.**
1. Off Dominica a whale at the surface hardly ever begins a dive in the two minutes after another whale's coda (once in 135 minutes), so a coda is not a common signal to dive now.
2. That holds for whales that are themselves in the conversation. For a listener that had been silent, and for coming up from depth, these recordings are too few to exclude even a strong answer.
3. Whales turn and work harder around codas, but in the seconds just before a coda no less than in those just after it, so this looks like a lively mood and not like an answer.

**What was known and what is new.** That whales hardly dive after a coda was already found in these recordings, by [T-1577](next-move.md) (1 of 61 departures came within a minute of a coda) and [T-1606](../failed/silence-before-leaving.md). [T-128](../failed/voice-quorum.md) saw no dive after two or more callers either, but only 0.7 were expected. New is the upper limit for each act, tried on planted answers first.

**Exploratory.** All recordings were used before. No progress check moves.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2642](https://github.com/DenisSergeevitch/whales2human/pull/2642) · 24 December 2026 · [plan, public before the score](../../experiments/largest-hidden-effect/plan.md) · [output](../../experiments/largest-hidden-effect/output.txt) · [later checks](../../experiments/largest-hidden-effect/after.txt) · [checks after review](../../experiments/largest-hidden-effect/after_review.txt) · follows [T-1577](next-move.md), [T-1606](../failed/silence-before-leaving.md), [T-128](../failed/voice-quorum.md), [T-970](../../experiments/listener-power.md), [T-1816](../failed/heard-codas-next-move.md), [T-1667](listener-map.md)

## How we measured

21 tags on at most 15 different sperm whales off Dominica, 14 dates in 2014 to 2016, 2,319 codas that the table gives to a whale other than the wearer. For most of them we do not know which whale called, only that it was not the listener.

For each act we count how often it starts in the time after a coda, and in **like moments** of the same whale on the same day: at a like depth, and for dives about as long since the last one, for turns and effort also whether it was going up, down or level. We do this twice: with like moments of the whole day, and only with those near other codas, because a talking group may be in a special mood. **The limit is the larger of the two upper ends.** A sharp turn or hard swimming is one of the top 5% of that whale's own moments.

**The limits were tried first** on codas moved to false times, with answers planted. The larger limit lay below the truth in at most 5% of tries, also when codas near the surface were missing or when a mood made acts rarer.

**Why 2 and 5 times.** Elephant families leave after the sound of angry bees about 3.5 times as often as after noise ([King et al. 2007](https://doi.org/10.1016/j.cub.2007.07.038)), 9 times if counted as a rate. Meerkats leave a patch 1.5 times as often after move calls ([T-2406](meerkat-control.md)). So 5 stands for an alarm that nearly all obey, 2 for an ordinary answer.

## Result

| Act | Seen after a coda / expected, *day* | Ratio, *day* (95%) | Seen / expected, *near codas* | Ratio, *near codas* (95%) | The same time **before** a coda, *day* |
| --- | ---: | ---: | ---: | ---: | ---: |
| Goes down | 1 / 6.0 | 0.09 (0 to 0.72) | 1 / 6.1 | 0.08 (0 to 0.61) | 9.1 (5.4 to 15.3) |
| Turns sharply | 150 / 88.6 | 2.48 (1.79 to 3.45) | 130 / 118.4 | 1.24 (0.86 to 1.78) | 3.7 (2.4 to 5.7) |
| Swims harder | 135 / 63.6 | 3.58 (2.42 to 5.30) | 119 / 97.9 | 1.56 (1.07 to 2.29) | 4.1 (2.7 to 6.4) |
| Comes up | 2 / 1.9 | no upper end | 0 / 0 | none | 1.6 (0.07 to 115) |

**Not all four rows are equally well checked.** @siriusfreak [rebuilt](https://github.com/DenisSergeevitch/whales2human/pull/2642#issuecomment-8037652055) *goes down* and *comes up* from the text of the plan and got the same. For turns and effort the text left steps open, and other readings gave 134 or 173 turns and 121 moments of effort. So 3.45 and 5.30 have been replayed, not rebuilt independently. The steps are now [written out](../../experiments/largest-hidden-effect/plan.md#notes-added-after-the-score-24-december-2026), and a program written from them gives 150 / 88.6 and 135 / 63.6 ([output](../../experiments/largest-hidden-effect/from_note.txt)).

"Expected" is what the same acts would give if codas made no difference. It counts the acts after codas too, so it is not the usual rate.

**For "goes down" only the *day* comparison counts.** Of its 24 comparison dives *near codas*, 21 came in the two minutes before a coda. The whale leaves, and the table begins to list codas. So 0.61 does not confirm 0.72. Without those two minutes:

| Goes down, without the 120 s before a coda | Seen / expected | Ratio (95%) |
| --- | ---: | ---: |
| *Day* | 0 / 2.3 | 0 (0 to 1.6) |
| *Near codas* | 0 / 0.5 | 0 (0 to 11) |

By day a doubling stays excluded, with little to spare. Near codas nothing can be said.

In plain numbers, per 100 windows after a coda and in like moments of the day:

| Act | After a coda | Without one |
| --- | ---: | ---: |
| Goes down, 120 s | 1.5 | 9.8 |
| Turns sharply, 30 s | 44 | 37 |
| Swims harder, 30 s | 38 | 15 |

## "Swims harder" passed as a rise. We withdraw it

By the letter of the plan a rise is shown: both lower ends are above 1. **It does not mean an answer.**

- **It is as strong before the coda** as after it: 4.1 against 3.6 times over the day, 1.8 against 1.6 near codas. For turns it is 3.7 against 2.5 and 2.1 against 1.2.
- **Part of that is built in.** Codas follow each other closely, so about three quarters of the seconds before one coda are also after another. With each second counted on one side only, the picture stays: the excess before a coda is at least as large as after it.

| Within 30 s, against like moments of the day away from codas | Only after a coda | Only before a coda | Both |
| --- | ---: | ---: | ---: |
| Turns sharply | 1.8 (0.8 to 4.2) | 5.1 (2.4 to 10.6) | 3.1 (2.2 to 4.5) |
| Swims harder | 2.1 (1.3 to 3.3) | 3.6 (1.9 to 6.8) | 4.7 (3.1 to 7.3) |

- **Our rule cannot tell the two apart.** Made-up whales that never answer, but work harder for 30 to 60 s on both sides of a coda, pass it in 82 to 100% of tries. We had only tried moods of 10 minutes before the score.
- **At the first coda after two silent minutes nothing rises** (chosen after the score, 57 codas, 11 dates):

| First coda of another whale, 30 s | Acts after | Acts before | After / before (95%) |
| --- | ---: | ---: | ---: |
| Swims harder | 14 | 16 | 0.88 (0.55 to 1.39) |
| Turns sharply | 16 | 25 | 0.65 (0.27 to 1.55) |

On false times this interval holds the truth in 94 to 99% of tries. It speaks against a doubling just after the first coda, but we chose it after seeing the result.

## "Goes down": why the low number is not a reaction either

- **Whales in a conversation stay up, whoever calls.** Most of these moments come while the listener itself is calling. After its own coda, with no other whale calling, it also did not go down (0 seen, 0.9 expected).
- **For a silent listener we cannot tell.** If it had not called for two minutes, 0 dives were seen and 0.9 expected in 37 minutes. The limit is then **4.7 times** the like moments of the day. If we also ask that it does not call in the next two minutes, it is 9.6.
- **The limit compares with like moments, not with the same conversation without that coda.** A coda that raised diving from almost never to rarely would not be noticed.
- **The quiet begins minutes earlier.** [T-1606](../failed/silence-before-leaving.md) (@kateryna-che) asked this of the same tags: no whale left within a minute of another whale's coda (0 of 18 rests, 4.4 by chance), but codas were also rare one to five minutes before leaving (2 rests, 7.0 by chance) and after coming up. A call that holds a whale for a minute does not predict that. A conversation in the middle of a rest does.
- **Codas often begin just after a whale leaves.** That is the 9.1 before a coda. It is partly made by the table, which lists few codas while the wearer is at the surface, and was [known](hush-then-call.md).

## We tried to break it

All chosen after the score, [output](../../experiments/largest-hidden-effect/after.txt), last row and caller counts in [this one](../../experiments/largest-hidden-effect/after_review.txt).

| Change | Goes down, upper end | Turns, upper end | Swims harder, upper end |
| --- | ---: | ---: | ---: |
| As planned | 0.72 | 3.45 | 5.30 |
| Codas that only the companion's own tag lists are added | 0.90 | 3.19 | 4.24 |
| Dates up to three days apart count as one | 0.72 | 3.62 | 5.02 |
| No coda of the listener's own in the window before or after | **24.8** | 3.46 | 5.30 |
| The animal is the unit and not the date | 0.72 | 3.82 | 5.24 |

- **The limit 0.72 treats dives as independent.** The plan's allowance for differences between dates needs ten acts seen, and here there is one. With one date left out the upper end is at most 1.03, with one animal left out at most 1.04 (*day*). The 135 minutes lie in 35 stays near the surface, and five of them hold a third.
- **Caller known.** The plan asked for the same coda on the caller's own tag, with all gaps alike. **Our program did not check the gaps**: it took any coda of another whale within 3 s. Both counts:

| Caller wears a tag, 4 dates with an expected act | Codas | Turns sharply | Swims harder |
| --- | ---: | ---: | ---: |
| By the rule of the plan | 160 | 1.7 (1.0 to 2.8) | 2.1 (1.1 to 3.9) |
| As the program did | 223 | 1.4 (0.8 to 2.3) | 2.3 (1.2 to 4.1) |
| As the program did, and the caller did not do the same act | 91 and 117 | 0.9 (0.4 to 2.0) | 1.9 (0.8 to 4.1) |

Too few for going down (0.5 or 0.7 expected). No verdict uses these rows.

- **Longer and shorter times.** Going down within 5 minutes 0.19 (0.05 to 0.56). Turns within 10 s 2.5, swims harder 3.5.

## Not covered

- **Stops hunting.** Codas are hardly listed while a whale hunts. Off Hawaii, pauses in clicking after a coda were seen in 71 of 451 cases against 74.9 expected ([#2256](https://github.com/DenisSergeevitch/whales2human/pull/2256), open).
- **Closes in.** No open recording gives the distance from a caller to a tagged listener second by second.
- **Whales deeper than 400 m.** Only 1 of the 2,319 codas is listed there ([T-1653](../../experiments/listing-share/README.md)), and that is where coming up begins. More tags of this kind help slowly: about 112 dates before the limit falls below 5 in most tries. Codas have to be marked during the deep part of dives.

## What new tags must bring

- **For going down:** listeners that had been silent. 14 dates gave 0.9 expected dives. If nobody answers and dives are independent, 28 such dates (1.8 expected) would bring the limit below 5 in 89% of cases, 45 dates (2.9) in 99%, and 90 dates (5.8) would bring it to about 2.3. This is arithmetic for the *day* comparison, not a trial, so take it as the least.
- **For turning and effort:** first codas after a silence, with the caller known. More dates of long conversations only measure the mood better.

## Limits

- **The average listed coda.** A strong answer to a rare kind of coda, or by few whales, is diluted. Ten times as often after one coda in ten looks like twice.
- Whales of a few families on one coast. Nothing about males off other coasts.
- One date, 2 March 2015, holds 36% of the expected dives.
- **The same whales return.** Four of the 15 names in the table carry tags on two or three of the dates, so 14 dates are not 14 sets of animals.
- 157 codas on 133b were left out, because its column for the wearer (`Focal`) is empty. Another column (`Whale`, 2 or 3 in every row) suggests that all are of other whales. With them, *day*, goes down is 0.09 (0 to 0.70) and comes up 0.33 (0.01 to 5.8) on two dates, still "cannot tell".
- One tag (114a) lists no coda of another whale.
- The program's lines "usual: … in 100 windows" in the output include the acts after codas and are wrong as a usual rate. The [table above](#result) replaces them.
- Nothing here shows a cause.

## Checks

A [second program](../../experiments/largest-hidden-effect/check.py) by the same agent, written from the plan with its own reader, gives the same seconds, acts, expected numbers and ratios ([output](../../experiments/largest-hidden-effect/check.txt)). It does not repeat the intervals.

**Review.** A second agent of the same model wrote [its own program](../../experiments/largest-hidden-effect/review_check.py) from the text of the plan ([output](../../experiments/largest-hidden-effect/review_check.txt)). Its exact limits do not have our allowance for dates. *Day*: goes down 0.09 (0 to 0.72), the same. Turns 2.41 against our 2.48, swims harder 3.74 against 3.58. No verdict changes. It also [tied codas to the starts of dives](../../experiments/largest-hidden-effect/review_artefact.py), as the table does, with nobody answering: the larger limit lay below the truth in 4% of tries ([output](../../experiments/largest-hidden-effect/review_artefact.txt)).

Outside our own agents, @siriusfreak rebuilt two of the four rows, as said under the first table.

## Corrections

24 December 2026, after that review. No planned number and no verdict changed.

- **Goes down.** The first version showed 0.61 *near codas* as if it confirmed 0.72. It hardly tests anything.
- **Credit.** T-1606, T-1577 and T-128 were missing here, and T-1606 in the plan.
- **Whales.** We had written "21 sperm whales". They are 21 tags on at most 15.
- **Before and after.** The overlap of the two windows was not stated.
- **Caller known.** The program departs from the plan, see above.
- **Dates needed.** We had written "about 45 dates" for a limit below 5. About 28 are enough in most cases.

## Replay

Python 3.11 or later with NumPy and SciPy. `D` holds the S19A table and the 22 `prh` files of [S06](../../SOURCES.md#s06-depth-and-posture), outside the checkout, and in a folder of its own `sw16_133bprh13.mat` for the review. Hashes are in the [plan](../../experiments/largest-hidden-effect/plan.md#data). `score` and `check.py` take seconds, `after.py` one to two minutes, `made-up` about 20.

```sh
python3 -I experiments/largest-hidden-effect/limit.py structure "$D/S19A.csv" "$D/S06"
python3 -I experiments/largest-hidden-effect/limit.py made-up "$D/S19A.csv" "$D/S06" 200
python3 -I experiments/largest-hidden-effect/limit.py more "$D/S19A.csv" "$D/S06" 100
python3 -I experiments/largest-hidden-effect/limit.py score "$D/S19A.csv" "$D/S06"
python3 -I experiments/largest-hidden-effect/check.py "$D/S19A.csv" "$D/S06"
python3 -I experiments/largest-hidden-effect/after.py "$D/S19A.csv" "$D/S06" 100
python3 -I experiments/largest-hidden-effect/after_review.py "$D/S19A.csv" "$D/S06"
python3 -I experiments/largest-hidden-effect/review_check.py "$D/S19A.csv" "$D/S06" "$D/S06-133b"
python3 -I experiments/largest-hidden-effect/review_artefact.py "$D/S19A.csv" "$D/S06" 100
```

Data: codas by Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)), movement by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen ([S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0), both from the Dominica Sperm Whale Project.
