# Do sperm whales leave in a gale?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

When several whales fall silent or leave together, this project often cannot tell company from a shared outside cause. A gale is such a cause, and the weather record dates it without listening to any whale.

**Test.** In the three days after a gale, once the wind has dropped, are sperm whales heard in fewer 5-minute pieces than usual at the same recorder, in the same month and at the same wind?

A yes means that weather belongs on the list of rivals for "they all left together", with a size. A no means that studies on recorders can keep stormy weeks once the wind is down.

**Closest results.**
- In print, one team followed single storms. [Newcomb and others 2004](https://doi.org/10.1063/1.1843024) heard fewer sperm whale clicks on three Gulf of Mexico recorders as Tropical Storm Barry passed in 2001, and not all of them came back within a week. They suggest that whales left. Our yes would agree, our no would not.
- [Fandel and others 2020](https://doi.org/10.1038/s41598-020-76077-3): bottlenose dolphins off Maryland were heard less during and after four autumn storms.
- Here, [T-1609](../../theories/failed/wind.md) compared the *form* of calls with daily wind and found no link. [#2732](https://github.com/DenisSergeevitch/whales2human/pull/2732) looked at weekends, magnetic storms and lightning in the Gulf. Nobody here has asked about the days after a gale, and two search engines showed no study with many storms.
- [#2760](https://github.com/DenisSergeevitch/whales2human/pull/2760) uses the same sound table. It shows that sperm whale entries go missing while dolphins click. Its advice is followed below.

## Data

- **Clicks.** Cohen, Frasier, Baumann-Pickering and Hildebrand 2023, [Zenodo 10017459](https://zenodo.org/records/10017459), CC0. Counts of named clicks in every 5 minutes, 1 May 2016 to 30 April 2019. We use the seven northern recorders (HZ, OC, NC, BC, WC, NFC, HAT), 450 to 1,210 m deep along nearly 1,000 km of the shelf edge from Georges Bank to Cape Hatteras. The four southern ones hold few sperm whales (0.5 to 3% of pieces).
- **Wind.** ERA5 hourly wind 10 m above the sea at the seven positions (Copernicus Climate Change Service), through [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), CC BY 4.0. It comes from a weather model fed with observations, not from an instrument on the spot. Request: `archive-api.open-meteo.com/v1/archive`, `models=era5`, `hourly=wind_speed_10m`, `wind_speed_unit=ms`, `timezone=UTC`, positions as in the README of the click table.
- Checksums: [inputs.sha256](inputs.sha256). The click table does not name its time zone. We take UTC. A few hours' error matters little against three days and will be tried.

## Rivals and what separates them

| | Whales leave or fall silent | Wind and waves hide the clicks | Season or a stormy month | The weather around a gale, not the gale |
| --- | --- | --- | --- | --- |
| During the gale | lower | lower | - | - |
| 24 to 72 h after, wind low again | **lower** | usual | - | - |
| Loud pieces (many clicks) | lower too | hardly lower | lower too | lower too |
| The three days *before* | usual | usual | lower too | lower too |

## Rules

- **Scored piece.** Five minutes with recording in all tables used, without clicks of the four dolphin kinds in it or in the piece on either side. These kinds are the short-beaked common dolphin, both Risso's types and the short-finned pilot whale.
- **Whale heard.** Sperm whale count above 0. **Loud** piece: count at or above that recorder's median over all its pieces with sperm whales. **Faint**: below it.
- **Gale.** Hours with wind of 15 m/s or more. Such hours up to 24 h apart are one gale. (15 m/s is a "near gale" on the Beaufort scale. A full gale begins at 17.2 m/s and is the second reading.)
- **Calm hour.** Wind below 10 m/s, and not between the first and last hour of a gale. Only calm hours are scored, apart from the line "during".
- **After.** Calm hours 1 to 72 h after the last hour of a gale, up to the next gale.
- **Before (mirror).** Calm hours 1 to 72 h before the first hour of a gale and more than 72 h after the one before it. So no hour is both.
- **Usual share.** Same recorder, within 30 days either way, same wind class (under 5, 5 to 7.5, 7.5 to 10 m/s), calm hours more than 72 h after any gale. At least 144 such pieces (12 h), else the hour is not scored. For the hours *before* a gale, the usual hours must also lie more than 72 h before any gale. For the hours *during* a gale, all wind classes under 10 m/s together serve as usual.
- **Loss** = 1 − pieces with whales / usual number, added up over gales. A gale needs 72 scored pieces (6 h) after it. No gale is dropped for having no whales, since choosing by whales would bend the comparison.
- **Weather event.** Gales at any recorders whose starts have no gap over 48 h.
- **Range, 95%.** The wider of two, on each side. (1) Whole weather events drawn again 2,000 times. (2) 1.96 times the spread of the loss when the whole whale record of all recorders is moved against the wind. The moves are 336 whole-day steps: 14 to 60 days either way, or one or two years give or take 60 days, with the end joined to the beginning. The first alone was too narrow: with nothing planted it held the truth in only 78% of trials.

**Answer, first match counts.** p = loss in the 72 h after.

| Answer | Condition |
| --- | --- |
| undecided | p ≥ .10 and range above 0, but p falls below .05 without one of the seven recorders or one of the three winters (split at 30 June) |
| fewer, but already before the gale | p ≥ .10, range above 0, loss before the gale at least half of p |
| fewer, mostly on the first day | same, loss at 24 to 72 h below .05 or below half of the first day's |
| fewer, only faint clicks | same, loud pieces lose less than .05 |
| **fewer after** | p ≥ .10, range above 0, none of the above |
| **more after** | p ≤ −.10, range below 0 |
| **no loss of a fifth** | range ends below .20 |
| undecided | otherwise |

A fifth is the size that other recorder studies here look for ([#2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) on ships, for example).

**Also reported, without a verdict:** the same with 17.2 m/s, the loss during the gale, after against before, the first and the later days, loud and faint pieces, beaked whales (Cuvier's, Gervais', Sowerby's, True's) and dolphins (all recorded pieces). Beaked whales and dolphins click at higher pitch and are other voices under the same waves.

## Already seen

Counts of gales and scored hours, the share of pieces with sperm whales over the whole table, and results on *moved* records only. An earlier scout counted gale starts and whales *before* them (545 starts, 301 with whales; repeated here, same numbers). **Nobody has looked at whales during or after a real gale in this table.**

Changed while testing on moved records: first the main measure was "after against before". Where two gales came close together, the days before one were the days after the other, and a true loss of .20 read as .14. So "after against usual" became the main measure. The range from weather events alone gave 11 wrong answers in 60 and was widened as above.

## Counts before the score

[results/count.txt](results/count.txt)

| | 15 m/s | 17.2 m/s |
| --- | ---: | ---: |
| Gales at seven recorders | 588 | 254 |
| Left out: under 6 h of scored time after | 72 | 38 |
| **Scored gales** | **516** | 216 |
| in weather events | 117 | 68 |
| by winter | 184, 152, 180 | 72, 65, 79 |
| Scored hours after a gale, median | 24 | 23 |
| of these in the first 24 h | 5.6 | 3.2 |
| Mean wind in calm hours: usual, before, after | 5.8, 6.4, 6.6 m/s | 5.9, 6.5, 6.5 |

**Share of the data that meets the condition:** 23,388 of 136,997 calm hours lie within 72 h after a gale. The first day after a gale is thinly covered, because the wind takes a median of 10 h to drop.

## Would the test see it, and can it be fooled?

[results/trials.txt](results/trials.txt). 200 made-up sets a row, seed 7. The real whale record is moved against the wind as above, then whole hours of sperm whale clicks are taken away. All real habits stay: rhythm, season, gaps in recording, dolphins, visits that several recorders share.

| Planted | fewer after | already before | mostly first day | only faint | more after | no loss of a fifth | undecided | Loss found |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| nothing | 1 | 2 | 0 | 0 | 4 | 192 | 1 | +.002 |
| noise hides by the wind of the hour | 4 | 1 | 1 | 0 | 7 | 186 | 1 | +.008 |
| noise lingers 12 h | 2 | 13 | 39 | 0 | 0 | 136 | 10 | +.072 |
| noise lingers 72 h, faint clicks | **73** | 29 | 1 | 86 | 0 | 8 | 3 | +.173 |
| fewer whales in stormy months | 10 | 6 | 0 | 0 | 1 | 175 | 8 | +.038 |
| 25% fewer from 72 h before to 72 h after | 0 | 189 | 0 | 0 | 0 | 6 | 5 | +.177 |
| 25% fewer from the day before | 129 | 70 | 0 | 0 | 0 | 1 | 0 | +.232 |
| silent in 10% of hours after | 67 | 29 | 1 | 0 | 0 | 91 | 12 | +.102 |
| silent in 15% | 141 | 26 | 5 | 0 | 0 | 20 | 8 | +.152 |
| **silent in 20%** | **174** | 21 | 0 | 0 | 0 | 3 | 2 | +.203 |
| silent in 25% | 191 | 9 | 0 | 0 | 0 | 0 | 0 | +.250 |
| all gone after 10% of weather events | 62 | 13 | 2 | 0 | 0 | 101 | 22 | +.097 |
| **all gone after 20%** | **161** | 13 | 1 | 0 | 0 | 10 | 15 | +.198 |
| all gone after 30% | 195 | 4 | 0 | 0 | 0 | 0 | 1 | +.305 |
| 40% fewer, first day only | 0 | 26 | 79 | 0 | 0 | 89 | 6 | +.105 |
| more after (a fifth fewer at all other times) | 0 | 0 | 0 | 0 | 199 | 1 | 0 | −.246 |

- **Nothing planted:** 3 of 200 say "fewer" in some form, 4 "more".
- **A loss of a fifth is seen** in 195 of 200 sets if hours fall silent at random, and in 175 of 200 if whales vanish after every fifth storm. The plain answer "fewer after" comes in 174 and 161.
- **"No loss of a fifth" is wrongly given** for a true loss of a fifth in 3 and 10 of 200. It does not exclude a loss of a tenth.
- **Noise during the gale** does no harm. Noise that lingers 12 hours seldom passes as leaving (2 of 200).
- **The weak spot:** noise that stays for three days after the wind has dropped and hides mostly faint clicks still passes as "fewer after" in 73 of 200. We know of no such noise at the pitch of these clicks (5 kHz and more), but a "fewer after" in which faint pieces lose much more than loud ones would have to be read with that in mind.

## What it cannot show

- Whether whales that are not heard left, or stayed and were silent.
- What whales do in the gale itself: noise and silence look alike there.
- A short pause of some hours, since the first day is thinly covered.
- Hurricanes. Few passed, and they are not a separate test.
- Anything about groups or companions. It gives the size of an outside cause only.

## Commands

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -I gale.py TABLES WIND count
python3 -I gale.py TABLES WIND trials 200 7
python3 -I gale.py TABLES WIND score
```

## Notes after the score, 25 December 2026

Rules and program were not changed. The score was run once with the program of commit 6579c5ba6. Answer: "no loss of a fifth". Later checks (after.py, check.py) also use NOAA's HURDAT2 storm list, which the plan does not name. [Result page](../../theories/failed/gale-leave.md).
The plan says that the wind takes a median of 10 h to drop. That came from a first count of fewer gales. Over all 588 it is 11 h.

**Corrections after the review of the same day.** The text above is left as it was.

- **Newcomb and others 2004** is summed up too simply under "Closest results". The click *rate* fell at three recorders. But recordings without any click became more common only at the deepest one, and were least common during the storm at the two shallower ones. The authors suggest that whales moved from the deep site towards the shallower ones. This study counts pieces with or without whales, so only the deepest recorder agrees with "whales leave".
- **Missing from "What it cannot show":** a loss that lasts longer than the 72 hours scored. "Usual" comes from calm hours more than three days after a gale, so it sinks as well. A loss of a fifth that lasts 7 days is read as .12, one of 14 days as .05 ([after_review.txt](results/after_review.txt), part 2).
- **Missing from "Changed while testing on moved records":** the rule for "fewer, mostly on the first day" was also tightened then, and the scoring part of the program was tried once on a whale record moved by 200 days. Both were before the plan was public and before the score.

**The full wind request, added on 25 December at the request of @DenisSergeevitch.** The text above named the service and the options, but not the positions or the dates. One request per recorder:

`https://archive-api.open-meteo.com/v1/archive?latitude=LAT&longitude=LON&start_date=2016-05-01&end_date=2019-04-30&hourly=wind_speed_10m&wind_speed_unit=ms&timezone=UTC&models=era5`

| Recorder | LAT, LON asked for | Point of the ERA5 grid that answered |
| --- | --- | --- |
| HZ, Heezen Canyon | 41.06, -66.35 | 41.00, -66.25 |
| OC, Oceanographer Canyon | 40.23, -67.98 | 40.25, -68.00 |
| NC, Nantucket Canyon | 39.83, -69.98 | 39.75, -70.00 |
| BC, Babylon Canyon | 39.19, -72.23 | 39.25, -72.25 |
| WC, Wilmington Canyon | 38.37, -73.37 | 38.25, -73.25 |
| NFC, Norfolk Canyon | 37.16, -74.47 | 37.25, -74.50 |
| HAT, Hatteras | 35.30, -74.88 | 35.25, -75.00 |

- **Downloaded** on 24 December 2026 and again on 25 December. All 26,280 hours at all seven recorders are the same. The files still differ in one field, the time the service needed (`generationtime_ms`). So a new download never has the checksum in inputs.sha256.
- **The wind itself is now here:** [wind.csv.gz](wind.csv.gz), one row per hour, one column per recorder, m/s with two decimals as delivered. [wind_table.py](wind_table.py) made it and turns it back into files for the programs. Count, score and second count from this table are the same as the committed outputs, byte for byte.
