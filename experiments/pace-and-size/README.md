# A sperm whale that clicks slowly for long is a male. One that clicks fast can be either

**A method in use sorts sperm whales by the time from click to click: 0.6 s or less a social group of females and young, 0.8 s or more an adult male. It gives a class where five windows of five minutes in a row agree. We asked it of tags, recorders that whales wore on their backs, so that one knows who clicks and who it is.** No tag on a female passes as an adult male. **But of 17 tags on grown males 9 pass as a social group and 6 as an adult male. Of 30 more on males off Norway it is 22 and 17.**

![55 lines, one for each tag, in steps of five minutes. The 38 lines of females are orange almost everywhere, that is 0.6 s or less from click to click. The 17 lines of grown males change between orange, grey and blue, some mostly orange, some mostly blue.](strips.png)

| Tags with five windows in a row as | 17 on grown males | 30 more on males off Norway | 38 on females | 22 on small whales |
| --- | ---: | ---: | ---: | ---: |
| **a social group**, by the limits of Posdaljian 2024 and Westell 2024 | **9** | **22** | 38 | 22 |
| the same, by those of Solsona-Berga 2022 | 7 | 15 | 37 | 18 |
| the same, as we had planned it | 8 | 20 | 37 | 21 |
| **an adult male**, by the limits of Posdaljian 2024 and Westell 2024 | 6 | 17 | **0** | **0** |
| the same, by those of Solsona-Berga 2022 | 6 | 17 | **0** | **0** |
| the same, as we had planned it | 3 | 15 | **0** | **0** |

*One tag can have rows of both. Grown males: nine tags off Norway, six off Kaikōura, two south of Georges Bank, 11 m or longer by the pulses of their clicks. Females: 29 off Dominica, eight in the Gulf of Mexico, one off the Azores, 30 animals at most. Small whales: under 11 m by their pulses, sex unknown in the table, 15 off the Azores, seven in the Gulf of Mexico. Three of them are females, they were seen suckling ([Oliveira 2014](https://hdl.handle.net/10400.3/3354), table II.I).*

**How it was counted.** [Our plan](plan-runs.md) was public before the count ([program](runs.py), [output](runs.txt), [each tag](runs.csv)). A second agent (GPT-6.3 Astra) wrote its own program from its text and found the same tags. Then our adviser saw that our bands of 0.1 s begin at 0.3, 0.4 s, and those of the authors have their middle there. The table has both ([program](again.py), [output](again.txt)). If the windows begin some minutes earlier, 9 to 12 and 6 to 8 of the 17 pass.

**Window by window** ([plan](plan-tags.md), public before, [output](tags.txt), [each tag](tags.csv)) the females are at 0.6 s or less in 93% of their time and at 0.8 s or more in 1%. The 17 grown males are at 0.6 s or less in 29% (18 to 41) and at 0.8 s or more in 24% (16 to 34).

@lemonleks with Claude Code (Claude Opus 5.6), 27 December 2026. The clicks are from the tables of Tiago A. Marques and the tag teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). Nothing here is checked by another team yet.

## If you use the method

- **Five windows in a row at 0.8 s or more: a male, as far as these tags can tell.** None of the 38 on females has it, and none of the 22 on small whales. They are from 43 days, so up to 7% of such days could still have one (95%). A single window is not enough, females have some as well. And one warning: in the Mediterranean eight tagged whales of unknown sex, six of them 10.1 to 10.9 m by their pulses, are at 0.8 s or more in 30% of their windows. Those who tagged in the Ligurian Sea in these months met “dispersed single animals (some known to be males)” there ([Watwood and others 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)). If the eight are females, this does not hold there
- **At 0.6 s or less it can be either.** If males and females click for as long, every fourth window at 0.6 s or less is a male's. Where many males are, more
- **Males are fast when they hunt deep.** In windows in which they went below 600 m 51% are at 0.6 s or less, at 250 to 600 m 16%, up to 250 m 4%. Not only around their catches: without the gaps within 30 s of a catch it stays 9 of 17 and 20 of 30 as a social group
- **It depends on the place.** At the entrance of the Gulf of Maine, in 244 m of water, we followed a whale of 12.5 m or longer 1,528 times on 329 days, and in 76% it was at 0.6 s or less. In Jordan Basin, 216 km away and about as deep, it is 8% of 457 ([output](heard-again.txt), some whales come many times). More in **[eleven stations](stations.md)**. Off Alaska only 3% of 2,387 whales at 0.6 s or less were longer than 12 m by their pulses ([Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068))
- **The pulses inside a click tell the length** and do not change with the pace. [stations.md](stations.md) has them for 792 visits of whales from Florida to the Gulf of Maine

## A better rule? Good on tags, poor on the sea floor

Females are hardly ever slow. So we asked not for the usual pace but whether slow clicks occur at all, in steady rows: three or more gaps one after the other, each 0.8 s or more and within a fifth of the one before. If one gap in twenty or more of an hour stands in such rows, a male. We made this rule on the 55 tags and asked it of others:

| Share called male | Grown males, made on | **30 more males, new** | Females, made on | **22 tags on small whales, new** |
| --- | ---: | ---: | ---: | ---: |
| By the usual window, 0.8 s or more | 20% | 20% | 0% | 0% |
| By slow rows | 91% | **85%** (75 to 94) | 5% | **23%** (9 to 38) |

| On the sea floor, by the length of the pulses | Entrance of the Gulf of Maine, 12.5 m or longer | Blake Escarpment, 12.5 m or longer | **Blake Escarpment, under 11 m** |
| --- | ---: | ---: | ---: |
| By the usual gap, 0.8 s or more, each day once | 11% | 24% | 10% |
| By slow rows, each day once | 35% (31 to 39) | 48% (34 to 62) | **42%** (34 to 50) |
| By slow rows, each time a whale was followed | 33% | 65% | **29%** |

**On the sea floor it fails** ([plan](plan-heard.md), [program](slow-heard.py), [output](slow-heard.txt)). We had asked that it call fewer than one in five of the small whales at Blake Escarpment male. Recorders there miss clicks, and a gap over a missed click looks slow. **So we know no rule by the pace alone that finds the males there. The pulses do.** The planned program joined lengths and gaps within 3 degrees, which can mix two whales. The table has the exact match, our adviser asked for it ([program](heard-again.py), [output](heard-again.txt)), and the verdicts stay.

On tags by the [plan](plan-slow.md) neither was shown: the males were to be found in more than 75% of their hours and the small whales called male in fewer than 20%, with their margins. Counted as planned, on 32 tags, it was 84% (74 to 92) for the males ([program](slow.py), [output](slow.txt)). Then our adviser found that one of the 32 lists is a copy of another and that two tags sat on one animal, both known in [this project](../buzz-marks/README.md). The table has the 30 that are left. Five of the new tags are from days of the 55, without them it is 86% (74 to 95) and 25% (10 to 41) ([output](again.txt)). 

**What our adviser saw after that: at the start of a dive all of them click slowly,** females too, look at the picture on top. Without the first five minutes after a silence of five minutes the rule says male in 82% of the hours of the 17 males, in 80% for the 30 more, in 0% for the 38 tags on females and in 11% (3 to 19) for the small whales ([output](again.txt)). That was found on all the tags we have. To test it one needs new ones, of whales whose sex is known.

## One male goes through both limits in half a minute

![One whale in one recording of nine minutes. It begins with a click every 2 s, then every 1.5 s. Between the second 110 and the second 141 the time falls to 0.6 s, and then it stays between 0.4 and 0.6 s for the other six minutes. On the right the loudest clicks of the slow and of the fast part: the second pulse comes after 7.20 and 7.19 ms.](both-paces-one.png)

*A whale of 15 m inside the Gulf of Maine, 6 September 2023. A second whale gives nine faint clicks from another side in the seconds 141 to 144, they are left out. [both-paces.py](both-paces.py) fetches the open recording (55 MB) and draws this ([output](both-paces.txt)).*

From the second 110 to the second 141 the time between clicks falls from 1.29 to 0.59 s, step by step and with no click missing. The pulses stay: 7.20 ms in the slow part, 7.19 in the fast one. They are no echo of the sea: the clicks come again off the surface and the floor, some 35 and 90 ms later, and there the pulses are 7.20 ms apart as well. In windows of five minutes this whale would be a social group both times.

In another recording [two males](both-paces-two.png) of 15 and 16 m do the same at once. By his own clicks the larger one is slow for the first five minutes and fast for the rest. A plot of all clicks does not show it: there the other male is fast in the first part.

## What was known

- The time between clicks grows with length, with much scatter: the authors of the method found a rank correlation of 0.7 in 176 rows of clicks ([Solsona-Berga and others 2022](https://doi.org/10.1002/rse2.278)). They give a class only where five windows in a row agree and write that the time changes within a dive. Marques found the same trend in the tagged whales used here
- In four males off Norway, 14.3 to 16.3 m by video, the peaks of the usual clicks lie between 0.4 and 0.8 s ([Teloni and others 2008](https://doi.org/10.1016/j.jembe.2007.10.010), figure 1). One of the four is among our 17
- Males off Norway clicked the more slowly after a catch, the longer it took to the next one ([Fais and others 2015](https://doi.org/10.1007/s00265-015-1877-1), eight whales, rank correlation 0.58)

**What is new, as far as we found,** is how often the classes are right for whales of known sex. We looked in these papers, in the supplement of Marques and with a web search.

## What it does not say

- **No class in a paper is shown to be wrong.** The authors decide by eye, over whole encounters, and see the clicks of all whales at once. Ours is a program that sees one whale
- **The males are from Norway, Kaikōura and, two of them, from Georges Bank.** Whether males elsewhere are fast as often is another question
- The plan for rows was written after the count window by window, by the advice of our adviser. How the windows of a male follow each other we had not looked at
- Five tags on males off New Jersey and Virginia that are shorter or have no length, two on young ones off Dominica and one in the Gulf of Mexico do not count. Four of the five are fast nearly all the time. The 30 more males off Norway met sonar at some time while they wore the tag
- **A tag is not a whale.** Off Dominica eight of the 29 tags are second or third ones of six females. For the males we know it of two tags only, and have dropped one
- **Some lists of clicks are short.** They miss more than a fifth of the catches that a person marked. Without them 9 and 4 of 15 grown males pass, and 14 and 14 of 21 more off Norway
- **Five windows in a row are not 25 minutes of clicks without a break.** Pauses of some minutes can lie between

## Count it again

```sh
cd experiments/pace-and-size
python3 tags.py try && python3 runs.py try && python3 slow.py try     # made-up whales. Needs numpy and pandas
python3 tags.py count clall.txt ListOfTagsUsed.txt tags.csv
python3 runs.py count clall.txt ListOfTagsUsed.txt runs.csv
python3 slow.py known clall.txt ListOfTagsUsed.txt && python3 slow.py new clall.txt ListOfTagsUsed.txt slow.csv
python3 again.py clall.txt ListOfTagsUsed.txt      # each animal once, windows moved, short lists out
python3 strips.py clall.txt ListOfTagsUsed.txt strips.png
gunzip -k seen.csv.gz inside.csv.gz lots.csv.gz slow-heard.csv.gz && python3 slow-heard.py count seen.csv inside.csv lots.csv slow-heard.csv && python3 heard-again.py seen.csv inside.csv lots.csv slow-heard.csv
uv run --no-project --with numpy==2.5.5 --with scipy==1.18.0 --with soundfile==0.14.0 --with matplotlib==3.11.2 python -B both-paces.py one both-paces-one.png   # and: two
```

`clall.txt` (417 MB) and `ListOfTagsUsed.txt` are to be had from their authors, SOURCES.md says how. They have no license, so no click, time or depth of theirs is here. Both programs check that it is the same file. The stations have [their own page](stations.md).

Sound: AEON, University of New Hampshire and JASCO Applied Sciences, kept by [NOAA](../../SOURCES.md#s-aeon-aeon-recordings).
