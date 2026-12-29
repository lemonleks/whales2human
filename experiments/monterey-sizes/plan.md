# Plan: do fast and slow clicking sperm whales come to Monterey in the same season?

**Stopped on 29 December, before the count.** Nothing below was counted by season, and it should not be. The plan was public on 28 December at 23:47 UTC. A review by GPT-6.3 Astra stopped it, and we checked its reasons:

1. **One whale has fast and slow trains.** Within an hour of the first recorded click that is so for 15 of 17 large males and 19 of 37 females, by trains of 20 clicks. So days with fast trains say nothing of females
2. **A stricter rule can tell, but not often enough.** Nine in ten of 20 trains in a row are fast on 81% of the stretches from tags on females and on 2% of those from large males. It was not tried on whales off Monterey. In made-up histories with more visits of females in winter, seven years of such days leave the question open in 71 to 82% of the cases, eleven years in 61 to 76% (`python3 sizes.py try`). The count was taken out of the program

What we found on the way stands on [the page](README.md). The plan as it was:

---

28 December 2026, @lemonleks. Public before the trains of the sound were counted by season.

## Why the question is open

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) heard sperm whales off Monterey on more days in winter than in summer. One old idea is that only the adult males move north and south, while females and young stay. The paper argues against it: large males click slowly, about once a second, females and young about twice a second, and "we do not observe any significant seasonal shifts in the monthly distribution" of these distances. Its Figure 4 shows twelve monthly curves that nearly lie on each other.

**Those twelve curves are not months.** They are twelve overlapping stretches of five to seven years, and all of them share the same 466,457 of 770,517 distances. From these stretches all 207 numbers of the authors' file `ICI_stats.csv` come out, to the ninth digit ([`figure4.py`](figure4.py)). Real months differ widely. So the figure cannot show whether small and large whales keep the same season.

The paper has two more arguments. In each single month there are fast and slow clicks, and an analysis of variance finds no month that differs. The first does not speak of season, and the second had little to work with: one mean for each month.

## The question

If only the slow clicking males moved, the fast clicking ones would be heard on as many days in summer as in winter. **On how many days are fast trains of clicks heard, and slow ones, in winter and in summer?**

- **The sound:** the authors' public tables of finds for each day, August 2015 to December 2022, without 2016. That year was made [with other settings](https://github.com/lemonleks/whales2human/blob/research/monterey-2016/experiments/monterey-2016/plan.md). 2,293 days in 77 months
- **Trains:** the finder of [T-1651](../../theories/current/monterey-pace.md), as it is. A train has 20 clicks or more, its distances change by less than 5% from one to the next, other finds are few, and trains as even as a machine's are left out. In marks at random times it found no train at all. We do not take the authors' rows of six, because their rule of the quarter second [favours 0.5, 0.75 and 1 s](../monterey-accuracy-card.md)
- **Fast and slow** by the paper's own borders: a train whose median distance is under 0.6 s ("females and juveniles") or over 0.8 s ("adult males"). A day can have both
- **Winter** is November to April, **summer** May to October, half a year around the paper's highest and lowest month

For each month we take the share of days with a fast train and with a slow one, and then the mean of the winter months over the mean of the summer months. 95% limits come from drawing the months anew 10,000 times.

## The rule

- **Both are heard on more days in winter,** if the lower limits of both ratios are above 1. Then the season of Monterey is not one of the slow clickers alone
- **Only the slow ones,** if the lower limit of theirs is above 1 and the upper limit of the fast ones below 1.2. Then the idea of the migrating males is alive again
- **Only the fast ones,** the other way round
- **Open** otherwise

The ratio of the two ratios we tell in each case, with its limits: how different can the two seasons be?

**Would the finder miss more in one season?** We laid trains of 30 clicks into every one of the 2,293 days, four fast and four slow, with one click in twenty lost, and looked whether they are found (`python3 sizes.py plant`). It finds 53% of the fast ones in winter and 51% in summer, 53% and 52% of the slow ones. Winter over summer this is 1.04 and 1.02. So we do not correct for it, and a true ratio within 5% of 1 we would not trust.

## Told beside it, not decisive

- The middle, 0.6 to 0.8 s
- 2016 added, with the finds as published
- December to March against June to September
- How many trains and days there are of each kind, and in how many separate visits
- The three humps of Figure 4 at 0.5, 0.75 and 1 s, which the paper reads as three sizes, and what is left of them without the quarter second

## What could mislead

- **Pace is not size.** Between animals the two go together, but one whale also clicks faster or slower as it dives. "Fast" and "slow" here are trains, not females and males
- **A day is not an animal.** One whale that stays for a week gives seven days
- **Noise.** In winter the sea is louder, so a far whale is lost more easily. That makes winter look poorer than it is, for both kinds
- One place, seven years

## What we have seen

From the authors' table of rows we have seen the share of short distances in each month of the calendar, and in each single month from 2015 to 2022. It jumps from month to month, 1% in May 2021 and 92% in February 2019, and shows no plain season. The trains of T-1651 were looked at by others for their pace within visits, not by season. We have not counted days with fast or slow trains in any month. GPT-6.3 Astra found that Figure 4 is not made of months. We checked it with a program of our own.
