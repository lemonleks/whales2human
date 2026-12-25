# Plan · Did whalers meet whales sooner after talking to another ship?

Frozen before any whale entry was compared with a meeting. Owner @NikitaZhidkov, with Claude Code (Claude Opus 5.6). 24 December 2026.

**This is a test on people, not on whales.** It checks our method.

**Question.** When two ships met at sea in whaling days and talked, did the ship that wrote the log meet whales on more of the next three days than of the three days before?

**Why here.** This project looks in tables of times and places for a sign that a message between two whales changed what one did next. For whales we never know that a message was passed. Here we do. Whalers "shared reports from home, tallies of coopered barrels of oil, and intelligence on where whaling was good" ([Bryant, *Herman Melville: A Half Known Life*, ch. 72](https://doi.org/10.1002/9781119072706.ch72)). One log says it outright: "Spoke and gamed Ship Mary of Edgartown ... just come from China Sea reported Whales plenty at that place" ([Brewster, 20 March 1864](https://whaling-logs.rmcentush.com/data/voyages/AV02036.json)). If a table of thousands of such talks shows nothing, a "no" about whales from a like table says little. If it shows something, the size is a yardstick.

**Closest results.**
- [Whitehead and Hope 1991](https://doi.org/10.1016/0162-3095(91)90018-L) compared where sperm whalers went with where the catch was good. [Jaquet 1996](https://doi.org/10.1111/j.1365-2907.1996.tb00146.x) cites them for the habit of trading news and adds that nobody knows how accurate the news was. We could read only what others say about the 1991 paper.
- Modern fishers who share information find fish faster in some years ([hake, 2003](https://doi.org/10.1139/f03-096)) and trawlers from the same port gain from each other ([2019](https://doi.org/10.3368/le.95.2.258)).
- [Baggio and Coşgel](https://media.economics.uconn.edu/working/2023-04R3.pdf) use the same logs for crews, not for meetings. We found no test of what a meeting did, in two search engines and OpenAlex.
- Here: [T-2425](../whaler-nearby-sightings/README.md) (other ships after a strike), [T-1834](../../theories/current/whalers.md) and T-2609 (success over the years). None uses the table of meetings. Human controls so far: T-1419 and T-2374, people in meeting rooms.

## Rivals and what separates them

| Explanation | Whales after against before the talk | Finbacks, which rowed boats could not catch |
| --- | --- | --- |
| **The news helped** | more after | no change |
| Ships meet where whales are; keepers who note ships note whales | alike before and after | alike |
| Talk comes on reaching a good ground | more after | more after too |
| No visits while a whale is being cut up | more after, but only through days with a struck whale | no change |
| A ship at work draws others to it | more before | no change |

So the days before the talk are the comparison: same ship, same crew, same waters. News cannot reach back in time.

## Data

| | First set | Second set, independent |
| --- | --- | --- |
| Source | [Census of Marine Life logbooks](https://whalinghistory.org/av/logs/coml/), 2018 files, New Bedford Whaling Museum and Mystic Seaport Museum, CC BY 4.0 | [Whaling Logs](https://whaling-logs.rmcentush.com/about) by Ryan (@rmcentush), logs of the Nicholson Whaling Collection, Providence Public Library, read by AI from scans, CC BY 4.0, generated 24 December 2026 |
| Voyages with daily entries | 198 | 50, of which 34 are not in the first set and are used |
| Days logged | 103,767 | 15,400 |
| Days with another ship | 7,121 | 1,583 |
| ... with proof of talk | 3,032 | 884 |
| **Talk days used** | **2,282 on 130 voyages** | **690 on 30 voyages** |
| Most from one voyage | 103 | 114 |

Checksums: in `spoken.py` for the first set, [atlas.sha256](atlas.sha256) for the second. A second website, "Thirty-Five Logbooks" at whalinghistory.org, holds more meetings but answered "not found" today.

**Left out** of days with another ship: first set 1,881 without three logged days at sea on both sides; second set 476. The rest without proof of talk.

**Already seen:** columns, counts, the comments on the other ship, and about 35 snippets of text from meeting days of the second set, some of which mention whales on the *same* day. That day is not scored. Program and rules were changed several times on made-up whales, before this commit. The rate of whale days was read only 8 days or more from any meeting (7.9% hunted whales, 3.7% finbacks), and real whales were run against meetings only after moving them 60 days or more.

## Method

1. **A meeting** is a day with an entry in the table of ships encountered (first set) or a "ship" entry (second set). The first table also lists ships only seen. **Proof of talk:** the log gives the other ship's months out or its oil, or the comment holds gam, spoke, on board, aboard, captain, report, letters, clean, no oil, nothing, no whales, no new. Second set: months out, or the day's text holds spoke, gam, months out, report, came or went on board.
2. **A day counts** if it and the three days on each side are logged and at sea. In the second set, days covered by an entry of another date do not count as logged.
3. **Whales** = sperm, right, bowhead, humpback, gray and plain "whale", seen, chased or struck. Dead whales found do not count. Several entries of one day count once. Finback and blue are the comparison. The day of the talk is left out, since the order within it is unknown.
4. **Gain** = 2 (A - B) / (A + B), where A and B are whale days on days 1 to 3 after and before all talk days. Talks on neighbouring days all count: forward and back they enter alike.
5. **Chance.** If talk does nothing, a voyage read backwards is as likely as forwards. So the sign of A - B is flipped at random for each whole voyage, 9,999 times, two-sided. Ranges come from drawing voyages 2,000 times.

## Decision, both sets together (one score)

| Verdict | Rule |
| --- | --- |
| **Yes** | p below .05 with more after; more after in **each** set; the gain exceeds that of finbacks (one-sided, 90% of draws); and there is a gain on days with whales but none struck (90% of draws) |
| After, cause open | p below .05 and more in each set, but one of the last two fails |
| Not in both sets | p below .05, one set does not agree |
| Fewer after | p below .05 with fewer after |
| **No** | none of these, and the upper end of the 95% range is below 0.14 |
| Undecided | the rest |

**Why 0.14.** It is the gain this measure shows when whales are met on 25% more of the three days after every talk (planted, below). It is smaller than 0.25 because talks come in rows, so that days after one talk are days before the next.

## Can it see anything, and does it cry wolf?

Real days, gaps and meetings, made-up whales: they come in runs, and are commoner around meetings, before and after alike. 200 tries a row.

| Planted | Mean gain | p below .05 with more after | Verdicts |
| --- | ---: | ---: | --- |
| Nothing | +0.012 | 6 | **yes 3**, open 3, no 183, undecided 10, fewer 1 |
| Nothing: the real whales, moved by 60 days or more | +0.004 | 6 | **yes 2**, open 2, no 163, undecided 25, fewer 6, not in both 2 |
| Keeper writes 50% more whales around meetings | +0.009 | 10 | **yes 2**, open 7, no 190, not in both 1 |
| Talk brings 15% more whales on days 1 to 3 | +0.091 | 119 | yes 60, open 55, no 49, undecided 32, not in both 4 |
| 25% more | +0.146 | 196 | **yes 151**, open 42, undecided 4, not in both 3 |
| 35% more | +0.184 | 200 | **yes 175**, open 25 |
| 50% more | +0.238 | 200 | **yes 198**, open 2 |
| Fault: half of the visits within two days of a struck whale fall out | +0.105 | 129 | **yes 24**, open 100, undecided 40, no 31, not in both 5 |
| Fault: twice the whales on every day with another ship in the log | +0.037 | 33 | **yes 10**, open 23, no 162, undecided 5 |
| Fault: 30% more of every kind after any meeting (reaching a ground) | +0.136 | 193 | **yes 21**, open 170, no 5, undecided 2, not in both 2 |

- A false yes comes in 1 to 2% of tries without a fault, in 5 to 12% with a strong one.
- A true gain of 25% is found in about 98%, and called yes in 76%. **A gain of 15% or less can be missed or end as "no".** "No" therefore means only: no 25%.
- **One lean is in the data.** After a talk the log names another ship more often than before it: 2,046 against 1,777 ship days in the three days. If whales and ships share days, this alone lifts the gain a little, to +0.04 in the harsh case above. So one row keeps only the 1,376 talk days with as many ship days before as after. That row alone finds a 25% gain in 73% of tries, which is why it is not the main score.

## Other rows, printed once, no verdict

Each set; sperm whales alone; days 1, 2, 3 and days 4 to 7; **as many ships before as after** (1,064 and 312 talks); **lone talks** (no other ship within 3 days: 813 and 206) with finbacks; ships met without proof of talk (782 and 56); the other ship had whales (94) or none (112); days to the next whales against days since the last; how sharply the ship turned, against days without a ship; how good the waters before and after were for other voyages (Maury's abstracts in the [2025 logbook file](https://whalinghistory.org/av/logs/aowl/), SHA-256 `11a186ef...9676e`).

**The usual test, too.** Many tests here match a call to like moments without one. We run that as well: days without a ship, same voyage, 7 to 45 days off, within 500 km, with as many whale days in the three days before. And its mirror, matched on the days after. If the usual test says yes where the main one does not, that is a warning about the usual test.

## What this cannot show

- A gain would show that talk days are followed by more whales, not what was said. A master may talk just when he means to change ground.
- News of an empty sea, or of a ground weeks away, helps later than three days. Ships also saw each other's smoke and boats without a word.
- What the other ship had met could not be used: its own log is in the first table for 6 lone talks.
- The second set was read by AI with little human checking. Mistakes there blur a link; I know no way in which they would favour the days after.
- Ships are not whales. A yes gives no hint that whales pass on news.

## Run

```sh
python3 -I experiments/spoken-ships/spoken.py counts COML ATLAS
python3 -I experiments/spoken-ships/spoken.py trials COML ATLAS 200   # trials.txt
python3 -I experiments/spoken-ships/spoken.py score COML ATLAS aowl_20250916.txt
```
