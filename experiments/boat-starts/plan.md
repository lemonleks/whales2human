# When a boat is first heard, do goose-beaked whales click less?

Plan of 24 December 2026, @NikitaZhidkov with Claude Code. Committed before the score.

## Question

[T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) found no sign that sperm whales click a fifth less in the hour after a ship. A reader cannot tell from it whether whales do not react, or whether click counts of one recorder cannot show a reaction. So we take a whale known to be shy. Goose-beaked whales (*Ziphius cavirostris*, also called Cuvier's beaked whales) click only on deep hunting dives and stop when they are disturbed.

**Test.** In the four hours after the hour in which a boat is first heard at a sea floor recorder, are there fewer minutes with goose-beaked whale clicks than at the same hour of nearby days that began the same way and had no boat?

- **If yes,** such tables can show a reaction, and the "no" for sperm whales weighs more.
- **If no,** either these whales bear these boats, or the table hides a reaction even in the shyest whale.

## Closest results

- **[Trickey et al. 2022](https://doi.org/10.1038/s42003-022-03959-9), the same table.** They compared all hours with and without each sound: fewer whale minutes in hours with vessel noise or an echosounder, and far fewer with ultrasound that keeps hulls clean. Boats come mostly from July to December, one boat stays for days, and hours in a row are alike, so this cannot say what changes when a boat comes. **We share all recordings with them. Their result makes "yes" more likely in advance.** New here: before against after each start, like hours of nearby days, and hours after the boat has gone.
- [Cholewiak et al. 2017](https://doi.org/10.1098/rsos.170940): from a ship that switched its echosounders on and off by the day, only 4 of 118 detections of beaked whales fell on days with sound.
- [DeRuiter et al. 2013](https://doi.org/10.1098/rsbl.2013.0223): two tagged goose-beaked whales stopped clicking when navy sonar was played. [Aguilar Soto et al. 2006](https://doi.org/10.1111/j.1748-7692.2006.00044.x): one tagged whale made an unusual dive as a large ship passed.
- A [thesis](https://scholarworks.calstate.edu/downloads/3r0752545) with recorders off California reports that the hourly chance to hear these whales fell by 7% after loud sound events (abstract read only).
- Here T-2706 is the closest. No goose-beaked whale has been scored against a boat in this project. We found no published before-and-after test of boat starts at a fixed recorder for this species.

## Rivals, and what separates them

| Explanation | What it predicts |
| --- | --- |
| Whales fall silent or leave | fewer minutes after the start, **also in hours when the boat is no longer heard** |
| The boat's sound hides the clicks from the finder | fewer only while the boat is heard, back at once when it has gone |
| Boats come at a season or hour with few whales | fewer already before the start: the mirror shows it too |
| The dive simply ended | none left, as the comparison hours had the same two hours before |

Hiding is a real worry for echosounders. A piece of 75 seconds counts as beaked whale only if more than 13% of all clicks found in it look like beaked whale clicks. Echosounder pings at 28 or 50 kHz can enter that sum and push a piece out. Engine noise lies mostly below 300 Hz, the clicks near 40 kHz.

## Data

[Trickey 2022](https://doi.org/10.6076/D1D011), hourly table, CC0, read from [Zenodo 7032873](https://zenodo.org/records/7032873). `Hourly_sums.xlsx`, SHA-256 `e933862e580d64c93ee85c03e9345f8deb6c6476344a77d724fe7b888a0be0a8`. New here. One recorder at about 1,100 m in the bay Bahía Norte, Guadalupe Island, Mexico, 19 November 2018 to 3 October 2020, with a gap of 27 hours in October 2019. For every hour it gives the minutes with whale clicks (program, then checked by a person), with vessel noise, with echosounder and with hull ultrasound (all three marked by a person). The table does not say which boat.

**Already seen:** the paper with its statistical table of hours with and without each sound, the counts below, and the whales in hours before starts and in hours far from any boat. **Not looked at:** whales in the hour of a start or after it.

## Counts before the score

[results/count.txt](results/count.txt)

| Step | Starts |
| --- | ---: |
| Boat sound (vessel noise or echosounder) begins | 464 |
| Fewer than 4 hours without boat sound before, or not recorded from 4 hours before to 4 after | −146 |
| Hull ultrasound within 4 hours | −124 |
| Left | 194 |
| No whales in the hour before | −88 |
| **Scored** | **106**, on 97 days in 46 weeks |
| of these with at least one hour without boat sound in the 4 hours after | 77 |

So the test covers 106 of 464 starts, 23%. Starts under hull ultrasound are left out of the verdict: it ran almost without a break from July to November 2019, the whales were already rarer, and it began too few times to be tested itself. They get a line of their own (37 with whales before).

**Echosounders alone cannot be judged.** Only 30 of the 106 have one in the hour of the start or the next four. Reported without a verdict.

## Rules

- **Start.** The first hour with any vessel noise or echosounder after 4 hours with none. Recorded from 4 hours before to 4 after, no hull ultrasound in that time.
- **Before.** Whale minutes in the last hour (thirds of all hours with whales: the two cuts are taken over the whole table) and in the hour before that (none, below or above the median). Only starts with whales in the last hour count.
- **After.** Whale minutes in the four hours after the hour of the start. That hour itself is left out, since the boat came at some point within it.
- **Quiet hours.** Those of the four in which no vessel and no echosounder is heard.
- **Comparison.** Hours 2 to 30 days away, within 1 hour of the same time of day, the same class before, no boat and no hull ultrasound within 4 hours on either side. If they fall on fewer than 5 days, the class of the last hour alone is used. If still fewer, the start is left out and counted (none is).
- **Score,** as in T-2706. Missing share = 1 − (sum of whale minutes after starts) / (sum expected). 0 means no change, 1 means silence.
- **Mirror.** The same with time turned round: starts with whales in the hour after, looking back at the four hours before.
- **Range.** Whole calendar weeks drawn again 4,000 times. A boat that stays or returns within a week is thus counted together.

| Answer | Condition |
| --- | --- |
| Fall | the 95% range is above 0, the share is at least .08, larger than the mirror (5% point of the difference above 0), and .04 or more without any one calendar month |
| **Yes, whales click less** | a fall, and the 95% range of the quiet hours is above 0 too |
| **Fewer, perhaps only hidden** | a fall, but the quiet hours do not show it |
| **No, not by a fifth** | the 95% range ends below .20 |
| **Undecided** | otherwise |

The limits .08, .04 and .20 are those of T-2706, so both answers can stand in one table.

Reported only, without a verdict: each hour from 0 to 4, the first two hours, share of hours with any whale, starts without whales before, starts under hull ultrasound, with and without echosounder, boat heard in one hour or longer, 15 minutes or more of sound in the first hour, no boat for 48 hours before, and without the dates of the whale surveys by boat, whose crews went looking for these whales.

## Can the test see it? Can it be fooled?

[results/trials.txt](results/trials.txt). 400 made-up sets a row. The real starts are moved by whole days to hours far from any man-made sound and keep their own pattern of boat sound over the next hours. The whale minutes stay as recorded, with their bouts, seasons and hours of the day.

| Planted | yes | perhaps hidden | no | undecided |
| --- | ---: | ---: | ---: | ---: |
| Nothing | .00 | .01 | .70 | .29 |
| Boats come where whales are few | .03 | .00 | .02 | .95 |
| Boat sound hides half of the minutes while it lasts | .03 | .55 | .03 | .39 |
| Boat sound hides all while it lasts | .03 | .90 | .00 | .07 |
| 12% of minutes gone for 4 hours | .14 | .07 | .17 | .61 |
| 20% gone | .46 | .17 | .03 | .34 |
| 23% gone | .64 | .10 | .00 | .26 |
| 30% gone | .91 | .06 | .00 | .03 |
| 40% gone | 1.00 | .00 | .00 | .00 |
| All silent for 4 hours after 20% of starts | .30 | .15 | .03 | .52 |
| after 30% | .67 | .13 | .01 | .20 |
| after 40% | .86 | .09 | .00 | .05 |
| All silent for 1 hour after every start | .00 | .00 | .01 | .99 |

The made-up sets hold about 75 starts with whales before, fewer than the real 106, so the real test should be a little sharper. **A loss of 30% or more over four hours would nearly always be seen. A loss of an eighth would mostly be missed. A silence of a single hour would end as undecided;** the lines for each hour are there for it.

The rule to stop without a score was: a loss of 40% often missed. It is not.

## What it cannot show

- **Silence or departure.** Both leave fewer minutes. The table has no positions.
- **How near the boat was.** Engines can be heard from far away. Boats may lie at anchor 2 to 3 km off with the engine off and then count as absent. Both make a loss look smaller.
- **What sets it off,** engine, echosounder or the boat itself.
- **A reaction longer than 4 hours** can reach into comparison hours and look smaller.
- **Other places.** One recorder, one small group of whales that probably lives there and may be used to boats, or may have lost its shyest members from the bay.
- **Anything about calls between whales.** It tests the measuring tool.

## Commands

Python 3 with numpy, one processor, under two minutes.

```sh
python3 -I boats.py Hourly_sums.xlsx count
python3 -I boats.py Hourly_sums.xlsx trials 400 7
python3 -I boats.py Hourly_sums.xlsx score
```
