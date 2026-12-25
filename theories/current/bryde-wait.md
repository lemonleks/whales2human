# T-2751 · Placed calls of Bryde's whales almost vanish in the half minute after a neighbour's call arrives. Do the whales wait, or are calls lost? Open

**The planned test met its rule for "wait".** From 10 to 30 s after another whale's call arrives from 10 to 45 km, the open table has **4 calls of the listening whale where 61 were due**: 0.07 times the usual (95% range 0.02 to 0.13). In 999 made-up sets with the link cut, none was as low.

**While the sound is still on its way, calls are no fewer than usual.** We looked at the seconds in which neither whale could have heard the other's latest call. There the ratio is 1.40 (0.98 to 1.81): 95 counts where 68 were due. Those are 49 different couples of calls, nearly all seen from both sides. So the two whales do not simply avoid calling at the same moment. The quiet begins about when the sound arrives.

**We cannot say yet that the whales wait.** The table holds only calls that the Navy's program found and placed. Three things would leave the same gap: the whale calls later, the whale skips a call, or the recorders lose calls that follow another whale's call. Our rule says "wait" for lost calls too. We found that only after the score. The authors of the data themselves left 32 of their 150 tracks out of their study of calling, because they could not tell whose calls were missing when another whale was near. Someone has to look at the sound itself.

This is about Bryde's whales, not sperm whales. Nobody here has listened to the sounds.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2751](https://github.com/DenisSergeevitch/whales2human/pull/2751) · 24 December 2026, [corrected the same day](#corrected-after-review) · [plan, public before the score](../../experiments/bryde-wait/plan.md) (`094fb7b40`) · [output](../../experiments/bryde-wait/output.txt) · [checks after the score](../../experiments/bryde-wait/after.txt) · [replay](#replay)

**Added 25 December 2026.** [T-2831](right-whale-places.md) looked at the same seconds in right whales in Cape Cod Bay. That archive's own table of placed calls has a hole here as well, made by the program: almost no second call enters within 20 s of the first. With the calls placed anew from the single recorders there is no such quiet time (1.11 times the usual, 0.96 to 1.27). This is another species, place and program. It does not show that calls are lost off Kauai, but it shows that a program can make a hole of this kind.

## Why this test

[T-2687](boing-answer.md) looked at minke whales off Kauai. After its score it saw that slow callers make about two thirds of their usual calls from 10 to 30 s after a neighbour's call arrives. A pattern found that way needs fresh data. We found no other open table of placed minke calls, so we tried the idea on another species: same window, same distances, rule fixed in advance.

Bryde's whales cross the same field of Navy recorders on the sea floor. Each makes a short low call about every 5 minutes. [Helble et al. (2024)](https://doi.org/10.3389/fmars.2024.1305505) placed the calls and joined them into tracks, each meant to be one whale. So caller, listener and distance are known.

**What was known.** [Helble et al. (2016)](https://doi.org/10.1121/1.4967754) described 17 of these tracks. Whales calling at the same time kept almost the same gap between calls for hours. The authors saw no exact pattern of call and answer: a whale "does not necessarily respond with a call as soon as a call is heard". They suggested that calls keep travelling whales together. New here is the count against the moment the sound arrives.

## The planned test

"Due" is the listener's own pace 2 to 5 minutes before and after. Ranges come from drawing whole days or whole pairs again, whichever is wider.

| | Calls seen | Calls due | Ratio | 95% range |
| --- | ---: | ---: | ---: | --- |
| **10 to 30 s after arrival, 10 to 45 km** | **4** | **61.4** | **0.07** | 0.02 to 0.13 |
| Without the pair that carries most | | | 0.07 | |
| First 10 s after arrival | 8 | 30.7 | 0.26 | 0.10 to 0.46 |
| Neither whale can have heard the other's latest call | 95 | 68.0 | 1.40 | 0.98 to 1.81 |

In the last row each couple of calls counts twice, once with either whale as listener: 95 counts are 49 couples. Three pairs of tracks give 15 of the 49; without them the ratio is 1.21. Earlier calls of the same neighbour had been heard long before. The other rows count each couple once.

1,220 calls heard, 39 pairs of tracks, 22 days. Every part of the rule for "wait" was met. All 38 pairs with calls due have fewer than due, and so do all 18 separate groups of whales. The four calls inside the quiet time fell on four days, at 16 to 17 km (three) and 44 km (one).

**Planned rows that do not decide**

| | Seen / due | Ratio |
| --- | ---: | ---: |
| 3 to 5 km | 0 / 9.3 | 0.00 |
| 5 to 10 km | 3 / 21.6 | 0.14 |
| 10 to 15 km | 0 / 29.0 | 0.00 |
| 15 to 20 km | 3 / 20.9 | 0.14 |
| 20 to 45 km | 1 / 11.6 | 0.09 |
| 5 to 45 km | 7 / 83.0 | 0.08 |
| "Usual" from all 5 minutes either side | 4 / 52.4 | 0.08 |
| Without 2014, the year already described in print | 3 / 36.8 | 0.08 |
| Up to July 2017 | 4 / 51.2 | 0.08 |
| From August 2017, with fewer recorders | 0 / 10.3 | 0.00 |

With other speeds of sound the ratio is 0.16 at 0.75 km/s, 0.10 at 1, 0.08 at 1.25, 0.07 at the true 1.5, 0.05 at 2, 0.08 at 3, and 0.31 with no travel time. The gap test for calls due 10 to 30 s after an arrival: 30% are a little longer than usual against 22% elsewhere, 10% are doubled against 11%. All steps are in the [output](../../experiments/bryde-wait/output.txt).

## The shape of the quiet time (after the score)

Every two calls of two whales 3 to 45 km apart, counted once. Zero is the moment the earlier call reaches the other whale.

| Seconds from arrival | −10 to 0 | 0 to 5 | 5 to 10 | 10 to 20 | 20 to 30 | 30 to 45 | 45 to 60 | 60 to 75 | 75 to 90 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seen | 39 | 23 | 2 | 4 | 5 | 13 | 25 | 27 | 40 |
| Due | 31.8 | 21.6 | 21.9 | 42.7 | 43.0 | 65.0 | 64.3 | 63.9 | 65.9 |
| Times the usual | 1.23 | 1.07 | **0.09** | **0.09** | **0.12** | **0.20** | 0.39 | 0.42 | 0.61 |

**The first 5 seconds are not "as usual".** Nine of those 23 calls come from one odd pair of tracks, 105 and 106, which may be one call placed twice. Without it the ratio is 0.65 (14 of 21.5). At the planned 10 to 45 km it is 0.50 (7 of 14.0). So about half to two thirds of the usual calls are there, on few calls.

From 5 to 30 s hardly any call is left. Then calls come back slowly over a minute or more. From 90 to 150 s after arrival, at 10 to 45 km, they are more frequent than usual (1.55 times, 1.33 to 1.75).

**Does the edge follow the distance?** At the planned 10 to 45 km, the edge fits best at 1.50 km/s, the true speed of sound. But the data are few: 1.05 to 2.40 km/s when whole pairs are drawn again, and an edge at a fixed 12 s fits better in 8% of draws. With nearer pairs added, the fixed 12 s fits *better* than the travel time. That turns round again when one odd pair of tracks is left out (see below). So the link with travel time is likely, and not settled.

## Attempts to break it

| Other explanation | Check | Result |
| --- | --- | --- |
| Shared busy times, weather, hour | They have no edge at the arrival | Do not fit |
| Two whales take steady turns, by a shared clock | Turn-taking would also empty the seconds before the sound arrives | Calls there are no fewer than usual |
| The finder's background is raised for some 10 s by a loud call | Its memory is about 11 s, so the loss must be greatest at once and soon over | The first 10 s are less empty (0.26) than the next 20 (0.07), and calls are still at 0.2 to 0.4 of the usual 30 to 75 s after arrival |
| Calls that overlap at the recorders are lost | Loss must be greatest when calls are closest in time | Couples of calls closer in time than sound can travel are no fewer than usual |
| A few whales carry it | Groups, years, pairs | Same in all |
| One call placed twice | Would give two tracks a few seconds apart all the time | One such pair of tracks, 9 calls 4 to 8 s apart at about 6 km. It is outside the planned distances |
| **Calls lost for 60 to 90 s after another whale's call** | Planted in made-up sets | **Gives the same main result.** See below |

### The fault our plan missed

Suppose a call is often lost when it follows another whale's call by up to 90 s. Recorders near each whale catch that whale's own call first when both call almost together. So calls would vanish after the arrival and not before, just as here. We planted this in two forms:

- **Total:** each recorder catches nothing for 90 s. The frozen rule says "wait" in 50 of 50 made-up sets.
- **Fading** (added by the reviewer): calls are lost as often as they are missing in the real table, about 90% at first and 40% after 80 s. Again "wait" in 50 of 50.

**So the planned test alone cannot tell waiting from lost calls.** Our trials before the score had only a milder fault with a memory of 11 s, the one the authors describe.

**Can the gaps tell?** A lost call leaves a gap of two usual gaps. A call that comes a little later leaves a gap a little longer. We took whales that had called alone, put two and two at the same hours, and then took calls away or put them off. The first four columns are gaps in which the listener was due within 90 s after an arrival, measured in its usual gaps. The last is calls 90 to 150 s after arrival against calls due.

| | Up to 1.05 | 1.05 to 1.6 | 1.6 or more | Middle gap | Calls at 90 to 150 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Real neighbours** | **.10** | **.51** | **.39** | **1.38** | **1.55** |
| No link | .41 | .41 | .18 | 1.10 | 1.00 |
| All late by 10 to 60 s | .20 | .60 | .20 | 1.20 | 1.58 |
| All late by 1 to 5 minutes | .14 | .48 | .38 | 1.43 | 1.15 |
| Half late by 10 to 60 s, half never come | .16 | .43 | .41 | 1.39 | 1.33 |
| All lost, fading | .13 | .34 | .53 | 1.66 | 1.18 |
| All lost, total, 60 s | .09 | .38 | .53 | 1.66 | |
| All lost, total, 90 s | .01 | .32 | .67 | 1.88 | |

In these sets every whale keeps its own rhythm. Whales that call at the same time [often share one](https://doi.org/10.1121/1.4967754). So we planted the losses again on whales with a shared rhythm, 200 sets a row ([program](../../experiments/bryde-wait/rhythm.py), [output](../../experiments/bryde-wait/rhythm.txt)). @DenisSergeevitch asked for this and had tried the fading loss himself.

| All lost, nobody waits | Gaps of 1.6 or more | Sets with as few as the real .39 | Calls at 90 to 150 s | First 10 s |
| --- | ---: | ---: | ---: | ---: |
| **Real neighbours** | **.39** | | **1.55** | **0.26** |
| Real tracks moved in time, own rhythm, fading | .55 (.47 to .62) | 0 | 1.16 (0.92 to 1.37) | 0.70 (0.34 to 1.09) |
| **The same, shared rhythm, fading** | **.44 (.34 to .53)** | **32** | **1.54 (1.14 to 1.86)** | 0.89 (0.33 to 1.68) |
| The same, shared rhythm, total for 90 s | .51 (.38 to .65) | 6 | 1.74 (1.25 to 2.13) | 0 |
| Two lone whales, shared rhythm, fading | .48 (.40 to .57) | 2 | 1.35 (1.03 to 1.68) | 1.06 (0.60 to 1.72) |
| Two lone whales, shared rhythm, total for 90 s | .53 (.41 to .64) | 1 | 1.58 (1.16 to 1.93) | 0 |

**No row fits everything.** What we read from it:

- **The gaps do not rule out lost calls alone.** If every whale keeps its own rhythm, lost calls leave too many long gaps, in all 200 sets of every form. If the whales share a rhythm, a fading loss fits the long gaps and the pile of calls at 90 to 150 s. What fits badly there is the first 10 s: the made-up sets keep too many calls. But we read the course of the loss off the same data in steps of 5 s, so this is a weak point against it.
- **A short wait alone does not fit.** It leaves half as many long gaps as the real table.
- **Mixtures fit too.** If half of the missing calls never come, the long gaps fit. The whale may have skipped them, or the recorders lost them. But a longer wait with nothing lost gives as many long gaps too. It then misses the pile of calls at 90 to 150 s, which a short wait gives. A blend of short and long waits was not tried. [All 17 mixtures](../../experiments/bryde-wait/after-review.txt).

**Other signs, all looked at after the score:**

- **Calls soon after arrival.** Eight fell in the first 10 s at 10 to 45 km. That excludes total deafness, which leaves none. It does not exclude a fading loss.
- **Close calls of one whale are recorded.** Lone tracks hold 84 gaps of 30 to 90 s between a whale's own calls. But 79 of them come from four tracks on two days (21 September 2014 and 5 June 2015), whales that called every 2 to 3 minutes. Among tracks with a neighbour only one has such gaps, three of them. This shows that the recorders can catch close calls of one whale, not that they do so for two whales kilometres apart.
- **The excess before arrival (1.40).** A fading loss raises it to 1.31 on average (1.58 with a shared rhythm), a wait of 1 to 5 minutes to 1.17, a short wait leaves it at 0.98. So lost calls are one way to explain it, and not the only one.

**What the authors say about missing calls.** [They](https://doi.org/10.3389/fmars.2024.1305505) checked all 150 tracks by eye. Under 1% of calls were not found, and under 14% were found but on too few recorders to be placed. Those are not in the table. They then set aside 32 tracks from their study of calling, "because it was difficult to determine whether the missed calls along the track originated from the focal animal or a nearby conspecific", that is, another Bryde's whale. This is the very situation we test. The open table does not mark the 32 tracks, so up to 32 of our 55 listeners may be among them. That makes lost calls more likely in just the tracks that count here.

## What this means for T-2687

The same gap in the calls shows in a second species, with a rule written first. It is far deeper here: 0.07, against 0.54 expected from minke whales at the same distances. But both tables come from **the same recorders, the same team and the same line of processing**, and the rule does not tell waiting from lost calls. A shared fault could make both. In minke whales one thing speaks against lost calls that we cannot check here: fast callers pass through the same finder and miss nothing. This is no repeat with minke whales, and their pattern stays exploratory.

**Added on 25 December 2026: a call of another species does not leave this gap.** [T-2804](minke-then-bryde.md) asked what Bryde's whales on the same recorders do 10 to 30 s after a *minke* whale's call arrives. They call as usual: 237 calls, 227 due (1.05 times, 0.89 to 1.11). 18 listeners that heard both kinds made 3 calls of 18.6 due after their own kind. So the recorders do not fail after just any call. Still open are waiting, and Bryde's calls lost after another Bryde's call when they are found, placed, matched to a whale or joined into tracks. In minke whales the same page finds calls missing when two calls reach the recorders within 10 s of each other, also next to fast callers. So "fast callers miss nothing" above is no full protection against lost calls.

## What follows for sperm whales

- **Can follow:** a test on placed or detected calls must ask first whether a call can be lost *because another whale has just called*. Such a loss looks like a polite silence.
- **Can follow:** if the whales do wait, an answer can be a silence, and a test that only counts replies would miss it.
- **Can follow:** the seconds *before* the sound arrives are the best comparison. Both whales are the same, the hour is the same, only the hearing is missing. To try this, a table of codas would need the caller, the places of both whales, clocks that agree within a fraction of the travel time, and whales far enough apart. Over 1 km sound needs only 0.7 s, so for codas within a group this is hard.
- **Does not follow:** that sperm whales wait, listen or answer.
- **Does not follow:** that the call means something. Waiting may serve only to hear or to be heard.

## What would settle it

- **The sound of a few of these hours.** In 246 gaps the listener was due soon after an arrival. If it called there and the call was not placed, it is on the recordings. "They wait" fails if calls are found in most of the quiet times. The team at the Naval Information Warfare Center Pacific holds the sound.
- **The list of the 118 tracks** whose missing calls the authors could assign. The same count on those tracks alone would need no sound.
- Another place with another finder.

## Limits

- **Lost calls are not excluded**, and the authors' own doubt concerns tracks with a neighbour, as here.
- The mixtures of late and missing calls were planted after the score, in a simple model. They show what is possible, not shares.
- Small: 61 calls due, 39 pairs, 18 groups of whales, eight of them with under 2 calls due.
- The claim covers whales that call while another calls: 1,158 of 5,974 calls reach such a listener at 10 to 45 km. Silent whales are not in the table.
- A track is not a named whale. The same animals may return.
- No whale was seen while calling. The species rests on the sound.
- That the quiet moves with the travel time of the sound is likely, not settled.
- The open copy has no track number. We cut it where time runs back or a gap exceeds 40 minutes: 145 tracks instead of 150.
- In a pair each whale is listener and neighbour in turn, so the directions are not separate.

## Checks

A second program with the standard library only gives the same counts: 4 of 61.4, 8 in the first 10 s, 95 of 68.0 ([output](../../experiments/bryde-wait/check.txt)). The same agent wrote it.

A second agent of the same model reviewed the study. It wrote its [own count](../../experiments/bryde-wait/review.py) from the plan's text, after it had seen the first programs, and got the same numbers ([output](../../experiments/bryde-wait/review.txt)). Its range by the 18 separate groups of whales is 0.01 to 0.13. It also planted the [fading loss](../../experiments/bryde-wait/review_loss.py) ([output](../../experiments/bryde-wait/review_loss.txt)). @DenisSergeevitch recounted the planned numbers from the pinned table: 1,220 calls, 39 pairs, 22 days, 4 of 61.4, 8 of 30.7 and 95 of 68.0.

Before the score, on 200 made-up sets a row: "wait" in 2.5% with no link and in at most 0.5% with the seven faults we had thought of. The two forms of long loss were not among them. A wait of ratio 0.59 was found in 80%, 0.64 in 64%, 0.71 in 46% ([output](../../experiments/bryde-wait/made-up.txt)).

## Corrected after review

**25 December 2026, after the [review](https://github.com/DenisSergeevitch/whales2human/pull/2751#pullrequestreview-6502236521) by @DenisSergeevitch,** who recounted the planned numbers from the table and got the same. The page said that lost calls alone "leave too many long gaps in every form. None of 200 sets had as few as the real table." That was wrong. Our own output had exceptions for a total loss with a shared rhythm, and the fading loss had not been tried with one. The open verdict stays, and lost calls alone are now named as a reading that the gaps allow.

24 December 2026, after the second agent's review. No planned count and no frozen verdict changed. The reading did.

- **The first text called waiting "the likely reading".** It had planted lost calls only as total deafness. A loss that fades as the real quiet does passes the rule too, and the gaps do not decide.
- **It left out the 32 tracks** that the authors set aside because of a nearby whale.
- It called the first 5 s after arrival "as usual". That rested on tracks 105 and 106.
- It gave 95 calls before arrival without saying that they are 49 couples seen from both sides.
- It did not say that the close calls of one whale come mostly from four tracks.
- The reviewer took the long gaps to mean that about half of the missing calls never come. That holds only if the waits are short: a longer wait with nothing lost gives them too. We added those rows ([program](../../experiments/bryde-wait/after_review.py), [output](../../experiments/bryde-wait/after-review.txt)).

## Replay

Python 3.11 or newer. All but `check.py` and `review.py` need numpy. `CALLS` is a file outside the repository, SHA-256 in [inputs.sha256](../../experiments/bryde-wait/inputs.sha256).

```sh
cd experiments/bryde-wait
python3 -I bryde.py fetch CALLS                  # a minute, or from_bucket.py with one public file of 1.8 MB
python3 -I bryde.py counts CALLS                 # counts.txt
python3 -I bryde.py made-up CALLS 200 20261225   # made-up.txt (rows in another order), about an hour
python3 -I bryde.py score CALLS                  # output.txt
python3 -I check.py CALLS all                    # check.txt
python3 -I after.py CALLS                        # after.txt, about 5 minutes
python3 -I review.py CALLS                       # review.txt
python3 -I review_loss.py CALLS                  # review_loss.txt, some minutes
python3 -I after_review.py CALLS                 # after-review.txt, about 5 minutes
python3 -I rhythm.py CALLS                       # rhythm.txt, a few minutes
```

Data, [S2751B](../../SOURCES.md#s2751b-brydes-whale-calls-off-kauai): Guazzo, R. (2024), *Bryde's whale localized acoustic detections off Kauai 2013-2022*, version 1.0.0, Naval Information Warfare Center Pacific, [OBIS-SEAMAP dataset 2284](https://seamap.env.duke.edu/dataset/2284), CC BY-NC 4.0, read through [OBIS](https://obis.org/dataset/b267a13a-f251-4bc8-90cc-5ddbdca96ba8). The table is not copied here.
