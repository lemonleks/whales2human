# After pilot whales or false killer whales turn up off the Azores, do boats meet sperm whales on fewer days?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

This project asks whether one whale's sound changes what another does next. Two *kinds* of whales are easy to tell apart, so they make a clean first case. Pilot whales and false killer whales are said to harass sperm whales. If that drives sperm whales away, whale-watching boats should meet them on fewer of the next days.

**Test.** Pilot whales or false killer whales are met at an island group, after three days without them. Sperm whales had been met there in those three days. Do boats meet sperm whales on fewer (or more) of the next three days than after like days without such an arrival?

## Closest results

- [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) asked this of one sea floor recorder in the Gulf of Mexico, for the two hours after a visit. Planned answer: no loss of a quarter. 12% was missing (3 to 22%), not shown to be real. A repeat on Atlantic recorders is planned by a sister study and not scored yet.
- [T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760): a list of clicks can lose sperm whales while other toothed whales click. **Eyes on a boat have no such fault.** That is why we ask again here.
- In print: single accounts of [pilot whales](https://doi.org/10.1111/j.1748-7692.1996.tb00071.x) (Weller and others 1996) and [false killer whales](https://doi.org/10.1111/j.1748-7692.1996.tb00070.x) (Palacios and Mate 1996) harassing sperm whales. Guides off the Azores [report such meetings too](https://whale.org/blog/snotbot-azores-all-kinds-of-whales). Papers on these boat records give seasons and places. A search with two engines found no count over the following days.

No encounter is shared with T-2752. Here a day is the unit, there five minutes. So this is a sister question with the same reasoning, not a repeat.

## Data

| Source | Trips | Terms |
| --- | ---: | --- |
| MONICET, whale-watching firms at several islands, 2009 to 2020: Azevedo, Fernández and González García, [doi 10.14284/599](https://doi.org/10.14284/599), [paper](https://doi.org/10.3897/BDJ.11.e106991) | 8,455 | CC BY-NC 4.0 |
| Futurismo Azores Adventures, São Miguel, 2008 to 2018, [doi 10.15468/6stn22](https://doi.org/10.15468/6stn22) | 4,219 | CC BY-NC 4.0 |

Checksums: [inputs.sha256](inputs.sha256). We publish counts only.

**How boats find whales.** [The makers write](https://doi.org/10.3897/BDJ.11.e106991) that lookouts on land find the animals and guide the boats. What the boats go to is "strongly influenced by commercial preferences", and sperm whales are preferred over shy kinds. So a day without sperm whales is mostly a day when none was found near enough. It is not proof that none was there.

**Doubles.** The firm Futurismo is in both tables. A MONICET trip of this firm is dropped if one of its encounters lies within 10 minutes and 2 km of an encounter in the Futurismo table on the same date. That drops 297 of 325 trips. 41 trips with two dates or two island groups in their rows are left out.

**A trap in the Futurismo table.** 3,348 encounters lack the link to their trip and look like trips of their own. We take the trip from the encounter's number. That gives 4,219 trips, the number its makers state. (A first count of ours had 4,332.)

## What was already seen

- Counts of structure, below.
- How often sperm whales are met at all: on 47% of the days with trips off São Miguel, 73% off Pico and Faial, 31% off Terceira.
- How often sperm whales are met around *comparison* days. The rule was tuned on those.
- **Nothing about sperm whales after, or before, a real arrival** beyond the plain yes or no "met in the three days before", which decides who counts.

## Counts before the score

[results/count.txt](results/count.txt)

| | Pilot or false killer whales | Risso's dolphins | Striped dolphins |
| --- | ---: | ---: | ---: |
| Arrivals | 263 | 346 | 240 |
| No trip in the three days before | 19 | 76 | 35 |
| No sperm whale in the three days before | 56 | 103 | 75 |
| No trip in the three days after | 6 | 7 | 3 |
| Under 5 comparison days | 22 | 83 | 40 |
| **Scored** | **160** | 77 | 87 |

The 160 arrivals lie in 65 months: 104 off São Miguel, 48 off Pico and Faial, 8 off Terceira. They have 418 days with trips after them. Of the 244 arrivals with a trip in the three days before, 188 (77%) had sperm whales then. The claim is about those. Mirror (below): 155.

Pilot whales alone: 132. False killer whales alone: 65. These overlap with each other and with the 160, because an arrival is counted anew for each. Killer whales come too seldom (14 arrivals in a first count) and are left out.

## Rules

- **Place.** Three island groups, by longitude: São Miguel (east of 26.4° W), Terceira (to 27.7° W), Pico and Faial (west of that).
- **Day.** Counts if at least one trip went out. Sperm whales are met if at least one trip lists them.
- **Arrival.** A day on which the visitor is met, with none met in the three calendar days before. Visitors: any *Globicephala*, or *Pseudorca*. For Risso's and striped dolphins, also no pilot or false killer whale that day or in the three days before.
- **Before.** Days with sperm whales among the days with trips in the three days before: none, up to half, more than half. Arrivals with none are not in the main score.
- **After.** Days with sperm whales among the days with trips in the three days after. The day of the arrival is left out.
- **Comparison.** Days with trips at the same place, 7 to 30 days away, visitor met neither that day nor in the three days before, same class of before, at least one trip in the three days after. Every such day counts the same. If fewer than 5, any day with sperm whales before will do. If still fewer, the arrival is left out.
- **Number of trips.** More trips find more. Each day after gets a weight: the share of comparison days at that place with the same number of trips that had sperm whales. Trip numbers with under 30 days are joined with their neighbours. Expected = weights after the arrival × (days with sperm whales after comparison days / their weights).
- **Zero point.** Made-up arrivals see 3.5% *more* than expected, because arrivals sit in busy weeks. So all expected numbers are raised by 3.5%. This was fixed on made-up arrivals.
- **Missing share.** 1 − (sum seen) / (sum expected). 0 is no change, 1 is no sperm whales at all.
- **Mirror.** Time turned round: arrivals with sperm whales in the three days *after*, looking at the three days *before*.
- **Range.** Whole calendar months drawn again 4,000 times, all places together.

| Answer | Condition, checked in this order |
| --- | --- |
| Fewer | the 95% range is above 0; the missing share is at least .10; it is larger than the mirror (5% point of the difference above 0); at least .05 is left without any one place or any one year; at least half is left when days on which the visitor was met are not counted |
| More | the same on the other side of 0 |
| No change by a fifth | the 95% range lies between −.20 and +.20 |
| Undecided | otherwise |

**If "fewer" or "more":** it speaks for these visitors as such only if it is clearly larger than after Risso's dolphins (5% point of the difference above 0). Risso's dolphins are the planned harmless visitor, though they were [once seen charging sperm whales](https://doi.org/10.1898/NWN13-11.1). Striped dolphins stand beside them.

Reported without a verdict: each visitor alone, share of trips in place of days, all arrivals and those without sperm whales before, days 4 to 6, each place, each year.

## What had to change from T-2752

| T-2752 | Here | Why |
| --- | --- | --- |
| 5 minutes, two hours after | One day, three days after | Boats go out by day, one to eight trips |
| Clock starts after the *last* click | After the day of the *first* sighting | Nothing hides sperm whales here, and a third of the visits last longer than a day. A check drops days with the visitor |
| Comparison free of visitors before *and after* | Only before and on the day | Asking for a future without visitors would pick days with few boats |
| Same hour of the day | Not needed | |
| 2 to 30 days away | 7 to 30 | Nearer days would share their three days with the arrival |
| No allowance for effort | Weight by number of trips | One trip finds sperm whales less often than five |
| Weeks drawn | Months drawn | Whales stay for weeks |
| "No" to a quarter | "No" to a fifth | The test is sharp enough |

## Rivals

| | It predicts | What tells it apart |
| --- | --- | --- |
| Sperm whales leave because of the visitors | fewer after, not before | |
| Boats go to the visitors and stop looking for sperm whales | fewer on days when the visitors are met again | the day itself is not scored; days with the visitor dropped |
| Season, or warm water that brings one kind and drives off the other over weeks | fewer before and after alike | comparison within 30 days, mirror |
| Fine weather or many boats bring more of everything | more after and before | number of trips, Risso's dolphins |
| Sperm whales fade just as the visitors come | fewer after, more before | **not told apart.** A clearly negative mirror would show it |

## What could this study detect? Can it be fooled?

[results/trials.txt](results/trials.txt), 300 made-up sets a row, seed 11. Each arrival is moved to a random day without a visitor at the same place, 7 to 30 days away. Sperm whales and trips stay as recorded. Then something is planted.

| Planted | fewer | more | no | undecided | mean missing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nothing | .00 | .00 | .99 | .01 | −.01 |
| *Artefact:* found more where more trips go | .00 | .00 | .98 | .02 | .00 |
| *Artefact:* visitors come in weeks poor in sperm whales | .01 | .00 | .87 | .12 | +.06 |
| *Artefact:* visitors come in weeks rich in sperm whales | .00 | .04 | .79 | .17 | −.07 |
| *Artefact:* on a fifth of the days after, boats stay with the visitor | .00 | .00 | .03 | .97 | +.19 |
| 15% of the days with sperm whales lost | .69 | .00 | .19 | .11 | +.14 |
| **20% of the days lost** | **.94** | .00 | .01 | .05 | +.20 |
| 33% of the days lost | 1.00 | .00 | .00 | .00 | +.32 |
| 25% of arrivals empty all three days | .94 | .00 | .00 | .06 | +.25 |
| 50% of arrivals empty the first day | .85 | .00 | .04 | .11 | +.17 |
| After a third of arrivals, half of the trips miss them | .19 | .00 | .70 | .11 | +.08 |
| After every arrival, half of the trips miss them | .98 | .00 | .00 | .02 | +.23 |
| 30% of the days without sperm whales get them | .00 | .59 | .18 | .23 | −.14 |

**Decision before the score.** We were to stop if a loss of a third would usually be missed. It is always found, and a loss of a fifth in 94%. So we go on. A loss of 15% is called "no" in 19% of sets. "No" therefore speaks against a fifth, not against a tenth.

**The weak spot is the row "after a third of arrivals, half of the trips miss them"** (found in 19%). Several groups of sperm whales can be off one island. If one group leaves and another is still found, the day still counts as a day with sperm whales. So "no" means that the *place* does not empty. It does not mean that no group moved.

## What it cannot show

- That a certain sperm whale met the visitors, heard them or fled.
- A change that is over by the next day.
- What a sperm whale does when another sperm whale calls.
- *Globicephala* may be short-finned or long-finned; the makers say they are hard to tell apart at sea.

No part of the data is held back: half of the arrivals would find a loss of a fifth too seldom.

## Commands

Python with NumPy, one processor. Each folder holds `event.txt` and `occurrence.txt` of one unpacked archive.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -I visitors.py MONICET_FOLDER FUTURISMO_FOLDER count
python3 -I visitors.py MONICET_FOLDER FUTURISMO_FOLDER trials 300 11
python3 -I visitors.py MONICET_FOLDER FUTURISMO_FOLDER score
```
