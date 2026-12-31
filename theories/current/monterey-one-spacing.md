# Did one large male stay off Monterey for months?

31 December 2026, @lemonleks, [#NNNN](https://github.com/DenisSergeevitch/whales2human/pull/NNNN). We saw this in a table that was made for [other questions](../../experiments/monterey-2026/README.md). So it is a lead and no result. A test for this winter is fixed below.

**From 9 September 2025 to 10 February 2026 nearly all large sperm whales that MBARI's hydrophone off Monterey, California, heard had the same time between the pulses of their clicks: on 87 of 95 days it lies within half a millisecond. In the ten years before, the best 95 such days in a row have 42.** This time grows with the head. At 8.5 to 9.0 ms it is a male of about 16.5 m. A single male who stays would sound like this.

![Each dot is a train of clicks with a large time between the pulses, July 2015 to December 2026, one line for each year. In most years a few dots stand together for a day or two and then jump to another height. From September 2025 to February 2026 they form one band at 8.5 to 9 ms](../../experiments/monterey-male/row.png)

*One dot is a train of even clicks with 7 ms or more between the pulses. Grey: no hydrophone in the water, or not counted yet. The band of the title is orange. From September to November 2026 it is there again, on 28 of 37 days.*

## How long must a male stay for that?

We made up our eleven years 4,000 times. One large male is there at a time, stays for a random time, and the next one has the size of another visit from the years before. How often does such a row come out, anywhere in the eleven years?

| Males stay on average | A row like this |
| ---: | ---: |
| up to 7 days | never |
| 14 days | 0.6% |
| 30 days | 11% |
| 60 days | 39% |
| 120 days | 70% |

**So males who come and go within days do not make this row.** Even where they stay for three weeks on average and the row does come out, one of them makes 23 or more of its 95 days in 19 of 20 cases. At known gathering places males have been seen [for a few days to a few weeks](https://doi.org/10.1139/z02-102). In our own earlier years a large male heard two to five days later was [mostly another one](../../experiments/monterey-stay/plan.md).

**What this cannot tell apart:** one male for five months, or two or three males of one size, one after the other or together. The middle of the band moves from 8.70 ms in September to 8.88 in February. [One whale can change by some 0.2 ms](https://doi.org/10.1121/1.5047657), but two whales would do as well.

## Is it the hydrophone?

It hangs there since April 2025, so this was our first thought. Three things speak against it:

- **Other large whales on it have other spacings.** On 13 of the 14 measured days of 11 to 25 June 2026 the middle lies at 7.4 to 8.0 ms. In the clicks of all whales with another large spacing nothing stands at 8.65 to 8.95 ms ([`trace.txt`](../../experiments/monterey-male/trace.txt))
- **There is a third pulse** at twice the time, in 228 trains of 79 days. With the time of another day it never comes out as high in 1,000 drawings. An echo from something near the hydrophone gives none
- **Other loud sounds do not have it.** On days without whales 2 of 111 stretches have a large spacing

## Whales with a name

NOAA's [photo catalogue](https://doi.org/10.25923/fnn5-qf15) of August 2026 says that male sperm whales come back to California for years. In the open records of [Happywhale](https://www.gbif.org/dataset/c1c87d2f-f66d-46bd-8f1a-5c44c17ddb01) the only one with a name in Monterey Bay between June 2025 and June 2026 is [Fig](https://happywhale.com/individual/141107), on 23 June and 27 November 2025 and on 5 February, 14 and 15 June 2026. The catalogue adds 31 January 2026. **Whether he is the one that we hear, we do not know.** Nearly every measured day of these months has 8.5 to 9.0 ms, so a day that matches proves nothing.

One dive shows what would tell. On 5 February 2026 Fig is in the records at 12:21:43, 10 km from the hydrophone. If this is winter time, the clicks begin within three minutes, after 78 minutes with hardly any, and until 23:00 UTC 17 of the 22 minutes that can be measured have 8.5 to 9.0 ms ([each minute](../../experiments/monterey-male/5-february-2026.csv)). If the camera still kept summer time, he was seen at 11:21, and nothing is heard for an hour. The photographer can tell.

## The test, fixed now

**From 2 December 2026 to 28 February 2027, do at least 70% of the measured days have their middle at 8.5 to 9.0 ms?**

- *Measured* is a day with a train of 7 ms or more, by the same programs. With fewer than 20 such days there is no answer
- If males stay for a week or less on average, the rule says yes by chance in about 5% of made-up winters or fewer. In the winter of the band it was 34 of 43 days
- **Yes:** the same size is there for a second winter. Males that stay or come back for months are then the simplest reading. **No:** the band did not come again. It does not say who made the first one
- We count on 1 March 2027 or later, once. No sound after 1 December 2026 has been opened

## Why it matters

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) read a migration from the days with whales off Monterey: more in winter, fewer in summer. Between October 2025 and January 2026 whales were heard on 115 of 123 days, more than in any four months before. If one male can do much of this, a month full of whales is not a sea full of whales, and days are no independent signs of them. We do not know how many of these days are his: on 90 of the 155 days of the band he, or one like him, was among those heard.

**You can help** if you have the time of day of a photo of a sperm whale in Monterey Bay, best of the moment when the flukes go up, and the clock of the camera. We can look up what the hydrophone heard then.

## Count it again

In `experiments/monterey-male`, without sound: `python3 row.py` (one minute, [output](../../experiments/monterey-male/row.txt)) and `python3 row.py picture`. With sound: `python3 minutes.py TABLES 2026-02-05 18:00 23:00 OUT.csv`, TABLES from [the release](https://github.com/lemonleks/whales2human/releases/tag/monterey-2023-2026). numpy, pandas, matplotlib, for the second scipy and numba.

*Credit:* the sound, MBARI, [Pacific Ocean Sound Recordings](https://registry.opendata.aws/pacific-sound/), CC BY 4.0. The finds up to 2022, Oestreich and others 2024. Sightings, Happywhale and its contributors through GBIF. GPT-6.3 Astra looked at the idea, threw out a test with photos of the past that could not have decided anything, and checked this page.
