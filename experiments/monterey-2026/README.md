# Sperm whales off Monterey: the calendar goes on to December 2026, and four questions were counted once

31 December 2026, @lemonleks, [#5612](https://github.com/DenisSergeevitch/whales2human/pull/5612). [The rules](plan.md) were public before the count.

**A hydrophone 891 m deep off Monterey, California, hears sperm whales. A study counted the days with whales up to 2022 ([Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x)). We went on with the same settings of the same detector: 1,159 more days, to 1 December 2026, 630 of them with whales. From October 2025 to January 2026, on a third hydrophone, it was 115 of 123 days. The best four months in a row on the first two had 91 of 117.**

The four questions in one line each. After El Niño the line was not reached: 6.8 of 16 points, three months higher and four were asked. The trains of clicks were faster in winter again (0.906 times the summer, 9,696 of 10,000 drawings below 1), but the season is not told apart from the change of the hydrophone (0.933 within the two of them, 9,033 of 10,000, asked were 9,500). Large spacings, a sign of large whales, were measured again in winter and in summer. Whether the large male that we hear later is the same one stays open.

![Share of the recorded days with sperm whales, by month and year. Winter is mostly darker than summer. October 2025 to January 2026 have 94, 93, 97 and 90%, the highest month before had 87%](months.png)

*Percent of the recorded days on which the detector found a row of even clicks. Months with fewer than ten days are empty. Red: another hydrophone. The third one may hear better or worse than the second, so 2025 and 2026 are not to be compared with the years above them. The detector tells days with a row of even clicks, not how many whales there are.*

**[`every-day.csv`](every-day.csv) has all 4,141 dates since August 2015**, also those without sound, with the hydrophone, the hours of sound, the noise, the finds, the pace of the clicks and the times between their pulses. An empty field means not measured, never zero.

**Two rules read the same finds, and they can disagree about a day:**

| Column | Rule | Used for |
| --- | --- | --- |
| `rows`, and from it `whales` | That of the study: six distances or more in a row, from one find to the next, are the same to a quarter of a second and lie between 0.5 and 2 s. Distances under 0.4 s are left out | Days with whales |
| `trains` | Ours, [T-1651](../monterey_pace.py): 20 clicks or more at a distance of 0.35 to 2.5 s that may drift slowly. Some other finds may lie between them, but no second row, and the beat is not as even as a machine's | Pace and spacings |

Of the 3,799 days 1,275 have both and 1,954 neither. 567 have a row and no train that can be followed. **Three have a train and no row, so `whales` is 0 there and `trains` is 1:** 19 July 2018 (24 clicks, 2.09 s apart, at most three distances alike in a row), 7 May 2023 (31 clicks, 0.93 s, drifting, at most five) and 24 August 2023 (45 clicks, 0.39 s, so the first rule leaves most of its distances out). We changed neither rule after the count ([output](rules.txt)).

## The four questions

The rules were fixed before a day was counted, and each question was counted once. All numbers below are from these days, not from the years that had given us the questions.

| Question | What came out | By the rule |
| --- | --- | --- |
| **Are there more days with whales after El Niño?** February to July 2024 against 2023, the same dates | On 6.8 points more of the dates of 2024 than of 2023 the detector found rows of clicks, 82 against 71 of 162 | **The line was not reached.** We had asked for 16 points, and for more days with whales in four of the six months. It was three |
| **Are the clicks faster in winter?** Winter is November to April | The trains of clicks that we can follow were faster in winter in the new years, too: 0.77 s from click to click, in summer 0.85. That is 0.906 times the summer, 9,696 of 10,000 drawings are below 1 | **Held, but the season is not told apart from the change of the hydrophone.** Within each of the two, taken together, it is 0.933 times the summer, and 9,033 of 10,000 are below 1. We had asked for 9,500 |
| **Do we measure large whales again?** | Large spacings that agree within a day were measured again in winter and in summer: 59% of the pairs agree, by chance it would be 31% at most | **Held in both seasons** |
| Are they smaller in winter? | The spacings did not differ beyond doubt: −0.13 ms (−0.41 to +0.18). Until August 2024 winter has 0.8 ms less, since April 2025 0.1 ms more | **Open** |
| Do fast clicks mean a small whale? | Large spacings are seen less often in fast trains, 0.52 times as often (0.34 to 0.71). Among the trains with a large spacing more than one in ten has a pace of 0.8 s or less, 33% (28 to 39) | **Held, both.** The same if drawings without an answer count against it, there were none |
| **Is the large male that we hear later the same one?** | Of the pairs of trains with a large spacing 52% fit the narrow part of our model if they are 6 to 18 hours apart (40 to 65), and 38% if they are 2 to 5 days apart (20 to 56) | **Neither rule held.** We had asked for more than 50% and less than 40%, limits included |

*A spacing is the time between the pulses inside a click. It grows with the head, and 7 ms or more is a whale of 14.5 m or longer. That these are the lengths of whales rests on [an earlier page](../monterey-lengths/README.md). In brackets are 95% limits.*

## What stands beside the answers

**El Niño: the detector finds more on quieter dates.**

- On the 91 dates on which 2024 was the quieter year it has 32 points more days with whales, on the 71 on which it was the noisier one 25 points fewer. A straight line through all pairs, added after the count, gives +2.5 points at equal noise and 5 points less for each decibel. **Who compares years by days with whales should look at the noise of both**
- Without some four weeks the difference is between +0.7 and +13.3 points
- A second test is fixed since 28 December: February to July 2027 against 2026, on one hydrophone. The El Niño of this winter is strong

**The pace: it hangs on a few visits.**

- All six visits slower than 1.2 s were in summer. Without them winter is 0.964 times the summer, 7,691 of 10,000, and without the visit of 22 August 2025 alone the rule would say "open"
- We looked at the gaps of 202 of the 679 trains of these six. In two of them clicks may have been missed ([`between.txt`](between.txt))
- By hydrophone winter is 0.933 and 0.932 times the summer, in the two full years 0.86 and 0.88. None of these alone reaches 9,500 of 10,000

**The lengths: is it the whale?**

- **On days on which other trains show a large whale, a fast train shows it as often as a slow one:** 1.00 times (0.74 to 1.25). In 2019 to 2022 it was 0.67 (0.24 to 1.14). So we see no sign here that a fast pace hides the spacing, and the fast trains without one come more from other days, perhaps from other whales
- If the spacings change places only within the same hydrophone, 36% would agree by chance at most. 59% is above it
- **A third pulse** at twice the spacing speaks for a whale and against a single echo. It is there on the third hydrophone (228 trains of 79 days, as high in none of 1,000 drawings), and not shown on the second (60 trains of 22 days in 2023 and 2024, 334 of 1,000)
- Other loud sounds, a sample: of 162 days without an even train until 2024, and of 148 from 2025, we drew five stretches of 40 s each. Of those with 16 loud sounds or more none of 151 has a large spacing until 2024 and two of 111 from 2025. Some of these days still have a row of clicks. Without them it is none of 108 and one of 69

**The same male: why so different from the years before?** There 78% of the pairs 6 to 18 hours apart fitted, and none 2 to 5 days apart. With the other choices that we had listed both answers stay open. *Seen after the count:* from September 2025 to February 2026 most large spacings are 8.5 to 9.0 ms. When one spacing makes most of them, trains that lie weeks apart agree as well, and the model cannot tell one male from the next. One male who stays for months would look like this, and so would several of one size. That is a question of its own, and we are writing it down apart.

## What this does not say

- **How many whales there are.** A day has whales or not, and one is enough
- **That there were more in 2025 and 2026.** The noise of the third hydrophone is like that of the second, but we do not know whether it hears as far
- That El Niño does nothing. A true rise of 20 points would be missed about every third time
- That summer whales are slower, or other whales. Only trains that stand alone are followed

## Take the data

```python
import pandas as pd
d = pd.read_csv("https://raw.githubusercontent.com/DenisSergeevitch/whales2human/main/experiments/monterey-2026/every-day.csv", parse_dates=["date"])
heard = d[d.sound == "counted"]                                     # 3,799 days. The others have no file or no whole day at sea
heard.groupby([heard.date.dt.year, heard.date.dt.month]).whales.mean().unstack().round(2)
```

- [`every-day.csv`](every-day.csv): what each column means stands at the top of [`every_day.py`](every_day.py). `used_before` tells which days had been looked at, for whoever needs fresh ones
- [`trains.csv.gz`](trains.csv.gz): 8,376 trains of clicks of 2016 and of 2023 to 2026, their begin and end in seconds of MBARI's file of the day, the pace, the loud clicks and the spacing. Those of the other years are [here](../monterey-lengths/trains.csv)
- [The finds of all 1,159 new days](https://github.com/lemonleks/whales2human/releases/tag/monterey-2023-2026) in the form of the [study's own tables](https://github.com/woestreich/cachalot_seasonal), one file a day, 248 MB

*Cite:* the sound, MBARI, [Pacific Ocean Sound Recordings](https://registry.opendata.aws/pacific-sound/), CC BY 4.0. Up to 2022, but for 2016, the days with whales come from the tables of Oestreich and others 2024, [repository](https://github.com/woestreich/cachalot_seasonal), MIT. The rest, this page with the commit that you used.

## Count it again

Without sound, in the folder `experiments/monterey-2026`, with numpy, pandas, scipy and numba:

```sh
python3 replay.py days                       # El Niño, from every-day.csv
python3 replay.py quiet                      # the other loud sounds
python3 replay.py rules                      # on which days the two rules agree
python3 replay.py pace                       # from new-pace.csv
python3 replay.py lengths                    # from trains.csv.gz
python3 replay.py stay                       # the same, four minutes
python3 beside.py pace new-pace.csv
python3 months.py                            # the picture and what is said of the months (months.txt), with matplotlib
```

The four counts give the lines of `days.txt`, `pace.txt`, `lengths.txt` and `stay.txt`, `days` with three more that were added after it. **From the sound, three examples in ten seconds** *(added after the review of 1 January 2027, no count changed)***:** `python3 sample.py` reads three pieces of MBARI's files, 12 MB. [`sample.csv`](sample.csv) has their keys, bytes and SHA-256. From them it makes the finds again ([`sample-finds.csv`](sample-finds.csv)) and then the rows of `trains.csv.gz` and of the control, with the programs of the count:

| Day and second of MBARI's file | Bytes | What comes out again |
| --- | --- | --- |
| 9 May 2024, 51,286 s | 2,460,647,612 to 2,464,782,391 | A train of 42 clicks, 1.07 s apart, all 42 loud, 9.09 ms between the pulses. 56 finds round it |
| 22 August 2025, 24,272 s | 1,163,926,082 to 1,167,867,265 | The one train of the slow visit on which the pace hangs: 21 clicks, 1.90 s apart, 16 loud, no time between pulses. 44 finds |
| 25 June 2025, 51,960 s | 2,493,002,012 to 2,497,044,439 | A control, drawn by lot from the 177 stretches on days without a row: 53 loud sounds, no time between pulses. 172 finds |

For the same three days [`sample-days.csv`](sample-days.csv) has the SHA-256 of the whole file of 4.1 GB. `python3 sample.py day 2024-05-09` reads it and makes the table of all finds of the day again, with the digest of `new-days.sha256`. It works for each new day. It also works out MBARI's ETag, which is no SHA-256 but the MD5 of the MD5s of parts of 8 MiB. For the other days we have kept only this ETag, not a SHA-256 of the sound.

The whole count from the sound takes three days: [`scan.py`](../monterey-2016/scan.py) finds the clicks of a day, [`tables.py`](../monterey-2016/tables.py) writes the table, and [plan.md](plan.md#the-order) has the order of the steps. [`files.csv`](files.csv) names each file of MBARI with its size and ETag, and [`new-days.sha256`](new-days.sha256) the digest of each table.

**How it was counted.** On 31 December 2026 between 15:16 and 16:49 UTC, each step public before the next: the hours of sound (72cd5bc160), the digests of the tables (4916c12943), days (fdf4a574c2), pace (7bb054d93e), lengths (0daf937dd4), the same male (14dd441ac4), what stands beside them (587b11a546), the calendar (b9404d5477). At 20:15 UTC we wrote these commits again, with the same dates, to take a path of our own computer out of `scans.txt`. No number changed. GitHub's [list of pushes](https://github.com/lemonleks/whales2human/activity?ref=research/monterey-2026) shows the first ones and their times. The plans: [days](../monterey-days/plan.md), [pace](../monterey-sizes/plan-pace.md), [lengths](../monterey-lengths/plan.md), [the same male](../monterey-stay/plan.md), and [what is told beside them](plan.md). GPT-6.3 Astra read the plans before the count and stopped a first version.
