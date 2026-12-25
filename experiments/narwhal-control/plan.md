# Would our rules notice narwhals that are known to stop hunting near a ship?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

Several pages of this project ask whether whales hunt less after a ship, a boat, sonar or another kind of whale. Nearly all end in "no" or "undecided". A reader cannot tell a calm whale from a blunt tool. The project has [tried](../../theories/failed/positive-control.md) [three](../../theories/failed/sonar-rate.md) [times](../../theories/failed/continuous-pos-control.md) to show that its rules see a reaction that is known to exist. None of these tests passed.

Here is another known reaction. Tagged narwhals off East Greenland stop hunting when a ship with air guns comes near. **That is the finding of [Tervo and others 2021](https://doi.org/10.1098/rsbl.2021.0220), not ours.** We ask only whether our rules, run as they were committed, would have noticed it.

A **buzz** is the fast run of clicks with which a toothed whale closes in on prey. It stands for one try to catch something.

## Closest results

- **Tervo and others 2021:** six narwhals, buzzing halved at 12 km from the ship, gone at 7 to 8 km. Their [second paper](https://doi.org/10.1126/sciadv.ade0440) finds the same for the ship without air guns. [Heide-Jørgensen and others 2021](https://doi.org/10.3389/fmars.2021.658173) describe the same trials, and one whale in detail: it stopped, and dived for food again once the ship was out of sight.
- **[T-89](../../theories/failed/positive-control.md), [T-478](../../theories/failed/sonar-rate.md), [T-1417](../../theories/failed/continuous-pos-control.md):** sperm whales and sonar, no control passed. We share no recording with them. New here are another whale, a reaction much stronger than under sonar, and the rules for recorders.
- **[T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757)** looked for a yardstick in goose-beaked whales and boats and found none. Nobody knew there whether those whales had reacted. Here it is known.
- Recorders can show such a thing: [Pirotta and others 2014](https://doi.org/10.1098/rsbl.2013.1090) found 15% fewer porpoise buzzes during an air gun survey, with many recorders in two areas. For baleen whales, [a report on wind farms](https://espis.boem.gov/final%20reports/BOEM_2023-041.pdf) works out by simulation how large a change recorders can see. We found no study that runs a recorder's test on tagged whales with a known reaction, though two searches are no proof.

## Data

Tervo and others 2021, [Dryad 10.5061/dryad.000000046](https://doi.org/10.5061/dryad.000000046), CC0, read from [Zenodo 5181455](https://zenodo.org/records/5181455). One file, SHA-256 `1d2de3ea174d92a67ec01676f521eb52fe497444fda0b473f6b8eb6ad3580541`. New in this project. One row a second: whale, start of a buzz (0 or 1), air gun active, distance to the ship, ship in line of sight. No clock, no depth and no ordinary clicks.

**A common clock.** The air guns fired for all whales at once. Seven or more starts of firing fall on the same second in all six records once the start of the 13.7 hour run is laid on top of each other. So we know which whales met the ship at the same time.

**First day left out.** Narwhals are silent for hours after release. The authors' companion paper drops the first 24 hours, and so do we. The records seem to begin at release: the starts differ by whale as the tagging dates do. No approach is lost.

## Already seen

- The published result, and so the likely answer to step 1.
- When the ship was where, and buzzing more than 2 hours from any time with the ship in sight.
- **Nothing about buzzes with the ship in sight or within 2 hours of it.** The rules were tried on made-up records only.

## Which rules, and why

The list was made from LOG.md, the pages and the open pull requests, before anything was scored. A rule is taken if

1. its page asks whether hunting or clicking whales make fewer such sounds after a dated event from outside, and did not find it,
2. its program is committed, prints a verdict and needs only event times and counts in equal pieces of time, and
3. no later rule of the same kind has replaced it.

| Rule | Its page | Pieces | What it scores |
| --- | --- | --- | --- |
| **T-2706** ship | sperm whales, recorder: no | 5 min | buzzes 45 to 105 min after the closest approach |
| **T-2752** visit | sperm whales after pilot whales, recorder: no | 5 min | pieces with a buzz 15 to 135 min after the visitor has gone |
| **T-2757** start | goose-beaked whales and boats, recorder: no | 1 hour | minutes with a buzz in the 4 hours after the boat's first hour |
| **T-478** rate | sperm whales and sonar, tags: not seen | 1 min | minutes with a buzz during the whole event |
| **T-89** stop | the same, tags: 1 of 31 scored | 1 min | no buzz in the first 10 min, if there was one in the 5 min before |

Left out:

| Rule | Reason |
| --- | --- |
| T-2672, killer whale calls | condition 3: T-2706 and T-2752 came out of it |
| T-2769, goose-beaked whales after pilot whales | needs a second, harmless visitor |
| T-2694, earthquakes | needs a sudden sound. A ship comes slowly |
| T-2774, gales | compares days, and these records last 4 to 8 days |
| T-1417, sonar | needs depth |
| T-2256, a hush after a coda | needs single clicks and their direction |
| T-180, T-1229, T-1274, T-2069, T-2599 and their kin | the event is a companion's silence and needs click times |
| T-2642 | asks about dives |
| T-2734, killer whale calls off Monterey | plan of another contributor, not scored when we last looked |

## What is changed in them

The programs are fetched from their commits and run. [notice.py](notice.py) replaces the pieces of text listed in its `PATCH`, each of which must fit exactly once. Everything counted in minutes or hours stays. Three things have to change:

| What | Before | Here | Rule for the change |
| --- | --- | --- | --- |
| Comparison days | 2 to 30 days away, on at least 5 days | 1 to 8 days away, on at least 2 | records last 4 to 8 days |
| Weeks drawn again | calendar weeks | **ship periods** | times within 12 km of any whale less than 4 h apart are one period. There are 7 |
| The event | ship within 6 km, boat heard, sonar on | **ship in sight and within 12 km** | the distance at which the authors' curve halves the buzzing |

Smaller ones that follow from these: "recording" or "month" left out in turn becomes "whale". T-478 asks for two thirds of its events, as before, and at least six groups. Its reference is the time before the ship was first in sight. Its trials draw 400 and not 10,000 sets, and in enlarged trials 1,000 drawn sign flips stand for all of them. The ship ran at 4.5 knots, so T-2706's limit of 5 knots is not used. As in the original, a ship farther out than the limit counts as no ship.

## Counts ([output](results/count.txt))

| Whale | Hours recorded | Approaches in sight | within 12 km | Hours within 12 km | Hours far from ships | Buzzes an hour there |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Asgeir | 146 | 5 | 2 | 5.3 | 85 | 43 |
| Frederik | 97 | 5 | 3 | 8.6 | 28 | 28 |
| Helge18 | 195 | 5 | 4 | 11.7 | 120 | 48 |
| Kyrri | 186 | 3 | 1 | 2.1 | 138 | 16 |
| Nemo | 111 | 4 | 3 | 10.4 | 56 | 33 |
| Siggi | 103 | 3 | 3 | 13.1 | 36 | 21 |
| **All** | | 25 | **16** | 51 | 463 | |

"Far from ships" means after the first day and no ship in sight within 2 hours. The 16 approaches fall into 7 ship periods. In the first, the same pass reached four whales. So there are 7 independent events at most, and 6 whales.

**How much of the known loss lies in what each rule scores?** From the ship's distance and the published curve alone (25% at 16 km, 50% at 12, 75% at 10, all at 7.5. We let it reach zero at 40 km):

| Rule | Known loss in the scored time | In its mirror, the time before |
| --- | ---: | ---: |
| T-2706 | 40% | **67%** |
| T-2752 | 14% | 9% |
| T-2757 | 53% | 7% |
| T-478 | 90% | has none |
| T-89 | 62% | has none |

- **T-2752 looks after the ship has gone.** The published loss is mostly over by then, so its answer here is no test of the rule. It is reported but not counted.
- **T-2706 asks that the loss after the ship be larger than before it.** That guards against ships that come where whales are few. But narwhals stop while the ship is still coming.

## Steps and verdict

**Step 1. Is the loss in our tables?** Buzzes with the ship within 12 km against the whale's own rate far from ships. "Yes" if half or more is missing, also without any one whale, and at most 5% of 1,000 records without a link lose as much. If not, we stop. Beside it: the same against the same time of day, and against the same time since release (other whales at that age), because freshly caught whales hunt little.

**Step 2. The rules, one table a whale.** A rule sees the loss if it prints its own word for a loss ("yes", or T-2757's "fewer, perhaps hidden").

| Of the four rules that can be tested (all but T-2752) | We say |
| --- | --- |
| 3 or 4 see it | our rules notice such a reaction |
| 1 or 2 | some do |
| none | none does, with this many approaches |

**Step 3. The table of a recorder.** A recorder hears several whales and does not know which one the ship is near. We add the buzzes of 2 or 5 other narwhals, drawn from their time far from ships. 200 draws. T-2706 and T-2757 see the loss if they say so in 80% of the draws or more, lose it below 20%, and otherwise it depends on the company.

**Why does T-2706 miss it, if it does?** Two explanations with different numbers. *Too few approaches:* then it says yes in trials with 8 times as many. *Its mirror condition:* then it stays below 20% there, but finds a loss that begins only at the closest point in half of the sets or more, and the real whales lose at least as much 105 to 45 minutes before the closest point as 45 to 105 minutes after.

Every other line the program prints is reported without a verdict.

## What could this study detect? Can it be fooled?

[results/trials.txt](results/trials.txt). 400 made-up sets a row, 200 with twice and 100 with 4 or 8 times as many approaches, seed 1. In each set a whale keeps its real ship times. Its buzzing near ships is replaced by pieces of its own buzzing far from ships, and the whole is turned round by a random time. So there is no link, but rhythm, gaps and good and bad hours stay. Then buzzes are taken away with the published chance for the ship's distance.

**Share of sets in which a rule says that there is a loss.** In brackets: it says "no", or "not seen".

| Planted, one whale a table | T-2706 | T-2752 | T-2757 | T-478 | T-89 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nothing | .07 (.09) | .04 (.01) | .04 (.26) | .01 (.98) | .03 (.95) |
| Nothing, 8 times as many approaches | .02 (.17) | .00 (.34) | .02 (.63) | .00 (1.00) | .09 (.91) |
| Ships come when little is hunted | .06 (.05) | .04 (.01) | **.12** (.09) | .03 (.97) | .04 (.88) |
| **The published loss** | **.01** (.03) | .05 (.01) | **.34** (.01) | **.57** (.42) | **.05** (.88) |
| the same, whole bouts of buzzes stay or go | .02 (.04) | .08 (.01) | .10 (.00) | .70 (.30) | .09 (.82) |
| Half of it | .03 (.09) | .02 (.01) | .09 (.14) | .03 (.97) | .05 (.90) |
| A quarter of it | .04 (.09) | .03 (.01) | .04 (.25) | .01 (.99) | .05 (.92) |
| Published loss, 2 times as many | .00 (.02) | .04 (.00) | .62 (.01) | .87 (.13) | .12 (.88) |
| 4 times as many | .00 (.01) | .01 (.03) | .93 (.00) | 1.00 (.00) | .21 (.79) |
| **8 times as many** | **.00** (.00) | .00 (.29) | **.99** (.00) | **1.00** (.00) | .29 (.71) |
| Half of it, 8 times as many | .01 (.04) | .01 (.31) | .19 (.09) | .00 (1.00) | .12 (.88) |
| Published, but only from the closest point on, 8 times | .58 (.00) | .03 (.28) | .52 (.00) | .01 (.99) | .06 (.94) |

| Planted, more whales in the table | T-2706, 3 whales | 6 whales | T-2757, 3 whales | 6 whales |
| --- | ---: | ---: | ---: | ---: |
| Nothing | .06 (.17) | .04 (.33) | .03 (.47) | .02 (.83) |
| Published loss | .03 (.11) | .04 (.24) | .16 (.11) | .12 (.54) |
| **Published loss, 8 times as many** | .00 (**.29**) | .01 (**.78**) | .74 (.12) | .26 (**.74**) |

What these say before any real buzz near a ship is counted:

- **False alarms** are 1 to 7% (T-89 9% with many approaches). If ships come when little is hunted, T-2757 is fooled in 12%.
- **With 16 approaches no rule is sure to see even this strong a reaction.** The best finds it in 57%. Half of it is found by none. T-478 cannot see it even with 8 times as many, because it asks for a third fewer buzz minutes and its expectation is unsteady.
- **T-2706 never says "yes" to narwhals that behave as published,** also with 8 times as many approaches. In 56 of those 100 sets its mirror condition alone stops the "yes". If the loss begins only at the closest point, it says "yes" in 58%.
- **In a table with 3 or 6 whales it then says "no" in 29 and 78%.** That "no" is true for the table, where 10 or 5% of the buzzes are missing, and wrong for the whale near the ship.
- **What the score can say.** If the whales behave as published and the rules err on their own, none of the four sees the loss in about 27% of cases, one or two do in about 72%, and three or more in about 1%. So "some do" is the likely answer. The score mainly checks that real whales, and not only our planted ones, give this picture.

These numbers were known when the verdict was written down. The limit of 80% for "only from the closest point on", set before, was missed (58%) and is replaced by a half.

## What it cannot show

- **Anything new about narwhals.** Seeing the loss repeats the authors' count on their own data.
- **That a rule which sees it is good for sperm whales.** Narwhals are among the shyest whales known. Eight sperm whales [did not swim away from air guns](https://doi.org/10.1016/j.dsr.2009.02.008), and buzzed 19% less, which could be chance. A quarter of the narwhals' reaction is nearer to that.
- **Clicks.** The table holds buzzes. A recorder mostly hears ordinary clicks, which are more frequent and carry farther. So our "recorder" is a table made from tags, not a recording. Noise, distance and whales swimming out of range are left out.
- **How the ship, the sonar on it and the air guns share the effect.** They came together.
- **Much from one score.** With 7 ship periods, chance decides much of what a rule prints. The trials weigh more than the single answer.

## Commands

Python 3 with NumPy, one processor.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
git fetch https://github.com/NikitaZhidkov/whales2human research/ship-passes research/pilot-whale-visits research/boat-starts
mkdir rules
git show c337baea6:experiments/ship-passes/ships.py > rules/ships.py
git show 087a7a78a:experiments/pilot-whale-visits/arrivals.py > rules/arrivals.py
git show d5fea4f49:experiments/boat-starts/boats.py > rules/boats.py
git show origin/main:experiments/sonar-rate/rate.py > rules/rate.py
git show origin/main:experiments/positive_control.py > rules/positive_control.py
curl -fLo narwhals.txt https://zenodo.org/api/records/5181455/files/data_BiolLet_Tervo_etal_2021.txt/content
python3 -I notice.py narwhals.txt rules count
python3 -I notice.py narwhals.txt rules trials 400 1
python3 -I notice.py narwhals.txt rules score
```

`notice.py` checks the SHA-256 of all five programs and of the data.

## Added after the score, 25 December 2026

Scored once, at the commit that follows this plan. Nothing above and nothing in `notice.py` was changed. Result: [T-2797](../../theories/current/narwhal-control.md). [after.py](after.py) and [check.py](check.py) were written afterwards.

**One statement above is wrong.** Only the first four starts of the air guns fall on the same second in all six records, not seven. Five records share seven. The published table lacks rows in three records without saying so, 19.1 hours in all: Asgeir twice 34 minutes, Frederik 10.6 hours in two pieces near the end, Kyrri 7.3 hours in four pieces. The second paper of the authors says that 16.2 hours of the sound were too noisy to use, which may be the reason. The rows as they stand are taken as continuous above, so after such a hole the common clock runs early in that record. No ship period changes. With the holes put back (`after.py`, part 3) the count of rules that see the loss is the same.

## Added after the review, 25 December 2026

After the points of @DenisSergeevitch and of a second agent. Nothing above is changed. The result page says what changed there.

**"The programs run as committed" and "full list of changes" are not complete.** Besides `PATCH` and the smaller changes named above, the functions of `notice.py` that feed the rules do two more things:

1. **No control half.** T-478 gets an empty control and T-89's control test is skipped. In the original rules a control event that also passes turns the answer into "confounded". These data hold no harmless ship to use as a control. So both rules answer here without that check.
2. **A lower limit on events.** "Nothing scored" is printed when a set of rows that a recorder rule needs has too few: fewer than 2 events after the ship or none in the mirror (T-2706, T-2752), fewer than 2 starts in the main set, the ship-free hours or the mirror, or all starts from one whale (T-2757). This limit is ours. [corrections.py](corrections.py) runs the rules without it.

**The reason given for not counting T-2752 was wrong here.** "The published loss is mostly over by then" followed from the published curve. In the data 64% was still missing in its window. It stays uncounted, because that was fixed before the score.

**Closest work that the list above lacks,** both on real recorders: [Radtke and others 2023](https://doi.org/10.1111/mms.13028) counted narwhal calls, buzzes among them, before, during and after ore ships passed in Milne Inlet, against times without ships. [Ewing and others 2025](https://doi.org/10.1038/s41598-025-04032-1) modelled the presence of narwhal clicks by the distance of the nearest ship on one recorder in Eclipse Sound. Both found less sound near ships. Neither runs its test on tagged whales.

**The rules in words.** Their plans: [T-2706](https://github.com/NikitaZhidkov/whales2human/blob/c337baea6ab8ab24ea6af518576f02df4cbe3b8d/experiments/ship-passes/plan.md), [T-2752](https://github.com/NikitaZhidkov/whales2human/blob/087a7a78ae3b63ddce0eba1e3b262d66543bf325/experiments/pilot-whale-visits/plan.md), [T-2757](https://github.com/NikitaZhidkov/whales2human/blob/d5fea4f4981e5eb7a2f1581d873a31b4d16c9991/experiments/boat-starts/plan.md), [T-478](../sonar-rate/plan.md), [T-89](../positive-control-plan.md). As run here, "ship" means in sight and within 12 km. "Like times" are 1 to 8 days away, within 1 hour of the same time of day, and must lie on at least 2 days.

| Rule | Which events, and what was going on before | Like times | It says there is a loss if | It says "no" if |
| --- | --- | --- | --- | --- |
| T-2706 | Each closest approach. Buzzes in 5-minute pieces, busy pieces cut to the whale's own 95% point. Needs a buzz 45 to 105 min before. Classes: thirds of the buzzing in that hour, times none, below or above the median in the hour before it. If too few, the thirds alone | same class, no closest approach within 2 h | 8% or more missing, 95% range above 0, more missing than in the mirror (5% point above 0), 4% or more without any one whale | upper end of the range below 20% |
| T-2752 | Pieces with the ship less than 3 h apart are one visit, with at least 2 pieces and at most 6 h long. Needs a buzz in the 2 h before. Classes: none, up to half, more than half of the pieces with a buzz, for each of the 2 hours. If too few, the last hour alone | same class, no ship from 3 h before to 3 h after | 10% or more missing, range above 0, more than in the mirror, 5% or more without any one whale | the whole range within 25% either way |
| T-2757 | First hour with the ship after 4 hours without, all hours from 4 before to 4 after recorded. Needs a buzz in the hour before. Classes: thirds of the minutes with a buzz, times none, below or above the median in the hour before. The cuts come from **all whales together** | same class, no ship within 4 h either way | 8% or more missing, range above 0, more than in the mirror, 4% or more without any one whale. "Yes" if the ship-free hours alone also show it, else "fewer, perhaps hidden" | upper end of the range below 20% |
| T-478 | Each run of minutes with the ship. Class: 0, 1, or 2 and more buzz minutes in the 5 before | the whale's own minutes before the ship was first in sight, same class, at least 20. Expected rate (buzz minutes + 1) / (minutes + 2) | a third or more missing, p below .05 by turning the signs of ship periods, range above 0, a loss without any one period, two thirds of events scored in at least 6 periods | never. It says "not seen" |
| T-89 | First minute with the ship. Needs a buzz in the 5 minutes before and 10 recorded minutes after | the whale's own minutes out of sight of the ship within 2 h, not within 10 min of such a first minute, with a buzz in the 5 before, at least 10 | silence for 10 minutes 1.5 times as often as expected, p below .05 | never. It says "not seen" |

A window counts if three quarters of it are recorded. The **mirror** is the same count with time turned round. Ranges come from drawing the ship periods again. Every comparison time counts the same.
