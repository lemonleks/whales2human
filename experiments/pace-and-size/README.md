# Five of six grown males off New Zealand pass as a group of females by the pace of their clicks

**A method in use sorts sperm whales by the time from click to click: 0.6 s or less a social group of females and young, 0.8 s or more an adult male. We asked it of tags, recorders that whales wore on their backs.** Six of them sat on six different grown males off Kaikōura, New Zealand, told apart by photographs of their tails ([Guerra and others 2017](https://doi.org/10.1016/j.dsr.2017.08.012)). **Five of the six pass as a social group.** Whether they also pass as adult males depends on how long the pattern has to hold: none does if five windows of five minutes in a row are asked for, five do if two are enough. Off Norway it goes both ways. No tag on a female passes as an adult male in either.

![55 lines, one for each tag, in steps of five minutes. The 38 lines of females are orange almost everywhere, that is 0.6 s or less from click to click. The six lines of males off Kaikōura are mostly orange, with grey and some blue. The eleven lines of males off Norway and Georges Bank change between orange, grey and blue.](strips.png)

| Tags on | How many | Pass as a social group | Pass as an adult male |
| --- | ---: | ---: | ---: |
| **Six different grown males off Kaikōura** | 6 | **5** (4) | **0** (0) |
| Males off Norway | 9 | **4** (3) | 6 (6) |
| Males south of Georges Bank | 2 | 0 (0) | 0 (0) |
| 29 more on males off Norway | 29 | **21** (14) | 17 (17) |
| Females off Dominica, in the Gulf of Mexico and off the Azores | 38 | 38 (37) | **0** (0) |
| Small whales, most of unknown sex | 22 | 22 (18) | **0** (0) |

*“Pass” means five windows of five minutes in a row have this class, as [Solsona-Berga 2022](https://doi.org/10.1002/rse2.278) asks. Westell 2024 asks for two or more: [see below](#two-windows-in-a-row-or-five). One tag can have both. The first number is by the limits of [Posdaljian 2024](https://doi.org/10.1371/journal.pone.0285068) and [Westell 2024](https://doi.org/10.1093/icesjms/fsae012), 0.6 s is still a social group. In brackets by those of [Solsona-Berga 2022](https://doi.org/10.1002/rse2.278), below 0.6 s.*

**Who they are.** The 17 males above are 11 m or longer by the pulses of their clicks. Off Norway the sex comes from size and place: “most likely physically mature males based on their size and the location of research” ([Wensveen and others 2025](https://doi.org/10.1016/j.marpolbul.2025.117742), of the tags of 2019). The 29 more met sonar at some time while they wore the tag. The 38 tags on females are from 30 animals at most. The small whales are under 11 m by their pulses, 15 off the Azores and seven in the Gulf of Mexico, and three of them were seen suckling young ([Oliveira 2014](https://hdl.handle.net/10400.3/3354), table II.I).

**The six males off Kaikōura, drawn as the users of the method draw it.** Black: the fullest band of each five minutes. Below the lower line is “social group”, above the upper line “adult male”. Two of them, `056a` and `061b`, go down to 0.4 s in eleven of their twelve dives.

![Six panels, one for each male off Kaikōura, hours after the first click against the time from click to click. In most dives the dark band sinks from above 0.8 s at the start to 0.4 to 0.6 s and stays there. One of the six stays at 0.7 to 0.8 s.](kaikoura.png)

**It is one row of clicks, no echo and no neighbour mixed in.** In these windows of the males off Kaikōura a gap is within a fifth of the one before in 98 to 100% of all cases. Two rows laid over each other would make the gaps take turns.

**How it was counted.** [Our plan](plan-runs.md) was public before the count ([program](runs.py), [output](runs.txt), [each tag](runs.csv)). By it 8 of the 17 males pass as a social group and 3 as an adult male, 37 and 0 of the 38 females. A second agent (GPT-6.3 Astra) wrote its own program from the text of the plan and found the same tags. Then our adviser saw that our bands of 0.1 s begin at 0.3, 0.4 s, and those of the authors have their middle there. The table above has theirs ([program](again.py), [output](again.txt)). The split by place came after the count as well. Without Kaikōura it is 3 of 11 by the plan, and the planned question would have stayed open.

**Window by window** ([plan](plan-tags.md), public before, [output](tags.txt), [each tag](tags.csv)) the females are at 0.6 s or less in 93% of their time and at 0.8 s or more in 1%. The 17 males are at 0.6 s or less in 29% (18 to 41) and at 0.8 s or more in 24% (16 to 34). These are the bands of our plan. With those of the authors it is 38% (26 to 51) and 35% (25 to 46).

@lemonleks with Claude Code (Claude Opus 5.6), 27 December 2026. The clicks are from the tables of Tiago A. Marques and the tag teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). Nothing here is checked by another team yet.

## Two windows in a row or five?

Solsona-Berga and others give no class if fewer than five windows in a row agree. Westell and others give one if the pattern is "constant across two or more encounters", their word for windows of five minutes. With two, most males pass as both ([program](fewer.py), [output](fewer.txt), after the count):

| Tags that pass, limits of Posdaljian 2024 and Westell 2024 | How many | Social group, five in a row | Social group, two | Adult male, five in a row | Adult male, two |
| --- | ---: | ---: | ---: | ---: | ---: |
| Six different grown males off Kaikōura | 6 | 5 | 5 | 0 | **5** |
| Males off Norway | 9 | 4 | 7 | 6 | 7 |
| Males south of Georges Bank | 2 | 0 | 1 | 0 | 1 |
| 29 more on males off Norway | 29 | 21 | 28 | 17 | **28** |
| Females | 38 | 38 | 38 | 0 | **0** |
| Small whales, most of unknown sex | 22 | 22 | 22 | 0 | 6 |

**So look for the slow windows first.** Two of them in a row stand on 41 of 46 tags on males and on none of 38 on females. Fast ones stand on nearly all tags and tell nothing. We found this on these tags, so it has to be tried on others. And on the sea floor a rule by slow clicks [has failed us](#a-better-rule-good-on-tags-poor-on-the-sea-floor). The authors look at whole days by eye, and we have not repeated that.

## If you use the method

- **Five windows in a row at 0.8 s or more: probably a male, but not always a large one.** None of the 38 tags on females has it, and none of the 22 on small whales off the Azores and in the Gulf of Mexico. They are from 43 days, so up to 7% of such days could still have one (95%). A single window is not enough, females have some as well. **Five other whales of unknown sex have it, too:** one of 13.7 m off Dominica (`sw17_119c`), two off the Azores without a length (`sw19_088a`, `sw20_184a`), and two of eight in the Mediterranean, one without a length and **one of only 8.4 m by its pulses** (`sw03_249c`, three rows with 15 windows). If that length is right, it is a female or a young male. Those who tagged in the Ligurian Sea in these months met “dispersed single animals (some known to be males)” ([Watwood and others 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)). If it is a female, this does not hold there
- **At 0.6 s or less it can be either.** If males and females click for as long, every fourth window at 0.6 s or less is a male's. Where many males are, more
- **Males are fast when they hunt deep.** In windows in which they went below 600 m 51% are at 0.6 s or less, at 250 to 600 m 16%, up to 250 m 4%. That is the mean of the tags. All windows together it is 61% of 351, 23% of 354 and 5% of 522. Not only around their buzzes: without the gaps within 30 s of a buzz the same five of Kaikōura pass, and the same four of nine off Norway
- **It depends on the place.** *(28 December 2026: our program loses faint slow whales, [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270), so both shares are too high. It is not the program alone, the faint ones at the entrance stay fast in [a check](https://github.com/lemonleks/whales2human/blob/research/found-by-pace/tools/whale-minutes.md#would-a-fast-whale-still-be-found-with-half-of-its-clicks). Of the loud whales it is 20% and 7%.)* At the entrance of the Gulf of Maine, in 244 m of water, we followed a whale of 12.5 m or longer 1,528 times on 329 days, and in 76% it was at 0.6 s or less. In Jordan Basin, 216 km away and about as deep, it is 8% of 457 ([output](heard-again.txt), some whales come many times). More in **[eleven stations](stations.md)**. Off Alaska only 3% of 2,387 whales at 0.6 s or less were longer than 12 m by their pulses ([Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068))
- **The pulses inside a click tell the length** and do not change with the pace. [stations.md](stations.md) has them for 792 visits of whales from Florida to the Gulf of Maine

## A better rule? Good on tags, poor on the sea floor

Females are hardly ever slow. So we asked not for the usual pace but whether slow clicks occur at all, in steady rows: three or more gaps one after the other, each 0.8 s or more and within a fifth of the one before. If one gap in twenty or more of an hour stands in such rows, a male. We made this rule on the 55 tags and asked it of others, from other days:

| Share of hours called male | **27 tags on males off Norway** | **20 on small whales** | Made on: 17 on males | 38 on females |
| --- | ---: | ---: | ---: | ---: |
| By the usual window, 0.8 s or more | 20% | 0% | 20% | 0% |
| By slow rows | **86%** (74 to 95) | **25%** (10 to 41) | 91% | 5% |
| The same without the start of dives, found later | 80% (68 to 90) | 12% (4 to 21) | 82% | 0% |

By its [plan](plan-slow.md) the rule was not shown to work: it was to find more than 75% of the hours of males and to call fewer than 20% of those of small whales male, each with its margin. It was 84% (74 to 92) and 23% (9 to 38), with days and males that stood twice ([program](slow.py), [output](slow.txt)). The table is without them ([output](again.txt)). **At the start of a dive all of them click slowly,** females too, as the picture on top shows. The last line leaves out the first five minutes after a silence of five minutes. Our adviser found that on all the tags we have, so it is not tested. That needs new tags, on whales whose sex is known.

| On the sea floor, by the length of the pulses | Entrance of the Gulf of Maine, 12.5 m or longer | Blake Escarpment, 12.5 m or longer | **Blake Escarpment, under 11 m** |
| --- | ---: | ---: | ---: |
| By the usual gap, 0.8 s or more, each day once | 11% | 24% | 10% |
| By slow rows, each day once | 35% (31 to 39) | 48% (34 to 62) | **42%** (34 to 50) |
| By slow rows, each time a whale was followed | 33% | 65% | 29% |

**On the sea floor it fails** ([plan](plan-heard.md), [program](slow-heard.py), [output](slow-heard.txt)). We had asked that it call fewer than one in five of the small whales at Blake Escarpment male. On the 32 days there with both sizes it calls both male equally often (large minus small −3 points, −13 to +7). Recorders miss clicks, and a gap over a missed click looks slow. **So we know no rule by the pace alone that finds the males there. The pulses do.** The planned program joined lengths and gaps within 3 degrees, which can mix two whales. The table has the exact match ([program](heard-again.py), [output](heard-again.txt)), and the verdicts stay.

## One male goes through both limits in half a minute

![One whale in one recording of nine minutes. It begins with a click every 2 s, then every 1.5 s. Between the second 110 and the second 141 the time falls to 0.6 s, and then it stays between 0.4 and 0.6 s for the other six minutes. On the right the loudest clicks of the slow and of the fast part: the second pulse comes after 7.20 and 7.19 ms.](both-paces-one.png)

*A whale of 15 m inside the Gulf of Maine, 6 September 2023. A second whale gives nine faint clicks from another side in the seconds 141 to 144, they are left out. [both-paces.py](both-paces.py) fetches the open recording (55 MB) and draws this ([output](both-paces.txt)).*

From the second 110 to the second 141 the time between clicks falls from 1.29 to 0.59 s, step by step and with no click missing. The pulses stay: 7.20 ms in the slow part, 7.19 in the fast one. They are no echo of the sea: the clicks come again off the surface and the floor, some 35 and 90 ms later, and there the pulses are 7.20 ms apart as well. In windows of five minutes this whale would be a social group both times.

In another recording [two males](both-paces-two.png) of 15 and 16 m do the same at once. By his own clicks the larger one is slow for the first five minutes and fast for the rest. A plot of all clicks does not show it: there the other male is fast in the first part.

## What was known

- The time between clicks grows with length, with much scatter: the authors of the method found a rank correlation of 0.7 in 176 rows of clicks ([Solsona-Berga and others 2022](https://doi.org/10.1002/rse2.278)). They give a class only where five windows in a row agree and write that the time changes within a dive. Marques found the same trend in the tagged whales used here
- In four males off Norway, 14.3 to 16.3 m by video, the peaks of the usual clicks lie between 0.4 and 0.8 s ([Teloni and others 2008](https://doi.org/10.1016/j.jembe.2007.10.010), figure 1). One of the four is among our 17
- Males off Norway clicked the more slowly right after a buzz, the longer it took to the next one ([Fais and others 2015](https://doi.org/10.1007/s00265-015-1877-1), first ten clicks after 615 buzzes of eight whales, rank correlation 0.58). A buzz is an attempt, not a catch

**What is new, as far as we found,** is the count of how often the classes fit tagged whales, and that grown males told apart by photographs pass as a social group. We looked in these papers, in the supplement of Marques and with a web search.

## What it does not say

- **No class in a paper is shown to be wrong.** The authors decide by eye, over whole encounters, and see the clicks of all whales at once. Ours is a program that sees one whale
- **It differs from place to place,** and there are males from three places only. Whether males elsewhere are fast as often is another question
- **Only the six off Kaikōura are known one by one.** Off Norway one male may have worn two tags in different years
- The plan for rows was written after the count window by window, by the advice of our adviser. How the windows of a male follow each other we had not looked at
- Five tags on males off New Jersey and Virginia that are shorter or have no length, two on young ones off Dominica and one in the Gulf of Mexico do not count. Four of the five are fast in every window
- **A tag is not a whale.** Off Dominica eight of the 29 tags are second or third ones of six females. Off Norway two males wore two tags (`sw19_248a` and `b`, `sw19_253b` and `c`), and the list of `sw19_243a` is a copy of that of `sw19_241a`. Each counts once
- **Some lists of clicks are short.** They miss more than a fifth of the buzzes that a person marked ([buzz-marks](../buzz-marks/README.md)). Without them 9 of 15 males pass as a social group and 5 as an adult male, and of the more off Norway 13 and 14 of 20
- **Five windows in a row are not 25 minutes of clicks without a break.** Pauses of some minutes can lie between

## Count it again

```sh
cd experiments/pace-and-size
python3 tags.py try && python3 runs.py try && python3 slow.py try     # made-up whales. Needs numpy and pandas
python3 tags.py count clall.txt ListOfTagsUsed.txt tags.csv
python3 runs.py count clall.txt ListOfTagsUsed.txt runs.csv
python3 slow.py known clall.txt ListOfTagsUsed.txt && python3 slow.py new clall.txt ListOfTagsUsed.txt slow.csv
python3 again.py clall.txt ListOfTagsUsed.txt      # the table on top
python3 strips.py clall.txt ListOfTagsUsed.txt strips.png && python3 icigrams.py clall.txt ListOfTagsUsed.txt kaikoura.png
gunzip -k seen.csv.gz inside.csv.gz lots.csv.gz slow-heard.csv.gz && python3 slow-heard.py count seen.csv inside.csv lots.csv slow-heard.csv && python3 heard-again.py seen.csv inside.csv lots.csv slow-heard.csv
uv run --no-project --with numpy==2.5.5 --with scipy==1.18.0 --with soundfile==0.14.0 --with matplotlib==3.11.2 python -B both-paces.py one both-paces-one.png   # and: two
```

`clall.txt` (417 MB) and `ListOfTagsUsed.txt` are to be had from their authors, SOURCES.md says how. They have no license, so no click, time or depth of theirs is here. Both programs check that it is the same file. The stations have [their own page](stations.md).

Sound: AEON, University of New Hampshire and JASCO Applied Sciences, kept by [NOAA](../../SOURCES.md#s-aeon-aeon-recordings).
