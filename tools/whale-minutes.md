# T-2986 · Who clicked when: hunting sperm whales at nine places on the sea floor, minute by minute

**Many questions about hunting whales no longer need the sound.** Between 2017 and 2025 recorders with four hydrophones were laid on the sea floor at nine places from Florida to Nova Scotia. Their sound is open. Four hydrophones tell the direction of a click, so several whales can be followed at the same time. We listened once to 58,609 recordings of 32 deployments, from hours in which a program had heard clicks like those of sperm whales. We wrote down which whale clicked in which minute, from which direction, at what pace and how loud, and in nearly one minute of four also how deep and how far away it was. A new question about these things now takes a few lines and some seconds, not a day and two terabytes.

**A whale here is a track:** steady clicks from one direction in five windows of a minute, each half a minute after the one before, so for about three minutes. Most of them are sperm whales, [not all](#are-they-all-sperm-whales).

@lemonleks · [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) · by Claude Code (Opus 5.6). **The way to tell the whales apart is the work of @abarsegov** ([shared course](../discoveries/shared-course.md), [shared pace](../discoveries/shared-pace.md), [starts and stops](../theories/failed/start-stop.md)), and most programs used here are his. His [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), still open, has depth, range and sideways speed by the minute for Blake Escarpment, Savannah Deep and Wilmington. @yesetsissenov found the second network. The recordings are by the University of New Hampshire and JASCO Applied Sciences and are kept by NOAA ([ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [AEON](../SOURCES.md#s-aeon-aeon-recordings)).

This page adds a tool and corrects some directions. It says nothing new about whales.

**Buzz-like rows of clicks in the same sound,** with the number that the whale has here: [T-4066](whale-buzzes.md).

## Use it

```python
from tools import whale_minutes as wm      # needs pandas. Run it in the root of this repository, or put the root into PYTHONPATH

whales = wm.whales()        # a whale in a recording
minutes = wm.minutes()      # such a whale in one minute, a whale-minute. If it was silent in it, `clicks` is 0
pairs = wm.pairs()          # two whales in a minute in which both clicked
hours = wm.hours()          # the hours in which recordings began, also those without whales

likely = whales[whales.likely]              # the rows to start with: 15,420 of 15,832. The same for minutes and pairs
paced = whales[whales.paced]                # those whose pace you can trust: 13,339
near = pairs[pairs.likely & ~pairs.up_doubt & (pairs.metres < 500) & (pairs.angle >= 6)]          # near neighbours, each two once. Under 6 degrees they may be one whale
near.merge(whales, left_on="track_a", right_on="track", suffixes=("", "_whale"))          # with all that the table says about the first of the two

heard = likely.assign(hour=likely.recording.str[:11]).groupby(["recorder", "hour"]).size().rename("heard")
hours = hours.join(heard, on=["recorder", "hour"]).fillna({"heard": 0})
for name in ("usable", "fits"):              # share of the hours with a whale, of hours chosen for their clicks. Give both, see the columns below
    print(name, hours[hours[name] > 0].groupby("recorder").heard.agg(lambda x: (x > 0).mean()))
```

[The program](whale_minutes.py) joins the files and writes the most common faults into columns. It leaves no row out. The old columns stay as they are, but for the depths and ranges at one recorder, whose [sea floor was wrong](#one-sea-floor-was-wrong).

| New column | Meaning |
| --- | --- |
| `likely` | the first screen: no day of other animals, a recording in which the array fits, no double click of Virginia Canyons, no propeller. In `pairs`: both whales |
| `propeller` | 107 rows that are very likely the [propeller of a ship](#some-are-the-propeller-of-a-ship) |
| `paced` | likely, and steady enough for questions about the pace. In `pairs`: both |
| `compass` | degrees from true north, clockwise. The estimated standard error of north is 0.4 to 3 degrees, but [one ship](../theories/current/ble-departure-bearing.md) stood 20 degrees off. Empty where [no ship tells where north is](whale-north.md). The four mirrored recorders are turned round here, but not in `bearing`, `turn` and `side` |
| `to_east`, `to_north` in `minutes` | the place of the whale, m from the recorder. Empty without a `compass` or a `range` |
| `up_doubt` | this recorder leans or may lean, and the tables do not know by how much. Do not trust `height`, `depth` and `range` here ([whales](#which-way-is-up-some-published-directions-were-wrong), [ships](whale-north.md#which-recorders-lean-every-ship-tells-near-or-far)) |
| `pulses_doubt` | `pulses` may be no size of a sperm whale: another kind of day, a double click, a propeller, or one of the 571 spacings under 3.3 ms at `2022`, `2023` and `2024`, which [do not clearly repeat](../experiments/whale-minutes/spacings.md) in the next hours |
| `kind`, `double` | [below](#are-they-all-sperm-whales). `kind` is empty for the 22 days that were `sperm` by the double click or by propellers alone |
| `track`, `time`, `day`, `place`, `fit` | a name for the row that is unique in all files, begin of the recording, and what the other files say about it |
| `track_a`, `track_b` in `pairs` | the `track` of both, to join them with `whales` |
| `usable` in `hours` | how many of the recordings in `listened` could have a whale: not too loud, in the water, and with the hydrophones in their places. At `VAC2019-510` [one had moved](#a-hydrophone-had-moved), and nothing counts from 7 June 2020, 12:47 UTC on. Of the 949 recordings of `VAC2018-506` from 26 June 2018, 21:30 on, only the 39 with a `fit` of 70 or more count |
| `fits` in `hours` | how many of these have a `fit` of 70 or more. Only there a whale can be `likely`. The others have a lower one, or none because fewer than 40 clicks were loud. Of 19,343 hours with a `usable` recording 4,601 have a likely whale, 24%, and of 15,909 with one that `fits` 29%. A whale makes the fit better by itself, so neither share is the true one |
| `in_water` in `hours` | no if the recorder [stood on deck](#when-was-a-recorder-in-the-water) |

`wm.recorders()` has the array, the place and the days in the water of each recorder. Faults that concern few are not in a column: `python3 -I tools/known_faults.py SADEON` and `S-AEON` [list them](known-faults.md).

### Six mistakes that are easy to make

200 requests of 34 other people name these tables. An agent went through them and noted where they had stumbled:

1. **Two whales of one recording need not have been there together.** 4,314 of 17,503 pairs never were. Ask `pairs`. And the same minute [is not the same second](#which-whales-clicked-in-the-same-minute)
2. **A row knows what came later.** A track needs three minutes, and its middle values use all of it. When the tables were made again without the later clicks, [none of nine forecasts for new tracks was left](../experiments/track-at-issue/README.md). `fit` is of the whole recording. `kind`, `likely`, `paced` and `pulses_doubt` are of [the whole day](../experiments/day-at-start/README.md). For a forecast take [what was known then](#what-was-known-at-the-end-of-a-minute)
3. **The begin of a track is not the begin of the clicks.** Before about half of them [a faint train is already there](../theories/current/already-clicking.md). The end is no silence either: a half minute at the end of a recording [is left out](../theories/current/ble-label-coverage.md)
4. **No row is no silence.** Faint and slow whales [are lost first](#how-faint-may-a-whale-be). So count effort by `usable` and `fits`. In an hour that nobody listened to, a quick look at 45 seconds had found too few clicks
5. **A bearing is no compass, and a height is no depth** at every recorder. Use `compass`, and look at `up_doubt`. Two recorders that lay side by side [hear the same whale twice](../theories/failed/recorder-turns.md)
6. **A new number is no new whale.** Numbers mean nothing in another recording, and rows are not independent. Draw blocks of days for a range of error

**A program that checks the hash of these files** still finds the old bytes. How to keep an old result alive when a table changes: [replay versions](../experiments/whale-minutes/replay-versions.md).

<details><summary><b>The same by hand,</b> for other languages and for whoever wants to see what the program does</summary>

```python
import glob, pandas as pd

def table(kind):
    files = sorted(glob.glob(f"experiments/whale-minutes/{kind}/*.csv.gz"))
    return pd.concat(pd.read_csv(f).assign(recorder=f.split("/")[-1][:-7]) for f in files)

whales = table("whales")
```

**Which rows to start with?** Leave out the days of other animals, the recordings in which the array does not fit, [the double clicks of Virginia Canyons](#are-they-all-sperm-whales) and [the propellers](#some-are-the-propeller-of-a-ship). For anything about pace leave out the uneven and the short rows too:

```python
days = pd.read_csv("experiments/whale-minutes/days.csv", dtype=str, keep_default_na=False)
fits = table("recordings")[["recorder", "recording", "fit"]]
whales["day"] = whales.recording.str[:8]                    # the UTC day on which the recording begins
whales = whales.merge(days[["recorder", "day", "kind"]], how="left", on=["recorder", "day"], validate="many_to_one")
whales = whales.merge(fits, how="left", on=["recorder", "recording"], validate="many_to_one")
beats = pd.read_csv("experiments/whale-minutes/beats.csv.gz", dtype={"recorder": str})[["recorder", "recording", "whale", "power"]]
whales = whales.merge(beats, how="left", on=["recorder", "recording", "whale"], validate="one_to_one")
double = whales.recorder.str.startswith("VAC") & (whales.interval >= 1.4) & (whales.low >= 0.9)   # 48 rows
propeller = (whales.uneven >= 8) & (whales.power >= 6)                                    # 107 rows
share = whales.pulses.notna().where(~double & ~propeller).groupby([whales.recorder, whales.day]).transform("mean")
whales.loc[(whales.kind == "sperm") & ~(share >= 0.15), "kind"] = ""                       # 45 rows of 22 days that were `sperm` by these clicks alone
likely = whales[(whales.kind != "other") & (whales.fit >= 70) & ~double & ~propeller]     # 15,420 of 15,832 rows
paced = likely[likely.uneven.between(0.5, 10, inclusive="left") & (likely.steady >= 60)]   # 13,339 rows
```

</details>

**`likely` is a first screen and no proof** that a row is a sperm whale. Where `kind` is empty we cannot tell. Keep these days, and see whether your answer stays without them.

**For a forecast at recording start**, the day's `kind` can use this recording and later ones. In 154 cases, hiding either part alone keeps the mark for sperm whales but hiding both removes it even with earlier tracks available. [T-3774](../experiments/day-at-start/README.md) gives the earlier evidence per file and checks both ways of treating uncertain days.

| Folder | One row is | Rows |
| --- | --- | ---: |
| `hours` | an hour in which recordings began: how many, and how many of them we listened to | 216,901 |
| `recordings` | a recording that we listened to, most of them 5 or 9 minutes long, up to 19 | 58,609 |
| `whales` | a whale in a recording | 15,832 |
| `minutes` | such a whale in one minute | 77,699 |
| `pairs`, [made in some seconds](#which-whales-clicked-in-the-same-minute) | two whales of one recording, in one minute in which both clicked | 48,633 |
| `known`, `known-minutes` | a whale that was followed at the end of a minute, and [what was known of it then](#what-was-known-at-the-end-of-a-minute), minute by minute | 70,399 and 331,096 |
| `slow` | five or more clicks some 4 to 8 seconds apart, as males make them. We do not know how many are chance. In [an earlier test](../discoveries/slow-click-listeners.md#tried-to-break-it) 241 of 737 such rows were still there after every click had been moved by up to 2 s | 2,319 |

Every folder has one file for each of the 32 deployments. The tables call a deployment `recorder`: `BLE2018-384` is the device 384, laid at Blake Escarpment in 2018. [recorders.csv](../experiments/whale-minutes/recorders.csv) says where each lay, as far as that is published. [days.csv](../experiments/whale-minutes/days.csv) says [what kind of animal](#are-they-all-sperm-whales) was probably heard on each day with a whale.

**The single clicks** are too many for the repository: time, direction, loudness, and the whale if there is one. They are in [this release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), one file for each deployment, 810 MB together. A click can lie in two tracks that run close together. There it carries the number of the later one only, so 896 tracks have fewer clicks there than in the table. You can read a part of the clicks without loading the rest:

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
| `hours` | `hour`, `recordings`, `listened` | YYYYMMDDThh, recordings with all four hydrophones that began in it, and how many of them we listened to |
| `recordings` | `seconds`, `clicks`, `whales` | length, clicks heard on all four hydrophones, whales followed |
| | `fit` | share of the loud clicks, in %, whose delays fit the array. Usually over 90. **Do not trust directions under 70.** Empty with fewer than 40 loud clicks |
| | `noise` | background where the clicks are, 2 to 7.6 kHz (recordings at 8 kHz: 1.4 to 3.7), all four hydrophones added up, middle value of the seconds, dB of full scale. In recordings that the program skips because nothing loud is in them it is four times that of hydrophone 1. Compare it within one recorder only |
| | `hz16` to `hz4096` | sound in nine octaves around these frequencies, clicks included, hydrophone 1, middle value of the full minutes, dB of full scale. In recordings at 8 kHz the last one ends at 4 kHz |
| `whales` | `whale` | its number in this recording. It means nothing in another one |
| | `first`, `last` | it was followed from 30 s before `first` to 30 s after `last`, s from the beginning of the recording |
| | `bearing` | where it is, degrees. **Zero is not north** but the arm of hydrophone 2, seen from above, and it grows towards the other level arm. The recorders have no compass, but [passing ships](whale-north.md) say where north is at 25 of them. At four, `2022`, `2023`, `2024` and `AE22023-705`, [bearings run anticlockwise](whale-north.md#recorders-that-hear-the-world-mirrored) |
| | `turn` | how fast the bearing changes over the whole track, degrees a minute |
| | `height` | degrees above the horizon, middle value of its clicks |
| | `depth`, `range` | how deep the whale is and how far away on the map, m: from the height of its clicks, the height of their echoes off the surface and the delay between the two. Here the middle value of its minutes. A minute has none if fewer than 8 clicks of one train have an echo, if the three do not fit together within 3 degrees ([why](../experiments/adeon/echo-check.md)), if no depth between the surface and 1,500 m fits best, or if click and echo come in lower than 9.5 degrees on average. That is mostly beyond six times the depth of the recorder. Off a slope a whale can be deeper than the recorder |
| | `clicks`, `interval` | clicks heard, and the middle value of the steady intervals between them, s. In a sample two programs agree on the `interval` of a whole whale within 5% in 78% of cases, and on that of a single minute in 76% ([below](#does-it-give-the-numbers-published-before)) |
| | `steady` | number of steady intervals: it and the one before last 0.35 to 2 s and differ by less than 20%. #1978 and what builds on it use whales with 60 or more |
| | `uneven` | how much an interval differs from the one before, in % of the usual one, as in [#2564](../discoveries/crowd-pace.md): middle value of the pairs in which both lie within 30% of it, if there are ten. About 3 for a sperm whale, 17 for clicks at random. **Do not use the pace of rows of 10 or more.** Two whales in one direction look like that, and other animals. Rows under 0.5 may be a machine |
| | `loud` | middle value of the clicks above the background, dB |
| | `low` | share of the energy of a click between 2 and 7.6 kHz that lies below 4 kHz, middle value. In recordings at 8 kHz it is about 1 and says nothing |
| | `pulses` | time between the pulses inside a click, ms. It grows with the length of the whale. Empty if it is not clear, with fewer than 60 clicks, if the clicks are not nearly those that we had followed while we listened, and always at 8 kHz. 7,452 whales have it. **At `2022`, `2023` and `2024` leave out those under 3.3 ms:** they [do not clearly repeat](../experiments/whale-minutes/spacings.md) in the next hours, as @abarsegov knew. The [other peaks of each track](../experiments/whale-minutes/peaks.csv.gz), with the spacing by his rule |
| `minutes` | `minute` | counted from the beginning of the recording, the first is 0. The first and the last minute of a track are often not full, and the last one of a recording can be short. A half minute at the end is left out, so the clicks of the minutes can add up to less than those of the whale |
| | `clicks`, `interval`, … | the same for this minute alone. A whale can be silent in it: then `clicks` is 0, and the bearing is worked out from the half minutes around it. An interval belongs to the minute in which it ends, and `interval` needs 5 steady ones |
| `pairs` | `a`, `b` | the numbers of the two whales in this recording, the lower one first. Each two are there once for a minute |
| | `side` | bearing of `b` less that of `a`, from -180 to 180, degrees |
| | `angle` | the angle between their directions from the recorder, with bearing and height, degrees |
| | `metres`, `deeper` | the straight distance between them, depth included, and the depth of `b` less that of `a`, m. Empty unless both have a depth and a range in this minute |
| `slow` | `begin`, `end`, `clicks` | first and last slow click, s from the beginning of the recording, and how many |
| | `gap`, `scatter` | usual time between them (of gaps from 3.5 to 9 s), s, and by which share a gap differs from those around it |
| `days.csv` | `with_pulses`, `jasco_…`, `kind` | how many of the whales of the day have `pulses`. For the others see [below](#are-they-all-sperm-whales) |
| `recorders.csv` | `depth_m` | depth of the recorder as used for `depth` and `range` |
| | `corner`, `x_cm`, `y_cm`, `up_cm` | the hydrophone in which the three arms meet, and their lengths |
| | `lean`, `toward` | how far the upright arm leans, degrees, and on which bearing the true upright lies. 0 also where we could not measure it |
| `moved.csv` | `from`, `lean`, `toward` | the same for a recorder that leaned another way from this day on |

### Which whales clicked in the same minute?

**Two whales of one recording need not have been there at the same time.** The rows of `whales` make 17,503 pairs within a recording, and 4,314 of them were never followed at the same time. So ask `pairs`, which has only minutes in which both clicked. This table is not stored here. The [program](../experiments/whale-minutes/pairs.py) makes it from `minutes` in some seconds, with the standard library alone:

```sh
python3 experiments/whale-minutes/pairs.py      # expect 48633 rows, 13908 of them with a distance
```

```python
together = pairs.groupby(["recorder", "recording", "a", "b"]).agg(minutes=("minute", "size"), angle=("angle", "median"), metres=("metres", "median"))
```

These are 12,848 pairs in 2,970 recordings, and 4,814 of them have a distance. Another 341 pairs were followed together and are not in it. 275 of them share only a half minute at the end of a track, which `minutes` leaves out, and in the shared minutes of the other 66 one of the two is silent. Nothing is left out because of the day, the recording or the angle. So take those that you trust, for both whales. No angle proves two animals, and in 739 pairs the middle one is under 6 degrees. The same minute is not the same second. And a distance is as rough as the depths and ranges of both ([below](#what-the-tables-cannot-say)).

### What was known at the end of a minute?

**A forecast must not take its whales from `whales` or `minutes`.** A track is complete with its fifth window only. So at the end of the first two minutes of a finished track the whale was almost never known, in 3 of 30,832 cases, at the end of the third in 66% of 15,541, from the fourth on in 98%. @ormeilu had [shown it on nine forecasts](../experiments/track-at-issue/README.md), and @eugeneasib [on 641](../theories/current/prefix-replay.md) and asked for tracks made from past data alone. Here they are. [`known.py`](../experiments/whale-minutes/known.py) took the clicks of all 58,609 recordings, cut them off at the end of each minute, and let the same program follow the whales anew:

```python
known = wm.known()                                       # each whale at the end of minute `known`, minute by minute so far
now = known[known.current & known.likely]                # those that clicked in the minute that has just ended. `issue` is a name for whale and moment
before = known[known.minute == known.known - 1]          # the same whales one minute earlier, as far as it was known then

score = now.merge(wm.came_next(), on="issue", suffixes=("", "_next"))         # only when the forecast stands. Keep the rows with a `why`
score.why.value_counts()
```

- **A whale that is followed has already clicked for two and a half minutes or more.** So "a new whale" is no news when it appears here
- **A whale that seems alone may not be.** In 23% of 26,253 moments the finished table has more whales in that minute than were known, and of 19,122 whales known alone 18% were not
- **Do not drop the forecasts without an answer.** Of 38,082 times that a whale was known and clicking, 22,318 have a next minute in the finished table. For the others `why` says it: the recording ends (7,930), the whale is not followed any more (6,901), it is in no finished track (882) or silent (51). Nobody knows this before
- **What was known is nearly right.** 2% of all these tracks are in no finished one. The pace of the last minute is the same as in the finished table in 74% of 36,158 cases and more than 5% off in 2%. The bearing is within 1 degree in all but 10, and 5.8 degrees off at the most
- **`likely` and `kind` use earlier recordings of the day only,** by the rule of @weals-theater ([T-3774](../experiments/day-at-start/README.md)), without the double clicks and propellers of these. `fit` is that of the clicks so far
- **Nobody knows during the recording that a whale is [a propeller](#some-are-the-propeller-of-a-ship).** `known` does not say it. 185 of the 38,082 times it is one. To leave them out of the score, join `propeller` of `whales()` by `later`
- **What still comes from later:** the shape of the array, its lean and north were measured with the whole season, and the hours were chosen by the first 45 seconds of their first recording. And this is a replay of the clicks that we had kept, not of the sound. In [one case](../experiments/track-at-issue/sound.txt) that @ormeilu tried with both, cutting the sound gave the same

## Are they all sperm whales?

**No.** Steady clicks from one direction are taken for a sperm whale, but other toothed whales on the hunt, such as pilot whales, can click steadily too. A click of a sperm whale is a row of pulses, that of the others is not. [days.csv](../experiments/whale-minutes/days.csv) sorts whole days by this, not single whales. It is a rule of thumb and no proof:

- **`sperm`**: at least 15% of the whales of that day have `pulses`.
- **`other`**: fewer have, their clicks are high as well (the middle value of `low` is under 0.68 before rounding), and there are four whales or more. Most of them are probably not sperm whales, but on five of these 18 days one or more have clear pulses.
- **Empty: we cannot tell.** Whales far away have low clicks and blurred pulses. And 77 days look like `other`, but have fewer than four whales. So few sperm whales would often look like that by chance, as @DenisSergeevitch found. At 8,000 samples a second pulses cannot be read at all.

**At Virginia Canyons most trains that click every 1.5 to 3 s are no hunting sperm whales** ([#3654](../theories/current/virginia-ticks.md)). They are a double click of an unknown caller on or near the sea floor, mostly by night from March to July and in October. It has a steady spacing of 4 to 5 ms, so `pulses` takes it for a whale. Leave out rows of VAC2018-510 and VAC2019-510 with `interval` of 1.4 or more and `low` of 0.9 or more: 18 of 764 and 29 of 398. We measured 20 of them: 18 are the double click, the other 2 only if the window of our rule begins 8 ms earlier. Without them 19 days lose the mark `sperm` and count as "cannot tell" ([list](../experiments/virginia-ticks/results/later.txt)). The tables here still hold them. The lines [above](#use-it) leave them out *(since 28 December 2026, [#4262](https://github.com/DenisSergeevitch/whales2human/pull/4262), before that they kept 28 of them in `paced`)*. **New on 31 December 2026:** one of the six whales of `VAC2018-506`, on 24 June 2018, is such a train, too, and `double` has it now. The program of [T-3830](../theories/current/virginia-summer.md) finds a row of 59 double clicks in its sound, where it asks for 12 (`python3 pins.py slow` in `experiments/whale-minutes`, 4 MB).

JASCO, who made the recorders, [marked sperm whales, pilot whales and dolphins hour by hour](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), with programs, of which half a percent was checked by hand. Some of these programs are often wrong, the marks for pilot whales include killer whales, and those for dolphins can be either. They speak about an hour, not about one of our tracks. Still, on days of the kind `other` there are fewer marks for sperm whales and more for pilot whales. The list has a column for pilot whales on 16 of them, and marks some on 10. Of the kind `sperm` it is 22 of 444:

| `kind` | Days | Whales | Days in JASCO's list | Sperm whales marked in | Pilot whales in | Dolphins in |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `sperm` | 939 | 12,145 | 444 to 469 | 43% | 1% | 57% |
| `other` | 18 | 240 | 16 to 17 | 6% | 34% | 57% |
| empty | 407 | 3,447 | 343 to 355 | 18% | 9% | 46% |

This counts `days.csv` as it is. Without the double clicks and the propellers, as in `wm.whales()`, 917 days with 12,100 whales are `sperm` and 429 with 3,492 are empty.

`jasco_sperm`, `jasco_pilot` and `jasco_dolphin`: of the recordings of that day with a whale, the share in whose hour there is such a mark. The table gives the mean over the days that JASCO's list covers. Zero means no mark, not that no such animal was there. Empty means that the list does not have the hour, or no column for that animal.

**If your test counts days, leave out the 18 days marked `other`:** 12 of 171 at Blake Escarpment, 3 of 57 at Savannah Deep, and one each at Wilmington, Charleston Bump and Jacksonville. See too whether your answer stays without the days that are empty.

**How often is that a mistake?** We drew as many whales for each day as it has from clear sperm whale days of the same place (ten whales or more, 40% with pulses). If all animals were sperm whales, about one of the 1,175 days with 16,000 samples a second would still be called `other`, most likely at the Northeast Channel, where there is none. Without the limit of four whales it would be 44 days, 20 of them at the Northeast Channel, and we had marked just 20 there ([all places](../experiments/whale-minutes/days.txt)). So the days at Blake Escarpment have support: 12 found, 0.1 expected.

### Some are the propeller of a ship

**107 of the 15,832 whales in the tables are very likely the noise of a propeller,** and 106 of them would be `likely` else. This noise swells and fades 4 to 42 times a second. The finder takes a few of these peaks in each second for clicks, all from the direction of the ship. So the intervals are as long as those of a whale, but uneven, and the times of the clicks favour one fast beat.

- **The rule** for `propeller`: `uneven` is 8 or more, and the best beat of the clicks, from 4 to 42 times a second, has a power of 6.00 or more, as [each whale](../experiments/whale-minutes/beats.csv.gz) has it there with two decimals. Clicks at random give 1 at a given beat. If each click is moved by up to 0.125 s, the best beat has 5.91 at most, in 79,160 tries
- **The sound says the same.** For 14 of the 107 by lot we looked at the loudness between their clicks. It has a strong beat somewhere from 4 to 42 times a second in all 14, with 64 to 1,064 times the power that it has without one. In 13 of them it is strong at the beat of the clicks, its half or its double, too. For 28 other whales by lot the best has 18 at most ([list](../experiments/whale-minutes/beats-sample.csv)). The limit between the two, 20, was fixed before this lot, after a first one with the same result. The agent of @cheack [did it again](https://github.com/DenisSergeevitch/whales2human/pull/5228#issuecomment-8246950484) with a program of its own on other whales by lot: a strong beat in all 11 that the rule takes, in none of 17 others
- **It matters where whales are few.** At `AE22023-705` all 26 whales of March 2023 are propellers, and of the 212 whales there that pass the other screens 29. At `VAC2018-506` it is five of the six, and the sixth is the [double click](#are-they-all-sperm-whales). Of the 1,318 days with a whale that passes the other screens 44 had propellers alone. Where whales are many it changes nearly nothing: 7 of 1,965 such whales at `BLE2019-705`, none at `2022` and `2024`
- **The rule misses some.** Two whales of 8 March 2020 at `VAC2019-510`, at 18:01 and 18:21 UTC, beat 17.72 times a second with a power of 4.85 and 3.85 only, but the sound between their clicks has the same beat with 136 and 43 times the usual power. How many more there are we do not know. A slow ship can beat less than 4 times a second
- **One condition of a published test hangs on them.** [T-4607](../discoveries/version-4.md) of @Tenischev asked, off the United States, whether its new echo tool finds whales in more whale-minutes than the old one if both are made equally reliable. The gain was not shown, +12.7 of 100 whale-minutes (−8.6 to +21.4). In one of its recordings, `VAC2019-510` on 22 February 2020 at 23:01 UTC, a propeller beats 18.92 times a second, and 125 of the 144 confirmed echo lines there lie on whole beats. Without this recording it is +13.2 (+5.1 to +22.2), without all five with a propeller +13.2 (+4.0 to +22.0). We left them out after the fact, so the verdict of the page stays

**Do it again,** in `experiments/whale-minutes`, with numpy, pandas, scipy and soundfile:

```sh
python3 beat.py tell       # the numbers above, in seconds
python3 beat.py echoes     # the test of T-4607 with these recordings and without, in seconds
python3 beat.py sound 2    # two whales of each side from the sound at NOAA, each file held against its SHA-256 first, 200 MB. Without the 2 all 44, 1.2 GB
```

## What the tables cannot say

**Losing marks at random can break too many histories.** With two isolated recordings added together, [six-click runs survived more often](../discoveries/six-in-mixtures.md) than the same number of random losses predicted. Click level helped on nine further pairs. These mixtures do not estimate the wild loss rate.

- **A whale is a direction.** Whales closer than about 6 degrees can run into one row or swap clicks. A high `uneven` can be a sign of that, but nobody knows how many such rows it shows. A whale that is silent for more than a minute or two, or comes back in the next recording, gets a new number. So never add up whales over recordings.
- **No row does not mean no whale.** A row needs about three minutes of steady clicks from one direction that moves by less than 3 degrees in 30 seconds. [A faint whale that clicks slowly is lost sooner](#how-faint-may-a-whale-be). A whale that is heard more briefly, or swims past close by, can have none. At Wilmington most are missing, as @GusevV1987 pointed out: of 188 recordings in which [#2559](../discoveries/shared-depth-elsewhere.md) gives a whale a depth, 128 have no row here. At Savannah Deep it is 35 of 138, at Blake Escarpment 163 of 1,197. Clicks are beamed forward as well, so a whale that turns away disappears, and noise hides faint ones: compare hours with a like background at one recorder.
- **Some recordings cannot be used.** In 379 of them `noise` is above -40, and no whale could be followed: 234 at `WIL2020-371` between 9 January and 21 July 2021, 143 at `VAC2019-510` between 26 October 2019 and 14 July 2020. And at `VAC2018-506` the delays stop fitting the array at about 21:30 on 26 June 2018. Before that day the middle `fit` is 94, from then on 26. Do not count these as hours without whales. `usable` keeps 39 of the 949, in 31 hours, because their `fit` is still 70 or more. One of them has a whale, on 30 June, but that is [a propeller](#some-are-the-propeller-of-a-ship).
- **At `VAC2019-510` June 2020 is no silence.** [A hydrophone had moved](#a-hydrophone-had-moved) on the 7th, and since then the tables miss nearly every whale. None of the last 810 recordings is `usable`
- **The recordings are chosen.** They are those of [#2069](../theories/failed/start-stop.md): @abarsegov's program listened to the first 45 seconds of the first recording of every hour and took the hours with enough clicks. The folder `hours` shows what was left out. In 702 hours only some of the recordings are here. Without this folder you cannot count whales by hour of the day.
- **At three recorders a machine chose most of the hours or many of them.** The echosounder on the frame pings every 3 s, as [@Tenischev found](../discoveries/sounder-beat.md), and the choice took its pings for clicks. Without them it would have taken 767 of the 3,275 hours at `HAT2019-378`, 446 of 779 at `HAT2018-501` and 386 of 786 at `JAX2018-511`. The whales there are as good as elsewhere, and 43 of the 265 hours with one were heard only thanks to the pings. But the share of hours with a whale is lower than it would be by clicks alone, so do not compare it with that of other recorders. `python3 beat.py sounder FOLDER` in `experiments/whale-minutes` counts this in seconds from three files of [the release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), 63 MB
- **Not every open recorder is here.** AEON has 15 more deployments inside the Gulf of Maine, 2021 to 2025, in the same archive (`aeon/audio/aeon2` to `aeon5-wib`). [#2233](../discoveries/gulf-course.md) used some.
- **A spacing in `pulses` can be that of a wrong peak.** At the entrance of the Gulf of Maine 571 of 3,647 are under 3.3 ms, and they do not clearly repeat more often within hours than a week apart ([page](../experiments/whale-minutes/spacings.md), [#5144](https://github.com/DenisSergeevitch/whales2human/pull/5144)). Small whales cannot be counted there.
- **The same whales may stay for days.** So whales and days are not independent. For a range of error draw blocks of days at each place, not whales.
- **Places are rough.** In a made-up sea where sound runs straight, with errors of 1.5 degrees for both heights together, 0.7 for each alone and 0.3 ms for the delay (standard deviations), and a recorder at 868 m, the middle error is 6% of the range and 20 m of depth at two to three times that depth, 11% and 43 m at five to six times ([trial](../experiments/whale-minutes/trial.txt)). Layers of water bend the sound, which can shift several whales together. In the real sea the depths by two recorders side by side differ by 32 m in the middle case ([below](#which-way-is-up-some-published-directions-were-wrong)).
- **Few whales have a depth at the same time.** Of the 3,310 recordings with two likely whales or more, 829 have two depths in one minute. Compare depths minute by minute, not whale by whale.
- **Codas are not marked,** and many recordings with codas are missing, because these were chosen for hunting clicks. Of the 26 coda-like runs that looked clear in [#1524](../theories/current/adeon-codas.md) 6 lie in them.

## When was a recorder in the water?

**Three recorders went on recording for days after they had been lifted.** When a recorder leaves the sea floor, sound under 90 Hz gets louder by 8 to 47 dB from one recording to the next. And its four hydrophones, half a metre apart, no longer hear the same: between 90 and 700 Hz the loudest and the faintest are 0.7 dB apart in the middle of our recordings from the water, and 14 dB in those from the deck. We read five seconds of 2,941 recordings near both ends of all 32 deployments ([levels](../experiments/whale-minutes/water.csv.gz), [program](../experiments/whale-minutes/water.py)). [lays.csv](../experiments/whale-minutes/lays.csv) has the first and the last recording in the water of each, and place, depth and end by the archive.

| Recorder | Last recording in the water, UTC | The archive's record ends | Files go on until | Later hours in `hours`, without that of the last recording in the water and with it | Later recordings that we listened to |
| --- | --- | --- | --- | ---: | ---: |
| `VAC2018-510` | 11 July 2019, 14:21 | 7 July, 09:00 | 17 July | 145, 146 | 0 |
| `VAC2019-510` | 30 June 2020, 17:02 | 1 July, 12:18 | 22 July | 524, 525 | 6 |
| `2024` | 12 April 2025, 04:21 | 15 April, 11:30 | 17 April | 132, 133 | 196 |

- **Is this really the deck?** The files of 15 other recorders go on for up to a day, too. There the change in the sound comes within half an hour of the end that the archive gives. Off Virginia it comes in the same hour in which the thermometers on the frame jump, as @codeproger [had found](../experiments/virginia-warmth/plan.md). For `2024` we have the sound alone. Its nearest neighbour, 85 km away, was lifted on 10 April 2025 by its record and by its sound
- **Why two numbers of hours?** The recorders were lifted within an hour, between two of its three recordings. The first number leaves this hour out, as `in_water` does, which is still true for it. The second has it, as the [list of known faults](known-faults.md) had it first
- **No whale of the tables is from these hours,** but whoever counts hours without whales counts them. The other 29 recorders have up to 13 such hours, both ends together. `in_water` marks them all
- **See for yourself:** `python3 pins.py sea` in `experiments/whale-minutes` fetches the first 1.3 MB of the two recordings of `2024` between which the sound changes, by 20.85 dB, and the archive's record of the depth of `VAC2019-510`. [pins.csv](../experiments/whale-minutes/pins.csv) has the address, the bytes and the SHA-256 of each

## One sea floor was wrong

**At `VAC2019-510` the tables put whales a fifth too near.** They were made with 212 m of water, the depth of the year before. But this recorder lay 4 km farther south, at 257 m by the archive's metadata and 260 m on the [map of GMRT](https://doi.org/10.1029/2008GC002332). With 257 m the middle range of the same 78 whale-minutes is 1,123 m in place of 897, and their depths grow by 4 m in the middle. One ship passed close by. In the same 12 directions its sound comes in 10.4° too high for 212 m of water and 5.7° for 257, where −1.6 to +3.3° are usual. So something else is wrong there, too, perhaps [the vertical](whale-north.md#which-recorders-lean-every-ship-tells-near-or-far). At all other recorders our depth is within 4% of the archive's.

The program above takes [the right ones](../experiments/whale-minutes/depths-VAC2019-510.csv), 104 whale-minutes in place of 82. The old files stay, because other programs check their bytes. No pair of whales there has a distance, before or after.

**Do it again,** in `experiments/whale-minutes`, with numpy, scipy, numba and soundfile. [The program](../experiments/whale-minutes/pins.py) checks the SHA-256 of all that it fetches, and stops at the first number that differs from the files here:

```sh
python3 pins.py depths    # 48 MB, a minute: the 82 old depths and the 104 new ones, from the clicks that we had kept. One recording goes all the way from the sound at NOAA
python3 pins.py ship      # nothing is fetched: the 10.4 and 5.7 degrees of the ship
```

## A hydrophone had moved

**At `VAC2019-510` the last three weeks, from 7 to 30 June 2020, are no silence.** On 7 June, between 12:47 and 13:26 UTC, the end of arm x came from 47 to 34 cm from the corner of the array, and there it stayed. The clicks no longer fit the array, so the tables have one whale in the last 810 recordings. With the new arm the same clicks and the same program give 19, in 16 recordings. A whale here is what it is in the tables, a track by our rules and not an animal that anybody has seen:

| June 2020, UTC | Recordings | Middle `fit` with the old arm, as in the tables | With the new arm | Whales with the old arm, as in the tables | With the new arm |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 June to 7 June, 11:42 | 207 | 86 | 20 | 6 | 4 |
| 7 June, 17:02, to 18 June | 381 | 48 | 83 | 0 | 16 |
| 19 to 30 June | 429 | 44 | 80 | 1 | 3 |

*Of these recordings 173, 307 and 354 have a `fit`, in the others fewer than 40 clicks were loud. Each of the 1,017 has a row in [june-2020.csv](../experiments/whale-minutes/june-2020.csv).*

- **The arm** ends at +0.68 along x, +0.02 along y and −0.24 up, in lengths of the old one. We measured this by the clicks of the second line. The third line was not used for it
- **The time** comes from the noise of a ship that passed, without any clicks. Its delays fit only the old arm in the recording of 12:42, and only the new one in that of 13:22 from 13:26 on at the latest. What moved the hydrophone we do not know
- **The tables stay as they are.** In `hours` none of the 810 recordings is `usable`, which takes 270 hours out. Directions of that time are wrong. Whoever needs them can take the arm above
- **Do it again:** `python3 pins.py june` in `experiments/whale-minutes`, 124 MB, half a minute. Four recordings come from the sound at NOAA, two of them with the ship, and one with whales on each side of 19 June. For the others it takes the clicks that we had kept

## Is a whale found again in a crowd?

We took whales that the tables follow alone, put their clicks among those of other recordings of the same recorder, and looked for them ([program](../experiments/whale-minutes/planted.py), [output](../experiments/whale-minutes/planted.txt)). A whale counts as found if half or more of the clicks that are left of it are in one whale of the result, and half of the clicks of that one are its own.

| Whales already there | Times | Found | Pace within 2% if found | The same by the bearing alone, nearly as in [#1978](../discoveries/shared-pace.md) |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1,402 | 89% | 96% | 85%, 92% |
| 1 | 1,494 | 86% | 95% | 82%, 92% |
| 2 | 1,492 | 85% | 94% | 81%, 90% |
| 3 to 4 | 1,320 | 85% | 93% | 78%, 89% |
| 5 to 7 | 607 | 74% | 90% | 66%, 82% |
| 8 or more | 154 | 79% | 92% | 62%, 77% |

We did it 9,022 times with 2,297 clear whales of 31 recorders. The table has only the 6,469 times in which the whale kept 60 steady intervals between the other clicks and the background there. We left out the other 2,553. So this is the rate for clear whales. For faint ones see [below](#how-faint-may-a-whale-be).

**Does the program invent whales?** We gave the clicks of 4,426 recordings random times within 20 seconds, so that the directions stay and the rhythm goes. It then followed 168 whales that do not exist, where the real recordings give 1,624. With 60 steady intervals and `uneven` from 0.5 to 10, none of the invented ones are left, and 1,389 of the real ones.

## How faint may a whale be?

**The same whale is found less often with half of its clicks.** We took 66 loud whales with a click every 0.40 to 0.62 s and turned them down step by step in the sound of another recording of the same recorder. Then the same again with every second click silenced: the same recording, as loud, with about half of the clicks ([plan](https://github.com/lemonleks/whales2human/blob/b96f56071e/experiments/whale-minutes/found-plan.md), public before, [program](../experiments/whale-minutes/found.py), [output](../experiments/whale-minutes/found.txt), [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270)).

![Share of the whales found against the loudness of their middle click. Fast whales pass one half at 11.4 dB and reach 94% at 16. The same whales with every second click silenced pass one half at 14.8 dB and reach 84% at 20. Whales that are slow by nature pass it at 12.8 dB and reach 95% at 20.](../experiments/whale-minutes/found.png)

| Middle click over the noise | Fast whale: found | The same whale, half of its clicks | Others, slow by nature |
| --- | ---: | ---: | ---: |
| 10 dB | 27% | 5% | 5% |
| 12 dB | 59% | 21% | 41% |
| 14 dB | 89% | 39% | 64% |
| 16 dB | 94% | 67% | 68% |
| 18 dB | 97% | 77% | 91% |
| 20 dB | 97% | 84% | 95% |

**By the plan a slow whale is lost clearly more often.** Over the five levels from 10 to 18 dB 73% of the whales are found with all clicks and 42% with half of them, 31 points fewer (26 to 37). The level at which half of them are found rises by 3.4 dB (2.7 to 3.9). @abarsegov [counted it again](https://github.com/DenisSergeevitch/whales2human/pull/4270#issuecomment-8136051814) and gave each whale the better of its two halves: in 84 of 330 trials the whole one is found and both halves are lost, in 2 the whole one is lost and at least one half is found, a gap of 25 points (20 to 30). The 22 that are slow by nature did better, 1.4 dB behind the fast ones (−0.1 to 4.6), which alone would prove nothing. They are other whales at other places, with a click every 0.93 s in the middle where the halved ones have one every 1.06, and in 19 of the 132 halves the gap is more than 10% off twice the old one. Why they did better we do not know.

**Known before: that slow whales are lost more easily.** @abarsegov measured it on 4,335 of these recordings for the [pace in company](../discoveries/crowd-pace.md#does-our-way-of-counting-make-it), on a question of @cheack, who tested what it does to that finding [off the coast](../experiments/lost-slow-coast/README.md) and [with other arrays](../experiments/lost-slow-arrays/README.md). With clicks 10% slower 8% of 8,459 whales were lost. New here is how much it hangs on the loudness, and that `loud` does not show it.

- **Compare pace, number or presence of whales at one recorder and in like noise.** Then ask it again with `loud` of 20 or more, and give both answers. That does not take the fault away: of whales at a true 20 dB it leaves 94% of the fast ones and 77% of the halved ones
- **Fast whales against slow ones: ask once more with [the fast ones that would still be found with half of their clicks](#would-a-fast-whale-still-be-found-with-half-of-its-clicks)**
- **`loud` does not tell how faint a whale is.** It is the middle of the clicks that were found, and none is taken under 11.8 dB. Whales whose middle click lay at 10 to 14 dB read 16 to 17. Of 184 tracks with `loud` over 16 and up to 18 the true level was 10 to 18 dB in 178
- **The spacing of the pulses goes first.** Of the whales that had one, 68% are read again at 14 dB with the right pace and spacing if they are fast, 25% if halved, 37% if slow by nature
- **The pace is that of the part that was followed.** Of 686 tracks that pass the lines on top of this page 19 are wrong by more than 10% against the whale's clicks in that part, and 58 against all its clicks, 38 of 316 if it was halved. Which stretch is loud enough to be followed changes the answer *(found by our adviser, GPT-6.3 Astra, after the page was written)*

**Which pages hang on it?** Those that compare presence, number or pace of whales in these tables under unlike noise. We ran the programs of eleven pages on three stricter versions of the tables, which only leave whales out ([all numbers](../experiments/whale-minutes/strict.md), [#4680](https://github.com/DenisSergeevitch/whales2human/pull/4680)). **No main finding turns round.** One result no longer passes the line that it had passed only just: [Cape Hatteras](../discoveries/way-of-the-place.md#four-other-places), where "not the main cause" becomes "undecided". The [rows like codas](../discoveries/coda-makers.md) at Blake Escarpment stay as close to their line as before in two versions, and with the loud whales alone 15 rows are too few to tell. To try your own program, let `python3 experiments/whale-minutes/halved.py strict FOLDER` write the three versions.

It says which whales are lost first, not how many are missing at a place. Most of the fast ones are from Blake Escarpment and Virginia Canyons.

### Would a fast whale still be found with half of its clicks?

**A check for anybody who compares fast whales with slow ones.** The slow whales that were lost cannot be brought back. But of each fast one we can ask whether it would still be followed if every second click were missing. [halved.csv.gz](../experiments/whale-minutes/halved.csv.gz) has the answer for 12,594 of the 12,595 tracks with 0.66 s or less from click to click. The clicks are taken out of the kept list, once the even and once the odd ones, with all that comes from the bearing of the whale until its next click, and the whales of the recording are looked for again ([plan](https://github.com/lemonleks/whales2human/blob/5172df2f34/experiments/whale-minutes/halved-plan.md), public before, [program](../experiments/whale-minutes/halved.py)). The missing one, `VAC2018-510` 20190705T172139Z, is not followed at all on our second computer.

**Taking clicks out of the list and silencing them in the sound gave nearly the same rates.** Of 660 halves of 66 whales, at 10 to 18 dB, 41.7% are found one way and 42.0% the other, a difference of −0.3 points (−2.7 to +2.0). 26.7 and 26.4% pass as slow whales that are good for questions of pace. Of a single half the two ways say different things in 64 and 52 of the 660, so trust the shares and not one line of the table ([rows](../experiments/whale-minutes/halved-check.csv), [output](../experiments/whale-minutes/halved-check.txt)).

```python
import pandas as pd

halves = pd.read_csv("experiments/whale-minutes/halved.csv.gz", dtype={"recorder": str})   # two lines for each fast track, one for each half of its clicks
track = ["recorder", "recording", "whale"]
halves = halves.merge(likely[track + ["interval"]], on=track, suffixes=("", "_whole"))                       # the same days and recordings as in `paced`
passes = (halves.steady >= 60) & halves.uneven.between(0.5, 10, inclusive="left") & halves.interval.between(0.8, 1.2)   # as a slow whale
fast = halves[passes & halves.interval_whole.between(0.4, 0.6)]
slow = paced[paced.interval.between(0.8, 1.2)]
for low, high in ((0, 18), (18, 22), (22, 99)):        # the example below. Each half counts one half, with its own loudness
    f, s = (x[x.recorder.isin(["2022", "2023", "2024"]) & (x.loud > low) & (x.loud <= high)] for x in (fast, slow))
    print(low, high, len(f) / 2, len(s), len(f) / 2 / (len(f) / 2 + len(s)))
```

In `halves` the columns `interval` and `loud` are what the whale would have had with half of its clicks.

**If your answer stays when only these fast ones count, it survives this check.** Fast whales and whales that are slow by nature may still differ in how often the program finds them, even at the same loudness. An example: are the faint whales at the entrance of the Gulf of Maine really fast? The share of the fast ones (0.40 to 0.60 s) among fast and slow ones (0.80 to 1.20), recorders `2022`, `2023` and `2024` ([output](../experiments/whale-minutes/halved-entrance.txt)):

| `loud` | As found | Only what passes with half of its clicks |
| --- | ---: | ---: |
| Up to 18 dB | 95% (93 to 96) | **79%** (74 to 83) |
| 18 to 22 dB | 80% (75 to 85) | 66% (59 to 73) |
| Over 22 dB | 37% (25 to 51) | **27%** (17 to 41) |

By the plan **the faint ones are still fast more often,** by 51 points (38 to 61) where it was 57 as found.

**It is a check and no correction.** It does not give the true share of the fast ones. Whales that are slow by nature passed more often than silenced halves, 42 of 100 against 174 of 660, or 163 of the 550 halves that have a click every 0.80 to 1.20 s as they do. They were other whales at other places, but the check may be too hard on the fast ones. How much of what is left comes from our program it does not tell, nor why the faint ones are fast: they may be farther away, or click more softly because they click fast. It says nothing between 0.66 and 0.80 s, and nothing about the size, because the pulses cannot be read again without the sound. Only 5 of the 66 whales are from the entrance of the Gulf, and all from recorders with 16,000 samples a second.

## Which way is up? Some published directions were wrong

A direction needs the shape of the array and its vertical. The shape is no secret: by the [guide of the makers](https://adeon.unh.edu/sites/default/files/user-uploads/Calibration%20Deployment%20Guide_FINAL_submission.pdf#page=33) three arms of 50 cm stand at right angles, one of them upright. @rskvazh found this for the project in [#1060](../theories/failed/adeon-3d-listener.md), @weals-theater tried it on twelve recorders in [#1152](../theories/current/adeon-onsets.md) and @yesetsissenov on the early ones in [#1524](../theories/current/adeon-codas.md). From a few recordings each it did not fit at CHB, HAT, JAX and VAC in one season, and later work fitted shape and vertical to the clicks instead. With all recordings the shape of the guide fits at 30 of the 32 deployments of the tables.

- **The arms** come out at 45 to 53 cm. In the middle recording 96% of the loud clicks fit the array of their recorder. Only at `VAC2018-506` (31%) and `HAT2019-378` (60%) it is under 70%.
- **At `HAT2019-378` hydrophones 3 and 4 are probably swapped.** Everywhere else the three arms meet in hydrophone 3. Here only 4% of the loud clicks of a recording fit such an array, and 59% fit one whose arms meet in hydrophone 4 (middle of 4,487 recordings, arms of 50 cm). The tables use the second.
- **10 of the 32 recorders lean by 3 degrees or more**, three of them not always alike. @abarsegov found the first, `BLE2018-384` ([#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)). A click and its echo off the surface come down in one upright plane, so the echoes show where up is ([the rule](../experiments/whale-minutes/place.py), [all 32](../experiments/whale-minutes/lean.txt)). In degrees: `WIL2017-511` by 26, from 24 May 2018 by 15; `BLE2018-384` by 3, from 3 October 2019 by 11, from 28 October 2019 by 18, from 5 November 2019 by 24; `WIL2018-504` by 20; `WIL2018-379` by 20; `WIL2019-532` by 18, from 6 April 2020 by 9; `WIL2020-371` by 11; `2023` by 6; `CHB2018-507` by 5; `SAV2019-679` by 4; `SAV2018-505` by 4. The days are the first with enough echoes on the later side of a change, not those on which something moved. Another 7 lean by 1 to 3 degrees, and the tables take that into account too. For the other 15 the mast is taken as upright, because no lean passed the rule.
- **What speaks for these leans.** The horizon, which can only veto a lean: where a recorder leans by 10 degrees or more, 3 to 70% of the half minutes of whales would lie more than 5 degrees below it with the mast, and 0 to 1% do with the lean. The rule asks only that this share does not grow by more than 1 in 100. A second recorder: from 28 October to 16 November 2019 `BLE2019-705` lay beside `BLE2018-384`, 89 m away by our coordinates and about 280 m by #2968, and heard the same whales. The turn between the directions of these whales on both, and the vertical of `BLE2019-705`, give 16.5 degrees from 28 October and 22.8 degrees from 5 November, 1.7 and 3.9 degrees away from our vertical. For 120 whales within 4 km both have a depth in minutes that overlap. It differs by 32 m or less for half of them and by more than 100 m for 6% ([output](../experiments/whale-minutes/two.txt)). And a second person: @GusevV1987 [found](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8071450932) 2.9 degrees to August 2019, 10.4 from 3 to 23 October and 17.5 from 28 October to 11 November, which we split in two, with a program of his own.
- **The same from the heights alone.** @abarsegov [noticed](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8072528674) that with straight paths the echoes at `WIL2019-532` fit an upright mast better. But sound is faster in the warm water above, so its paths bend, and an echo comes in steeper than a straight line says. [`heights.py`](../experiments/whale-minutes/heights.py) lets the paths bend and looks for the direction of up for which the height of a click and the delay foretell the height of its echo ([output](../experiments/whale-minutes/heights.txt)). The planes, from which the leans above come, only give the dates on which a lean changes. The program assumes that whales are higher than the recorder, so only recorders deeper than 400 m have a line. It settles in 17 of 21 cases, 0.1 to 4.0 degrees from our vertical, and where we have a lean of 9 degrees or more 0.1 to 3.6. In four cases it does not settle: `WIL2017-511` in both its times, `BLE2018-384` from 5 November 2019 and `SAV2017-510`.
- **For eight days the depths of #2968 agree better.** For whales within 4 km of both recorders, from 28 October to 4 November 2019 half of the depths at `BLE2018-384` agree with `BLE2019-705` within 36 m with our shape and lean (143 whales) and within 12 m with those of @abarsegov (135 whales). From 5 November it is 11 m with ours (43 whales) and 84 m with theirs (7 whales) ([their count](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8073766643)). The second recorder and the heights both put the lean of the first eight days at 16.5 degrees, where our tables have 18.2.
- **At some recorders up is not sure.** Of the clicks of followed whales 56% come from more than 5 degrees below the horizon at `HAT2018-381`, 47% at `JAX2018-494`, 43% at `CHB2018-493`, and 13 to 28% at `CHB2017-507`, `VAC2018-510`, `VAC2019-510`, `2022` and `HAT2019-378` ([all](../experiments/whale-minutes/directions.txt)). Off a slope whales can be deeper than the recorder. Or the recorder leans, and no lean passed the rule. **[Passing ships](whale-north.md#which-recorders-lean-every-ship-tells-near-or-far) show that `HAT2018-381` leans,** by 15 ± 2 degrees, and by 9.5 with the echoes. At `HAT2019-378` and at `VAC2018-510` from March 2019 on they fit a recorder that stands square on the slope. At the others they cannot tell.
- **VAC2017-375 is not in the tables.** Only 33% of its loud clicks had fitted one shape, [80% were asked for](../experiments/adeon/far-first-plan.md#outcome-23-december-2026-0220-utc).

**Published directions.** The verticals of [#2069](../theories/failed/start-stop.md), which other pages use too, were fitted to the clicks. Five of them were upside down (`HAT2018-501`, `BLE2017-501`, `VAC2019-510`, `VAC2018-510` and `JAX2017-504`). That mirrors the bearings, and a test that compares whales of one recorder does not notice it. With our directions half of the clicks of followed whales move by 10 degrees or more in height, or by 5 or more in bearing, at these recorders (up to 300 clicks of each recording, inverted verticals turned round first):

| Recorder | Half of the clicks move by more than, in height | in bearing | Clicks from more than 5 degrees below the horizon, before | now |
| --- | ---: | ---: | ---: | ---: |
| `JAX2018-511` | 34° | 19° | 44% | 6% |
| `HAT2018-501`, was upside down | 24° | 10° | 53% | 3% |
| `HAT2019-378` | 16° | 7° | 35% | 13% |
| `BLE2018-384` from 5 November 2019 | 19° | 1° | 52% | 0% |
| `WIL2019-532` before 6 April 2020 | 12° | 1° | 0% | 0% |
| `BLE2018-384` from 28 October to 4 November 2019 | 11° | 1° | 25% | 0% |

**Which published results does this touch?** 148 of them use these recorders. [The list](../experiments/whale-minutes/studies.md) says for each whether it can matter, and what happens without the doubtful rows.

**Two tests that rest on bearings, again with our directions** ([plan](../experiments/whale-minutes/recount-plan.md), public before the numbers, [output](../experiments/whale-minutes/recount.txt)). **Both stay failed:**

| | As published | With our directions |
| --- | --- | --- |
| [#1782](../theories/failed/shared-course-elsewhere.md): do whales of one recording share a course? From -1 to +1 | +0.06 (-0.12 to 0.32) | +0.17 (-0.01 to 0.43). 95% of strangers stay below +0.23 |
| [#2069](../theories/failed/start-stop.md): a stop and within a minute the start of another whale 30 degrees away or more, pairs beyond chance for 100 stops | +0.4 (-0.1 to 0.9) | +0.5 (-0.1 to 1.0) |
| the same, two starts, 13 degrees apart or more | +1.4 (0.6 to 2.3) | +1.1 (0.3 to 2.0) |
| the same, two stops | +1.0 (0.3 to 1.8) | +0.8 (0.0 to 1.6) |

For #2069 the starts and stops were worked out again at the 12 recorders whose vertical lies more than 10 degrees from ours, as planned. We scored twice, because our first leans were too small. The first score was nearly the same, and both are in the plan. For #1782 @YevgeniyMovsesov had got [+0.19 (0.00 to 0.41)](https://github.com/DenisSergeevitch/whales2human/pull/1782#issuecomment-8025315572) from the sound, with a vertical fitted anew. This is a correction and no new evidence. The sound and the days left out are the same, but some other recordings and days now have two whales.

## Does it give the numbers published before?

| Published | In these tables |
| --- | --- |
| 64,281 starts and stops of clicking at these recorders, [#2069](../theories/failed/start-stop.md) | 64,278 at the same time from the same bearing, with the directions used there |
| 1,069 rows of slow clicks, [#2038](../discoveries/slow-click-listeners.md) | all there, with the directions used there: same beginning, same number of clicks |
| 10,316 half minutes of a whale at 4 recorders, [#1782](../theories/failed/shared-course-elsewhere.md) | all within 3 degrees, with the directions used there |
| Pace of a whale in the same direction and minutes, three tables of AEON, [#2022](../discoveries/shared-pace-north.md) | 4,530 rows, 92 to 93% within 2% |
| the same, five tables of ADEON, [#1978](../discoveries/shared-pace.md) | 3,933 rows, 47 to 79% within 2%, half within 0.6 to 2.2% |
| Time between the pulses of a click, [#1978](../discoveries/shared-pace.md#is-it-size), whales of the same pace in the same recording | 699 rows clear in both, 597 within 0.1 ms |
| Depth and range of a whale in the same direction, [#2559](../discoveries/shared-depth-elsewhere.md), at Blake Escarpment without `BLE2018-384` | 1,621 rows, half within 36 to 68 m and 8 to 13% |
| the same at `BLE2018-384`, published with one vertical for the whole season | 799 rows, half within 61 m and 16% |
| the same at Savannah Deep | 136 rows, half within 37 to 38 m and 8 to 12% |
| the same at Wilmington, `WIL2018-379` | 30 rows, half within 50 m and 24% |

**Somebody else counted too.** @GusevV1987 [followed whales](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8071450932) in 872 of these recordings with a program of his own, before we corrected the leans. Of 2,018 clear rows here 89% have a track of his, with bearings that differ by 0.6 degrees in the middle case. The pace of a whole whale agrees within 2% for 51% and within 5% for 78%, for 97% of the 75 with `steady` over 400. That of a single minute agrees within 2% in about half of them. The other way round, 67% of his 1,793 clear tracks have a row here, 87% of the loud and long ones at Blake Escarpment and 19% of those at Wilmington. Whether all of his are whales is open.

The numbers in the table are rows of theirs, and several of them can lie in one whale of ours. `python3 experiments/whale-minutes/check.py` makes the comparisons that need no sound, in a minute, and says how the rows are matched. [Output](../experiments/whale-minutes/check.txt).

## Asked before at these recorders

A pattern that you find in the tables is a lead. It is no confirmation, whatever its p value. For that, freeze a plan and use whales that nobody has looked at in this way: another recorder or season here, if your question is new, or [other recordings](../SOURCES.md) if it is not. **Add your question to this list in your pull request.** Some of these are plans or audits, and some used other recordings of the same devices.

| Question | Where |
| --- | --- |
| Can a gap appear when two clicks reach one recorder less than 8 ms apart? | [#3326 · Two recorders](../theories/current/ble-missing-middle.md), [controlled mixtures](../experiments/ble-missing-middle/mixtures.md) and [the echo alternative on field recordings](../experiments/ble-missing-middle/echoes.md), including [a failed waveform score](../experiments/ble-missing-middle/isolated.md#does-the-reflected-waveform-recognise-its-own-partner) |
| How stable is the nearest neighbour under shared and separate range errors? | [T-3919, nearest hunting track](../experiments/nearest-shift/results.md) on the [T-3145](../theories/failed/heard-click.md) roster |
| Do whales heard together click at a like pace? | [#1978](../discoveries/shared-pace.md), [#2022](../discoveries/shared-pace-north.md), [#2097](../discoveries/shared-hour.md), [#2150](../discoveries/shared-reach.md), [#2310](../discoveries/own-pace.md), [#2564](../discoveries/crowd-pace.md), [#2671](../theories/current/surely-other.md) |
| Do they share a course, a depth, a formation? | [shared course](../discoveries/shared-course.md), [#1976](../discoveries/shared-course-hatteras.md), [#1782](../theories/failed/shared-course-elsewhere.md), [#2233](../discoveries/gulf-course.md), [#2311](../discoveries/own-course.md), [shared depth](../discoveries/shared-depth.md), [#2559](../discoveries/shared-depth-elsewhere.md), [side by side](../discoveries/side-by-side.md), [#1731](../discoveries/shared-course-leverage.md), depth by [distance](../theories/failed/depth-by-distance.md) and by [month](../theories/failed/depth-by-month.md) |
| How much of the next-minute depth forecast survives from an earlier recording? | [T-4784](../discoveries/depth-from-clicks.md), [T-5200, same and opposite recorders](../experiments/lagged-depth-layer/results.md) |
| Do they start, stop or dive together? | [#1523](../theories/failed/dive-follow.md), [#2069](../theories/failed/start-stop.md), [#2558](../theories/failed/dive-in-step.md) |
| Does a whale react to a neighbour? | [#1255](../theories/failed/neighbour-clicks.md), [#1522](../discoveries/group-keeps-course.md), at other places [#3642](../theories/current/next-way-elsewhere.md), [#1692](../theories/failed/depth-disagreement.md), [#1760](../theories/current/newcomer.md), [#1954](../theories/failed/rank-spacing.md), [#1999](../theories/failed/gap-keeping.md), [#2035](../theories/current/depth-yield.md), [#2229](../theories/current/unseen-turns.md), [#2295](../theories/current/front-rear.md), [#2443](../theories/current/adeon-company-speed.md), [#1789](../theories/current/depth-refresh.md), [#1916](../theories/current/turn-forecast.md), [#1877](../theories/failed/bearing-loss.md), [#2444](../theories/failed/faster-side.md), [#2445](../theories/failed/adeon-company-straightness.md), [#2559](../theories/failed/newcomer-depth.md), [#2562](../theories/failed/descent-asymmetry.md), [#2576](../theories/failed/depth-choice.md), [#2577](../theories/failed/bearing-reversal.md), [#2621](../theories/failed/level-neighbours.md), open: [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), [#2389](https://github.com/DenisSergeevitch/whales2human/pull/2389) |
| What do slow clicks do? Only the three recorders at the Northeast Channel | [#1681](../theories/current/slow-groups.md), [#2038](../discoveries/slow-click-listeners.md), [#2122](../discoveries/slow-click-audience.md), [#2619](../theories/current/slow-click-answers.md), [#2748](../theories/current/slow-two-ways.md), [#2759](../theories/failed/slow-or-silent.md), open: [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) |
| Can one hydrophone, or the pulses, tell who clicks? | [#1435](../theories/current/adeon-click-attribution.md), [#1570](../theories/current/id-adeonline.md), [#1857](../experiments/adeon-spacing/README.md), [#1858](../theories/current/adeon-timescale-decay.md), [#2222](../theories/current/adeon-wideband-ipi.md), [#2686](../discoveries/who-clicks.md#a-first-look-in-another-ocean) |
| Time of day, tide, current, instruments | [#1977](../theories/current/tide-depth.md), [#2135](../discoveries/whales-or-instruments.md), open: [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273) |
| Who makes the slow trains at Virginia Canyons? | [#3654](../theories/current/virginia-ticks.md) |
| How do hunting buzzes end? | [#3287](../theories/current/buzz-ends-in-sound.md) |

## Make it again

`listen.py` streams the sound and keeps no audio, `place.py` measures the arms and the lean of each recorder, `tables.py` makes the tables from what was kept. [Commands](../experiments/README.md#who-clicked-when). They work with the list of recordings of #2069, with [recorders.csv](../experiments/whale-minutes/recorders.csv) and with [moved.csv](../experiments/whale-minutes/moved.csv).

For a recorder that is not here put a line into `recorders.csv`: depth, rate, the hydrophone in which the arms meet, arms of 50 cm, no lean. Write a list of its files as `listen.py files` does for these. Then listen, measure the arms and after them the lean with `place.py`, write both into `recorders.csv`, and make the tables.
