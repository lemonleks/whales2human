# Plan: do Bryde's whales also fall quiet after a minke whale's call, and does the quiet follow the whale or the recorders?

Written before the score. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track, a control for T-2751.

## Question

On the Navy's recorders off Kauai, [T-2751](https://github.com/DenisSergeevitch/whales2human/pull/2751) found almost no placed call of a Bryde's whale from 10 to 30 s after another Bryde's whale's call reached it: 4 calls, 61 due. Its rule could not say why. The whales may wait. Or the recorders and the program that finds the calls may lose a call that follows another one.

This plan asks for the cause, on the same recorders, in two parts:

1. **Another kind of whale.** When the call that arrives is a **minke** whale's, do Bryde's calls go missing as well?
2. **Whose clock?** A call often passes the recorders many seconds before it reaches the listening whale. Do the listener's calls go missing after the moment at the **whale**, or after the moment at the **recorders**? Only minke whales have enough calls for this.

One sentence for the reader: the closest results are T-2751 and [T-2687](../../theories/current/boing-answer.md) (minke whales after minke whales); all recordings here are shared with them; new are the crossing of the two tables and the recorders' own moment.

## How the calls were found

Both tables come from the same 47 recorders, the same team and the same later steps (placing, joining into tracks). The first step differs:

| | Bryde's whale | Minke whale |
| --- | --- | --- |
| Program that finds the call | its own, with a background that remembers about 11 s | its own, with its own long-term background |
| Band it listens in | 11.7 to 82 Hz | 1,320 to 1,450 Hz |
| Recorders needed | 6 | 8 |
| Checked by eye | all tracks | 26 tracks: 4.6% of calls missing |
| Source | [Helble et al. 2024](https://doi.org/10.3389/fmars.2024.1305505) | [Martin et al. 2022](https://doi.org/10.3389/fmars.2022.897298) |

So a minke call should not raise the background of the Bryde's program. We did not measure how much low sound a minke call holds. The published description puts most of its energy at 1,350 to 1,440 Hz.

## Part 1: what each explanation predicts

| Explanation of T-2751's quiet | After a Bryde's call (known) | After a minke call (**asked here**) | Minke calls after a Bryde's call |
| --- | --- | --- | --- |
| A. The whales wait, for their own kind only | gone | as usual | open |
| B. The Bryde's program loses a call that follows another Bryde's call | gone | as usual | as usual |
| C. The whales hush after any call they hear | gone | fewer | open |
| D. The recorders, or the steps shared by both species, fail after any call | gone | fewer | fewer |

**The test parts A and B from C and D. It cannot part A from B, nor C from D for sure.** So "as usual" is no proof that the whales wait. And "as usual" has a further reading: the minke call may be too faint for a Bryde's whale. Minke calls have a middle source level of 166 dB ([Helble et al. 2020](https://doi.org/10.1121/10.0000596)) and reached the recorders at 87 dB against 79 dB of noise in their band. That can be heard near by. At 30 to 45 km it is doubtful. How well a Bryde's whale hears at 1.4 kHz has not been measured.

## Part 2: what parts B from A, in minke whales

T-2687 saw, after its score, that slow minke whales make about two thirds of their usual calls 10 to 30 s after a slow neighbour's call arrives. The same doubt hangs over it: do the whales wait, or does their program lose calls?

A fault in the recorders runs on the recorders' clock. Take a listener outside the field of recorders. The neighbour's call passes the recorders first and reaches the listener later. If the recorders are at fault, the listener's calls go missing after the *first* moment. If the whale waits, after the *second*. We take only arrivals where the two moments lie 20 s or more apart, so that the two windows of 20 s do not overlap.

**The recorders' moment.** A call must be caught by 8 recorders. So we take the moment after which fewer than 8 recorders would still get the listener's call before the neighbour's: time of the call + the 8th largest value of (distance neighbour to recorder − distance listener to recorder) / 1.5 km/s. The recorders' places are read roughly off the published map (figure 3 of Helble et al. 2024) and set in the program as four lines of ten and seven further south. Errors of a few km shift the moment by a few seconds.

**Bryde's whales can not be tested this way:** only 4.8 calls are due between the two moments.

## Data

- **Bryde's whales:** Guazzo, R. (2024), *Bryde's whale localized acoustic detections off Kauai 2013-2022*, version 1.0.0, Naval Information Warfare Center Pacific, [OBIS-SEAMAP dataset 2284](https://seamap.env.duke.edu/dataset/2284), CC BY-NC 4.0. Our saved table has SHA-256 `b9b2b29bb8954b8be2e4ff8b182e9e65e684127d02fdd2824f6a90c9be906845`: 5,974 calls, 145 tracks.
- **Minke whales:** Guazzo, R. (2022), *Minke whale localized acoustic detections off Kauai*, version 1.0.0, same owner, [doi:10.82144/505c7146](https://doi.org/10.82144/505c7146), CC BY-NC 4.0. SHA-256 `4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9`: 223,727 calls, 2,162 tracks.

Both are times (whole seconds, when the whale called) and places. Nothing is copied here. Neither has a track number: a new track begins where time runs back or a gap exceeds 40 minutes. Nobody here has listened to the sounds.

**Seen before this plan:** both earlier pages with all their results, so the quiet after a call of the own kind is known in both species, and for minke whales over all arrivals together (0.65). A count of couples of calls within five minutes, without their order or timing. The counts below. **Not computed:** any call of one species after an arrival of the other, and any split by the recorders' moment.

## Measure

Taken over from T-2751 without change:

1. Places in km: x = (longitude + 159.95) × 102.75, y = (latitude − 22.55) × 110.75.
2. Distance from the caller to the listener's place at that moment, on a straight line between the listener's calls before and after. **Arrival** = time of the call + distance / 1.5 km/s.
3. An arrival counts if the listener's track runs from at least 320 s before to 320 s after it, the distance is at least 10 and under 45 km, the listener has at most 7 calls within 320 s either side of the arrival, and the caller at most 8 within 320 s either side of its call, that call included.
4. **Seen:** the listener's calls from 10 up to (not including) 30 s after arrival. **Due:** 20 s times the listener's own pace from 120 to 300 s before and after. **Ratio** = all seen / all due.
5. The same for 0 to 10 s after arrival, and for "neither has heard the other", from −2 × distance / 1.5 km/s to 0 s before arrival.
6. **Chance level:** every track of both species is moved in time by its own random amount, up to 15 minutes either way, 999 times. p is the share of these worlds with a ratio as low as the real one. Distances stay those of the real table.

Changed, because one whale now hears several minke whales at once: the 95% range comes from drawing whole **days**, whole **groups of overlapping tracks** (either species) or whole **listeners** again 2,000 times, whichever is widest. T-2751 used day or pair.

**Part 2** uses the same steps 1 to 5 for minke whales with minke whales, on arrivals with the recorders' moment 20 s or more before the arrival. Window W: 10 to 30 s after the arrival at the whale. Window R: 10 to 30 s after the recorders' moment. Both are divided by the same calls due. Range by days or groups, whichever is wider.

## Counts, blind to the outcome

| | Arrivals | Calls due in 20 s | Days | Groups | Listeners |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Part 1: Bryde's whale hears a slow minke, 10 to 45 km** | **5,459** | **226.6** | **18** | **12** | **36** |
| 10 to 20 km | 1,226 | 49.7 | 18 | 11 | 32 |
| 20 to 30 km | 1,851 | 77.1 | 16 | 9 | 32 |
| 30 to 45 km | 2,382 | 99.8 | 18 | 12 | 35 |
| 3 to 10 km | 436 | 20.1 | 11 | 6 | 18 |
| Fast minke callers, 10 to 45 km | 3,344 | 132.2 | 11 | 8 | 15 |
| Reverse: slow minke hears a Bryde's whale, 10 to 45 km | 4,753 | 227.7 | 18 | 11 | 102 |
| **Part 2: recorders 20 s or more ahead** | **57,435** | **2,460.6** | **291** | **164** | **1,190** |

**Part 1 is lopsided.** One group, 3 to 6 April 2017, holds 56% of the calls due, and the 18 days are worth about 7 equal ones. All days but one lie in November to April, when minke whales are there.

**Left out in part 1:** 9,075 minke calls reach a Bryde's track at 10 to 45 km. 272 come within 320 s of its ends, 3,344 from fast callers. 36 of 145 Bryde's tracks are used. The claim is about Bryde's whales that call while minke whales call.

## Rule

**Part 1**

- **Quiet:** ratio at most 0.80, its range below 1, p at most .02, ratio at most 0.85 without the pair *and* without the day that carries most of the missing calls, ratio below that for "neither has heard the other", and the first 10 s not more than 0.20 below the ratio. This is T-2751's rule for "wait", with the day added.
- **Loss of another shape:** the first four hold and one of the last two fails, or the first 10 s have a ratio of 0.50 or less. This fits a finder that is deaf for some seconds.
- **No quiet:** the whole range lies above 0.68 (T-2751's number).
- **Not as deep as after their own kind:** the whole range lies above 0.40.
- **Undecided:** anything else.

Reading, fixed now. "Quiet" or "loss of another shape": A and B are not enough, C or D is at work. "No quiet" or "not as deep": C and D can not make the quiet of T-2751 at its full depth, for minke calls as loud as these; A and B stay open. The reverse row is printed and does not decide.

**Part 2**

- **Whale's clock:** ratio in W at most 0.80, and W minus R below 0 over its whole range.
- **Recorders' clock:** ratio in R at most 0.80, and W minus R above 0 over its whole range.
- **Undecided:** anything else.

"Whale's clock" speaks for waiting in minke whales and against a fault in their program. It does **not** settle Bryde's whales, whose program is another one.

## Can the rule tell?

Each made-up set starts from the real tracks moved in time, which cuts every link. Then a quiet or a fault is planted. "As deep as own kind" is the time course of T-2751: 90% of calls missing 5 to 30 s after an arrival, fading to 40% at 90 s, after every minke call from 3 to 45 km.

| Part 1, made-up case | Runs | "Quiet" | "Loss of another shape" | "Not as deep" | "No quiet" | Ratio, mean | First 10 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **No link** | 200 | **1** | 0 | 3 | 196 | 1.01 | 1.01 |
| Spells, a third of the time, in which half of both species' calls are missed | 60 | 1 | 0 | 3 | 56 | 1.02 | 1.04 |
| **Calls never come, as deep as own kind** | 60 | **60** | 0 | 0 | 0 | 0.11 | 0.58 |
| Calls come late, as deep as own kind | 60 | 60 | 0 | 0 | 0 | 0.18 | 0.54 |
| Never come, 70% as strong | 60 | 60 | 0 | 0 | 0 | 0.39 | 0.71 |
| Never come, 50% | 60 | 59 | 0 | 1 | 0 | 0.56 | 0.80 |
| Late, 50% | 60 | 60 | 0 | 0 | 0 | 0.56 | 0.77 |
| **Never come, 35%** | 60 | 54 | 0 | 5 | 1 | 0.71 | 0.85 |
| Never come, 25% | 60 | 19 | 0 | 16 | 25 | 0.81 | 0.88 |
| **Every recorder deaf 60 s after any minke call** | 60 | 60 | 0 | 0 | 0 | 0.00 | 0.00 |
| Every recorder deaf 30 s | 60 | 0 | 60 | 0 | 0 | 0.72 | 0.04 |

**False yes: 0.5% with no link.** A quiet as deep as after their own kind is always found, one of a third in 90%. A loss of about a fifth is often missed: "no quiet" does not exclude it. Whales that hush and recorders that go deaf for a minute get the same word, "quiet", as the table of explanations says.

For part 2 the planted quiet has the time course seen in minke whales and leaves two thirds of the calls. 100 runs a row.

| Part 2, made-up case | "Whale's clock" | "Recorders' clock" | Undecided | Window W | Window R |
| --- | ---: | ---: | ---: | ---: | ---: |
| **No link** | 0 | 0 | 100 | 1.00 | 1.00 |
| **Whales skip calls after the sound reaches them** | **100** | 0 | 0 | 0.63 | 1.01 |
| Whales call later | 100 | 0 | 0 | 0.64 | 0.91 |
| Whales skip, distances wrong by 5 km | 100 | 0 | 0 | 0.64 | 1.00 |
| **All recorders fail from one shared moment** | 0 | **100** | 0 | 0.80 | 0.64 |
| Each recorder fails after the call has passed it | 0 | 100 | 0 | 0.94 | 0.70 |
| The same, calls caught up to 30 km only | 0 | 99 | 1 | 0.82 | 0.68 |
| The same, only recorders where the neighbour is nearer | 0 | 70 | 30 | 0.95 | 0.79 |

No planted fault was ever taken for the whale's clock. [Full output](made-up.txt). In first trials of three runs the late calls were put off only once; they now go on being put off until the time is free. The words for a very short deafness and the wrong distances were added then too. No real count had been made.

## Planned rows that do not decide

Part 1: 3 to 10, 10 to 20, 20 to 30, 30 to 45 and 45 to 80 km; fast callers; "usual" from all 300 s either side; steps of 10 s; every day; the same Bryde's listeners after a call of their own kind. The reverse with the same rows. Part 2: steps of 10 s by how far the recorders are ahead; recorders moved 5 km east or north; only the 40 northern ones.

A second program, `check.py`, counts the planned numbers again with the standard library only.

## What it can not show

- That Bryde's whales wait for each other. "No quiet" leaves a fault in the Bryde's program open.
- That a Bryde's whale heard the minke whale.
- What a call means, or anything directly about sperm whales.
- Part 2 rests on rough places of the recorders and on whales outside the field, where the placing of calls is least exact.

## Notes added on 25 December 2026, after the score and the review

Nothing above was changed.

- **The recorders' places** decide which arrivals count in part 2, and the text above does not list them. They stood in `cross.py`, public in the same commit as this plan. In km, in the coordinates of step 1: ten at each of x = −8.5, −3.5, 2 and 6.5, with y evenly spaced from 25 to −26 (steps of 5.67); and (−3, −31), (0, −30), (2, −33), (8, −32), (−1, −36), (3, −38), (4, −48).
- **Row D of the table of explanations is worded too widely.** It names "the recorders, or the steps shared by both species". The steps share a method, but each species' calls go through them on their own. A minke call never enters the placing, matching or joining of Bryde's calls. So "as usual" speaks only against the recorders. A step that loses a Bryde's call because of another Bryde's call belongs to row B.
- **"C and D can not make the quiet of T-2751 at its full depth" holds for C only if the whales hear minke calls to about 30 km.** The trials above planted the hush at all distances from 3 to 45 km. With hearing up to 20 km the rule says "quiet" in 19 of 40 sets, up to 15 km in 1 of 40 ([output](review_hearing.txt)).
