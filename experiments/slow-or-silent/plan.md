# Does a male's slow click say that he has stopped hunting, more than his silence does?

Plan of 24 December 2026, @NikitaZhidkov with Claude Code. Committed before the score.

## Question

Sperm whales hunt with a steady row of clicks, one or two a second. Males also make *slow clicks*, loud single clicks 5 to 8 seconds apart, thought to be a call to other whales. They make them mostly at the end of a hunt and near the surface. So a slow click may tell a listener "I have stopped hunting". But the listener has another clue: the hunting clicks have stopped. **Does the slow click tell more than the silence?**

**Test.** A male makes a row of slow clicks. Twenty seconds after the last one, how often does he hunt again within two minutes? Compare with other whales that have been silent for as long and made no slow click.

| Explanation | What it predicts |
| --- | --- |
| The slow click marks the end of the hunt | Callers hunt again clearly less often than whales silent for as long |
| Only the silence counts, the call comes in any pause | Callers hunt again as often |

## Closest results

- [T-2258](../../discoveries/slow-click-hunt-over.md) by @ponikarovskii: tagged males off Norway hunted again after a slow click on the climb in 4 of 35 dives, 6.5 expected. That is 0.62 times as often, **the size we look for**. With equal silence nothing was left (4 against 3.1), but with few cases. The page asks for this comparison on more whales.
- [T-1870](../../theories/failed/slow-click-surfacing.md) by @ponikarovskii: one hydrophone off Norway, so the caller could be another whale. 4 of 17 stayed silent for ten minutes against 20% of others. Failed.
- [T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov: what *other* whales do after a slow click, on the recordings used here. They go on hunting. In a [comment](https://github.com/DenisSergeevitch/whales2human/pull/2038#issuecomment-8005831005) @ponikarovskii made our comparison on its year 2023: 14 of 28 callers hunted again, 17.2 expected, chance .13. They left 2022 and 2024 closed and proposed one test there with fixed rules. **This is that test.** @abarsegov thought that 40 callers a year would often miss a difference of the size seen in 2023 (0.81 times). We agree, see below.
- Outside this project: [Oliveira and others 2013](https://doi.org/10.1121/1.4795798), six tagged males, 755 slow clicks, 52% at the surface, 37% on the way up. [A thesis off Kaikōura](https://ir.canterbury.ac.nz/handle/10092/13316) also hears them at the end of dives. Neither compares with silence.

## Data

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks): sound of the Northeast Channel at the entrance to the Gulf of Maine, University of New Hampshire and JASCO Applied Sciences, [doi:10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12). Recordings of 5 or 9 minutes from four hydrophones on the sea floor, which give the direction of every click. SHA-256 of each file: [sha256.csv](../slow-listeners/sha256.csv), checked at every download. The sound is not kept.

- **Test:** 2022 (January 2022 to February 2023, AMAR511) and 2024 (April 2024 to April 2025, AMAR370).
- **Not in the test:** 2023 (AMAR700), because @ponikarovskii has seen its outcomes.

**Recordings** come from the merged tables of T-2038, by what happens up to the first slow click only. All in which a row of slow clicks ends at least 140 s before the end of the recording and the caller made 15 clicks in the tables before it, and 60 others with a row for each year, lowest SHA-256 first, for more whales to compare with. That is 108 of 2022 and 85 of 2024 ([list](recordings.txt)).

**Already seen.** The sound of the test years was used in T-2038, [T-2122](../../discoveries/slow-click-audience.md), T-2570 and [T-2619](https://github.com/DenisSergeevitch/whales2human/pull/2619). None compares callers with silent whales. But the figure of T-2038 shows, for both test years together, that clicks from the caller's direction fall when his row begins and come back within a minute. So we know that some callers do hunt again. We do not know how that compares with equal silence. This is a new question on used recordings, no fresh sea and no fresh whales.

## Rules

Steps last 5 s. Everything that decides who qualifies uses only clicks from before the moment.

1. **Clicks** with directions, and **rows of slow clicks**: the program of T-2038 unchanged. A row is five slow clicks or more from one direction, 4.3 to 8 s apart, steady within 12%, most energy below 4 kHz, and no other click from there within 2.5 s. We run it again at every step on the clicks so far, so a row is known only from its past.
2. **A whale** is a direction, 6 degrees to each side of the middle of its last 20 clicks. For the caller these are the last 20 before his first slow click: his slow clicks would show where he is now, and nothing shows that for the others.
3. **Hunting clicks.** A click within 0.25 s after a kept one is its echo. The rest count if a neighbour is 0.4 to 1.6 s away. A step is *hunting* if it has two.
4. **Moment of the caller:** the first step 20 s or more after the last slow click of his row. Rows less than 20 s and 10 degrees apart are one. Each row counts once, so a whale with two rows in a recording counts twice (56 rows in 50 recordings). *Silence* runs from the end of his last hunting step to this step.
5. **Moments of others:** every 5 s from second 40, all directions with 20 clicks so far and more than 15 degrees from every slow clicker known by then.
6. **Both qualify** with 20 hunting clicks before, no hunting for the last 20 s or more, 120 s of recording left, and at most one *crowded* click for every 20 s of the silence. Crowded: another click within 2.5 s, echoes not counted. A caller has an empty direction by the rule for slow clicks, so the others need one too. Else a whale that only turned away and is half heard would pass as silent.
7. **Outcome:** a hunting step within the next 120 s.
8. **Alike.** For each caller, moments of others from other recordings of the same year at **exactly the same silence** (in steps of 5 s), share of hunting steps within a factor of 2 and loudness of the last 20 hunting clicks within 5 dB. So each silence of another whale that lasts as long counts once, at the moment when it is as long. At least three recordings, or the caller is left out and counted. *Expected* is the share of those moments with the outcome.
9. **Score.** Difference: share of callers that hunt again minus the mean expected. Ratio: the same two divided. 95% ranges from 4,000 draws of whole calendar weeks.

| Answer | Condition |
| --- | --- |
| **Yes, the call adds something** | the range of the difference is below 0, and the difference is also below 0 without the week that carries most and in each of the two years |
| **No, it does not add what T-2258 has** | the whole range of the ratio is above 0.62 (4 divided by 6.5) |
| **Undecided** | anything else |

If both hold, the answer is yes, and we say that it is smaller than in T-2258.

One score. Without a vote we also print: each year, how the return falls with silence (a check of the measure), any loudness, like pace (the usual gap between clicks within 20%, since big males click more slowly), crowded silences, short and long silences, loud and faint callers, the moment when the row is first known, and **the mirror**: with time turned round, had the caller hunted just *before* the row less often than others? If the mirror is as strong as the test, slow clicks only sit in the middle of long pauses and do not look ahead.

## Counts, without any outcome

| | Recordings | Callers | Crowded | Without peers | **In the test** | Weeks | Recordings with a peer, middle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 | 108 | 38 | 2 | 1 | 35 | 20 | 44 |
| 2024 | 85 | 18 | 1 | 1 | 16 | 10 | 42 |
| **Test** | **193** | **56** | **3** | **2** | **51** | **30** | |

10,374 moments of other whales in 171 recordings. **So the claim is tested on 51 of the 737 rows of these years (7%)**: those with a clear hunt before them and two minutes of recording after. Middle silence of the callers 75 s (2022) and 80 s (2024). Loudness 15.4 and 15.3 dB against 14.5 for others. Pace 0.55 s for both, so the callers are not plainly bigger whales. No week has more than three callers. [Output](count.txt). [check.py](check.py), written from the text above without the first program, finds the same 51 in 30 weeks.

## What could this study detect?

Made-up whales hunt in spells and rest, with a pace, loudness and drift of their own, and weeks with short and long rests. A third of them make rows of slow clicks in their rests. Clicks go through the real program. Studies of the real size (193 recordings, 56 callers) are drawn 400 times by whole weeks. *Taken away*: that share of the callers' returns is removed by hand. 38% is the size of T-2258.

| World | Taken away | Yes | No | Undecided |
| --- | ---: | ---: | ---: | ---: |
| No link | 0 | **2.2%** | 91.5% | 6.2% |
| | 20% | 34% | 35% | 31% |
| | **38%** | **83%** | **4.2%** | 12.5% |
| | 50% | 96% | 0.2% | 3% |
| Whales fade in and out by 6 dB as they turn | 0 | 1.2% | 95% | 4% |
| | 38% | 90% | 3.2% | 7% |
| Another whale behind every third | 0 | 3.5% | 86% | 11% |
| | 38% | 88% | 2.2% | 10% |
| Callers 6 dB louder | 0 | 8.2% | 85% | 7% |
| Slow clicks run on into the next hunt | 0 | 15.2% | 70% | 15% |
| Louder, fading, another whale behind, twice the company | 0 | 5.0% | 94% | 1% |
| | 38% | 96% | 1.5% | 3% |
| **Planted artefact:** callers are big slow whales that always rest longer | 0 | **11.2%** | 73% | 15% |
| Planted link: slow clicks only when the dive is over | | 99.8% | 0% | 0.2% |

[Output](made-up.txt). **Two of these are too high,** and every study of one world comes from one pool of some 400 callers, which can lie off by chance. So we made [new, larger pools](pools.py). There a yes comes up in 3.8% (louder callers), 1.5% and 4.2% (slow clicks that run on) and 3.8% (no link), and the mean difference is -0.4, +2.9, -0.5 and +1.7 points ([output](pools.txt)). We take the rate of false yeses as **about 4%**.

**On real whales.** In 2023, the year that is not in the test, we called other whales callers, at silences like those of the callers: 0.5% yes in 400 draws. There whales silent for 20, 40, 80 and 160 s hunt again in 83, 77, 57 and 31%. So the measure works: a longer silence says more ([output](null-2023.txt)).

**What this means.** A difference as large as in T-2258 is found in about 83 to 90% of studies. A weaker one is often missed: with 20% taken away the three answers are equally likely. So a "no" shuts out the size of T-2258 and not a weaker link. The planted artefact shows that a "yes" can come from the kind of whale.

**Two faults found on made-up whales and repaired before this plan.** (1) A first version compared a caller with whales silent for *about* as long, within a factor of 1.5. That gave 14% false yeses, because whales that came back before they had been silent for as long as he was were counted too. Hence the equal silence. (2) A mean over recordings first, and not over silences, gave recordings with several short rests too little weight and made a yes too rare. The callers of 2022 and 2024 were not looked at beyond the counts above.

## What it cannot show

- **Whether the slow click or the kind of whale tells it.** If whales that make slow clicks always rest longer, they would come back less often with or without a call. The row on like pace helps only if such whales also click more slowly.
- **Whether he came up.** The recorder gives no depth.
- **A longer pause.** Two minutes only. T-2258 looked at the whole rest of the dive, so our limit 0.62 is borrowed from a longer outcome.
- **A silent whale may have left.** Then the others come back too seldom, and a real difference looks smaller. This speaks against a yes, and it weakens a no.
- **A whale is a direction.** Another whale in the same direction may take over. This too blurs a difference.
- What a listener does with the call.

## Run

From this folder, Python 3.12 with numpy 2.5.5, scipy 1.18.1, numba 0.68.1, soundfile 0.14.0. `WORK` is any empty folder.

```sh
python3 -I silence.py clicks  WORK 2022 2024       # streams about 14 GB of sound, keeps a few MB of click times
python3 -I silence.py rows    WORK
python3 -I silence.py count   WORK 2022 2024
python3 -I silence.py made-up WORK/worlds 56 193   # WORK/worlds must exist. An hour or more
python3 -I pools.py   WORK/worlds
python3 -I null.py    WORK 2023                    # needs clicks and rows of 2023 too
python3 -I check.py   WORK count
python3 -I silence.py score   WORK 2022 2024
```
