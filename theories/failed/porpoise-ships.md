# T-2794 · Porpoises as a yardstick for our two ship rules

**The yardstick failed again.** We ran two of our rules on harbour porpoises, whose reaction to ships is published, to learn whether the rules can see such a reaction. After a ship arrives, porpoises are heard in 16.5% fewer minutes over the next four hours in 2017. In 2018 and 2019, kept closed until the plan was public, nothing is missing (−3.7%, that is 3.7% more than expected). So the loss after a single arrival did not hold, and the question about the rules has no answer.

**We had chosen the yardstick badly.** The published fall is large when many ships crowd round a recorder for a whole hour. If it grows evenly with ship time, which is our assumption, a single arrival like ours should cost only a few percent. Our rules call nothing below 8% a loss. We saw this only after the score.

**What this means for the whale pages.** The "no" for sperm whales ([T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706)) and goose-beaked whales ([T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757)) gains no weight and loses none. Both pull requests are still open.

**When are porpoises back?** Not shown. There was too little loss to date its end.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2794](https://github.com/DenisSergeevitch/whales2human/pull/2794) · 25 December 2026 · [plan, public before the score](../../experiments/porpoise-ships/plan.md) (58f5d0ab7, notes c3a6091a4) · scores for [2017](../../experiments/porpoise-ships/results/score_2017.txt), [2018 and 2019](../../experiments/porpoise-ships/results/score_2018_2019.txt), [all years](../../experiments/porpoise-ships/results/score_all_years.txt) · [checks after the score](../../experiments/porpoise-ships/results/after.txt) · [reviewer's count](../../experiments/porpoise-ships/results/check.txt) · [commands](../../experiments/README.md#t-2794-porpoises-and-ships)

## The question

Our two rules compare the clicks after a ship with the same time of day 2 to 30 days away, after a similar start and without a ship. For whales both said "no loss of a fifth". Is that because whales do not react, or because the rules cannot see it? Harbour porpoises are small, shy toothed whales that click almost all the time. [Benhemma-Le Gall and others 2021](https://doi.org/10.3389/fmars.2021.664724) showed with click recorders off Scotland that porpoises are heard less where there is more ship time. They published the recordings ([S2794P](../../SOURCES.md#s2794p-porpoises-and-ships-in-the-moray-firth), CC0). That porpoises react to ships is their finding, not ours.

The tables give, for every recorder and hour, the minutes with porpoise clicks, the number of ships within 5 km and the distance of the nearest. The ships report their own position by radio.

**One rule is an hourly version.** T-2757 works in hours and runs unchanged. T-2706 counts in pieces of 5 minutes, and this table has only hours. So here it scores the whole hour after the ship's hour, not 45 to 105 minutes after the closest approach. It takes any single ship within 5 km, as the table gives neither speed nor type. The original takes ships within 6 km at 5 knots or more and leaves out fishing vessels. What is said here about T-2706 is about this hourly version.

## Planned result

"Missing" is the share of porpoise minutes that did not come. A minus sign means more than expected. Ranges come from drawing whole weeks again.

| Rule | Set | Arrivals scored | Missing | Range (95%) | Mirror, the hours before | Answer of the rule |
| --- | --- | ---: | ---: | --- | ---: | --- |
| T-2757: a ship comes, four hours after | 2017 | 634 | **+16.5%** | +2 to +27% | +1.7% | fewer, perhaps only hidden |
| | 2018 and 2019 | 1,278 | **−3.7%** | −12 to +5% | +1.7% | no |
| T-2706, hourly: one ship passes, the hour after | 2017 | 365 | −6.3% | −20 to +7% | −3.2% | no |
| | 2018 and 2019 | 659 | −3.4% | −14 to +8% | +1.5% | no |

"Perhaps only hidden" means that in the hours when the ship had gone the loss was not sure. The four hours split like this:

| T-2757 rule, hours +1 to +4 | 2017 | 2018 and 2019 |
| --- | --- | --- |
| Ship still there | **+30%** (+15 to +41%) | **−2%** (−12 to +9%) |
| Ship gone | +10.5% (−4 to +24%) | −4.5% (−13 to +4%) |

The [page on goose-beaked whales](https://github.com/DenisSergeevitch/whales2human/pull/2757) has a lead of the same kind: 21% missing while the boat is still heard. Porpoises show it in 2017 and not in the two years kept closed.

**Planned first condition.** The loss beside the ship had to show in both sets. It is +17% (+2 to +26%) in 2017 and +2.6% (−5 to +11%) in 2018 and 2019. It does not. So we do not say "the rules miss a real reaction", although neither rule said yes in either set.

**Near and far ships.** The paper finds a fall of 35 points with ships at 2 km, 24 at 3 km and none at 4 km. Our loss of 2017 does not follow that pattern:

| Nearest ship | 2017 | 2018 and 2019 |
| --- | --- | --- |
| under 1 km in the first hour | +28% (+3 to +49%), 64 arrivals | +5% (−19 to +25%), 102 |
| 1 to 3 km in the first hour | +9% (−12 to +27%), 194 | −1% (−13 to +10%), 456 |
| 3 to 5 km in the first hour | +19% (+8 to +29%), 376 | −7% (−16 to +4%), 720 |
| never nearer than 3 km up to hour +4 | +18% (+1 to +32%), 274 | −3% (−16 to +10%), 463 |

The loss is as large with ships at 3 to 5 km, where the paper finds little or none. That speaks against reading it as the published reaction.

**How even is it?** Seven weeks hold 75% of the minutes expected in 2017, and 20% in 2018 and 2019. Without any one week the loss of 2017 is still 14 to 21%. All three years together give +3.2% (−5 to +11%, 1,966 arrivals), answer "no".

**Hours until return** (all years together, 1,923 visits of up to 12 hours):

| | Ship there | +1 h | +2 h | +3 h | +4 to +6 h | +7 to +12 h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Missing | +7.1% | +0.7% | +8.6% | −1.7% | +3.7% | +8.7% |
| Range | 0 to +14% | −8 to +8% | 0 to +17% | −13 to +8% | −6 to +13% | +1 to +16% |

The planned answer is "not shown", for "half back" and for "back". Others saw porpoises return 8 to 20 minutes after a ship. A table of hours cannot show that.

**When nobody came.** Real arrivals moved to times without ships should show no loss. In 2017 the T-2757 rule prints +2.9% for them on average, and its range lies above 0 in 18% of such sets, where 2.5% would be right. **So the 2017 range of +2 to +27% looks surer than it is.** A small loss can come from the method alone. The whole 16.5% can hardly: made-up sets scatter by about 4 points around their mean. In 2018 and 2019 the rule prints +2.2% on average, with the range above 0 in 5% of sets. The hourly T-2706 prints less than 1% in both.

## Could the rules have seen it?

Share of made-up data sets in which the rule says yes, with a loss planted by us. For T-2757 the second figure is "perhaps only hidden":

| Planted loss | T-2706 hourly, 2017 | T-2757, 2017 | T-2706 hourly, 2018 and 2019 | T-2757, 2018 and 2019 |
| --- | ---: | ---: | ---: | ---: |
| nothing | .02 | .01 / .00 | .01 | .01 / .01 |
| 8% | .18 | .29 / .07 | .31 | .38 / .04 |
| 12% | .34 | .58 / .04 | .61 | .71 / .03 |
| 23% | .91 | 1.00 / .00 | .99 | 1.00 / .00 |
| 35% | 1.00 | 1.00 / .00 | 1.00 | 1.00 / .00 |
| half of the minutes hidden, only while the ship is there | .04 | .10 / .90 | .06 | .07 / .72 |

200 sets a line ([2017](../../experiments/porpoise-ships/results/trials_2017.txt), [2018 and 2019](../../experiments/porpoise-ships/results/trials_2018_2019.txt)). So a lasting loss of a quarter would have been seen, and one of a tenth often missed. For 2018 and 2019 the made-up sets hold only half as many arrivals as the real one (T-2757), so the real power there is higher.

**A strong reaction only while the ship is there would not escape T-2757.** Its four hours include hours with the ship still present, about 28% of the expected minutes. A halving in just those hours is flagged in all sets for 2017 and in 79% for 2018 and 2019, mostly as "perhaps only hidden". A small or short one would escape, and we did not test this with as few arrivals as the whale study had. T-2706 looks only at the time after the ship, so it cannot see such a reaction.

**With as few arrivals as T-2757 had, even the loss of 2017 would mostly be missed.** We drew about 106 of the 634 arrivals of 2017, 100 times. The mean loss stays at 16%, yet the rule says "yes" in 12% of draws and "perhaps only hidden" in 10%. In 72% it is undecided ([all rows](../../experiments/porpoise-ships/results/thin_2017.txt)). With all arrivals, but half of them replaced by arrivals of nobody, it says one or the other in 29%, with three quarters replaced in 12%, with all replaced in 3%. T-2706 says yes in none of these draws and in 3% when nobody came.

## Why was nothing there? Checks chosen after the score

**1. The published pattern is in the data, in each year.** We compared all hours with ships against hours without, at the same recorder, in the same week and part of the day, far from pile driving. Hours with porpoises missing, ships on average within 3 km:

| Ship minutes in the hour, all ships added | 2017 | 2018 | 2019 |
| --- | ---: | ---: | ---: |
| up to 30 | +14% | −1% | +11% |
| 30 to 75 (about one ship all the time) | +30% | +14% | +6% |
| 75 to 150 | +54% | +25% | +12% |
| 150 to 300 (three to five ships) | +68% | +49% | +13% |

The more ship time, the fewer porpoises. This is a plain comparison, not a repeat of the authors' model. They also left out hours with a ship under 1 km, because its noise can hide clicks. Without those hours the 2017 column reads 9, 26, 49 and 52%.

**2. Our arrivals carry little ship time.** The scored arrivals bring 10 to 20 ship minutes an hour on average, as many ships soon leave. The authors' fall from 37 to 2% of hours belongs to 9.8 ship minutes per square kilometre. That is 770 in an hour, or about 13 ships at once. **Our plan quoted the 35 points as if one ship caused them. That was a misreading.** How much should our arrivals cost?

| Way to estimate the loss over the four hours | Counted in | 2017 | 2018 and 2019 |
| --- | --- | ---: | ---: |
| The authors' two end points, every ship at 2 km, an even fall of the odds between them (our assumption) | hours with porpoises | 3% | 4% |
| Losses of all hours of these years, put on the ship hours of our arrivals | hours with porpoises | 3.5% | 1.9% |
| The same | **porpoise minutes, as our rules count** | **7%** | **2.4%** |

Hours and minutes are not the same measure: the arrivals of 2017 miss 8% of the hours with porpoises and 16.5% of the minutes. All of these lie below the 8% that our rules ask for. Our first version set the 3 to 4% of hours beside the 8% of minutes as if they were alike.

**3. One small group of hours fits this explanation.** In the scored arrivals of 2018 and 2019, hours with 75 to 150 ship minutes within 3 km on average miss 38% (+22 to +56%). These are 59 hours, picked out of many lines. All 191 hours with that much ship time, near and far, miss only 5% (−11 to +19%). So this is a hint and no more.

**4. The ship times are right to about an hour, at one place.** A sound recorder beside one of the porpoise recorders is loudest within an hour of the time at which the table has a ship within 1 km. In 2018 and 2019 it is the same hour, in 2017 the hour after. The clocks of the porpoise recorders were not tested.

**5. Pile driving does not explain 2017.** Before the first pile of that year the loss is the same (+16%, 0 to +29%). With no pile driving for 28 hours either way it is +15%.

**2017 stays unexplained.** It differs from the later years by more than chance would easily give (20 points, range 4 to 34). At the 11 recorders scored in both sets it is +13% against −1%. Two things may matter, and neither is tested here:

- **Getting used to ships.** For the same ship time the loss in all hours also shrinks from year to year (30, 14 and 6% in the second row of the first table).
- **Another way of listing ships.** The authors had ship positions every 5 minutes in 2017 and every minute later, so ship minutes may not mean quite the same.

**Second counts.** The author's second program, written from the plan's text without the two rule programs, gives the same 634 and 1,278 arrivals and the same +16.5% and −3.7%. A reviewing agent wrote [a third](../../experiments/porpoise-ships/check.py) for both rules and the hours of return. All planned numbers agree, but for one visit of 612 in the 2017 curve (+17.1 for +17.0%), which nobody has traced.

## What the test covers, and what it leaves open

- **A small share of ships.** Of 32,763 times a ship came, 1,912 are scored. The rest came too soon after another ship, near pile driving, when no porpoise had been heard, outside the record, or had too few comparison days.
- **A loss of up to about 5% after an arrival** fits the 2018 and 2019 range, and so fits what little is expected. "No loss of a fifth" is not "no reaction".
- **Whales are different.** A porpoise is heard within a few hundred metres, a sperm whale over many kilometres. Nothing here says how sperm whales take ships.
- **Silent or gone** look the same, and so might a deafened recorder.
- **Ships without a radio reporter** are missing from the table.

**Traps in these tables,** for whoever uses them next. 2,722 ship rows of 2017 have no time stamp but still give day and hour. Ship reports are missing altogether for 1,074 hours in 2018 and 2019. Recorder 108 has no ship table from July 2017 on. Read as "no ship", each would spoil the comparison.

## Where we left the plan

- The files of 2018 and 2019 had holes that the plan did not foresee. The reader of the tables was changed before the score and noted in the plan. No rule was changed.
- The trials for all years that belong to the hours of return ran with 60 sets instead of 200, to spare the shared computer. A loss planted to last 2 hours was dated right in 68% of sets, and 50% were needed. **The order was not kept:** the plan wanted these trials before that score, but the score file (02:24) is older than the end of the trials (02:26). The answer was "not shown" either way.
- The thinning of real arrivals was run for 2017 only, with 100 draws instead of 200. In 2018 and 2019 there is no loss to thin.

## Changed after review

25 December 2026. The planned numbers and the verdict are as before.

**@DenisSergeevitch** [reviewed the plan](https://github.com/DenisSergeevitch/whales2human/pull/2794#pullrequestreview-6502930770) and asked for a stricter meaning of "the rule misses it" before the score. Our scores had been run 44 minutes before he wrote, though they were not yet public. So we could not add his point as a note made before the score. **He is right.** Our plan asked only for a loss while the ship is there, but both rules score the hours after. Porpoises back within minutes would have made a correct "no" count as a miss. It does not change the answer, because the first condition failed anyway. For any later test we take his meaning, chosen here after the score:

- A rule **misses** a reaction only if a loss that this rule finds in at least 80% of made-up sets is shown in the very hours it scores.
- "Undecided" and "perhaps only hidden" are given by themselves and are not a miss.

By that meaning nothing was missed here. In 2018 and 2019 no such loss is shown. In 2017 T-2757 did answer to its 16.5%, with "perhaps only hidden", and in the first hour after a ship, which T-2706 scores, our own curve finds only 3% missing (−12 to +16%).

He also asked for new trials of 2017, because the old ones held 3,672 hours of recorder 108 without a ship table. Those are now run, and so are trials for 2018 and 2019, with 200 sets each ([first run with 60](../../experiments/porpoise-ships/results/trials_2018_2019_first.txt)). The new numbers for 2017 stand above and differ little: the range lies above 0 in 18% of sets where nobody came (15% before), and a loss of 12% gets a yes in 58% (62% before). The [first run for 2017](../../experiments/porpoise-ships/results/trials_2017_first.txt) is kept.

**A second agent of the same model** recounted everything and found these faults, now mended:

- We said that a reaction present only while ships are close would mostly escape both rules. For T-2757 that was wrong.
- The hours with the ship still there, the split by distance and the few weeks behind 2017 were not shown.
- Hours with porpoises were compared with minutes (check 2).
- The page did not say that T-2706 runs in an hourly version.
- The headings of checks 3 and 4 claimed too much, and the order of trials and score was not told.

One agent did the study and another of the same model reviewed it. No person has checked the numbers.

## What would settle it

A yardstick needs a **known loss after a single event**, of 25% or more over the hours scored. Pile driving and echosounders have such published losses for porpoises. Beside a fish-finding echosounder [65 to 79% of the detections](https://doi.org/10.1016/j.envpol.2025.127569) were gone while it ran and back within about 30 minutes, which asks for a table finer than hours. For whales, the more useful step is to score the hours *with* ships, by ship time and distance, and not only the hours after.
