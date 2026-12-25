# T-2770 · Did whalers meet more sperm whales at some phases of the moon?

**No broad swing worth counting.** Averaged over all their grounds, American whalers met sperm whales about as often all through the lunar month. The best and the worst phase differed by 7%, as false months of 24 to 39 days often give (p .32). **A smooth rise and fall of more than about 17% is excluded at 95%.** An older claim, more sperm whales at new and full moon, is not supported either.

| What stays open | |
| --- | --- |
| A short peak | One day with 30% more whales would be missed in 5 of 6 trials, two days with 20% more in 2 of 3 |
| A single sea | Swings of about 20 to 36% are still allowed, depending on the sea |
| The night | Lookouts saw whales by day. Hunting, depth and calling could still follow the moon |

**What it means here.** On average over these grounds the moon is at most a weak reason for two sperm whales to look alike from day to day, as far as being met at the surface goes. At the 17% limit, two whales that both followed the moon would be met on the same day 1.004 times as often as by chance. At 36%, the limit of the least certain sea, it would be 1.016 times. A study in one sea should still check the moon for itself.

2026-12-24, wording narrowed 2026-12-25 after two reviews ([changes](#changed-after-review)) · planned test, scored once · @NikitaZhidkov with Claude Code · [#2770](https://github.com/DenisSergeevitch/whales2human/pull/2770) · [Plan](../../experiments/whalers-moon/plan.md) and programs public before the score ([75d818d](https://github.com/NikitaZhidkov/whales2human/commit/75d818d03b24f907025a6a03720faf64316f28dd)) · [Output](../../experiments/whalers-moon/results/score.txt) · [Recount by a second agent](../../experiments/whalers-moon/review/) · [Replay](../../experiments/whalers-moon/README.md)

## The question

Whales near each other do things together, and we often cannot tell company from a shared cause. The moon is a shared cause with exact dates. Many squid rise and sink with moonlight, and sperm whales eat squid.

Whaling ships kept a log for every day at sea, with or without whales. That gives what most sighting lists lack: the days on which nothing was seen.

Others looked before, in other ways. [Holm and Jonsgård 1959](https://icrwhale.org/pdf/SC037167-172.pdf) reported the largest Norwegian catches in the Antarctic near ocean banks at new and full moon (we know the paper only from this later report). [Whitehead 1996](https://doi.org/10.2307/5778) found no link with signs of feeding off Galápagos. Recorders on the sea floor disagree from place to place ([Pacific](https://doi.org/10.3354/esr00960), [Ireland](https://doi.org/10.3354/meps13594), [South Africa and Antarctica](https://doi.org/10.3389/fevo.2026.1918874)). Here, [calls did not follow the moon](moon.md) on 383 dates. We found no earlier test on the American logbooks.

## The test

[American Offshore Whaling Logbook Data](https://whalinghistory.org/av/logs/aowl/), CC BY 4.0, by the New Bedford Whaling Museum, the Nantucket Historical Association and Mystic Seaport Museum ([S2770L](../../SOURCES.md#s2770l-american-whaling-logbooks-day-by-day)).

| Set | Voyages | Ship-days | Days with sperm whales |
| --- | ---: | ---: | ---: |
| Daily logs, copied by Maury (1850s) and the Census of Marine Life (2000s) | 754 | 442,683 | 14,210 |
| Catch charts, copied by Townsend (1930s), other voyages, held out | 627 | 393,972 | 8,006 |

Each ship was compared only with itself inside one lunar month, so that good grounds, seasons and crews drop out. Chance came from 600 false months run through the same program. They keep runs of good days, gaps, and ships that share a date.

A "yes" needed three things: a curve in the daily logs, the same curve in the catch charts, and more of it in sperm whales than in baleen whales. Baleen whales share the crew but not the squid. If sailors only kept a better watch by moonlight, both would follow the moon.

## Result

| Planned step | Result | |
| --- | --- | --- |
| Any curve in the daily logs? | p .32 (needed: under .05) | no |
| Same curve in the catch charts? | p .070 (needed: under .05) | no |
| More than in baleen whales? | p .078 (needed: under .02) | no |
| Largest swing still allowed, 95% | 16.8% (needed for a "no": under 20%) | **no swing worth counting** |

| | Days used | Swing, best to worst phase | Allowed up to |
| --- | ---: | ---: | ---: |
| Sperm whales, daily logs | 13,783 | 6.6% | 16.8% |
| Baleen whales, daily logs | 37,207 | 2.8% | 10.0% |
| Sperm whales, catch charts | 7,479 | 6.5% | 21.2% |

The limits move a little with the draw of false months: 16.8 to 17.5% for the first row in all the versions we ran. They hold for a smooth curve with one or two waves in a lunar month. Cut into ten slices of about three days, the daily logs still allow a difference of 25% between two slices.

**The catch charts have an edge.** Their first and last day at sea are catch days by construction. That alone puts a small false curve into them (+0.011 in the first coefficient, where 0 is expected). Without those two days per voyage the second step gives p .055 in our program and .042 in the reviewer's, instead of .070. So this step is borderline. It does not change the verdict, because the first step had already failed.

Days are used if the ship logged at least half of that lunar month. 427 days with sperm whales in the daily logs and 527 in the charts fall out by this rule.

**The claim of 1959 (planned).** The rate in the weeks around new and full moon was 0.2% lower than in the weeks between, not higher. More than 2% higher is excluded at 95%. This is the average over the American grounds. Catches near Antarctic banks could still differ.

The report that cites the paper names a second half of the claim: fewest catches under the waning moon. We did not plan a score for that. The joined curve has the waning half 0.6% below the waxing half, and up to 3% is not excluded (one-sided 95%, added in review). The same report lists three huge gatherings of sperm whales, seen two, three and five days after full moon. Three cases are too few to test.

**By eighths of the lunar month**, from a second program with its own reading of the file. 1 is the ship's own mean.

| Slice begins at | Sperm whales, daily logs | Sperm whales, catch charts | Baleen whales, daily logs |
| --- | ---: | ---: | ---: |
| New moon | 0.99 | 1.01 | 0.99 |
| | 1.01 | 1.00 | 0.99 |
| First quarter | 0.99 | 1.04 | 1.00 |
| | 1.03 | 0.99 | 0.98 |
| Full moon | 0.98 | 0.98 | 1.00 |
| | 0.98 | 0.96 | 1.00 |
| Last quarter | 1.03 | 1.04 | 1.02 |
| | 0.99 | 0.98 | 1.01 |
| Standard error of each | 0.02 | 0.03 | 0.01 |

It sees no curve in any set either (sum of squares 5.3, 7.3 and 6.4, about 7 expected by chance).

## Could the test have seen one?

Before the score, curves were planted in the real tables with a false month as the moon.

| Planted swing | Curve found in the daily logs | Wrong "no" |
| --- | ---: | ---: |
| none | 5% (false alarm) | |
| 10% | 55 to 75% | 13 to 25% |
| 15% | 90 to 99% | 0 to 4% |
| 20% | 100% | 0% |

A full "yes" came out in 0.5% of runs with nothing planted. A planted moonlit watch, 20 to 30% more of every whale at full moon, passed as a sperm whale effect in 3 to 6%.

So a swing of 10% would often be missed. "No" here means less than about 17%, not zero.

**Short peaks** (added in review). Extra sperm whale days were planted around full moon only, 200 trials a row:

| Planted peak | Found | Wrong "no" |
| --- | ---: | ---: |
| 1 day, 20% more | 7.5% | 65.5% |
| 1 day, 30% more | 16.5% | 36% |
| 1 day, 50% more | 44% | 9.5% |
| 2 days, 20% more | 35.5% | 31% |
| 2 days, 30% more | 70% | 2.5% |
| 3 days, 20% more | 76.5% | 6.5% |
| 3 days, 30% more | 99% | 0.5% |

The rows for three days come from the reviewer's own program, the others from ours.

**Made-up voyages** were harder on the rule, with about half as many ship-days as the real logs. With nothing planted, 15 of 20 sets ended "undecided" and 4 "no". A planted moonlit watch passed as a whale effect in 2 of 20.

## What we tried against it

**Planned before the score**

| Check | Days | Swing | Allowed up to | p |
| --- | ---: | ---: | ---: | ---: |
| Maury's rows alone | 10,378 | 8% | 20% | .28 |
| Census rows alone | 3,405 | 11% | 31% | .49 |
| Struck sperm whales only | 5,733 | 13% | 28% | .09 |
| First day of a run only | 10,362 | 9% | 19% | .11 |
| Pilot whales, grampus and killer whales | 3,627 | 14% | 33% | .27 |

The checks were planned. Their limits and p values were worked out after the score, those of Maury and the Census in review.

- **Both halves of the sightings.** Swing 4% in the earlier half, 12% in the later one.
- **Dates moved by a day either way.** The curve hardly changes, swing 7% both times.
- **Other units.** With the voyage or the lunar month as the unit, the errors are the same size (0.013 to 0.014).

**Chosen after the score**

- **Seas apart.** Only the Pacific and Indian Ocean together would pass our own rule for a "no", and barely (19.2 to 19.6%, [output](../../experiments/whalers-moon/review/seas.txt)). The other parts hold too little data:

| Sea | Swing | Allowed up to | p |
| --- | ---: | ---: | ---: |
| Pacific and Indian Ocean | 8% | 20% | .27 |
| Atlantic | 8% | 33% | .90 |
| Tropics | 12% | 29% | .13 |
| North of the tropics | 8% | 32% | .85 |
| South of the tropics | 11% | 36% | .74 |

Curves of opposite sign in different seas could cancel in the total.

- **Both sets joined.** Swing 6%, p .19, allowed up to 15%.
- **Are the dates right?** Two teams copied nine of the same voyages. Of 176 days on which the Census has sperm whales, Maury's rows have them on the same date in 122, on the day before in 39 and on the day after in 45 (runs of days count more than once). In three of the nine voyages Maury's rows name no sperm whale on any of these days. The dates agree, the species less so.
- **A hint, not a finding.** In both sets the rate is a little higher about four days before new and full moon. It is the largest of four terms, 2.3 to 2.4 times its noise. We saw it only after the score. A term as large turns up in 4 to 11% of false months, depending on how many we draw (11% with the 400 of our [first check](../../experiments/whalers-moon/results/after.txt), 6% with the 600 of the score). Without the edge days of the catch charts it is 3%. New logs would have to show it.
- **Do not lean on struck whales for the hint.** It is larger there, but one of Maury's indexers [did not separate struck whales from sighted ones](https://whalinghistory.org/av/logs/maury/about/), and two thirds of the struck days are Maury's.

## What it does not show

- A ship meets whales if they are near and at the surface. If both changed in opposite ways, the rate would stay flat.
- "Whale" without a species is mostly right whale in Maury's books, [says the archive](https://whalinghistory.org/av/logs/maury/about/). Some may be sperm whales.
- The catch charts leave out empty days. We counted every day between a voyage's first and last catch as a day at sea.
- Nothing here concerns a caller or a listener.

## Next

For hunting, depth by phase of the moon on tags that ran for weeks would be the test. The hint before new and full moon needs another dated catch series, with that one term fixed in advance.

## Choices and changes

- Step 3 stood at .05 in the first draft of the plan. It was tightened to .02 after trials with a planted moonlit watch and before any score. The limit for a "no" went from 25% to 20%, also before the score, once the noise was known.
- The plan quotes synthetic voyages run before that change. The [rerun](../../experiments/whalers-moon/results/synthetic.txt) with the final rule is beside it.
- The published plan said that a baleen curve like that of sperm whales would mean "cannot tell". That case did not arise.
- The plan says that Wright 2005 found the fewest strandings at full moon. That is true only for the British Isles. In Eastern Canada [the same paper](https://doi.org/10.1111/j.1748-7692.2005.tb01214.x) found the most at full moon. The plan is left as published.

## Changed after review

@DenisSergeevitch asked for the first three on [#2770](https://github.com/DenisSergeevitch/whales2human/pull/2770#pullrequestreview-6501994347). A second agent of the same model recounted the study from the plan with its own program before it read ours. It got the same counts for the daily logs, the same swing and the same verdict (p .45 against our .32, limit 17.5% against 16.8%), and asked for the rest. No person has checked this. The planned score and its output are unchanged.

- **The headline was too wide.** It said that a difference of 17% "between any two phases" is excluded and that the moon "can be struck from the list of causes". It now speaks of a smooth curve averaged over all grounds, with short peaks and single seas beside it.
- **Planned checks are marked as planned,** and the planned split of Maury and the Census, missing before, is in the table.
- **The records** in the log, the sources and the index are there.
- **The edge of the catch charts** was not mentioned before.
- **The chance of the hint** stood at 11%, one value of a range.
- **Smaller points:** the waning half of the 1959 claim, the made-up voyages, the caution about struck whales, Wright 2005.
