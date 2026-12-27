# Has a quick row of clicks its own echo, as late as the usual clicks of the whale have theirs?

Written on 27 December 2026, 21:12 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the count.

**Why.** Of the rows of quick clicks that two AI models [flag at Blake Escarpment](../../../tools/whale-buzzes.md) about half have no second witness. No [even row of clicks](../ear-of-a-model/plan-even.md) stands in their sound, and a [second recorder](../two-recorders/plan.md) could not show that they are real. Both tests are weak there: a buzz with a changing pace is not even, and the other recorder was not aimed. This one needs one recorder only.

**The idea.** A click reaches the recorder twice: straight, and a little later off the surface of the sea, from higher up. How much later hangs on where the whale is. **So if the quick clicks come from the whale that was followed, each of them has an echo as late as its usual clicks have.** Clicks of other whales have other delays, and noise has none. A row without order is the best case, because its pattern fits itself at one delay only.

**What is done** ([echo.py](echo.py), [rows.csv.gz](rows.csv.gz)). For each row of the table:

1. **The echo of the usual clicks.** The four hydrophones are aimed at the whale, and at 4 degrees steps above it. From the usual clicks in the 30 s before and the 30 s after the row, not in it, we take the height and the delay at which most comes after them, between 25 and 1,300 ms, and how this delay changes as the whale moves
2. **It must be clear:** the first and every second other of these clicks say the same delay within 3 ms each on their own, it stands out of the other delays by 10 times the usual jitter, and it is 40 ms or more. Else the row can not be tested. In shallow water most can not
3. **The quick clicks:** every ms in the row that stands out of the 41 around it, straight from the whale. What stands over 60% as far out as the usual clicks does not count, nor what comes in the 100 ms after it, so the whale's loud clicks and what follows them are out. **And of the rest each counts by how often a louder one is near it:** lay a stretch of 0.4 s at random over a click, and it counts by the share of these in which it is not the loudest. The usual clicks of a whale come once in 0.4 s at most, so faint ones count little or nothing. Together the clicks must count 10 or more
4. **What comes after the quick clicks from the height of the echo,** on average, at each delay up to 400 ms around

**The row has its own echo, if more comes at the delay of the usual clicks, within 4 ms, than at 95% of all other delays.** By chance that is 5%.

**What it is compared with.** The same for one moment on the same track without a row in 3 s, just as long, drawn by lot among those in which the whale clicks as usual. There are clicks of other whales there, echoes and noise as well, and faint clicks of the whale itself.

**What counts.** All rows of the table but the 74 with which this was set up. 95% ranges from draws of whole dates of a place.

**The question.** Are the flagged rows of Blake Escarpment without an even row quick clicks of the whale that was followed? Let U be the share of them with their own echo, E the same for the flagged rows with an even row, and C for the usual clicks on the tracks of U.

| U − C, 95% range | and (U − C) / (E − C) | Reading |
| --- | --- | --- |
| above 0 | lower end 0.5 or more | **They are, most of them.** The page says so, and no longer that half of the rows of Blake have no witness |
| above 0 | lower end under 0.5 | Some of them are, and how many we can not say |
| else | | **Not shown.** The first lines of the page say that half of the flagged rows of Blake are in doubt |

The second column asks what part of them is real, if the test finds a real row without evenness as easily as one with it. That is an assumption.

**Also given, without a verdict:** the rows between and those that both readers call none. The other places. Loud and faint rows, and those in which the loud usual clicks of the whale stop and do not. How often the delay of the echo is the highest of all. The same if the loudest clicks count as much as the others. Each row of the table gets `delay_match`: yes, no, or empty where it can not be tested.

**It was set up with 74 rows,** those of the [pilot of the ears](../ear-of-a-model/plan.md) and the twenty of the second recorder, and one moment of usual clicks for each. We tried about 70 settings on them: which clicks count, how loud, what is masked. In nearly all of them 50 to 70% of the flagged rows had their own echo and 5 to 12% of the usual clicks. In the form that we take it is 8 of 14 flagged rows of Blake without an even row, 7 of 10 with one, 0 of 20 moments of usual clicks and 0 of 4 rows that both readers call none ([output](try.txt)). These rows do not count.

**What we expect:** 50 to 70% of the flagged rows of Blake with an even row and without, about 5% of the usual clicks, 30 to 50% of those between, 5 to 15% of those that both call none.

**What it will not say.**

- **That it is a buzz.** It says that quick clicks come from where the whale is that was followed by its usual clicks. A coda would pass as well, and another animal at the same place
- **That a row without its own echo is false.** The echo of a faint click drowns. A buzz is aimed at the prey, and what goes up to the surface is weaker
- **Anything on rows whose whale has no clear echo**

## Changed at 21:22 UTC, while the count runs and before anybody has seen a number of it

**The first line of the table above does not hold any more.** Our adviser (GPT-6.3 Astra) made up sounds with the four hydrophones: a dense row of *another* source with an echo of its own, and only eight faint usual clicks of the followed whale among them, some 650 ms apart. Through our program as it is, the row then "has its own echo" in 5 of 12 tries, and in 11 of 12 if each usual click has three pulses. With the other source alone it is 1 of 12, and if only the echoes of the eight clicks are taken out, 0 of 12. *(Corrected at 21:25 UTC: here stood 16 and 24 of 24, from a simpler trial in which the delay was given and not searched.)* So a few faint usual clicks are enough, because among dense clicks they are not the loudest and count in full. Our moments of usual clicks do not show this, since there the usual clicks are loud and are left out.

So whatever comes out, we do not say that most of these rows are quick clicks of the whale that was followed, and we name no share. What the count can say:

| U − C, 95% range | Reading |
| --- | --- |
| above 0 | Clicks with the echo of the followed whale are in these rows more often than in moments of its usual clicks. **Whether they are the quick ones stays open** |
| else | Not shown, as above |

Which of the two it is needs another test, with a control as dense as the rows. It gets a plan of its own before it is counted.

## Looks fixed before any number was seen, 21:35 UTC

They have no vote ([after.py](after.py), from the tables alone). Our adviser found that the rows which count are not as independent of the set-up as it seems: 88 of the 315 flagged rows without an even row come from recordings of days that the set-up used as well. And that a sound can stand in two beams, and a day at two recorders. So beside the planned count we give:

- whole days of a place drawn, by the day on which the recording begins, both recorders of Blake Escarpment together
- one row for each sound, and no day of the set-up
- only pairs of a row and a moment on the same track in which both could be tested
- the delay of the followed whale as the highest of all, and not only over 95%
- each of them without any one day

**In the table the column is called `delay_match` and not "own echo":** it says that energy comes back at the delay of the followed whale, from a beam that points above it. The height of that beam is what fitted best, no measured direction.

**The next test** asks what this one can not: do the clicks that the program had picked for the row come back at this delay themselves, several of them within a tenth of a second, and not at the delay of another whale of the same recording? It must first turn down the made-up mixtures above. It gets its own rule before its count.

*The first run stopped at 21:42 UTC, after half an hour, with an error of the program: a row in which nothing at all could be compared after the usual clicks. It prints and writes only at the end, so nobody has seen a number. Such a row now counts as one that can not be tested, and a row that breaks the program is named and stops no other. On the rows of the set-up nothing changes. Started again at 21:45 UTC.*

## The stricter test failed its own trial and is not run, 21:50 UTC

The count above was still running, and nobody had seen a number of it. Our adviser (GPT-6.3 Astra) wrote the test that is asked for above and tried it on the set-up rows and on made-up mixtures: only the clicks that the program had picked for the row count, and the delay of the followed whale must be the highest of all.

| | Passes |
| --- | ---: |
| Flagged rows of Blake Escarpment in the set-up, without an even row and with one | 4 of 11 and 6 of 10 |
| Another dense source with eight faint usual clicks of the followed whale, first draw | 0 of 24 |
| The same drawn anew, each usual click with three pulses | 1 of 12 |
| The same, and the echo of the other source half as strong | 2 of 12, and 4 of 12 with three pulses |

So it can not tell whose the quick clicks are either, and it gets no count. For moments of usual clicks it says nothing at all, too few clicks are picked there. **What one recorder can not settle here, a second one that is aimed, a tag, or people who know the sound can.**

What it did show in the set-up: in the same rows the delay of *another* whale of the recording passes 0 of 9 times without an even row, where that of the followed whale passes 6 of 9. So the match goes with this whale and not with any delay. Whether by its quick clicks or its faint usual ones stays open.

## Outcome, 27 December, 22:46 UTC

([Output](echoes.txt), [every row and moment](echoes.csv), [the looks without a vote](after.txt))

| Energy comes back at the delay of the followed whale's echo | Blake Escarpment | The other places |
| --- | ---: | ---: |
| **Both readers flag it, no even row** | **92 of 251, 37%** (29 to 45) | 2 of 6 |
| **Usual clicks on the same tracks** | **12 of 177, 7%** (3 to 11) | 0 of 3 |
| Both flag it, with an even row | 119 of 231, 52% (42 to 59) | 33 of 53, 62% (49 to 76) |
| Between | 74 of 294, 25% (19 to 31) | 14 of 75, 19% (9 to 30) |
| Both call it none | 2 of 38, 5% (0 to 15) | 0 of 3 |

**By the rule as it stood before the count: clicks with the echo of the followed whale are in these rows more often than in moments of its usual clicks, by 30 points (23 to 38). Whether they are the quick ones stays open.** A few faint usual clicks of that whale among the quick clicks of another are enough, see above.

- **It hangs on no single day** (28 to 31 points without any one of them) and not on the days of the set-up (72 of 174 against 9 of 121 without these)
- **The first form of the rule would have said "most of them" here:** 0.67 of what the even ones have, 0.52 to 0.88. It was taken back before anybody saw a number, because made-up mixtures pass as well, so we do not say it
- **Less than we had expected:** 50 to 70% of the flagged ones
- **951 of the 2,148 rows could be tested.** In the others the usual clicks have no clear echo (519), it comes too soon (316), or there are too few quick clicks (268) or usual ones (94). That is no vote against a row
