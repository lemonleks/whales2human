# Plan: does a Bryde's whale fall quiet just after a neighbour's call reaches it?

Written before the score. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track.

## Question

[T-2687](https://github.com/DenisSergeevitch/whales2human/pull/2687) looked at minke whales off Kauai, placed by the Navy's recorders on the sea floor. Its planned test was undecided. A pattern chosen *after* the score was strong: when two whales both call slowly, the listener makes about two thirds of its usual calls from 10 to 30 s after the other's call reaches it. That is a lead and no finding, because it was found on the table on which it was chosen.

**Does the same quiet time appear in another species that nobody has scored this way?** Bryde's whales cross the same field of recorders and also call slowly, about every 5 minutes.

This is a test of the idea in a second species. It is not a repeat with minke whales: we found no open table of placed minke calls outside the one already used.

One sentence for the reader: the closest results are T-2687 and [Helble et al. (2016)](https://doi.org/10.1121/1.4967754); no encounter is shared with any page here; a dip after the *arrival* of the sound, and none while neither whale can have heard the other, would separate waiting from shared busy times.

**What the owners of the data already wrote.** Helble et al. (2016) described 17 of these tracks, all from 2014. They saw no exact call and countercall pattern. They did see that two whales calling at the same time kept almost the same gap between calls for hours, and they suggested that the calls keep travelling whales together. They gave no count of calls against arrival. [Helble et al. (2024)](https://doi.org/10.3389/fmars.2024.1305505) studied swimming and gaps in the whole set, not single calls of neighbours.

## Rivals

| Explanation | 10 to 30 s after arrival | First 10 s after arrival | Neither has heard the other |
| --- | --- | --- | --- |
| **The listener waits** | clearly down | a little down | about as usual |
| No link | as usual | as usual | as usual |
| Both share a rhythm with no fixed order | as usual on average, wide range | same | same |
| Noise hides calls of both in the same minutes | as usual | as usual | as usual |
| Two calls overlap at the recorders and one is lost | about as usual | a little down | clearly down |
| **The call finder is dulled for some seconds by a loud call** | down | **far down** | a little down |
| Two whales take turns at half a cycle, by any means | down | down | down |

The dulled finder is the most dangerous artefact. The authors' finder compares each sound with a background that remembers about 11 s (999 parts old, 1 part new, every 1,024 samples at 96 kHz). A loud call raises that background, so a call soon after it can be missed. The recorders lie near both whales, so this too follows the arrival. But it must hit the first 10 s hardest. The rule uses that.

The last row is **not** separated from waiting by this test. A steady order between two whales more than 10 km apart would also need hearing, or a shared start, but not a reaction to each call.

## Data

Guazzo, R. (2024), *Bryde's whale localized acoustic detections off Kauai 2013-2022*, version 1.0.0, Naval Information Warfare Center Pacific, [OBIS-SEAMAP dataset 2284](https://seamap.env.duke.edu/dataset/2284), CC BY-NC 4.0. Read on 24 December 2026 through the [OBIS](https://obis.org/dataset/b267a13a-f251-4bc8-90cc-5ddbdca96ba8) interface with `bryde.py fetch`. Saved columns: record number, time (whole seconds, UTC, when the whale called), latitude, longitude. SHA-256 of the saved table `b9b2b29bb8954b8be2e4ff8b182e9e65e684127d02fdd2824f6a90c9be906845`. It is not copied into this repository.

5,974 calls. The authors' paper has 6,042 calls in 150 tracks from 2011 to 2022; the open table starts in August 2013. They checked the calls of each track by eye: under 1% missed or false, up to 14% heard but not placed, and so absent here.

**Tracks.** The open copy has no track number. Its rows are kept track by track. We begin a new track where time runs backwards or a gap exceeds 40 minutes, the authors' own limit. That gives 145 tracks, the shortest with 12 calls, the authors' own minimum. A few borders may stay hidden.

Nobody here has listened to these sounds. The species rests on the authors' reading of the call: no whale was seen while calling.

## What was seen before this plan

Both papers, the shape of the table (track lengths, gaps between a whale's own calls, distances between tracks) and the counts below. The number of calls after the real arrivals has not been computed. Every trial used tracks moved in time.

## Measure

1. **Positions** in km: x = (longitude + 159.95) × 102.75, y = (latitude − 22.55) × 110.75.
2. **Pair.** Two tracks that overlap in time, each once as listener and once as neighbour. Distance at each call of the neighbour: to the listener's place at that moment, on a straight line between the listener's calls before and after.
3. **Arrival** = time of the neighbour's call + distance / 1.5 km/s.
4. **Use** an arrival if the listener's track runs from at least 320 s before it to at least 320 s after it, the distance is at least 10 and under 45 km, and both call slowly: at most 7 calls of the listener within 320 s either side of the arrival, and at most 8 of the neighbour within 320 s either side of its call, that call included.
5. **Observed:** the listener's calls from 10 up to (not including) 30 s after arrival.
6. **Due:** 20 s times the listener's own pace from 120 to 300 s before and after the arrival.
7. **Ratio** = all observed / all due.
8. **First 10 s:** the same for 0 to 10 s after arrival. **Neither has heard the other:** the same from −2 × distance / 1.5 km/s to 0 s before arrival, when the two calls are closer in time than sound can travel. This is the check of the mirror in time.

**Window and slow class carry over unchanged** from T-2687 (steps 4 to 6). The middle gap is 318 s here and about 7 minutes in slow minke whales, so the window is a similar share of the cycle (6% and 5%). All arrivals that pass the distance and time limits also pass the slow limit.

**Unit:** the day of the arrival or the pair of tracks, whichever gives the wider range. The 95% range comes from drawing whole units again 2,000 times.

**Chance level:** each track is moved in time by its own random amount, up to 15 minutes either way, 999 times. That cuts any link and keeps every whale's rhythm. p is the share of these worlds with a ratio as low as the real one.

## Counts, blind to the outcome

| Distance | Calls heard | Pairs | Days | Calls due in 20 s | Fullest pair | Worth equal pairs / days |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 to 5 km | 215 | 18 | 14 | 9.3 | .27 | 7 / 5 |
| 5 to 10 km | 450 | 29 | 16 | 21.6 | .14 | 16 / 9 |
| **10 to 45 km** | **1,220** | **39** | **22** | **61.4** | .09 | 21 / 12 |
| 10 to 15 km | 559 | 32 | 19 | 29.0 | .13 | 15 / 8 |
| 15 to 20 km | 404 | 19 | 14 | 20.9 | .22 | 9 / 10 |
| 20 to 45 km | 257 | 13 | 9 | 11.6 | .18 | 8 / 4 |

**The set is small: 61 calls due**, against 17,884 in minke whales. By year: 2013 0.9, 2014 24.6, 2015 7.1, 2017 19.1, 2020 9.8.

**What is left out.** 2,072 arrivals fall inside a listener's track. 83 lie within 320 s of its ends, 736 come from under 10 km and 33 from 45 km or more. 1,220 remain, made by 1,158 different calls, 19% of the table. Of 145 tracks, 70 overlap with another one and 55 are used as listeners. The claim concerns whales that call while another one calls.

## Rule

- **Wait:** ratio at most 0.80, its range below 1, p at most .02, ratio at most 0.85 without the pair that carries most of the missing calls, ratio below that for "neither has heard the other", **and** the first 10 s not more than 0.20 below the ratio (else a dulled finder explains it as well).
- **No wait of the minke size:** the whole range lies above 0.68, the minke figure with the wider "usual".
- **Undecided:** anything else.

**One part of T-2687's rule is dropped.** It asked that the dip be deepest at the true speed of sound. With 61 calls due, made-up whales show that this can not be judged: see "without travel time" below. The speeds are printed and do not decide. So even a yes here would not show again that the quiet moves with the travel time.

## Can the rule tell?

Every case starts from the real tracks moved in time, which cuts any link. Then an artefact or a wait is added. A planted wait follows the time course seen in minke whales, with the given share at its deepest; the listener's later calls shift along. The finder cases use a grid of 48 recorders over 20 by 58 km; "caught at 14 km" means that a lone call is just caught there, and a call must be caught by 6 recorders.

| Made-up case, 200 runs each | "Wait" | "No wait of the minke size" | Undecided | Ratio, mean | First 10 s | Neither has heard |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **No link** | **5** | 117 | 78 | 1.00 | 1.00 | 1.00 |
| Spells of 3 to 20 minutes, a third of the time, in which half of all calls are missed | 1 | 113 | 86 | 1.04 | 1.02 | 1.01 |
| All whales of a group share one rhythm, each at its own random offset | 0 | 100 | 100 | 1.28 | 1.25 | 1.28 |
| Calls arriving within 5 s of another one are lost at that recorder | 0 | 123 | 77 | 1.03 | 0.93 | 0.36 |
| Dulled finder, caught at 20 km | 1 | 56 | 143 | 0.89 | 0.18 | 0.93 |
| Dulled finder, caught at 14 km | 0 | 24 | 176 | 0.80 | 0.12 | 0.85 |
| Dulled finder, caught at 11 km | 0 | 1 | 199 | 0.63 | 0.08 | 0.71 |
| Shared rhythm and dulled finder, 14 km | 0 | 34 | 166 | 0.99 | 0.14 | 1.04 |
| Wait, 30% at its deepest | 91 | 8 | 101 | 0.71 | 0.78 | 0.96 |
| Wait, 35% | 127 | 1 | 72 | 0.64 | 0.80 | 0.94 |
| **Wait, 40%** | **160** | 1 | 39 | 0.59 | 0.74 | 0.96 |
| Wait, 50% | 182 | 0 | 18 | 0.51 | 0.68 | 0.93 |
| Wait, 60% | 197 | 0 | 3 | 0.42 | 0.65 | 0.93 |
| Wait, 50%, but counted from the moment the neighbour called | 97 | 0 | 103 | 0.60 | 0.53 | 0.69 |
| Two whales take turns at half a cycle | 54 | 0 | 146 | 0.39 | 0.37 | 0.31 |

**False yes:** 2.5% with no link, at most 0.5% in the seven artefact cases.

**Found:** the size to look for depends on distance. The minke ratios were 0.52 at 10 to 20 km, 0.58 at 20 to 30 and 0.75 at 30 to 45. Weighted by the calls due here, most of them from under 20 km, that gives 0.54. A wait a little weaker than that (0.59) is found in 80% of runs. A wait of 0.64, the minke figure over all distances, is found in 64%, and one of 0.71 in 46%. So a miss of a weaker wait is likely, and "undecided" is a likely word.

The last two rows are no false alarms of chance. They are other kinds of link, and the rule often calls them "wait". A wrong start of the clock (the moment of calling instead of the arrival) gives a lower ratio with no travel time than with it in 83% of runs. But a true 40% wait gives the wrong order in 22%. That is why the speed of sound does not decide.

[Full output](made-up.txt). The rule changed twice in earlier trials on made-up whales, before any score. First, the first 10 s had to lie above the ratio; that threw out real waits, so 0.20 below is now allowed. Then p went from .05 to .02, because 200 runs with no link gave 5% false yeses at .05.

## Planned rows that do not decide

Other distances (3 to 5, 5 to 10, 10 to 15, 15 to 20, 20 to 45, 5 to 45 km); "usual" from all 300 s either side; other speeds of sound; steps of 10 s and 30 s around the arrival; without 2014, the year already described in print; up to July 2017 and from August 2017, when some recorders had failed; pairs with fewer and with more calls than due; every pair; and whether gaps that would have ended in the quiet time are a little longer (a wait) or doubled (a lost call).

## What it cannot show

- Whether a wait is a reaction to each call or a steady turn-taking.
- A weak wait. See the row with 0.71.
- Whether a whale waits to listen, to be heard, or for another reason, or what a call means.
- Anything about silent whales: they are not in the table.
- Anything directly about sperm whales.

If the answer is no, T-2687's pattern stays what it is now, an unconfirmed lead in minke whales, and it does not extend to this species at that size.
