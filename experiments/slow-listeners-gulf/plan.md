# Plan: do hunting whales go on hunting when slow clicks begin, inside the Gulf of Maine too?

Written on 31 December 2026, before any listener at these recorders was compared before and after a slow click. Owner @sergekzhr, with a Claude Code agent (Opus 5.6).

## Question

[T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov found at one place, the Northeast Channel at the entrance to the Gulf of Maine, that hunting whales go on hunting when another whale begins to make slow clicks: −1.0 points of their time in the next minute (−2.7 to +0.5), 1,047 listeners. It has not been repeated anywhere else. [T-5184](../onset-elsewhere/README.md) looked for a second place in the minute tables of T-2986 and found too few cases. It did not count the 13 recorders inside the Gulf that @abarsegov read for [T-2859](../../theories/current/near-quiet.md).

**Closest result:** T-2038, whose first rule we take unchanged. **Shared encounters:** no recording is shared. The 13 recorders stand at four other places, 85 km and more from the entrance, but in the same years. Of our 216 recordings 90 fall on a date with a slow-click row at the entrance and 18 within 30 minutes of one. The same whales may visit both.

**What tells the explanations apart**

| If … | then inside the Gulf |
| --- | --- |
| slow clicks do not stop a hunt | no change, as at the entrance |
| whales at the entrance are used to them (rows in 9.5% of its recordings, in 3.0% of those inside the Gulf) | a change here |
| "no change" comes from listed directions that are no sperm whales, or from chance rows | no change in the whole list, but a change where the row is steady or the listener has a steady beat |

## Data

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences: four-channel files at 16 kHz of the 13 deployments in [arrays.json](../near-quiet/arrays.json), February 2021 to March 2025. Only the 216 recordings that hold a case are read. [Counts](supply.txt), from the committed tables of T-2859:

| | Listeners | Beginnings | Weeks |
| --- | ---: | ---: | ---: |
| **All** | **392** | 226 | 82 |
| Steady row: scatter of its gaps below 0.06 | 136 | 81 | 45 |
| Listener with a beat: 10% or more of its clicks in chains, beyond chance | 131 | 90 | 42 |
| Both | 58 | 38 | 21 |

**Seen before.** T-2859 asked of these recordings whether a whale with a neighbour near in direction makes fewer slow clicks. We read its page. Rows, directions and beats are its committed tables. Nobody has published, and we have not computed, a listener's clicks before and after a beginning here. As a check of our installation we read four recordings of the entrance again and got its published rows and listener series exactly.

## Every rule

1. **Clicks, rows, listeners:** the program of T-2038, [slow.py](../slow-listeners/slow.py), unchanged, with the array shapes of T-2859. A *row* is five slow clicks or more from one direction, usual gap 4.3 to 8 s, scatter below 0.12, no other click from there within 2.5 s. A *listener* is a direction with 30 usual clicks or more within 6 degrees and 20 intervals of 0.25 to 1.6 s, more than 15 degrees from every row of the recording.
2. **Beginning:** the first slow click of a row, 60 s or more from both ends of the recording and more than 90 s after the beginning of the row before.
3. **Clicking:** share of 5-second steps with two clicks or more. **Change:** the minute after minus the minute before, from the step boundary nearest to the beginning.
4. **Steady row:** scatter below 0.06, the limit T-2859 chose. More than half of all rows inside the Gulf may be chance, few of the steady ones.
5. **Beat:** the value in [beats.csv.gz](../near-quiet/beats.csv.gz) for the listed direction nearest to the listener, less than 6 degrees away, 0.10 or more, the limit of T-2859. No match counts as no beat. The beat is read over the whole recording, also after the beginning. It is a share of the clicks made, so a whale that falls silent keeps it, unless too few clicks are left.
6. **Interval:** 95%, 4,000 draws of whole calendar weeks, all recorders together. **Random moments:** 200 draws of one moment for each beginning, in the same recording, the same listeners.

## Verdict, from one run of `gulf.py score`

| Verdict | When |
| --- | --- |
| **They react** | the interval of all leaves out 0 and the change lies outside 95% of random moments (rule 1 of T-2038) |
| **They go on hunting here too** | the interval of all lies inside ±0.04 (rule 1 of T-2038), **and** those of the steady rows and of the listeners with a beat each lie inside ±0.08 |
| No average change in the list, open for sperm whales | only the first of these |
| Open | otherwise |

Fewer than 300 listeners or 12 weeks after reading the sound: no verdict, as in T-2038. If a part (steady, beat) leaves out 0 and its own random moments, it is reported as a lead without a vote.

**Reported without a vote:** both parts together, the caller's own usual clicks (at the entrance they fall by 4.2 points, partly made by the method), 30 s and 120 s, each recorder left out, the recordings within 30 minutes of a row at the entrance left out.

**We expect** "they go on hunting here too", or "open" because the sample is small.

## What the test can see ([output](power.txt))

1,000 made-up studies a row on our case list, with listeners of the entrance drawn week by week and their mean change taken off.

| Silent for the whole minute after | "Go on here too" | Interval of all below 0 |
| --- | ---: | ---: |
| nobody | 50% | 3.5% |
| one in twenty | 32% | 18% |
| one in ten | 12% | 49% |
| one in five | 0% | 95% |
| one in five, at steady rows only | 12% | 28% |
| three in ten, at steady rows only | 1.4% | 48% |
| three in ten of those with a beat only | 2.3% | 43% |

So a yes speaks against one listener in five falling silent, and against three in ten where the row or the listener is surest. It says little about one in twenty. Even if nobody reacts, half of such studies end without a yes.

## What it cannot show

- That a listener heard the slow clicks, how far away the caller was, or who either whale is.
- A turn, a dive, a change of pace, an answer later than two minutes, or whales that stop while as many others begin.
- A steady beat makes a sperm whale likely. Nobody saw one.

---

**Note after the score, 31 December 2026.** The plan above is as frozen. Rule 1 says that a listener is a direction more than 15 degrees from every row. `slow.py`, which the rule takes unchanged, takes out the clicks within 15 degrees of a row before it looks for directions, so a listener's centre can be nearer. This was so for 3 of 386 cases. The [result page](README.md#corrected-after-review) gives the count under both readings.
