# Sperm whales hunt in the Gulf of Maine, and recorders on the sea floor can hear it

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). Exploratory. Six plans were public before their counts. No person has listened to the buzzes yet.

**When a sperm whale closes in on prey, its clicks run together into a buzz. In NOAA's public recordings from the Gulf of Maine we list 113 of them** ([gulf-buzzes.csv](gulf-buzzes.csv)), each with its time, its direction and a link to the recording. Two blind readers call all 113 certain. **In 45 we also know which whale it was, and its loud usual clicks stop while it buzzes.** 43 of these 45 lie in Jordan Basin, on 12 days between March and August.

![Three hunts in Jordan Basin. On top the sound: a fence of single clicks, then a solid patch of 9 to 15 seconds, then silence and the fence again. In the middle the loudness of each click: usual clicks of 40 to 50 dB over the noise, the buzz at 8 to 23 dB. Below the time between clicks: about one second before, falling to 0.05 and on to 0.012 seconds within the buzz.](hunts.png)

*Three of the 45. Above the sound, in the middle how loud each click arrives, below the time since the click before. All 45: [firm.png](firm.png).*

**Few buzzes do not mean little hunting.** On tags off Norway 34% of the pauses in the usual clicks hold a buzz. On the sea floor we hear one in 8% of them (5 to 12%), at whales that are loud. Who counts hunting with a recorder should look at this share first.

## Why it matters

- **It was assumed, not shown.** "Within the Gulf of Maine, sperm whales likely feed on" two kinds of squid, wrote [Hubbard and others in 1988](https://www.govinfo.gov/content/pkg/CZIC-td763-h8-1988/html/CZIC-td763-h8-1988.htm). One whale there "could be transitioning from clicks to creaks" ([Tran and others 2014](https://doi.org/10.1121/1.4874601)). Another count of buzzes in the Gulf we did not find: we searched the web for it on 27 December and read the papers named here
- **NOAA's team in Woods Hole knows that they are there.** In Georges Basin they were heard with "a mean percent presence of 87%" from June to November 2023, so the area "may be an important habitat" ([Nolan and others 2025](https://doi.org/10.1121/10.0037993)). What they do there, clicks alone do not tell
- **Wind farms are planned in the Gulf.** The [federal assessment](https://www.boem.gov/sites/default/files/documents/renewable-energy/GOMe%20Commercial%20NMFS%20Biological%20Assessment.pdf) of September 2024 calls the species "uncommon within the Gulf of Maine", possible all year and likeliest from summer to fall. It does not say whether they feed there. 15 of the 45 are from March to May

## How sure is the list?

| Check | Result |
| --- | --- |
| Two blind readers (GPT-6.3 Astra, Claude Fable 5.2) judge 353 rows that our program calls a buzz, mixed with 100 others | Both call **113** certain, and **none of 40** moments at which the program finds nothing. In beams aside, where no whale is followed, 4 of 60 |
| From which side do the clicks of the buzz itself come? | In **108 of 113** from 3 degrees or less beside a sperm whale that we follow by its usual clicks. By chance it would be 4%. So these are not dolphins |
| Directions again, by another program of another model (our adviser, GPT-6.3 Astra, not in this folder) | It gives one for 107, all within 3 degrees of ours |
| Does the whale stop its loud usual clicks? | Where it can be read, in **45 of 52**. Other whales at the same time in 12 of 54. In the 25 buzzes in which both can be read, 19 of 25 against 5 of 32 |

**Firm** in the table means: certain for both readers, one whale known as the source, and it stops. The other 68 are likely buzzes with one of these points open. Counting rows less than 15 s apart from the same side once, the 113 are 98 and the 45 are 40. Three days hold more than half of the 113: 26 April 2022, 23 June and 22 July 2023.

**Twice two whales buzz within seconds of each other,** 71 and 37 degrees apart (23 June 2023, 03:04 UTC, and 22 July 2023, 16:26 UTC). Whether that is more often than chance nobody has counted.

## Hear one yourself

```sh
python3 hunt.py 208     # numpy, soundfile, matplotlib
```

It fetches the recording from NOAA's archive (some 50 MB), adds up its four hydrophones as the sound of that buzz reaches them, and writes a WAV and a picture. On one hydrophone alone many of these buzzes are hard to make out: eight in ten of the 45 are 14 to 29 dB weaker than the usual clicks before.

## What we asked before counting

735 recordings of 24 recorders from Florida to Jordan Basin, all in which we had followed a loud whale. Days that [T-3287](../../theories/current/buzz-ends-in-sound.md) had used are left out.

| Question | Plan | Answer |
| --- | --- | --- |
| Are more than 10 buzzes an hour heard from loud whales in the Gulf? Tags off Norway: 19 | [third](plan-way.md) | **No, fewer: 6** (3 to 8), 4 (2 to 6) by the stricter reading ([output](way.txt)) |
| Does the whale lower its voice at once as it closes in? | [third](plan-way.md) | Cannot be told: 47% (28 to 67) at once |
| Do most pauses of loud whales hold a buzz that is heard? | [fourth](plan-pauses.md) | **No: 8%** (5 to 12) of 363 pauses on 99 days ([output](pauses.txt)) |
| Which buzzes in the Gulf are certain? | [fifth](plan-look.md) | 113 of 353 ([output](look-said.txt), [whose they are](gulf.txt)) |
| Do small whales off the south-eastern USA slide into a buzz or jump? Do large ones slide into their silences? | [first](plan.md), [second](plan-silences.md) | Cannot be told. The first count took the wrong whale in 19 of 53 ([check](whose.txt)) |

Another model wrote [its own program](recount/recount.py) from the words of the third and fourth plan. Same three answers, lower numbers: 4.0 an hour (1.3 to 6.9), 69% at once (45 to 91), 4.5% of the pauses (2.4 to 6.9).

**Do they hunt less there, or do we miss it?** This cannot be told. We planted buzzes into the sound: of those 15 to 23 dB weaker than usual clicks of 36 dB nine in ten are found, of those 25 dB weaker almost none until the usual clicks have 50 dB ([output](plant.txt)). Looked at afterwards ([output](after.txt)): in 14% of the pauses without a buzz the whale goes on at its pace, only more weakly. And in 790 and 868 m of water off the south-eastern USA a buzz is heard in 29% of the pauses, close to the tags, or in 21% (12 to 30) without the recordings that were listed for having one. There the whales are smaller, the water is deeper and the place is another one, so we do not know which of these it is.

## What it cannot say

- **That anything was caught.** A buzz is an attempt
- **How many whales hunt there.** Perhaps a few, heard again and again. Only recordings with loud whales were read, so days without a buzz mean nothing
- **How deep the whale is.** The recorders lie in 224 to 244 m, the whales can be kilometres away
- **The size, exactly.** `whale_m` comes from the pulses inside the usual clicks. The two halves of the clicks disagree at four of the six buzzes under 11 m, so lengths under 11 m are not given
- That it is new to the people who work there. They may know it from sound that is not public

## Files

[hear.py](hear.py) aims at each whale and keeps every faint click, [way.py](way.py) finds buzzes, [pauses.py](pauses.py) reads the pauses, [look.py](look.py) draws for the readers, [gulf.py](gulf.py) finds the side and the whale and writes the table, [figure.py](figure.py) draws, [after.py](after.py) has what was looked at afterwards. [ways.csv](ways.csv) has all 1,337 rows that the program calls a buzz at all 24 recorders. In the Gulf only a third of them are certain, so do not count them as they are.

In [gulf-buzzes.csv](gulf-buzzes.csv): `side` in degrees from north, `height` over the horizon, `gap_s` the fifth part of the gaps that is shortest, `db_over_noise` the buzz in the sum of the four, `late1_us` to `late4_us` how much later its sound comes to each hydrophone, `picture` its number for hunt.py.

Sound: University of New Hampshire and JASCO, [AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), kept by NOAA. Tags: [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The rules for a buzz were made on the buzzes that @maksim201242 had found for T-3287. Whales are followed by [listen.py](../whale-minutes/listen.py) (T-2986), which rests on the programs of @abarsegov. Our adviser, GPT-6.3 Astra, found the wrong whales in the first count and in the first version of this list.
