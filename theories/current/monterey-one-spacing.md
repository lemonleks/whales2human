# One spacing for five months: did a large sperm whale stay off Monterey?

31 December 2026, @lemonleks, [#NNNN](https://github.com/DenisSergeevitch/whales2human/pull/NNNN). We saw this in a table that was made for [other questions](../../experiments/monterey-2026/README.md). So it is a lead and no result. A forecast for this winter is fixed below.

**From 9 September 2025 to 10 February 2026 MBARI's hydrophone off Monterey, California, could measure large sperm whales on 95 of 155 days. On 87 of these 95 the time between the pulses of their clicks, the median of the day, was 8.5 to 9.0 ms.** This time grows with the head, and here it is that of a male of 16.5 or 16.8 m, by two formulas. Large means 7 ms or more. In the ten years before, large whales were measured on 29 days at most in as long a time, and from one visit to the next the spacing mostly changed.

**The size is not new, only how long it lasts.** 8.5 to 9.0 ms is the commonest large spacing here: 116 of the 323 measured days before had it. In 2023, on the second hydrophone, 16 measured days one after the other had it, from 15 April to 31 August, and that was the most. In the row it was 38.

![Each dot is a train of clicks with a large time between the pulses, July 2015 to December 2026, one line for each year. In most years a few dots stand together for a day or two, and the next ones stand at another height. From September 2025 to February 2026 they form one band at 8.5 to 9 ms](../../experiments/monterey-male/row.png)

*One dot is a train of even clicks with 7 ms or more between the pulses. Grey: no hydrophone in the water, or not counted yet. The band is orange. In September to November 2026 it is there again, on 26 of 38 measured days. 46 trains over 9.6 ms lie outside the picture. The hydrophone was changed in June 2017 and in April 2025.*

## What must males do to make this?

We made up our eleven years thousands of times, with the same measured days and with the sizes of the visits before, 39% of them in the band, and looked for such a row anywhere in them.

| If the males | A row like this |
| --- | ---: |
| come one after the other, sizes at random, and stay a week or less on average | never in 8,000 |
| the same, and stay 14, 30, 60, 120 days on average | 0.7, 11, 39, 71% |
| change every day, but for some months only males of one size come | 0.1 to 11% |

**Two explanations are possible: a male stayed for weeks to months, or for months nearly only males of one size came.** We do not know which, and there may be others. The hydrophone cannot tell two males of one size apart, and [the spacing of one whale can change by some 0.2 ms](https://doi.org/10.1121/1.5047657). The middle of the band moved from 8.70 ms in September to 8.88 in February, which one changing whale or two whales could do.

Both would be new to us. At known gathering places males were found to stay [for days to weeks](https://doi.org/10.1139/z02-102). For California NOAA's [photo catalogue](https://doi.org/10.25923/fnn5-qf15) of August 2026 shows males that come back over years, and says that little is known of how long they stay.

## Is it the hydrophone?

It has been there since April 2025, so this was our first thought. Four things speak against it:

- **The second hydrophone heard the same spacing,** on 84 of 211 measured days, and for 16 of them one after the other
- **Other large whales on it have other spacings.** From 11 to 25 June 2026 the middle was 7.4 to 8.0 ms on 13 of 14 measured days. In the clicks of all whales with another large spacing nothing stands at 8.65 to 8.95 ms ([`trace.txt`](../../experiments/monterey-male/trace.txt))
- **There is a third pulse** at twice the time, in 228 trains of 79 days. With the time of another day it never comes out as high in 1,000 drawings. A single echo gives none
- **Other loud sounds do not have it.** On days without a row of clicks one of 69 stretches has a large spacing

What may come from the hydrophone is that there are so many more measured days than before. We do not know whether it hears farther than the second.

## Whose clicks?

The only male with a name in the open records of [Happywhale](https://doi.org/10.82144/5ae51962) for Monterey Bay between June 2025 and June 2026 is [Fig](https://happywhale.com/individual/141107), on 23 June and 27 November 2025 and on 5 February, 14 and 15 June 2026. The catalogue adds 31 January 2026. **That he is the one we hear is not shown.** In the five months 87 of 95 measured days have the band, so a day that matches proves nothing.

What would tell is a dive. If you photographed a sperm whale in Monterey Bay when its flukes went up, and know the time to the minute and the clock of your camera, please write in this thread. We can look up what the hydrophone heard before and after, on several dives, and also when it was another whale.

## The forecast, fixed now

**From 2 December 2026 to 28 February 2027 at least 70% of the measured days will have their middle at 8.5 to 9.0 ms.** And there must be more of them than in 95 of 100 made-up winters with the same measured days, in which one male at a time stays for a week on average. Before the row 36% of the measured days had the band.

- With fewer than 20 measured days there is no answer. The program works out the second limit from the dates alone. Last winter it would have asked for 31 of 43 days, and there were 34
- **If it holds,** the same size fills a second winter. That is not yet the same whale. **If not,** the band did not meet both limits, and this does not say who made the first one
- We count on 1 March 2027 or later, once: `python3 row.py next TRAINS DAYS`. No sound after 1 December 2026 has been opened

## Why it matters

Who counts days with whales easily reads a full month as many whales. From October 2025 to January 2026 the detector found whales on 115 of 123 days, on this third hydrophone, and in the same months the band was there on most measured days. If one male does much of this, such days are no independent signs of whales. Of these 115 days 63 have their median in the band, eight another large one, and on 44 no large spacing could be measured.

## Count it again

In `experiments/monterey-male`, without sound, with numpy, pandas and matplotlib: `python3 row.py` (three minutes, [output](../../experiments/monterey-male/row.txt)) and `python3 row.py picture`. The band, 8.5 to 9.0 ms, was chosen after we had seen the table, so the made-up years look for a row at any spacing.

**From the sound, in a quarter of a minute:** `python3 sample.py`, with scipy and numba too, reads 16 MB of MBARI's files, by the bytes and SHA-256 in [`sample.csv`](../../experiments/monterey-male/sample.csv), and makes the finds, the train and the spacing of four trains again. They were drawn by lot:

| Train | Spacing | Drawn from |
| --- | ---: | --- |
| 4 November 2025, 13,735 s | 8.68 ms | 358 trains in the band during the row |
| 10 February 2026, 21,077 s | 8.92 ms | the same |
| 4 June 2023, 70,648 s | 8.97 ms | 54 in the band from 15 April to 31 August 2023, on the second hydrophone |
| 13 June 2026, 50,870 s | 7.83 ms | 42 of 7.4 to 8.0 ms from 11 to 25 June 2026, on the third one |

*Credit:* the sound, MBARI, [Pacific Ocean Sound Recordings](https://registry.opendata.aws/pacific-sound/), CC BY 4.0. The times of the clicks until 2022, but for 2016, [Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x). Sightings, Ted Cheeseman, Happywhale and its contributors, through GBIF. GPT-6.3 Astra looked for what could be wrong, three times. It found the males of one size, and stopped a test with old photos that could not have decided anything.
