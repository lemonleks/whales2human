# Plan: do sperm whales off Monterey click faster in winter, in years that we have not looked at?

29 December 2026, @lemonleks. Public before the clicks of these years were found.

*Changed on 29 December, 03:45 UTC, when none of the new days had been searched for clicks yet: the program compares the dates of the tables and not only their number, it also tells the slow visits, and the chances of each verdict come from a program. The test and its rule are as they were ([before](https://github.com/lemonleks/whales2human/blob/9e549397fd/experiments/monterey-sizes/plan-pace.md)).*

In the open tables of 2015 to 2022, without 2016, the whales clicked faster in winter than in summer: 0.74 s from click to click against 0.83 s, 0.900 times (95% limits 0.830 to 0.975). We saw this while we checked [a study](README.md), and tried several ways to count. So it is a lead and no result. The sound after 2022 is open, and we know of nobody who has looked at the pace in it.

## The test

- **The days:** the 1,159 days of [`new-days.txt`](new-days.txt), 1 January 2023 to 6 August 2024 and 10 April 2025 to 1 December 2026, 530 in winter and 629 in summer. All must be there
- **The finds:** made from [the sound](https://registry.opendata.aws/pacific-sound/) by our copy of the authors' detector ([T-4598](https://github.com/DenisSergeevitch/whales2human/pull/4598)) with the settings of their Table S3, and the noise hop of 0.496 s (305 steps) of their program where the table has 0.5 s, written as Raven writes them. They are being made for [another plan](https://github.com/lemonleks/whales2human/blob/research/monterey-days/experiments/monterey-days/plan.md), too
- **The pace** is the time from click to click. In a train of 20 even clicks or more it is the median, and only trains that the finder of T-1651 lets through count. For a day we take the geometric mean of its trains, for a visit that of its days, for a season that of its visits, each with one vote
- **A visit** is a row of days with trains, each at most two days after the last. It belongs to winter if more than half of its days with trains lie in November to April, else to summer
- **One count:** `python3 pace.py new TABLES new-pace.csv`, as it stands here

## The rule

One number decides: the pace of winter over that of summer.

- **Held:** it is below 1, and in at least 9,500 of 10,000 drawings of the visits within each season (seed 1230) it is too
- **Not held:** it is 1 or more
- **Open** otherwise

If the new years are like the old ones, we expect about 128 visits. Drawn from the old visits, the rule says "held" in 56%, "open" in 41% and "not held" in 4% of the cases. If the season did nothing, it would say "held" in 5% (`python3 pace.py power`). So "open" would be no surprise.

## Told beside it, not decisive

- The two instruments apart, the one until August 2024 and the one from April 2025
- Old and new years together
- How many visits are slower than 1.2 s in winter and in summer. In the old years most of the difference came from 6 and 17 such visits

## What the answers mean

- **Held:** the trains of clicks that are heard off Monterey are faster in winter. The mix of whales or what they do changes with the season. Which of the two, the pace does not tell
- **Not held:** the lead does not repeat. Whether it was chance or the sea has changed, this does not tell
- In no case does this say how many females there are

## What we have seen of these days

The noise of every day, and how well whales laid into the sound are found, from [T-2734](../../theories/failed/killer-whales-monterey.md). Its minutes with sperm whales, found by another detector, have not been looked at by month, and they hold no pace.
