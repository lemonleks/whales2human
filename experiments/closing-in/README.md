# Sperm whales hunt in the Gulf of Maine, and recorders on the sea floor can hear it

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). Exploratory. Each of ten plans was public before its count. No specialist has listened to these buzzes yet.

**When a sperm whale closes in on prey, its clicks run together into a buzz. In NOAA's public recordings from the Gulf of Maine we list 113 of them** ([gulf-buzzes.csv](gulf-buzzes.csv)), each with its time, its direction and a link to the recording. Two AI models judged them blind, among pictures without a buzz, and both call every one of them certain. **In 45 the buzz comes from the side of one whale that we follow, and its loud usual clicks stop meanwhile.** 43 of these 45 were heard in Jordan Basin, on 12 days between March and August.

![Three hunts in Jordan Basin. On top the sound: a fence of single clicks, then a solid patch of 9 to 15 seconds, and in two of them the fence again. In the middle the loudness of each click: usual clicks mostly 35 to 50 dB over the noise, the buzz mostly 8 to 20 dB. Below the time between clicks: about one second before, then falling from 0.05 to 0.02 seconds or less within the buzz.](hunts.png)

*Three of the 45. Above the sound, in the middle how loud each click arrives, below the time since the click before. All 45: [firm.png](firm.png).*

**Few buzzes do not mean little hunting.** On tags off Norway 35% of the pauses in the usual clicks hold a buzz, by chance 10% would ([output](pauses-after.txt)). On the sea floor, from Florida to the Gulf of Maine, we hear one in 8% of the pauses of loud whales (5 to 12%). Whoever counts hunting with a recorder should look at this share first, and at how near and how deep the whales are: **[whales that are near and deep are heard to hunt four times as often as the others](far.md)**.

**The same for all recorders:** [576 buzzes from Florida to the Gulf of Maine](buzzes.md), each to be heard with one command, and [231 more of fainter whales](../closing-in-faint/README.md). Most recorders have a single hydrophone: [it shows four in ten of what these four show](single.md).

## Why it matters

- **It was assumed, not shown.** "Within the Gulf of Maine, sperm whales likely feed on" two kinds of squid, wrote [Hubbard and others in 1988](https://www.govinfo.gov/content/pkg/CZIC-td763-h8-1988/html/CZIC-td763-h8-1988.htm). In one recording from there the clicks "could be transitioning from clicks to creaks" ([Tran and others 2014](https://doi.org/10.1121/1.4874601), a whale of about 9.3 m in 160 m of water, May 2013). We found no earlier count of buzzes in the Gulf (web searches of 27 December and the papers named here)
- **NOAA's team in Woods Hole knows that they are there.** In Georges Basin they were heard with "a mean percent presence of 87%" from June to November 2023, so the area "may be an important habitat" ([Nolan and others 2025](https://doi.org/10.1121/10.0037993)). What they do there, usual clicks alone do not tell
- **Wind farms are planned in the Gulf.** The [federal assessment](https://www.boem.gov/sites/default/files/documents/renewable-energy/GOMe%20Commercial%20NMFS%20Biological%20Assessment.pdf) of September 2024 calls the species "uncommon within the Gulf of Maine", possible all year and most numerous from summer to fall. It does not say whether they feed there. 15 of the 45 are from March to May

| Recorders | Depth | Recordings read | Days | Certain buzzes, days | Firm, days |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Jordan Basin** | 224 m | 170 | 40 | **106** on 19 | **43** on 12 |
| 85 km inside the Gulf | 231 m | 51 | 24 | 5 on 4 | 0 |
| Its entrance, Northeast Channel | 239 to 244 m | 52 | 38 | 2 on 2 | 2 on 2 |

Only recordings of ten minutes in which we had already followed a loud whale were read. So the table shows where hunting is heard, not how often it happens.

## How sure is the list?

| Check | Result |
| --- | --- |
| Two blind readers (GPT-6.3 Astra, Claude Fable 5.2) judge pictures of 353 rows that our program calls a buzz, mixed with 100 others | Both call **113** certain, and **none of 40** moments of loud whales at which the program finds nothing. In beams aside, where no whale is followed, 4 of 60 |
| From which side do the clicks of the buzz itself come? | In **108 of 113** from less than 3 degrees beside a sperm whale that we follow by its usual clicks. If sounds came evenly from everywhere that our beam lets through, it would be 37% |
| The side again, by a program of another model that does not aim ([program](recount/sides-again.py), [table](recount/sides-again.csv)) | It gives one for 107, all less than 3 degrees from ours |
| Do the loud usual clicks from that side stop? | Where it can be read, in **45 of 52**. Those of other whales at the same time in 12 of 54. Within the same buzz 19 of 25 against 5 of 32 |

**Firm** means: certain for both readers, one whale as the source without doubt, and its loud usual clicks come at a quarter of their pace or less. The other 68 are likely buzzes with one of these points open, for example two whales 3 degrees apart. Rows less than 15 s apart from the same side counted once, the 113 are 98 and the 45 are 40. Three days hold more than half of the 113: 26 April 2022, 23 June and 22 July 2023.

Dolphins live there too and buzz as well. A buzz that comes from the side of a sperm whale just when that one falls silent speaks against them. A person who knows both by ear would settle it.

**Twice two whales buzz within seconds of each other,** some 70 and 38 degrees apart (23 June 2023, 03:04 UTC, and 22 July 2023, 16:26 UTC). Whether that is more often than chance nobody has counted.

**What the same table can be used for:** [are they heard to hunt more by night?](night.md) At Blake Escarpment it is not settled: 0.88 buzzes by night for each one by day in the first recordings (0.52 to 1.41), 0.49 in others with fainter whales (0.33 to 0.87). [Do neighbours turn towards a whale that has just buzzed?](towards.md) Off the south-eastern USA, 808 cases, most of them more than a kilometre apart: on balance not at once.

## Hear one yourself

Put [hunt.py](hunt.py) and [gulf-buzzes.csv](gulf-buzzes.csv) into one folder. Then

```sh
pip install numpy soundfile matplotlib
python3 hunt.py 208
```

It fetches the recording from NOAA's archive (50 to 100 MB), adds up its four hydrophones as the sound of that buzz reaches them, and writes `hunt-208.wav` and `hunt-208.png`. The buzz begins 20 s after the start. On one hydrophone alone many of these are hard to make out: eight in ten of the 45 arrive 14 to 29 dB weaker than the usual clicks around them. Begin with 208, 184, 259 and 158.

## What we asked before counting

The programs read 735 recordings of 24 recorders from Florida to Jordan Basin. The counts use the 427 of them on days that [T-3287](../../theories/current/buzz-ends-in-sound.md) had not used, 197 days.

| Question | Plan | Answer |
| --- | --- | --- |
| Are more than 10 buzzes an hour heard from loud whales in the Gulf? Tags off Norway: 19 | [third](plan-way.md) | **No, fewer: 6** (3 to 8), 4 (2 to 6) by the stricter reading ([output](way.txt)) |
| Does the level fall at once, within one click, as the whale closes in? | [third](plan-way.md) | Cannot be told: in 47% (28 to 67) |
| Do most pauses of loud whales hold a buzz that is heard? | [fourth](plan-pauses.md) | **No: 8%** (5 to 12) of 363 pauses on 99 days ([output](pauses.txt)) |
| Which buzzes in the Gulf are certain? | [fifth](plan-look.md) | 113 of 353 ([readers](look-said.txt), [sides and whales](gulf-buzzes.txt)) |
| Do small whales off the south-eastern USA speed up over several clicks before a buzz, or jump into it? Do large ones speed up before their pauses? | [first](plan.md), [second](plan-silences.md) | Cannot be told. The first count took the wrong whale in 19 of 53 ([check](whose.txt)). On tags each of 20 whales off Dominica has buzzes with a brief and with a long run-up ([preprint of July 2026](https://doi.org/10.64898/2026.07.29.741536)) |

Another model wrote [its own program](recount/recount.py) from the words of the third and fourth plan. Same three answers, lower numbers: 4.0 an hour (1.3 to 6.9), 69% at once (45 to 91), 4.5% of the pauses (2.4 to 6.9).

**Do they hunt less there, or do we miss it?** This cannot be told. We planted buzzes into the sound ([output](plant.txt)). Of those that are 15 to 23 dB weaker than the usual clicks nine in ten are found, if the usual clicks have 36 dB. If the level falls by 25 dB and then by 10 more, none of 24 is found at 36 dB, one at 40 dB and all at 50. Looked at afterwards ([output](after.txt)): in 14% of the pauses without a buzz the whale goes on at its pace, only more weakly. And in 790 and 868 m of water off the south-eastern USA a buzz is heard in 29% of the pauses, close to the tags, or in 21% (12 to 30) without the recordings in which T-3287 had listed one. There the whales are smaller, the water is deeper and the place is another one, so we do not know which of these it is.

## What it cannot say

- **That anything was caught.** A buzz is an attempt
- **How many whales hunt there.** Perhaps a few, heard again and again
- **How often.** Only recordings with loud whales were read, and how many buzzes are heard [depends on where the whale is](far.md)
- **Where the whale is.** It can be kilometres from the recorder, and at another depth
- **How long it is, exactly.** `whale_m` comes from the pulses inside the usual clicks. Lengths under 11 m are not given: at four of the six buzzes that had one, the first and the second half of the clicks gave two answers, as our adviser found
- That it is new to the people who work there. They may know it from sound that is not public

## Files

[hear.py](hear.py) aims at each whale and keeps every faint click, [way.py](way.py) finds buzzes, [pauses.py](pauses.py) reads the pauses, [look.py](look.py) draws for the readers, [buzz_sides.py](buzz_sides.py) finds the side of a buzz and its whale, [gulf-buzzes.py](gulf-buzzes.py) writes the table, [figure.py](figure.py) draws, [after.py](after.py) has what was looked at afterwards, [towards.py](towards.py) is for the neighbours. [buzz-sides.csv](buzz-sides.csv) has a side and, where there is no doubt, a whale for the rows of all recorders. **[buzzes.csv](buzzes.csv) has all 1,337 rows that the program calls a buzz, at 22 of the 24 recorders, with what both readers say** ([columns](buzzes.md#columns)). Less than half are certain, so do not count them as they are.

In [gulf-buzzes.csv](gulf-buzzes.csv): `bearing` in degrees from north by ships that passed ([T-3158](../../tools/whale-north.md)), `height` over the horizon, `gap_s` the time between clicks that a fifth of them stays under, `db_over_noise` the middle level of the buzz in the sum of the four hydrophones, `nearest_whale_deg` and `next_whale_deg` how far beside it the followed whales are, `late1_us` to `late4_us` how much later its sound comes to each hydrophone, `picture` its number for hunt.py.

Sound: University of New Hampshire and JASCO, [AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), kept by NOAA. Tags: [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The rules for a buzz were made on the buzzes that @maksim201242 had found for T-3287. Whales are followed by [listen.py](../whale-minutes/listen.py) (T-2986), which rests on the programs of @abarsegov. Our adviser, GPT-6.3 Astra, found the wrong whales in the first count and in the first version of this list, before it was public.
