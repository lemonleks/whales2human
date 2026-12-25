# Do goose-beaked whales fall silent when pilot whales come?

Plan of 24 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

This project asks whether one whale's sound changes what another does next. Between two sperm whales it is hard to say who made a sound. Between two *kinds* of whales it is easy, because their clicks differ. Goose-beaked whales (also called Cuvier's beaked whales) are thought to be the shyest: they stop clicking and leave when killer whale sounds are played. If any deep diver goes quiet when another whale turns up, it should be this one.

**Test.** From 15 to 75 minutes after the last pilot whale click of a visit, do goose-beaked whales click in fewer 5-minute pieces than at like times without pilot whales? And is the loss larger than after common dolphins?

**Why it matters.** A yes shows how the reaction of a listener looks on a sea floor recorder. A no limits what the same method can say about sperm whales ([T-2672](https://github.com/DenisSergeevitch/whales2human/pull/2672), [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752)).

## Closest results

- [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) asked this for sperm whales in the Gulf of Mexico: no loss of a quarter, a loss of about 12% possible. Our method is close to that one. New here: another listener, another sea, a second visitor to compare with, and another chance model.
- [T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757) asked whether goose-beaked whales off Mexico fall silent for boats. Not by a fifth over four hours. A shorter silence stayed open.
- [T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760) used **the same table** and found that, while dolphins click, three in ten sperm whale entries go missing. Within 5 to 10 minutes they are back. That is probably the program. So we score only from 15 minutes after the last visitor click. Its score was read before this plan was final.
- In print: [Tyack and others 2011](https://doi.org/10.1371/journal.pone.0017009) played killer whale calls to one tagged Blainville's beaked whale. It stopped clicking as soon as the calls were above the background noise and swam away for 10 hours. [Aguilar de Soto and others 2020](https://doi.org/10.1038/s41598-019-55911-3) explain the silent rise of beaked whales by fear of killer whales. They name dolphins as a possible disturbance, without a number. [Cohen and others 2023](https://doi.org/10.3354/meps14396) made our table and describe how the kinds part by season, hour and place, not what happens around a visit. Two search engines gave no test of beaked whales around visits of pilot whales.

## Data

Cohen, Frasier, Baumann-Pickering and Hildebrand 2023, [Zenodo 10017459](https://zenodo.org/records/10017459), CC0, a copy of [Dryad D1WS32](https://doi.org/10.6076/D1WS32). Number of clicks of each kind in every 5 minutes, 1 May 2016 to 30 April 2019. Checksums: [inputs.sha256](inputs.sha256). We use the recorder off Cape Hatteras (about 1,200 m deep), where these beaked whales are heard almost daily.

**How the kinds were told apart** ([Cohen and others 2022](https://doi.org/10.1371/journal.pone.0264988)). A program sorts the clicks of each 5 minutes into groups and names each group. One piece can carry several names. The name "short-finned pilot whale" was given to a click type because it fits the places, seasons and three sightings. "Common dolphin" rests on place and season alone. Both names are probable, not proven.

## What was already seen

- Counts of structure, shares of time with each kind by month, how often beaked whales click in the hour before a visit, and how their clicking goes on by itself (no visitor in the sum).
- **One leak, by mistake.** An early version of the trials took comparison times from hours with pilot whales too. It printed that goose-beaked whales are heard about a quarter *less* in times with or near pilot whales than in times without. This was the same before and after, so it does not tell the answer. But I knew it when I fixed the rest. The rule was then changed so that no trial holds real visits. Choices made after the leak: gap of 75 instead of 120 minutes (for more visits), comparison within 2 hours instead of 1, weights, the limits. Each was chosen by numbers of visits or by scatter in shifted tables.
- Nothing else about beaked whales during or after a visit.

## Counts before the score

[results/count.txt](results/count.txt). A scout's counts (772 arrivals on 457 days for pilot whales, 1,307 on 634 for dolphins, by a simpler rule) were repeated and agree.

| | Pilot whales | Common dolphins |
| --- | ---: | ---: |
| Visits at Hatteras, 1,002 days | 2,517 | 3,249 |
| One piece only | 733 | 716 |
| 6 hours or longer | 232 | 483 |
| Pilot whales within 75 minutes | | 1,147 |
| **Visits left** | **1,552** | **903** |
| 2 hours before not recorded | 2 | 0 |
| No beaked whale in the 2 hours before | 525 | 237 |
| Other dolphins in more than half of the time after | 175 | 2 |
| Comparison times on fewer than 5 days | 98 | 294 |
| **Scored** | **752**, 129 weeks | **370**, 103 weeks |

The claim is about visits that find beaked whales clicking: 1,025 of 1,552 pilot whale visits (66%). We score 752 of them.

**Most pilot whale visits also hold dolphins.** Only 190 of the 850 with enough clean time had no common dolphin from 75 minutes before to 75 minutes after.

## Rules

- **Piece.** 5 minutes. A kind is heard if its count is above 0 (the smallest counts are 5 for beaked whales and about 25 for the visitors).
- **Recorder change.** A hole of an hour or more, and 14 December 2018 14:40 (table 1 of the 2022 paper). Five deployments.
- **Visit.** Pieces with clicks of one visitor, with at most 15 pieces (75 minutes) from one to the next. At least 2 such pieces, and less than 72 pieces (6 hours) from first to last. A dolphin visit counts only if no pilot whale is heard from 75 minutes before to 75 minutes after.
- **Before.** For each of the two hours before the first visitor click: no piece with beaked whale clicks, up to half, more than half. At least three quarters recorded. Visits with none in both hours are not scored.
- **After.** Pieces 4 to 15 after the last visitor piece, that is 15 to 75 minutes. Pieces with clicks of pilot whales, common dolphins or Risso's dolphins (both types) are not counted, since these can hide the beaked whales. At least 6 of the 12 must be left. The outcome is the share of them with beaked whale clicks.
- **Comparison.** Times of the same deployment, 2 to 30 days away, up to 2 hours earlier or later in steps of 10 minutes, with the same class in both hours before. The time after starts as late as after the real visit. For pilot whales, no pilot whale from 75 minutes before to 75 minutes after. For dolphins, neither dolphins nor pilot whales. If such times fall on fewer than 5 days, the class of the last hour alone is used, still with a beaked whale in the two hours. If still fewer, the visit is left out. Every comparison time counts the same.
- **Missing share.** 1 − (sum of the shares after visits) / (sum expected). 0 means no change, 1 silence.
- **Mirror.** The same with time turned round: beaked whales in the two hours after, looking back 15 to 75 minutes before the first visitor click.
- **Alike visits.** For pilot whales against dolphins, visits are put into 3 classes of length by 4 classes of loudness (visitor clicks per piece), cut at the thirds and quarters of the pilot whale visits. In a class with *a* pilot whale visits and *b* dolphin visits, the first weigh b/(a+b), the second a/(a+b).
- **Range.** Calendar weeks drawn again 4,000 times, both visitors together. Every range is then stretched by 1.25 around the result, because shifted tables (below) scatter that much more than drawn weeks.

| Answer | Condition, checked in this order |
| --- | --- |
| **Quiet after pilot whales** | missing at least .10 with the 95% range above 0, larger than the mirror (5% point of the difference above 0), at least .05 without any one deployment, a mirror range that is not wholly below 0, **and** larger than after alike dolphin visits (5% point above 0) |
| **Quiet after both** | all but the last hold, and the loss after dolphins is at least .10 with its range above 0 |
| **More clicking** | missing −.10 or lower, range below 0, lower than the mirror, −.05 or lower without any one deployment |
| **No change by a quarter** | the 95% range lies between −.25 and +.25 |
| **Undecided** | otherwise |

Reported without a verdict: number of clicks instead of pieces, three parts of the time after, visits that find no beaked whale, pilot whales without dolphins, each deployment, the place of the result among 1,000 shifted tables, and Gervais' beaked whales at the Gulf Stream recorder.

## Two explanations, and rivals

| | Fear of pilot whales | The visitors' clicks hide the beaked whales | Shared food, water or season |
| --- | --- | --- | --- |
| 15 to 75 minutes after | fewer | as usual | fewer |
| Before the visit (mirror) | as usual | as usual | fewer too, if slow |
| After dolphins | less so | same as after pilot whales | same, if they share it |

Beaked whales end their dives anyway: the comparison times began the same way and run as long, so the usual fall is in what we expect.

**Not told apart:** something that drives beaked whales off within hours and brings pilot whales, but not dolphins, at the same time.

## What could this study detect? Can it be fooled?

[results/trials.txt](results/trials.txt). 300 made-up sets a row, seed 31; the first row 1,000 sets, seed 21. **In each set the three visitor tables are moved together by 14 to 1,081 whole days.** Visits keep their clusters, lengths, hours and company, but have no link with the beaked whales. Then something is planted. Moving single visits, as in T-2752, gave only half of the scatter and would have promised too much. That is why ranges are stretched and the limit for "no" is a quarter.

| Planted | Quiet after pilot whales | after both | More | No | Undecided | Missing, pilot whales | Mirror | Missing, dolphins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Nothing** (1,000 sets) | 0.00 | 0.00 | 0.01 | 0.82 | 0.17 | -0.024 | -0.026 | -0.027 |
| Nothing, second run of 300 | 0.00 | 0.00 | 0.00 | 0.85 | 0.14 | -0.012 | -0.024 | -0.022 |
| Visitors hide all clicks while they click | 0.00 | 0.00 | 0.00 | 0.50 | 0.50 | -0.017 | -0.076 | -0.030 |
| And for 30 min after their last click heard | 0.06 | 0.47 | 0.00 | 0.00 | 0.48 | +0.264 | -0.075 | +0.218 |
| Both visitors come on days with few beaked whales | 0.01 | 0.03 | 0.00 | 0.01 | 0.96 | +0.243 | +0.244 | +0.220 |
| Both come on days with many | 0.00 | 0.00 | 0.03 | 0.00 | 0.97 | -0.340 | -0.337 | -0.458 |
| Pilot whales alone come on days with few | 0.03 | 0.00 | 0.00 | 0.01 | 0.97 | +0.251 | +0.247 | -0.020 |
| Pilot whales alone come on days with many | 0.00 | 0.00 | 0.04 | 0.00 | 0.96 | -0.318 | -0.325 | -0.002 |
| Both come as beaked whales fade over 6 h | 0.01 | 0.99 | 0.00 | 0.00 | 0.00 | +0.317 | -0.412 | +0.326 |
| Pilot whales alone come as they fade | 0.98 | 0.00 | 0.00 | 0.00 | 0.02 | +0.316 | -0.405 | -0.039 |
| Beaked whale clicks taken for pilot whales | 0.00 | 0.00 | 0.03 | 0.06 | 0.91 | -0.195 | -0.196 | -0.012 |
| 30% of pilot visits: hidden before and after alike | 0.00 | 0.00 | 0.00 | 0.49 | 0.51 | +0.063 | +0.195 | -0.023 |
| 10% of pilot visits silence all | 0.07 | 0.00 | 0.00 | 0.68 | 0.25 | +0.083 | -0.017 | -0.027 |
| 15% of pilot visits silence all | 0.16 | 0.00 | 0.00 | 0.38 | 0.46 | +0.126 | -0.025 | -0.023 |
| 20% of pilot visits silence all | 0.39 | 0.00 | 0.00 | 0.14 | 0.47 | +0.175 | -0.019 | -0.029 |
| 25% of pilot visits silence all | 0.63 | 0.00 | 0.00 | 0.04 | 0.33 | +0.228 | -0.007 | -0.018 |
| 35% of pilot visits silence all | 0.95 | 0.00 | 0.00 | 0.00 | 0.05 | +0.324 | -0.021 | -0.028 |
| 50% of pilot visits, clicks back after 30 min | 0.10 | 0.00 | 0.00 | 0.59 | 0.32 | +0.100 | -0.048 | -0.023 |
| 30% of visits of both kinds silence all | 0.04 | 0.69 | 0.00 | 0.00 | 0.27 | +0.291 | -0.004 | +0.272 |
| 25% of pilot visits bring clicking beaked whales | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | -0.455 | +0.010 | -0.019 |

- **Nothing planted:** a false "quiet" in fewer than 1 of 100 sets, a false "more" in 1 of 100. The 95% range misses 0 in 4 of 100.
- **Size looked for: a quarter of the visits silence all.** Found in 54 to 63 of 100 sets, called "no" in 4. A third is found in 95 of 100. **A silence in 15% of visits is found in 16 of 100 and called "no" in 38.** The real tables hold about 750 scored visits and the shifted ones about 600, so the real test is slightly better.
- **Clicks hidden while visitors click** give no false "quiet". If hiding went on for 30 minutes after the last click, the answer would be "after both" or undecided, seldom (6 of 100) "after pilot whales".
- **Good and bad days** shared by visitors and beaked whales are caught by the mirror. The answer is then "undecided".
- **The weak spot:** if visitors come just as beaked whales fade over 6 hours, the first version of the rule said "quiet" in 98 to 99 of 100 sets. But then the mirror shows more clicking than usual before the visit. So one condition was added: no "quiet" if the mirror's range lies wholly below 0. With it, 200 new sets a row (seed 32) give "quiet" in 0 to 1 of 100 for such fading, and still find a silence in a quarter of the visits in 54 of 100. The table above is from before this change.
- A fading that takes an hour or so and comes with pilot whales alone would still pass.
- In some worlds visits were taken away, so those rows have fewer visits (270 to 490).

## What it cannot show

- That a certain beaked whale heard or met the visitors. Nobody listened to the sound for this.
- Whether beaked whales fell silent or swam away.
- A reaction that ends within 15 minutes of the last click. Then clicks may be hidden.
- Anything about killer whales, or about sperm whales reacting to each other.

## Not used

Hold-out: no year or site is set apart. With half of the visits the test would find a silence of a quarter less than half of the time. Hawaii ([Ziegenhorn and others 2022](https://zenodo.org/records/7450093)) gives hours only and one name per piece, with about 113 arrivals.

## Commands

Python with NumPy, one processor.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
T=folder_with_the_csv_files
python3 -I quiet.py $T count
python3 -I quiet.py $T trials 1000 21 nothing
python3 -I quiet.py $T trials 300 31                 # before the last condition was added, see above
python3 -I quiet.py $T score
```
