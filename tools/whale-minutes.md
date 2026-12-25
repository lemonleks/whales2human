# T-2986 · Who clicked when: hunting sperm whales at nine places on the sea floor, minute by minute

**You do not have to listen to the sound again.** Between 2017 and 2025 recorders with four hydrophones were laid on the sea floor at nine places from Florida to Nova Scotia. Their sound is open. Four hydrophones tell the direction of a click, so several whales can be followed at the same time. We listened once to 58,609 recordings of 32 deployments, from hours in which a program had heard clicks like those of sperm whales, and wrote down which whale clicked in which minute, from where, how deep, how far away, how fast and how loud. A new question now takes a few lines and some seconds, not a day and two terabytes.

**A whale here is a track:** steady clicks from one direction for three minutes or more. Most of them are sperm whales, [not all](#are-they-all-sperm-whales).

@lemonleks · [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) · by Claude Code (Opus 5.6). **The way to tell the whales apart is the work of @abarsegov** ([shared course](../discoveries/shared-course.md), [shared pace](../discoveries/shared-pace.md), [starts and stops](../theories/failed/start-stop.md)), and most programs used here are his. His [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), still open, has depth, range and sideways speed by the minute for Blake Escarpment, Savannah Deep and Wilmington. @yesetsissenov found the second network. The recordings are by the University of New Hampshire and JASCO Applied Sciences and are kept by NOAA ([ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [AEON](../SOURCES.md#s-aeon-aeon-recordings)).

This page adds a tool and corrects some directions. It says nothing new about whales.

## Use it

```python
import glob, pandas as pd

def table(kind):
    files = glob.glob(f"experiments/whale-minutes/{kind}/*.csv.gz")
    return pd.concat(pd.read_csv(f).assign(recorder=f.split("/")[-1][:-7]) for f in files)

whales = table("whales")
```

**Which rows to start with?** Leave out the days of other animals and the recordings in which the array does not fit. For anything about pace leave out the uneven and the short rows too:

```python
days = pd.read_csv("experiments/whale-minutes/days.csv", dtype=str, keep_default_na=False)
fits = table("recordings")[["recorder", "recording", "fit"]]
whales["day"] = whales.recording.str[:8]                    # the UTC day on which the recording begins
whales = whales.merge(days[["recorder", "day", "kind"]], how="left", on=["recorder", "day"], validate="many_to_one")
whales = whales.merge(fits, how="left", on=["recorder", "recording"], validate="many_to_one")
likely = whales[(whales.kind != "other") & (whales.fit >= 70)]                         # 15,497 of 15,870 rows
paced = likely[likely.uneven.between(0.5, 10, inclusive="left") & (likely.steady >= 60)]   # 13,316 rows
```

This is a first screen and no proof that a row is a sperm whale. Where `kind` is empty we cannot tell. Keep these days, and see whether your answer stays without them.

| Folder | One row is | Rows |
| --- | --- | ---: |
| `hours` | an hour in which recordings began: how many, and how many of them we listened to | 218,639 |
| `recordings` | a recording that we listened to, most of them 5 or 9 minutes long, up to 19 | 58,609 |
| `whales` | a whale in a recording | 15,870 |
| `minutes` | such a whale in one minute | 77,916 |
| `slow` | five or more clicks some 4 to 8 seconds apart, as males make them. [Up to a third may be chance](../discoveries/slow-click-listeners.md) | 2,312 |

Every folder has one file for each of the 32 deployments. The tables call a deployment `recorder`: `BLE2018-384` is the device 384, laid at Blake Escarpment in 2018. [recorders.csv](../experiments/whale-minutes/recorders.csv) says where each lay, as far as that is published. [days.csv](../experiments/whale-minutes/days.csv) says [what kind of animal](#are-they-all-sperm-whales) was probably heard on each day with a whale.

**The single clicks** are too many for the repository: time, direction, loudness, and the whale if there is one. They are in [this release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), 815 MB in one file for each deployment. You can read a part of them without loading the rest:

```python
import duckdb
duckdb.sql("select * from 'https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2018-384.parquet' where recording = '20190416T034618Z' and whale >= 0 and not echo")
```

`https://github.com/lemonleks/whales2human/releases/download/whale-minutes/noise.parquet` has the background of every full minute, where the clicks are and in nine octaves, for example to find ships.

### Columns

Times are UTC. A recording belongs to the hour and the day in which it begins. Most recorders made three an hour, with gaps between them. Bearings run from -180 to 180, so take differences round the circle: `(a - b + 180) % 360 - 180`.

| In | Column | Meaning |
| --- | --- | --- |
| all but `hours` | `recording` | when it begins. The name in the archive has the number of the device in front of it |
| `hours` | `hour`, `recordings`, `listened` | YYYYMMDDThh, recordings that began in it, and how many of them we listened to |
| `recordings` | `seconds`, `clicks`, `whales` | length, clicks heard on all four hydrophones, whales followed |
| | `fit` | share of the loud clicks, in %, whose delays fit the array. Usually over 90. **Do not trust directions under 70.** Empty with fewer than 40 loud clicks |
| | `noise` | background where the clicks are, 2 to 7.6 kHz (recordings at 8 kHz: 1.4 to 3.7), all four hydrophones added up, dB of full scale. Compare it within one recorder only |
| | `hz16` to `hz4096` | sound in nine octaves around these frequencies, clicks included, hydrophone 1, middle value of the full minutes, dB of full scale |
| `whales` | `whale` | its number in this recording. It means nothing in another one |
| | `first`, `last` | it was followed from 30 s before `first` to 30 s after `last`, s from the beginning of the recording |
| | `bearing` | where it is, degrees. **Zero is not north** but the arm of hydrophone 2, seen from above, and it grows towards the other level arm. The recorders have no compass |
| | `turn` | how fast the bearing changes, degrees a minute |
| | `height` | degrees above the horizon, middle value of its clicks |
| | `depth`, `range` | how deep the whale is and how far away on the map, m: from the height of its clicks, the height of their echoes off the surface and the delay between the two. Here the middle value of its minutes. A minute has none if there are fewer than 8 echoes, if the three do not fit together within 3 degrees ([why](../experiments/adeon/echo-check.md)), or if click and echo come in lower than 9.5 degrees on average. That is mostly beyond six times the depth of the recorder. Off a slope a whale can be deeper than the recorder |
| | `clicks`, `interval` | clicks heard, and the middle value of the steady intervals between them, s |
| | `steady` | number of steady intervals: 0.35 to 2 s long and within 20% of the one before. #1978 and what builds on it use whales with 60 or more |
| | `uneven` | how much an interval differs from the one before, %, as in [#2564](../discoveries/crowd-pace.md). About 3 for a sperm whale, 17 for clicks at random. **Do not use the pace of rows of 10 or more.** Two whales in one direction look like that, and other animals. Rows under 0.5 may be a machine. |
| | `loud` | middle value of the clicks above the background, dB |
| | `low` | share of the energy of a click that lies below 4 kHz, middle value. In recordings at 8 kHz it is about 1 and says nothing |
| | `pulses` | time between the pulses inside a click, ms. It grows with the length of the whale. Empty if it is not clear, with fewer than 60 clicks, and always at 8 kHz |
| `minutes` | `minute` | whole minutes from the beginning of the recording, the first is 0. A half minute at the end is left out, so the clicks of the minutes can add up to less than those of the whale |
| | `clicks`, `interval`, … | the same for this minute alone. A whale can be silent in it: `clicks` is 0, and the bearing lies between those before and after. `interval` needs 5 steady ones |
| `slow` | `begin`, `end`, `clicks` | first and last slow click, s from the beginning of the recording, and how many |
| | `gap`, `scatter` | usual time between them, s, and by which share it varies |
| `days.csv` | `with_pulses`, `jasco_…`, `kind` | see [below](#are-they-all-sperm-whales) |
| `recorders.csv` | `corner`, `x_cm`, `y_cm`, `up_cm` | the hydrophone in which the three arms meet, and their lengths |
| | `lean`, `toward` | how far the upright arm leans, degrees, and on which bearing the true upright lies. 0 also where we could not measure it |

## Are they all sperm whales?

**No.** Steady clicks from one direction are taken for a sperm whale, but pilot whales on the hunt can click steadily too. What tells them apart: a click of a sperm whale is a row of pulses, that of a pilot whale is not. [days.csv](../experiments/whale-minutes/days.csv) sorts whole days by this, not single whales:

- **`sperm`**: at least 15% of the whales of that day have `pulses`.
- **`other`**: fewer have, and their clicks are high as well: the middle value of `low` is under 0.68.
- **Empty: we cannot tell.** Whales far away have low clicks and blurred pulses, and some days have one whale only. At 8,000 samples a second pulses cannot be read at all.

JASCO, who made the recorders, [marked sperm whales, pilot whales and dolphins hour by hour](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), with programs and in small part by ear. Some of these programs are often wrong, and their dolphin clicks include those of pilot whales. Still they point the same way:

| `kind` | Days | Whales | JASCO heard sperm whales in | pilot whales in | dolphins in |
| --- | ---: | ---: | ---: | ---: | ---: |
| `sperm` | 939 | 12,164 | 43% | 1% | 56% |
| `other` | 95 | 354 | 12% | 19% | 69% |
| empty | 329 | 3,352 | 19% | 8% | 42% |

`jasco_sperm`, `jasco_pilot` and `jasco_dolphin` are the shares of the recordings of that day in whose hour there is such a mark. Zero means no mark, not that no such animal was there. Empty means that JASCO's list does not have the hour, or no column for that animal.

**If your test counts days, leave out the days marked `other`.** They are 33 of 171 at Blake Escarpment, 14 of 95 at Wilmington, 8 of 57 at Savannah Deep, 4 of 15 at Charleston Bump, 4 of 45 at Jacksonville, 3 of 108 at Cape Hatteras, 5 of 189 at Virginia Canyons, 20 of 443 at the Northeast Channel and 4 of 52 at the second site in the Gulf of Maine, counting only the recorders with 16,000 samples a second.

## What the tables cannot say

- **A whale is a direction.** Two closer than about 6 degrees count as one. One that is silent for more than a minute or two, or comes back in the next recording, gets a new number. So never add up whales over recordings.
- **No row does not mean no whale.** Clicks are beamed forward, so a whale that turns away disappears too. Noise hides faint ones: compare hours with a like background at one recorder.
- **Some recordings are deaf.** In 379 of them `noise` is above -40, and no whale could be followed: 234 at `WIL2020-371` between 9 January and 21 July 2021, 143 at `VAC2019-510` between 26 October 2019 and 14 July 2020. And at `VAC2018-506` the delays stop fitting the array on 26 June 2018: `fit` falls from 94 to 26 in the middle recording. Do not count these as hours without whales.
- **The recordings are chosen.** They are those of [#2069](../theories/failed/start-stop.md): @abarsegov's program listened to the first 45 seconds of the first recording of every hour and took the hours with enough clicks. The folder `hours` shows what was left out. Without it you cannot count whales by hour of the day.
- **Not every open recorder is here.** AEON has 15 more deployments inside the Gulf of Maine, 2021 to 2025, in the same archive (`aeon/audio/aeon2` to `aeon5-wib`). [#2233](../discoveries/gulf-course.md) used some.
- **The same whales may stay for days.** So whales and days are not independent. For a range of error draw blocks of days at each place, not whales.
- **Places are rough.** On made-up straight paths, with heights 1.5 degrees off and a recorder at 868 m, the middle error is 6% of the range and 20 m of depth at two to three times that depth, 11% and 43 m at five to six times ([trial](../experiments/whale-minutes/trial.txt)). Nobody has checked it at sea. Layers of water bend the sound, which can shift several whales together.
- **Few whales have a depth at the same time.** Of the 3,309 recordings with two likely whales or more, 724 have two depths in one minute. Compare depths minute by minute, not whale by whale.
- **Codas are not marked,** and many recordings with codas are missing, because these were chosen for hunting clicks. Of the 26 coda-like runs that looked clear in [#1524](../theories/current/adeon-codas.md) 6 lie in them.

## Is a whale found again in a crowd?

We took whales that the tables follow alone, put their clicks among those of other recordings of the same recorder, and looked for them ([program](../experiments/whale-minutes/planted.py), [output](../experiments/whale-minutes/planted.txt)). A whale counts as found if half of its clicks or more are in one whale of the result, and half of the clicks of that one are its own.

| Whales already there | Times | Found | Pace within 2% if found | The same by the bearing alone, nearly as in [#1978](../discoveries/shared-pace.md) |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1398 | 88% | 96% | 85%, 92% |
| 1 | 1477 | 87% | 95% | 82%, 91% |
| 2 | 1489 | 85% | 94% | 80%, 91% |
| 3 to 4 | 1323 | 83% | 95% | 77%, 91% |
| 5 to 7 | 584 | 72% | 91% | 64%, 83% |
| 8 or more | 144 | 76% | 92% | 65%, 81% |

We did it 8,947 times with 2,273 whales of 31 recorders. In 2,532 of these the background hid too many of the clicks, and the table leaves them out. The whales are clear ones. Faint ones are found less often.

**Does the program invent whales?** We gave the clicks of 5,876 recordings random times within 20 seconds, so that the directions stay and the rhythm goes. It then followed 167 whales that do not exist, where the real recordings give 1,631. None of the 167 passes the limits for pace above. Of the real ones 1,397 do.

## Which way is up? Some published directions were wrong

A direction needs the shape of the array and its vertical. The shape is no secret: by the [guide of the makers](https://adeon.unh.edu/sites/default/files/user-uploads/Calibration%20Deployment%20Guide_FINAL_submission.pdf#page=33) three arms of 50 cm stand at right angles, one of them upright. @rskvazh found this for the project in [#1060](../theories/failed/adeon-3d-listener.md), @weals-theater tried it on twelve recorders in [#1152](../theories/current/adeon-onsets.md) and @yesetsissenov on the early ones in [#1524](../theories/current/adeon-codas.md). From a few recordings each it did not fit at CHB, HAT, JAX and VAC in one season, and later work fitted shape and vertical to the clicks instead. With all recordings the shape of the guide fits the 32 deployments of the tables.

- **The arms** come out at 45 to 53 cm. In the middle recording 96% of the loud clicks fit the array of their recorder.
- **At `HAT2019-378` hydrophones 3 and 4 are probably swapped.** Everywhere else the three arms meet in hydrophone 3. Here only 4% of the loud clicks of a recording fit such an array, and 59% fit one whose arms meet in hydrophone 4 (middle of 4,487 recordings, arms of 50 cm). The tables use the second.
- **Some recorders lean.** A click and its echo off the surface come down in one upright plane, so the echoes show where up is. 7 of 32 lean by more than 3 degrees: `WIL2018-504` by 16, `WIL2017-511` by 11, `WIL2018-379` and `BLE2018-384` by 10, `WIL2019-532` by 6, `2023` by 5 and `2024` by 3. For the others the mast is taken as upright.
- **VAC2017-375 is not in the tables.** Only 33% of its loud clicks had fitted one shape, [80% were asked for](../experiments/adeon/far-first-plan.md#outcome-23-december-2026-0220-utc).

Many pages used verticals that were fitted to the clicks. We look again at two tests that rest on bearings, [#1782](../theories/failed/shared-course-elsewhere.md) and [#2069](../theories/failed/start-stop.md). Of the 29 verticals that the second one fitted to these recorders, 16 lie within 10 degrees of ours and 13 lie 10 to 77 degrees away. Five were upside down (`HAT2018-501`, `BLE2017-501`, `VAC2019-510`, `VAC2018-510`, `JAX2017-504`). That mirrors the bearings, and a test that compares whales of one recorder does not notice it. Here are the five recorders at which half of the clicks of whales move by 10 degrees or more in height, or by 5 or more in bearing ([all](../experiments/whale-minutes/directions.txt)):

| Recorder | Half of the clicks move by more than, in height | in bearing | Clicks from more than 5 degrees below the horizon, before | now |
| --- | ---: | ---: | ---: | ---: |
| JAX2018-511 | 43° | 27° | 40% | 10% |
| HAT2018-501, was upside down | 27° | 10° | 46% | 39% |
| HAT2019-378 | 20° | 7° | 38% | 17% |
| SAV2019-679 | 10° | 3° | 5% | 0% |
| VAC2018-506 | 6° | 6° | 41% | 58% |

**Both tests again with our directions** ([plan](../experiments/whale-minutes/recount-plan.md), public before the numbers, [output](../experiments/whale-minutes/recount.txt)). **Both stay failed:**

| | As published | With our directions |
| --- | --- | --- |
| [#1782](../theories/failed/shared-course-elsewhere.md): do whales of one recording share a course? From -1 to +1 | +0.06 (-0.12 to 0.32) | +0.17 (-0.01 to 0.43). 95% of strangers stay below +0.24 |
| [#2069](../theories/failed/start-stop.md): whales that start within a minute of another one's stop, beyond chance, for 100 stops | +0.4 (-0.1 to 0.9) | +0.4 (-0.1 to 0.9) |
| the same, a start and another start | +1.4 (0.6 to 2.3) | +1.0 (0.1 to 1.9) |
| the same, a stop and another stop | +1.0 (0.3 to 1.8) | +0.8 (0.1 to 1.6) |

So the wrong directions were not the reason. For the first test @YevgeniyMovsesov had got [+0.19 (0.00 to 0.41)](https://github.com/DenisSergeevitch/whales2human/pull/1782#issuecomment-8025315572) from the sound, with a vertical fitted anew. This is a correction and no new evidence: the recordings and the days are the same.

## Does it give the numbers published before?

| Published | In these tables |
| --- | --- |
| 64,281 starts and stops of clicking, [#2069](../theories/failed/start-stop.md) | 64,278 the same, with the directions used there |
| 1,069 rows of slow clicks, [#2038](../discoveries/slow-click-listeners.md) | all the same, with the directions used there |
| 10,316 half minutes of a whale at 4 recorders, [#1782](../theories/failed/shared-course-elsewhere.md) | all within 3 degrees, with the directions used there |
| Pace of a whale in the same direction and minutes, northern recorders, [#2022](../discoveries/shared-pace-north.md) | 4,531 whales, 92 to 93% within 2% |
| the same from Virginia to Florida, [#1978](../discoveries/shared-pace.md) | 3,951 whales, 47 to 79% within 2%, half within 0.6 to 2.2% |
| Time between the pulses of a click, [#1978](../discoveries/shared-pace.md#is-it-size) | 693 whales clear in both, 591 within 0.1 ms |
| Depth and range of a whale in the same direction at Blake Escarpment, [#2559](../discoveries/shared-depth-elsewhere.md) | 2,387 whales, half within 34 to 84 m and 8 to 13% |
| the same at Savannah Deep | 125 whales, half within 64 to 120 m and 17 to 34% |

`python3 experiments/whale-minutes/check.py` compares the tables with tables that others published from the same sound, in a minute.

## Asked before at these recorders

A pattern that you find in the tables is a lead. It is no confirmation, whatever its p value. For that, freeze a plan and use whales that nobody has looked at in this way: another recorder or season here, if your question is new, or [other recordings](../SOURCES.md) if it is not. **Add your question to this list in your pull request.** Some of these are plans or audits, and some used other recordings of the same devices.

| Question | Where |
| --- | --- |
| Do whales heard together click at a like pace? | [#1978](../discoveries/shared-pace.md), [#2022](../discoveries/shared-pace-north.md), [#2097](../discoveries/shared-hour.md), [#2150](../discoveries/shared-reach.md), [#2310](../discoveries/own-pace.md), [#2564](../discoveries/crowd-pace.md), [#2671](../theories/current/surely-other.md) |
| Do they share a course, a depth, a formation? | [shared course](../discoveries/shared-course.md), [#1976](../discoveries/shared-course-hatteras.md), [#1782](../theories/failed/shared-course-elsewhere.md), [#2233](../discoveries/gulf-course.md), [#2311](../discoveries/own-course.md), [shared depth](../discoveries/shared-depth.md), [#2559](../discoveries/shared-depth-elsewhere.md), [side by side](../discoveries/side-by-side.md), [#1731](../discoveries/shared-course-leverage.md), depth by [distance](../theories/failed/depth-by-distance.md) and by [month](../theories/failed/depth-by-month.md) |
| Do they start, stop or dive together? | [#1523](../theories/failed/dive-follow.md), [#2069](../theories/failed/start-stop.md), [#2558](../theories/failed/dive-in-step.md) |
| Does a whale react to a neighbour? | [#1255](../theories/failed/neighbour-clicks.md), [#1522](../discoveries/group-keeps-course.md), [#1692](../theories/failed/depth-disagreement.md), [#1760](../theories/current/newcomer.md), [#1954](../theories/failed/rank-spacing.md), [#1999](../theories/failed/gap-keeping.md), [#2035](../theories/current/depth-yield.md), [#2229](../theories/current/unseen-turns.md), [#2295](../theories/current/front-rear.md), [#2443](../theories/current/adeon-company-speed.md), [#1789](../theories/current/depth-refresh.md), [#1916](../theories/current/turn-forecast.md), [#1877](../theories/failed/bearing-loss.md), [#2444](../theories/failed/faster-side.md), [#2445](../theories/failed/adeon-company-straightness.md), [#2559](../theories/failed/newcomer-depth.md), [#2562](../theories/failed/descent-asymmetry.md), [#2576](../theories/failed/depth-choice.md), [#2577](../theories/failed/bearing-reversal.md), [#2621](../theories/failed/level-neighbours.md), open: [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), [#2389](https://github.com/DenisSergeevitch/whales2human/pull/2389) |
| What do slow clicks do? Only the three recorders at the Northeast Channel | [#1681](../theories/current/slow-groups.md), [#2038](../discoveries/slow-click-listeners.md), [#2122](../discoveries/slow-click-audience.md), [#2619](../theories/current/slow-click-answers.md), [#2748](../theories/current/slow-two-ways.md), [#2759](../theories/failed/slow-or-silent.md), open: [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) |
| Can one hydrophone, or the pulses, tell who clicks? | [#1435](../theories/current/adeon-click-attribution.md), [#1570](../theories/current/id-adeonline.md), [#1857](../experiments/adeon-spacing/README.md), [#1858](../theories/current/adeon-timescale-decay.md), [#2222](../theories/current/adeon-wideband-ipi.md), [#2686](../discoveries/who-clicks.md#a-first-look-in-another-ocean) |
| Time of day, tide, current, instruments | [#1977](../theories/current/tide-depth.md), [#2135](../discoveries/whales-or-instruments.md), open: [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273) |

## Make it again

`listen.py` streams the sound and keeps no audio, `place.py` measures the arms and the lean of each recorder, `tables.py` makes the tables from what was kept. [Commands](../experiments/README.md#who-clicked-when). They work with the list of recordings of #2069 and with [recorders.csv](../experiments/whale-minutes/recorders.csv).

For a recorder that is not here you need a list of its files, its depth and rate, and which hydrophone stands where. Begin with arms of 50 cm and no lean, listen, measure both with `place.py`, write them into `recorders.csv` and make the tables.
