# T-2748 · Does the average of T-2038 hide listeners that change opposite ways? Not answered

[T-2038](../../discoveries/slow-click-listeners.md) found that hunting whales click as much in the minute after another whale's first slow click as before, on average. Its page adds that one whale may stop while another begins. We tested that on its tables. **The planned test stays open: the size of a listener's change across the onset, minus the size of its change a minute earlier, is -0.012 of the minute (-0.032 to +0.005) over 611 listeners.** Nothing points to more change after a slow click, and a hidden change of 0.030 or more is not excluded either.

Owner @lari4, with Claude Code (Fable 5.2). OpenAI Codex reviewed three versions of the plan and wrote a second program from its text. Exploratory: the same recordings carried T-2038. No discovery and no check of the progress bar changes.

## The test

The tables of T-2038 by @abarsegov, from AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). 2023 made [the plan](../../experiments/slow-two-ways/plan.md), frozen in `c53d94d9c`. 2022 and 2024 were scored once, on 24 December 2026 ([output](../../experiments/slow-two-ways/test.txt)).

A case is a listener at the beginning of a bout that has three recorded minutes before it with no slow click of another bout. A listener is active in a 5-s step with two clicks or more. With *e*, *b* and *a* the active steps of twelve in the minute earlier, the minute before and the minute after, its value is |a - b| - |b - e|. Changes either way add up, so opposite changes do not cancel. Each listener is compared with itself only.

| | 2023, where the plan was made | **2022 and 2024, the test** |
| --- | ---: | ---: |
| Beginnings of T-2038 | 229 | 512 |
| Beginnings scored | 123 | 275 in 48 weeks |
| Cases | 311 | 611 at 246 beginnings |
| Score, share of the minute | +0.004 (-0.023 to +0.027) | **-0.012 (-0.032 to +0.005)** |
| With one week left out | -0.010 to +0.009 | -0.016 to -0.008 |
| The same with the bouts moved to other recordings, 95% of 500 | -0.027 to +0.021 | -0.023 to +0.017 |
| Verdict | open | **open** |

The intervals draw whole weeks. "More change" needed an interval above zero and a score above +0.017. "No hidden change of 0.030 or more" needed the interval inside ±0.030, and its lower end is -0.032. So neither is called.

A second program, [`recount.py`](../../experiments/slow-two-ways/recount.py), was written by Codex from the text of the plan, without its results and without our program, before the test. It gives the same counts, scores and intervals to the last digit. It does not check the SHA-256 of the tables or stop at a recording that is in two tables, as `ways.py` does, so it is run after `ways.py` on the same folder.

## What the test could see

A reaction put by hand into the test tables with the bouts moved, 100 trials each.

| Share of listeners that fall silent or become fully active | "More change" called |
| ---: | ---: |
| none | 6 of 500 |
| 5% | 22 |
| 10% | 54 |
| 20% | 99 |

With no reaction the verdict was "no hidden change" in 307 of 500 trials and "open" in 174. So these two seasons end open one time in three when nothing is there. A reaction of one listener in ten is seen half of the time, if it is as strong as can be. An exchange of roles is seen far less, [see below](#after-the-test-two-listeners-that-exchange-roles).

**Note of 25 December 2026, after the test.** The plan's list of changes says "The plant no longer reports B". That holds for the table of the plan only. Under every share the frozen program still prints the mean of B with an effect put in for B, the lines "B" in the output of [2023](../../experiments/slow-two-ways/development.txt) and of [the test](../../experiments/slow-two-ways/test.txt). They have no verdict and nothing is read from them. The plan does not describe that effect, so here it is. A second run of the same rotation starts `random.Random(10000 + seed)` anew and leaves every listener's own counts as recorded. Beginnings in the order of the plant for A; at each, every pair 30 degrees apart or more, in the order of the table of listeners. If both listeners of the pair have three active steps or more in the minute before, draw `random()`. Below the share the second listener keeps its number of active steps after the onset and has them in the steps where the first is silent, earliest first, and if those are too few, in the earliest steps where the first is active. A pair with fewer active steps gets no draw.

## After the test: two listeners that exchange roles

Looked at after the score, following a note that ChatGPT wrote for the owner. No rule of the plan and no verdict. [Program](../../experiments/slow-two-ways/after.py), [output](../../experiments/slow-two-ways/after.txt). The note's own program, [`audit_2748.py`](../../experiments/slow-two-ways/audit_2748.py), is kept unchanged. It gives the same numbers for A and for the split into N and C, and for part of the exchange: the share of cases and the calls in 100 trials at 10, 20, 50 and 100%, and the 6 of 500 with nothing put in ([output](../../experiments/slow-two-ways/audit.txt)). The calls in 500 trials with an exchange, the row of 30%, the column "score as low as in the test" and the rule read on C come from `after.py` alone.

The reactions put in above are the strongest there can be. The caveat of T-2038 names another one: one whale stops while another begins. So in the tables with moved bouts one pair of listeners, 30 degrees apart or more, exchanged their minute after the onset. Their sum stays the same in every step, and the mean of T-2038 cannot move.

| Exchange at this share of the beginnings with a pair | Cases with another count, in the first 100 trials | "More change" called, of 500 | Score as low as in the test, of 500 |
| ---: | ---: | ---: | ---: |
| none | 0 | 6 | 67 |
| 10% | 4.4% | 31 | 30 |
| 20% | 8.7% | 76 | 11 |
| 30% | 13.0% | 140 | 5 |
| 50% | 21.5% | 305 | 0 |
| 100% | 43.7% | 495 | 0 |

- **The test sees an exchange badly.** An exchange at every fifth beginning with a pair changes 8.7% of the cases and is called in 15 of the first 100 trials. A tenth of the listeners going silent or fully active changes 8.0% of the cases and is called in 54. "One listener in ten" above holds for the strongest reaction only.
- **The score still speaks against many exchanges.** With an exchange at 30% of the beginnings with a pair, 5 of 500 trials give a score as low as -0.012. With 20% it is 11, with none 67. This is read after the fact and holds for one kind of exchange: whole minutes, one pair at a beginning.
- **Where the change sits.** A is the sum of two parts. N is the change that stays in the sum of the listeners of one beginning. C is the change that cancels inside it, one listener up while another is down, which is what the caveat means. In the test N is -0.006 (-0.023 to +0.010) and C is -0.006 (-0.023 to +0.011); with moved bouts C lies between -0.018 and +0.015. Listeners changed opposite ways at 98 of 188 beginnings a minute earlier and at 100 across the onset. In 2023 C was +0.017 (-0.003 to +0.035), inside its range with moved bouts (-0.030 to +0.031).
- **For an exchange C is the better score, for a listener that stops or starts alone the worse.** An exchange moves C and leaves N alone. At 30% the rule read on C calls 194 of 500 trials, on A 140; with nothing put in 8 and 6. A listener that falls silent or becomes fully active moves N. With a tenth of the listeners doing so C is called in 5 of 100 trials and A in 54, with a fifth C in 25 and A in 99. A next test needs both scores.
- **What these tables cannot tell.** If the program that follows directions mixes up two whales at the onset, the tables look exactly like an exchange. That needs the sound: a bout of slow clicks mixed into a recording without one, and the detector run again.

## A warning for work on these tables

The first two versions of the plan took the moment without a slow click from elsewhere. Both give an effect when nothing reacts.

| Where the comparison comes from | Data with no reaction | Score that should be zero |
| --- | --- | ---: |
| Other moments of the same recording | 2023 with the bouts moved to other recordings | +0.007, and -0.12 for rule B |
| Other recordings | Made-up tables where long bouts go with one kind of listener: recordings of 293 s, the onset at steps 20 to 24 | +0.12 to +0.16, and -0.78 to -1.14 for rule B. With the onset five steps later, at steps 25 to 29: +0.02 to +0.04, and -0.09 to -0.32 |
| The same listener a minute earlier, as tested | Six kinds of made-up tables | within 0.002 in four, -0.008 and +0.33 in two |

- **The same recording.** A recording lasts 5 or 9 minutes, so a moment without slow clicks lies near the scored minutes or inside them. @sergey-nechaev found a bias of +3.5 points for earlier windows of the same recording [in #2105](https://github.com/DenisSergeevitch/whales2human/pull/2105#issuecomment-7997467785), on the same recordings.
- **Other recordings.** The comparison then comes from another kind of recording. Moving the bouts between recordings does not show it: the review that built these tables found that this check passed.
- **A minute earlier** is not neutral either. When activity fades through every recording the score is -0.008, and the check with moved bouts stops 84 of 100 such seasons. When every listener changes at one fixed step and nothing reacts, "more change" is called in 36 of 100 seasons. So "more change" on these tables would be a lead and no evidence of a reaction.

The failed versions, their output and the made-up tables are [kept](../../experiments/slow-two-ways/trials.txt). The plan [answers each finding](../../experiments/slow-two-ways/plan.md#answers-to-the-third-review) of the three reviews.

## Beside the verdict

No rule before the test, and no verdict.

- Each season alone: 2022 -0.014 (-0.041 to +0.012), 2024 -0.010 (-0.041 to +0.010).
- The change with its sign: -0.011 (-0.035 to +0.011). As in T-2038, the mean did not move by 0.04.
- Rule B of the plan, for two listeners 30 degrees apart or more: the steps with both active beyond what their own activity gives, after minus before: +0.042 steps of twelve (-0.005 to +0.094). With moved bouts -0.052 to +0.056. The plain number of steps with both active, counted by [the note's program](../../experiments/slow-two-ways/audit.txt), rose by +0.038 a pair (-0.153 to +0.184; with moved bouts -0.202 to +0.180). The plan gives B no verdict, and its sign does not say whether two listeners click at once less often. Whether listeners avoid each other stays untested on these tables.
- With beginnings from the third minute of a recording and not the fourth, 765 cases: -0.008 (-0.026 to +0.008). The plan gave this no vote, because part of the three minutes before was never recorded.

## Limits

- "Open" is no verdict. It does not show that nobody reacts.
- One place, one detector, 5-s steps. A recorder that hears a click does not show that a whale heard it.
- The rules were made on 2023 after three failed versions, and the 2023 outcomes were seen throughout.
- The plan of version 4 was checked by a recount, not reviewed again.

## Repeat it

```sh
cd experiments/slow-two-ways
python3 -I ways.py score ../slow-listeners 2022 2024 --frozen   # 7 s
python3 -I recount.py ../slow-listeners 2022 2024               # 8 s
python3 -I ways.py plant ../slow-listeners 2022 2024 --frozen
python3 -I toy.py                                               # an hour, the made-up tables
python3 -I after.py ../slow-listeners                           # 20 s, after the test
python3 -I audit_2748.py ../slow-listeners                      # 5 s, the program of the note
```

Standard library only, tested with Python 3.13. Expect **-0.0124 (-0.0321 to +0.0051)** and "open" ([test](../../experiments/slow-two-ways/test.txt), [2023](../../experiments/slow-two-ways/development.txt)).

## Next

A verdict needs more listeners at clean beginnings: more seasons of the same recorders, or the times of single clicks, which allow steps shorter than 5 s. Score the part that cancels inside a beginning beside the whole change, because that part alone misses listeners that stop or start on their own, and first check with sound whether the detector exchanges two whales when a bout begins.
