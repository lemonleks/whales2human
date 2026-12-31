# Plan: are the pulse spacings of large sperm whales at the entrance of the Gulf of Maine shorter from August to October?

30 December 2026, @lemonleks with omp (Claude Opus 5.6). Made public before anybody of us looked at the spacings of 2023 or 2024 by month.

## Why

The time between the pulses inside a click grows with the length of a sperm whale. Males live apart from the females for much of their life, and much of what is known on where males of which size go comes from whaling. A fixed recorder can say when longer and shorter ones are heard at one place. In a short search of the web on 30 December 2026 we found no table of pulse spacings month by month from a fixed recorder in the western North Atlantic. [Westell and others 2024](https://repository.library.noaa.gov/view/noaa/60638) have the months off southern New England by the time between clicks, in three classes.

## What we saw in 2022

At the entrance of the Gulf of Maine (Northeast Channel, 244 m deep) the middle spacing of a month was 7.0 ms in May, 6.8 in July, 5.6 in September, 5.4 in October and 6.7 in December ([output](seen.txt)). @abarsegov had already written in [T-2310](../../discoveries/own-pace.md) that whales with 4.9 ms were common there for six weeks from August 2022, and those with 7.0 ms in July. So the question comes from 2022, and 2022 cannot answer it.

## Two readings of the same clicks, and why one is not enough

- **The rule of T-2310** (column `by_2310` in [peaks.csv.gz](../whale-minutes/peaks.csv.gz)): the peak of the mean curve between 4.3 and 9 ms, 12 times the scatter or more and twice as high as the next. It takes 983 of the tracks of 2022. T-2310's own table has 937: its list of tracks is partly another one, and it reads the curve in steps
- **The tallest good peak from 4.3 ms on**, which `spacings.py` takes from the column `pulses`: 6 times the scatter or more, on three of the four hydrophones and in both halves of the clicks, whatever the other peaks do. It has 1,957 tracks of 2022, with more wrong ones among them

**The rule of T-2310 does not take all sizes alike.** From August to October of 2022 it takes 67% of the tallest good peaks under 5 ms and 37% of those over 6.5 ms. In the other months it takes 51% of both. That would be so if there are fewer large whales in those months, since a wrong peak is seldom clear. But if the reason lies in the sound, then this rule alone would show a season without any change of the whales, in 68 of 100 made-up pairs of seasons. So both readings have a vote. They read the same clicks, so they are two readings, not two proofs.

## The question and the rule

[`sizes.py`](sizes.py) `count`, once, on the seasons `2023` (February 2023 to January 2024) and `2024` (April 2024 to April 2025). They are other years at the same place.

1. For each reading: a week has the middle spacing of its tracks, if it has three or more. It belongs to August to October if its middle day does
2. For each season: the mean of the weeks of August to October less the mean of the other weeks that have a value. These are mostly weeks of May to December, few are in winter. A week can begin on any of seven days, and we take the mean of the seven
3. Then the mean of the two seasons
4. Chance: the window of 92 days that begins on 1 August is moved over the real dates by 0 to 51 weeks, in each season freely. Weeks without tracks stay where they are. A turn counts only if in all seven ways to begin a week each side has three weeks or more

**"Shorter from August to October"** if in both readings the spacings are shorter in each of the two seasons, and the mean of the two is as low in 5% of the turns or fewer. **"Longer"** if the same holds the other way round. **"Not shown"** otherwise, also if a season has too few weeks.

## How sure is the rule?

1,000 made-up pairs of seasons with the days and the tracks of 2022. Each whale gets a spacing by lot and keeps it while it stays ([output](power.txt)). How long a whale stays there we do not know. On the left it stays as long as its spacing comes back within 3 hours. On the right within a week, which links tracks over up to 104 days, so this is a hard test.

| | 3 hours, "shorter" | "longer" | A week, "shorter" | "longer" |
| --- | ---: | ---: | ---: | ---: |
| nothing there | 0.7% | 2.0% | 2.8% | 2.5% |
| nothing there, but the rule of T-2310 takes sizes as in 2022 | 3.3% | 0.0% | 4.8% | 0.8% |
| 15% of the whales of August to October replaced by some under 5 ms, -0.3 ms | 53% | 0.0% | 14% | 0.5% |
| 30%, -0.5 to -0.7 ms | 99.6% | 0.0% | 36% | 0.3% |
| the whales of 2022 as they were, by lot as many as 2023 and 2024 have | 99.5% | 0.0% | | |

So a pattern like that of 2022 would be found, also with the fewer tracks of the two seasons (860 and 568 by the rule of T-2310). A smaller one can be missed, and "not shown" does not mean "no change".

## What stands beside it, without a vote

The quieter and the louder half of the recordings, loud tracks (18 dB over the noise or more), slow ones (a click every 0.55 s or more), spacings that another recording within three hours has too, and both seasons turned alike. Days with a tallest good peak of each size out of all days with tracks. How many of each size the rule of T-2310 takes. The middle spacing of each month.

## What else could look like it

- **One whale that stays for weeks.** The turns keep it whole, and the second column of the table above is made for it
- **An error that both readings share**, such as an echo that is taken for a pulse. The water has layers in summer, so echoes may come with the season. A made-up season in which 15% of the whales got one passed in more than half of the draws (a check of the adviser, GPT-6.3 Astra). The rule cannot tell it from shorter whales
- **Hearing.** Wind and ships change with the season, and large whales may be heard from farther. In 2022 the difference was -0.9 and -1.3 ms in the quieter half of the recordings and -0.4 ms in the louder half. How far away the whales were we do not know

So even if the rule passes, the finding is that shorter spacings are measured. That the whales are shorter would be one reason for it.

## What we know of these seasons

All spacings of 2023 and 2024 were read before, for T-2310, T-2986 and [T-4256](../../theories/current/pace-of-males.md), and are public. We looked at them by place, by pace, by the hours between two recordings, and as single examples, never by month. So the recordings are not new, the question is. Our page on the [short spacings](../whale-minutes/spacings.md) shows that spacings under 3.3 ms cannot be read as whales there, and from 3.3 to 3.8 ms it is not clear. All under 4.3 ms are left out here, so this says nothing of whales shorter than some 11 m.

## What it cannot say

No whale was seen, and the sex is not known. Two whales of one length have the same spacing. Three seasons at one place are three seasons at one place.

## Correction

**Added on 30 December, after the count.** The words above are left as they were. "The tallest good peak from 4.3 ms on" is taken from the column `peaks` of [peaks.csv.gz](../whale-minutes/peaks.csv.gz), not from the column `pulses` as the text says. The program was right and ran as it stood here. With the column `pulses` from 4.3 ms on the difference is -0.53 ms, and 1.7% of the turns give as little ([output](after.txt)). The season `2023` was recorded until February 2024, its last track with a spacing is of January.

**Which tracks exactly.** Both readings take spacings between 4.3 and 9 ms, the two ends not included. A track without one is left out of that reading, so the two readings have different tracks, and a week needs three tracks in the reading at hand. This is what the program did from the start.
