# Sperm whales of 15 to 17 m, the size of large males, click off Oregon in summer and in autumn

29 December 2026, @lemonleks, [#NNNN](https://github.com/DenisSergeevitch/whales2human/pull/NNNN). [The plan](plan.md) was public before any train of clicks of the summer and the autumn was measured. Counted once.

**On 25 of the 30 days with whales in July and August 2024, and on 4 of 22 in October to December 2023, we measured trains of clicks whose pulses fit whales of 15.3 to 17.1 m. Females are hardly ever longer than 12.5 m: of 5,680 that the Soviet fleet took in the North Pacific in 1969 two were ([Ivashchenko and Clapham 2015](https://doi.org/10.1098/rsos.150177)). Our first rule asked for three such days in each of the two seasons, and it held. The second one stays open: we could not show that the length two to five days later is more often the same than ten days later.**

![Length of each measured train of clicks by its date, in autumn 2023, spring 2024 and summer 2024. The large ones lie between 14.6 and 17.5 m, the others between 8 and 14 m](lengths.png)

## What came out

[T-1778](../oregon-pair/README.md) by @yesetsissenov found sperm whales in the open sound of a station on the slope off Oregon, 581 m deep. A click of a sperm whale is a series of pulses, and the time from one to the next grows with the body. We measured it in every file of T-1778 in which both hydrophones heard a whale, and the first one alone too. One whale can give many trains.

| | July and August 2024 | October to December 2023 | April to June 2024, tried out |
| --- | ---: | ---: | ---: |
| Files with whales, days | 172, 30 | 61, 22 | 61, 34 |
| Trains with 16 clean clicks or more | 339 | 62 | 84 |
| **Measured** | **179 in 101 files** | **15 in 9 files** | 33 in 27 files |
| 7 ms and more: trains, days | **142, 25** | **11, 4** | 24, 16 |
| Their length, one train a day, middle and range | **16.3 m (15.3 to 17.1)** | **16.5 m (15.3 to 17.1)** | 15.9 m (14.6 to 17.0) |
| 5 to 7 ms, 12 to 14.5 m: trains, days | 12, 7 | 2, 1 | 2, 1 |
| Under 5 ms: trains, days | 25, 15 | 2, 2 | 7, 4 |

- **Rule 1 held.** It asked for a large whale on three days or more, in two calendar weeks or more, in summer and in autumn. There were 25 days in five weeks and 4 days in four weeks
- **Rule 2 is open.** One large train a day, days at least 48 hours apart: 2 of 15 pairs two to five days apart have the same length within 0.15 ms, and 8 of 40 pairs ten days and more apart (p = 0.75). It asked for more alike pairs among the near ones
- **Beside it, without a verdict:** the 25 and 4 days stay if we leave out the files whose directions T-1778 doubts, those in which it heard the station knock, or the trains near three times the ping of the station

## Seen after the count

**The lengths of the summer stand in clumps.** Of its 142 large trains 52 lie within 0.10 ms of 8.43 ms (16.3 m). They come from 38 files on 20 days, 6 July to 11 August. Only two lie between 8.09 and 8.31 ms, where the spring has 8 of its 24. We chose these borders after we had seen the numbers.

It would be nice to say that the same few males stayed there for weeks. **We cannot say so.** Different whales can have the same length. And the lengths of the summer fit those of the autumn before, nine months earlier, as often as those of another stay in the same summer: 11% of the pairs of trains lie within 0.05 ms, and 4% for summer and spring. The autumn has only four days, so that is a hint and no more. Whether the same lengths come back in one summer more often than in other summers needs new sound and its own plan (`python3 tell.py after`).

## Can we trust it?

- **Each time was found five times:** in all clicks, in every other one, in the rest, and on each of the two hydrophones alone. It counts only if all five lie within 0.08 ms
- **Sound with known whales.** We laid 30 recordings from Blake Escarpment in the Atlantic into files of Oregon without whales. In each is a whale of about 10 m or shorter. In 11 of them we measured a short time, in none one of 7 ms or more. So most of these mixtures give no short time, and **our table must not be read as the share of large and small whales**
- **The station itself** sends a ping that repeats after 2.76 ms, and an early version of ours took it for a whale. Clicks beside a ping are left out now. Three times 2.76 is 8.28 ms: ten of the 142 large trains of the summer lie within 0.08 ms of it, and without them the days stay
- **A short time is no proof of a small whale.** All 15 summer days with a time under 5 ms also have a large whale. Clicks of a large male heard from the side can show a shorter time too

## What it does not tell

- **Which whale it is.** Two males can have the same length
- **How many large and small whales there are,** or that females are missing. Small ones in company often give no time
- **What they do there,** and why more are heard in one season than in another
- One place, one autumn, one spring and one summer. Season and year cannot be told apart

## Take the data

- [`spring.csv`](spring.csv), [`third.csv`](third.csv) (summer), [`autumn.csv`](autumn.csv): every train with 16 clean clicks or more, with its five times. `spacing_ms` is empty if they do not agree
- [`spring-files.csv`](spring-files.csv), [`third-files.csv`](third-files.csv), [`autumn-files.csv`](autumn-files.csv): every file with the number of its trains, also none
- [`control.csv`](control.csv), [`control-recordings.csv`](control-recordings.csv): Blake Escarpment
- Length in metres: [5.736 + 1.258 × ms](https://doi.org/10.1121/1.3578455), from 33 males off New Zealand

## Run it

```sh
python3 tell.py count        # the numbers of the summer and the autumn from the tables, no download. Its output: told.txt
python3 tell.py spring       # those of the spring
python3 tell.py after        # what was seen after the count
python3 figures.py           # the picture

python3 whales.py fetch third RAW && python3 whales.py fetch autumn RAW        # 18 GB, checked by their SHA-256
python3 whales.py measure third RAW OUT/third && python3 whales.py measure autumn RAW OUT/autumn
```

numpy, scipy, pandas, numba, obspy, matplotlib. The control needs soundfile too.

*Sound: NSF Ocean Observatories Initiative, and for the control ADEON, University of New Hampshire and JASCO Applied Sciences via NOAA.*
