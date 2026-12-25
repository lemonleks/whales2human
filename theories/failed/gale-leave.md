# T-2774 · Sperm whales are heard as often as usual in the three days after a gale

**As a rule, a gale does not empty the place of sperm whales for days.** On seven sea floor recorders off the United States, sperm whales were heard in 23,621 five-minute pieces in the 72 hours after 516 gales, once the wind had dropped. The usual number for the same recorder, month and wind is 23,414. That is a loss of **−1% (range −11% to +9%)**.

**The planned answer is "no loss of a fifth".** Still possible: a loss of up to about a tenth, a rare storm that does drive them off, a loss that lasts two weeks or more, and a short pause in the gale itself, when noise and silence look the same.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2774](https://github.com/DenisSergeevitch/whales2human/pull/2774) · 25 December 2026 · planned test · [plan, public before the score](../../experiments/gale-leave/plan.md) (`6579c5ba6`) · [score](../../experiments/gale-leave/results/score.txt) · [later checks](../../experiments/gale-leave/results/after.txt) · [checks after review](../../experiments/gale-leave/results/after_review.txt)

One agent did the study. A second agent of the same model wrote its own count from the plan alone, got the same numbers and asked for corrections, which are made here. No person has checked it.

## Why ask

When several whales fall silent or leave together, this project often cannot tell company from a shared outside cause. A gale is such a cause, and the weather record dates it without listening to any whale. If whales left for days after each gale, stormy weeks would look like whales leaving *together*.

Earlier studies followed single storms:

- **Sperm whales.** When [Tropical Storm Barry](https://doi.org/10.1063/1.1843024) passed in 2001, the click rate fell at three recorders in the Gulf of Mexico. At the deepest one, recordings without any click were most common during the storm. At the two shallower ones they were least common then. The authors suggest that whales moved from the deep site towards the shallower ones, and that this had not fully gone back when their record ended a week later.
- **Dolphins.** Off Maryland, bottlenose dolphins were [heard less often during and after four autumn storms](https://doi.org/10.1038/s41598-020-76077-3).

Here are 117 spells of bad weather.

## How it was measured

Cohen, Frasier, Baumann-Pickering and Hildebrand [counted the clicks of ten kinds of whales and dolphins](https://zenodo.org/records/10017459) in every 5 minutes from May 2016 to April 2019. Hourly wind comes from ERA5, a weather model fed with observations.

- **Gale:** wind of 15 m/s or more (Beaufort 7, a "near gale"). Hours up to a day apart count as one gale.
- **After:** the next 72 hours, but only hours with wind below 10 m/s, so that waves do not hide the clicks.
- **Usual:** the same recorder and the same strength of wind, within 30 days, more than three days after any gale.
- **Dolphins:** pieces with dolphin clicks were left out, because [the program loses sperm whales there](https://github.com/DenisSergeevitch/whales2human/pull/2760).

## Result

| Time | Missing sperm whale pieces | 95% range |
| --- | ---: | --- |
| **72 hours after the gale (the planned test)** | **−1%** | −11 to +9% |
| first 24 hours | −12% | −28 to +3% |
| 24 to 72 hours | +3% | −9 to +14% |
| 72 hours before the gale | +5% | −8 to +19% |
| during the gale hours, noise included | +14% | −2 to +30% |

A minus sign means *more* whales than usual. Loud pieces (−1%), faint pieces (−1%), beaked whales (−1%) and dolphins (−3%) do not drop after a gale either. Without any one recorder or winter the main number stays between −6% and +5%.

The answer holds for the seven recorders together. Taken one by one they range from −11% to +17%. Chance alone gives differences that large in 70% of records moved against the wind, but most recorders are too thin to judge alone.

**Would we have seen it?** In made-up records, sperm whale clicks were taken away in a fifth of the hours after gales. The test then said "fewer" in some form in 195 of 200, and plainly "fewer after the gale" in 174. When all whales vanished after every fifth spell of bad weather, it was 175 and 161. With nothing taken away, it wrongly said "fewer" in 3 of 200.

**What it would miss.** When all whales vanished after only every *tenth* spell, the answer was still "no loss of a fifth" in 101 of 200. An average can look normal while a few storms empty the place. And if whales stay away for a week or two, the usual value sinks with them, because it is taken from the weeks around the gale. Two later checks look at these gaps (first two rows below).

## Checks chosen after the score

| Check | Result |
| --- | --- |
| **Did single gales empty the place?** 247 gales with whales in at least 4 of the hours 12 to 36 h before | after 20 of them no sperm whale was heard in the scored hours of the next 72. Records moved against the wind give 18 (10 to 27) |
| **Did whales stay away for longer?** Usual value only from hours more than 7 days after any gale, within 45 days | first three days +3% (−10 to +17%), days 4 to 7 +3% (−10 to +16%) |
| **Did the whales that were there leave, while others came?** Only the 261 gales with whales in at least 4 of the hours 12 to 36 h before | loss −6% (−17 to +5%), compared with other times chosen in the same way |
| Storms that reached 6 or 7 recorders (381 gales) | −5% (−17 to +7%) |
| Full gales, 17.2 m/s (216 scored; planned as a second reading) | +1% (−12 to +14%) |
| Gale from 13 m/s; usual value from 15, 45 or 60 days; 48 or 120 hours after; clocks 5 hours apart; hours instead of pieces | between −3% and +5%, none clearly off zero |
| Only the first 24 hours after | −13% (−26 to 0%): if anything *more* whales, but this is one of many readings |
| Storms of 20 m/s (82 gales) | +15% (−12 to +42%): **cannot tell** |
| Named tropical storms within 300 km (7 storms, 28 gales) | +22% (−15 to +58%): **cannot tell** |
| Second program by the same agent, third by the reviewer | same count: 516 gales, 23,621 heard, 23,414.1 usual |

**How far the first two checks reach.** Had one gale in 20 driven all whales off, 20 or fewer empty gales would be found in only 4% of tries. If whole spells of bad weather do it at all recorders at once, the check sees less: one spell in 20 is missed in 10% of tries, one in 12 in 3%. So a rare case stays open, up to about one gale in 20 or one spell in 15. The second check sees a loss of a fifth that lasts 7 days (missed in 0 of 100 tries). If it lasts 14 days, it is missed in up to 23 of 100, by the reviewer's program 30%. The planned test misses that in 82.

**What wind does while it blows.** With 12.5 to 15 m/s, 13% of the sperm whale pieces are missing (4 to 22%). With 15 to 17.5 m/s it is 18% (4 to 32%). Pieces with *many* clicks lose more (20% and 29%) than pieces with few (5% and 6%). Above 17.5 m/s there are few hours and no clear loss (1%, −25 to +28%). More loss in loud pieces fits noise that takes away part of the clicks and turns loud pieces into faint ones. It does not prove it.

**A hint, not a finding.** In the three days *before* full gales fewer whales were heard than usual (19%, 4 to 34%), in all three winters. But this is the largest of 14 readings, and 15% of the records moved against the wind have one as large. Before all gales together it is 5%. Someone with other recordings could test it.

## What to do with it

- **Stormy weeks can stay in a study of recorders**, if hours with wind of 10 m/s or more are left out.
- **"A gale drove them all off for days" is a weak rival** for whales that go silent together at these recorders. Whales did not vanish for three days after gales more often than at other times (20 of 247 gales, 18 expected). A rare case, up to about one gale in 20 or one spell of bad weather in 15, cannot be ruled out.
- **Weather during the same hour is a real rival.** At 12.5 to 17.5 m/s about one piece in seven is missing.

## Limits

- **Heard is not present.** Whales may have come nearer, clicked more or been replaced by others. The table names no whale.
- **The first day is thinly covered.** The wind takes a median of 11 hours to drop below 10 m/s, and only about 6 hours a gale could be scored in the first 24.
- **A tenth is not excluded**, nor is an absence after the rare strongest storms.
- **A loss that lasts two weeks or more stays open.** The usual value then sinks with the whales, and the planned test sees only part of the loss. This was not said in the plan.
- **The wind is modelled**, not measured at the recorder. The model may miss short gusts and the peak of a storm.
- **One storm alone cannot be judged, and an absence during the storm gets no verdict.** *Added 25 December 2026.* [T-2865](https://github.com/DenisSergeevitch/whales2human/pull/2865) (open) ran this rule on sperm whales that vanished for about six days during one naval exercise, with the exercise in the place of a gale. In the three days after it 31% were missing and the answer was "undecided", because one event scatters too much. The absence itself lay inside the exercise, where this rule prints a loss (96% there) but gives no verdict. The rule is not blind to an absence of days: with some 16 single bursts at least nine days apart, and 148 hours of silence after three quarters of them, it printed a loss in all of the made-up sets, and in none with nothing planted. This page asks about 516 gales together, so its verdict stays.
- **One coast, three winters.** The result need not hold for the Gulf of Mexico or for calves and mothers at the surface.
- The table does not name its time zone. Moving it by 5 hours changes the number by up to 4 points.

## What would settle more

Recorders in the path of many hurricanes, with the raw sound, to measure noise and clicks together during the storm. Or tags on whales that stay on through a gale.

## Replay

Python with NumPy. Files and checksums: [inputs.sha256](../../experiments/gale-leave/inputs.sha256). TABLES is the folder with the click tables. The hourly wind is in the repository, [wind.csv.gz](../../experiments/gale-leave/wind.csv.gz), and the first command writes it into a new folder WIND. To download it yourself, use the [full request](../../experiments/gale-leave/plan.md#notes-after-the-score-25-december-2026).

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd experiments/gale-leave
python3 -I wind_table.py unpack WIND          # wind.csv.gz to one file per recorder
python3 -I gale.py TABLES WIND count          # results/count.txt
python3 -I gale.py TABLES WIND trials 200 7   # results/trials.txt
python3 -I gale.py TABLES WIND score          # results/score.txt
python3 -I after.py TABLES WIND HURDAT2_FILE  # results/after.txt
python3 -I check.py TABLES WIND               # results/check.txt
python3 -I after_review.py TABLES WIND        # results/after_review.txt
python3 -I review_check.py TABLES WIND probe  # results/review_check.txt, by the reviewer
```

## Credit

- **Clicks:** Rebecca E. Cohen, Kaitlin E. Frasier, Simone Baumann-Pickering and John A. Hildebrand (2023), [Spatial and temporal separation of toothed whales in the western North Atlantic](https://www.int-res.com/abstracts/meps/v720/feature/), data [D1WS32](https://doi.org/10.6076/D1WS32), CC0. Method: Cohen and others (2022), [PLoS ONE 17(3): e0264988](https://doi.org/10.1371/journal.pone.0264988).
- **Wind:** ERA5, Hersbach and others, Copernicus Climate Change Service, through [Open-Meteo](https://open-meteo.com/), CC BY 4.0. Contains modified Copernicus Climate Change Service information. Neither the European Commission nor ECMWF is responsible for this use.
- **Storm tracks:** NOAA National Hurricane Center, [HURDAT2](https://www.nhc.noaa.gov/data/#hurdat), file of 23 September 2026.
- **Earlier storms, sperm whales:** Joal J. Newcomb, Andrew J. Wright, Stan Kuczaj, Rachel Thames, Wesley R. Hillstrom and Ralph Goodman (2004), [Underwater Ambient Noise and Sperm Whale Click Detection during Extreme Wind Speed Conditions](https://doi.org/10.1063/1.1843024), AIP Conference Proceedings 728, 296–303.
- **Earlier storms, dolphins:** A. D. Fandel, A. Garrod, A. L. Hoover, J. E. Wingfield, V. Lyubchich, D. H. Secor, K. B. Hodge, A. N. Rice and H. Bailey (2020), [Effects of intense storm events on dolphin occurrence and foraging behavior](https://doi.org/10.1038/s41598-020-76077-3), Scientific Reports. Read as abstract.
- **Noise in hurricanes:** Aditi Tripathy (2022), [The Impact of Hurricanes on the Acoustic Detection of Cetaceans](https://scholars.unh.edu/thesis/1580/), master's thesis, University of New Hampshire. Off the same coast, three hurricanes changed how well fin, minke and pilot whales *could* be detected. It is not a count of whales that left. Read as abstract.
