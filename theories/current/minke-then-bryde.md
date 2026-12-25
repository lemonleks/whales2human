# T-2804 · Bryde's whales do not fall quiet after a minke whale's call. So their quiet after their own kind does not come from recorders that fail after any call. Its cause stays open

**The planned test says "no quiet".** From 10 to 30 s after a minke whale's call arrives from 10 to 45 km, Bryde's whales off Kauai made **237 calls where 227 were due**: 1.05 times the usual (95% range 0.89 to 1.11). After a call of their own kind the same rule had found 4 calls where 61 were due ([T-2751](bryde-wait.md)).

**This rules out one cause of that quiet.** The recorders do not go deaf after just any call.

**It speaks against a second cause, on a condition.** Perhaps Bryde's whales hush after any whale call they hear. A hush as deep as after their own kind does not fit, *if* they can hear minke calls. How well they hear at that pitch has not been measured. If they hear them only within 15 to 20 km, a hush could slip through this test ([trials](#how-far-can-they-hear-a-minke)).

**Two causes are left, and this test cannot tell them apart.** The whales may wait for calls of their own kind. Or calls are lost on the way into the table when they follow another *Bryde's* call: not found, not placed, given to the wrong whale, or left out of a track. **So this is no proof that the whales wait.**

**A second planned test, in minke whales, speaks for waiting there.** Slow minke whales also make fewer calls after a neighbour's call ([T-2687](boing-answer.md)). We looked at calls that reached the recorders long before they reached the other whale. There are two dips:

- One 10 to 30 s after the call reaches the *whale*: 0.77 times the usual. The recorders' clock does not explain it.
- One, a little deeper, when both calls reach the *recorders* within 10 s of each other: 0.70 times. That is before the listener could hear anything. Most likely calls are lost there. We saw it only after the score.

This is about Bryde's and minke whales, not sperm whales. Nobody here has listened to the sounds.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2804](https://github.com/DenisSergeevitch/whales2human/pull/2804) · 25 December 2026, [corrected the same day](#corrected-after-review) · [plan, public before the score](../../experiments/minke-then-bryde/plan.md) (`a8220f492`) · [output](../../experiments/minke-then-bryde/output.txt) · [checks after the score](../../experiments/minke-then-bryde/after.txt) · [replay](#replay)

## Why this test

T-2751 is a strong lead with an open cause: after one Bryde's whale calls, another one's calls almost vanish for half a minute. Either the whales wait, or calls are lost on the way into the table.

The same recorders also hold minke whales, often on the same day. Each species has its own search program: 11.7 to 82 Hz for [Bryde's whales](https://doi.org/10.3389/fmars.2024.1305505), 1,320 to 1,450 Hz for [minke whales](https://doi.org/10.3389/fmars.2022.897298). The recorders are the same. Placing the calls and joining them into tracks follow the same method, but each species' calls go through on their own, with [settings for that species](https://doi.org/10.3389/fmars.2024.1305505). So we asked what a minke call does.

| Cause of the quiet | After a minke call it predicts | Result |
| --- | --- | --- |
| Bryde's whales wait for their own kind only | as usual | **fits** |
| A step for Bryde's calls (finding, placing, matching to a whale, joining into tracks) loses a call that follows another Bryde's call | as usual | **fits** |
| The whales hush after any call they hear | fewer calls | a deep hush does not fit, if they heard the call |
| The recorders themselves fail after any call | fewer calls | does not fit |

## Part 1. Bryde's whales after a minke call

"Due" is the listener's own pace 2 to 5 minutes before and after. Window, distances and due level are those of T-2751. Ranges come from drawing whole days, groups of overlapping tracks or listeners again, whichever is widest.

| | Seen | Due | Ratio | 95% range |
| --- | ---: | ---: | ---: | --- |
| **10 to 30 s after a minke call arrives, 10 to 45 km** | **237** | **226.6** | **1.05** | 0.89 to 1.11 |
| First 10 s after arrival | 128 | 113.3 | 1.13 | 0.96 to 1.31 |
| Before either whale can have heard the other | 445 | 425.5 | 1.05 | 0.96 to 1.18 |
| Reverse: slow minke whales after a Bryde's call | 222 | 227.7 | 0.98 | 0.77 to 1.06 |
| **The same Bryde's listeners after their own kind** | **3** | **18.6** | **0.16** | |

5,459 arrivals, 36 listening tracks, 18 days, 12 separate groups. Sets with the link cut give 0.87 to 1.13.

The last row matters most. 18 of the 36 listeners heard both kinds, on the same days, in the same table. The quiet is there after their own kind and not after a minke.

**Planned rows that do not decide**

| | Seen / due | Ratio |
| --- | ---: | ---: |
| 3 to 10 km | 16 / 20.1 | 0.80 (0.52 to 1.10) |
| 10 to 20 km | 50 / 49.7 | 1.01 (0.75 to 1.76) |
| 20 to 30 km | 69 / 77.1 | 0.90 (0.59 to 1.06) |
| 30 to 45 km | 118 / 99.8 | 1.18 (0.76 to 1.36) |
| 45 to 80 km | 18 / 14.4 | 1.25 (0.58 to 1.91) |
| After minke whales that call fast | 139 / 132.2 | 1.05 (0.96 to 1.20) |
| "Usual" from all 5 minutes either side | 237 / 228.9 | 1.04 (0.90 to 1.09) |

In steps of 10 s from 60 s before to 120 s after arrival the ratio stays between 0.86 and 1.18. Every day and step is in the [output](../../experiments/minke-then-bryde/output.txt).

**Attempts to break it, after the score**

| Doubt | Check | Result |
| --- | --- | --- |
| One group, 3 to 6 April 2017, holds 56% of the calls due | Leave it out | 94 / 100.5 = 0.94 (0.81 to 1.06) |
| Many minke whales call at once, so there is no quiet moment to compare with | Only arrivals with no other minke call in the 60 s before | 130 / 127.4 = 1.02 (0.87 to 1.21) |
| The window was wrong | 0 to 60 s after arrival | 694 / 679.8 = 1.02 (0.91 to 1.06) |
| Far minke calls are too faint to hear | Only 3 to 20 km | 66 / 69.8 = 0.95 (0.77 to 1.51) |

### How far can they hear a minke?

This is the weakest point. How well a Bryde's whale hears at 1.4 kHz has not been measured. Minke calls have a middle source level of 166 dB and arrive at the recorders about 8 dB above the noise in their band ([Helble et al. 2020](https://doi.org/10.1121/10.0000596)). That a Bryde's whale near by can hear them is our guess. At 30 to 45 km it is doubtful, and 100 of the 227 calls due lie there.

Our trials before the score planted a hush after every minke call from 3 to 45 km. The reviewer planted it only where the call can be heard:

| Minke calls heard up to | Hush planted | Sets | Rule says "quiet" | "Not as deep" | "No quiet" | Mean ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 45 km (before the score) | as deep as after own kind | 60 | **60** | 0 | 0 | 0.11 |
| 30 km | as deep | 40 | **39** | 1 | 0 | 0.51 |
| 20 km | as deep | 40 | 19 | 10 | 11 | 0.80 |
| 15 km | as deep | 40 | 1 | 13 | **26** | 0.91 |
| 45 km (before the score) | half as strong | 60 | **59** | 1 | 0 | 0.56 |
| 30 km | half as strong | 40 | 23 | 5 | 12 | 0.79 |
| 20 km | half as strong | 40 | 2 | 6 | **32** | 0.90 |
| 15 km | half as strong | 40 | 0 | 2 | **38** | 0.95 |

So the planned verdict excludes a deep hush only if the whales hear minke calls to about 30 km. For shorter hearing only the near rows help: 1.01 (0.75 to 1.76) at 10 to 20 km, 0.80 (0.52 to 1.10) at 3 to 10 km. A hush as deep as after their own kind would leave about a tenth of the calls there. It does not fit. A weaker one stays possible, and these rows were not planned to decide.

## Part 2. Whale or recorder? Minke whales among themselves

Often a call passes the recorders long before it reaches a whale outside the field. We took the 57,435 arrivals (16% of all) in which the recorders had the call at least 20 s before the listener. If the recorders lose calls, the dip must start from *their* moment. If the whale waits, from *its own*.

| 10 to 30 s after the neighbour's call reached | Seen | Due | Ratio | 95% range |
| --- | ---: | ---: | ---: | --- |
| **the listening whale** | **1,883** | **2,460.6** | **0.77** | 0.70 to 0.82 |
| **the recorders** | **2,238** | **2,460.6** | **0.91** | 0.86 to 0.96 |
| Difference | | | **−0.14** | −0.21 to −0.09 |

By the rule this is the **whale's clock**. In 400 made-up sets with a fault planted in the recorders the rule said "recorders' clock" 369 times, "undecided" 31 times and never "whale's clock". In 300 sets with a planted wait it always said "whale's clock". The reviewer planted five other faults, 30 sets each, among them a loss only at the recorders nearest the listener: never "whale's clock" either ([output](../../experiments/minke-then-bryde/review_attack.txt)).

**Two dips, one on each clock.** Ratio by seconds since the call reached the whale (planned, does not decide). In *italics*: the steps in which the call reaches the recorders.

| Recorders ahead by | −50 to −40 | −40 to −30 | −30 to −20 | −20 to −10 | −10 to 0 | 0 to 10 | 10 to 20 | 20 to 30 | 30 to 40 | 40 to 50 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 to 5 s | 0.71 | 0.77 | 0.80 | 0.76 | *0.79* | 0.83 | **0.60** | **0.59** | 0.73 | 0.91 |
| 5 to 10 s | 0.77 | 0.85 | 0.83 | 0.80 | *0.86* | 0.87 | **0.63** | **0.64** | 0.78 | 0.93 |
| 10 to 15 s | 0.80 | 0.85 | 0.79 | *0.77* | 0.84 | 0.92 | **0.67** | **0.67** | 0.77 | 0.95 |
| 15 to 20 s | 0.82 | 0.82 | 0.77 | *0.82* | 0.92 | 0.89 | **0.69** | **0.69** | 0.87 | 0.93 |
| 20 to 25 s | 0.88 | 0.80 | *0.70* | 0.84 | 0.88 | 0.93 | **0.78** | **0.71** | 0.88 | 0.92 |
| 25 to 60 s | *0.89* | *0.67* | *0.61* | 0.84 | 1.01 | 0.93 | **0.80** | **0.79** | 0.88 | 1.00 |

- **The dip after arrival stays with the whale**, however far the recorders are ahead (bold).
- **Another dip stands at the recorders' moment.** It shows apart from the first only where the recorders are 20 s or more ahead. In the last row it is the deeper one: 0.61.

The bold dip is shallower where the recorders are far ahead. Part of that is distance: those whales are 35 km from the caller on average, and T-2687 had already seen 0.75 at 30 to 45 km. At 30 to 45 km the dip is 0.71, 0.74 and 0.80 as the lead grows. Whales far outside the field are also placed less exactly, which blurs the whale's moment.

**Checks.** The verdict holds with the recorders moved 5 km east or north and without the seven southern ones (planned). After the score: with four other definitions of the recorders' moment the difference stays between −0.14 and −0.18. The sign is the same in all five winters, but in two of them (2015 and 2016) the range includes zero. Of 256 listeners with three or more calls due, 150 have fewer calls in the whale's window and 83 in the recorders'. The reviewer took only arrivals in which *every one* of the 47 recorders had the call 20 s before the whale: 540 of 713.0 at the whale (0.76), 681 at the last recorder (0.96), difference −0.20 (−0.29 to −0.10).

### The dip at the recorders: probably lost calls

This was seen after the score. When both calls reach the recorders **within 10 s of each other**, 30% of the listener's calls are missing: 1,716 of 2,460.6 due, 0.70 (0.66 to 0.74). That is a little deeper than the dip after arrival (by 0.07, 0.00 to 0.13). Next to a fast neighbour, where T-2687 saw hardly any waiting, 13% are missing (0.87, 0.83 to 0.94). At that moment the call has not reached the other whale yet, so this is no reaction to it. The likely cause is that two calls at about the same time are found or placed badly. We did not test that. Not all 30% need be lost: the seconds around it are below the usual too (0.77 to 0.89), since two slow whales [keep out of step](boing-answer.md#slow-pairs-keep-out-of-step).

- It may explain what T-2687 could not: calls missing "before either whale could hear the other".
- It cannot make the dip after arrival. That lies 30 s and more later on the recorders' clock.
- It is a warning. A program that searches for calls can lose one that falls close to another. For Bryde's whales T-2751 saw no such loss before arrival (1.40 times the usual).

## What this means for T-2751

- **Closed:** recorders that fail after any call, for minke calls as loud as these.
- **Unlikely, not closed:** a hush after any whale call. A deep one does not fit if the minke calls were heard. A weak one, or one after near calls only, is not excluded.
- **Open:** waiting for the own kind, or Bryde's calls lost after another Bryde's call at any step: finding, placing, matching to a whale, joining into tracks. A minke call never enters those steps, so this test does not touch them. The authors themselves [removed tracks from their study of calling](https://doi.org/10.3389/fmars.2024.1305505) where they could not tell which whale a missed call belonged to. The sound would settle it.
- Part 2 makes waiting more believable in general, because another baleen whale seems to do it. It says nothing direct about the steps for Bryde's calls. We could not repeat part 2 with Bryde's whales: only 4.8 calls are due between the two moments (3 were seen, which tells nothing).
- [#2785](https://github.com/DenisSergeevitch/whales2human/pull/2785) (still open) looks at Bryde's whales in the Panama Basin, with sound and another call finder. Its test of the quiet is undecided. But the list of calls there had lost clear calls that lay 3 to 15 s from another whale's call. So loss of the second kind is real in at least one such list.

## What follows for sperm whales

- **Can follow:** a silence after a call can be tested against a call of *another* species on the same recorder. It is cheap, and it removes faults of the recorder. It does not remove faults in finding and sorting the calls of one species.
- **Can follow:** where recorders and listener lie far apart, compare the two clocks. For codas within one group they agree within a fraction of a second, so it will not help there.
- **Does not follow:** that sperm whales wait, listen or answer.

## Limits

- **A loss of about a fifth is not excluded in part 1.** The rule found one of a third in 90% of made-up sets, one of a quarter in 32%.
- "No quiet" may also mean "not heard": see [above](#how-far-can-they-hear-a-minke).
- Part 1 is lopsided: 18 days are worth about 7 equal ones, all between November and April.
- Only Bryde's whales that call while minke whales call are counted: 36 of 145 tracks.
- Part 2 is a new cut of a table whose pooled dip was known. It is a test of the cause, not a fresh sample.
- The recorders' places were read roughly off a published map (figure 3 of [Helble et al. 2024](https://doi.org/10.3389/fmars.2024.1305505)). They decide which arrivals count in part 2, and the plan's text did not list them. They stood only in the program, public in the same commit. In km east and north of 159.95° W, 22.55° N: ten at each of x = −8.5, −3.5, 2 and 6.5, with y evenly spaced from 25 to −26; and (−3, −31), (0, −30), (2, −33), (8, −32), (−1, −36), (3, −38), (4, −48).
- A track is meant to be one whale. Nobody saw it. Both tables lack track numbers; we cut them where time runs back or a gap exceeds 40 minutes.

## Checks

A second program with the standard library only gives the same counts: 237 of 226.6, 222 of 227.7, 4 of 61.4, and 2,238 of 2,460.6 at the recorders. It gives 1,884 instead of 1,883 at the whale: the main program rounds times to 4 thousandths of a second, and one call lies on the edge ([output](../../experiments/minke-then-bryde/check.txt)). The same agent wrote it.

A second agent of the same model reviewed the study. It wrote its [own program](../../experiments/minke-then-bryde/review_check.py) from the plan's text and got the same counts ([output](../../experiments/minke-then-bryde/review_check.txt)): 237 of 226.6, and 1,884 and 2,238 of 2,460.6. No single day, group or listener carries part 1: without any one of them the ratio is 0.94 to 1.07. It also ran the trials on [hearing](../../experiments/minke-then-bryde/review_hearing.txt) and on [other faults](../../experiments/minke-then-bryde/review_attack.txt). **No person has checked the result.**

**The first run stopped** after part 1 at a row that does not decide: no Bryde's whale is a fast caller, so the row was empty ([its output](../../experiments/minke-then-bryde/output-stopped.txt)). We added a guard for empty rows and ran again with the same random seed. Part 1 came out the same. Part 2 had not been computed before.

Before the score, part 1 gave one false "quiet" in 200 sets with no link.

A joint fit of both clocks at once is in the output of the later checks. It leaves the slope of the two curves free, so we read nothing from it.

## Corrected after review

25 December 2026, after the second agent's review. No count and no planned verdict changed. Three readings did.

- **The first text said that a hush after any whale call was ruled out.** That holds only for a deep hush, and only if the whales heard the calls. The trials with short hearing are new.
- **It said that the steps shared by both species were ruled out, and left only a fault in the program that finds Bryde's calls.** Placing, matching and joining run on Bryde's calls alone, so they stay open too. Row D of the plan was worded too widely in the same way.
- **It said that the dip in minke whales follows the whale and not the recorders.** Its table began at the whale's moment and left out, without saying so, the columns with the second dip at the recorders. They are back.
- It did not list the recorders' places, called the minke whale a sister species of Bryde's whale (minke whales [split off early](https://doi.org/10.1093/sysbio/syz068) from the other rorquals), and gave as likely that a Bryde's whale near by hears a minke.

## Replay

Python 3.11 or newer; all but `check.py` and `review_check.py` need numpy. `BRYDES` and `BOINGS` are files outside the repository, SHA-256 in [inputs.sha256](../../experiments/minke-then-bryde/inputs.sha256). They are made by `boing.py fetch` ([T-2687](boing-answer.md#replay)) and `bryde.py fetch` ([T-2751](bryde-wait.md#replay)).

```sh
cd experiments/minke-then-bryde
python3 -I cross.py counts BRYDES BOINGS                    # counts.txt
python3 -I cross.py made-up BRYDES BOINGS 1 200 20261225 "no link"   # made-up.txt; other cases of part 1 with 60 runs
python3 -I cross.py made-up BRYDES BOINGS 2 100 20261225    # made-up.txt, part 2
python3 -I cross.py score BRYDES BOINGS                     # output.txt, a minute or two
python3 -I check.py BRYDES BOINGS part2                     # check.txt, some minutes
python3 -I after.py BRYDES BOINGS                           # after.txt, some minutes
python3 -I review_check.py BRYDES BOINGS                    # review_check.txt, some minutes
python3 -I review_hearing.py BRYDES BOINGS 40               # review_hearing.txt, some minutes
python3 -I review_attack.py BRYDES BOINGS 30                # review_attack.txt, some minutes
```

Data, both by the Naval Information Warfare Center Pacific, CC BY-NC 4.0, read through OBIS and not copied here: Guazzo, R. (2024), *Bryde's whale localized acoustic detections off Kauai 2013-2022*, [OBIS-SEAMAP dataset 2284](https://seamap.env.duke.edu/dataset/2284) ([S2751B](../../SOURCES.md#s2751b-brydes-whale-calls-off-kauai)); Guazzo, R. (2022), *Minke whale localized acoustic detections off Kauai*, [doi:10.82144/505c7146](https://doi.org/10.82144/505c7146) ([S2687M](../../SOURCES.md#s2687m-minke-whale-calls-off-kauai)).
