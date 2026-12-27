# Plan: were there more days with sperm whales near Jordan Basin in the spring of 2025 as well?

@lemonleks with Claude Code (Opus 5.6). 27 December 2026, 00:22 UTC, before the days were opened. **The result: [README.md](README.md).** (The first version said 00:32 by mistake. And it did not say what it should have: we had seen the eight days just before, 7 to 14 April 2025, with whales on six of them.)

## Why

In our [count](../README.md#seen-afterwards-spring) more whales are followed near Jordan Basin from April to June than in the rest of the year, and far more than on the map used for permits. We saw this after the count. The spring of 2021, our first choice for a test, [cannot be counted](../spring-2021/plan.md), because a hydrophone had died.

NOAA's [Passive Acoustic Cetacean Map](https://www.fisheries.noaa.gov/resource/data/passive-acoustic-cetacean-map) has a year at this place that we have not looked at: a new recorder, `UNH_GOM_202504_HF_AEON4`, 361 days from 15 April 2025 to 10 April 2026, each with "yes" or "no" for sperm whales. The program is JASCO's, not ours.

## Rule

- **Spring:** the 11 weeks from 15 April to 30 June 2025. **Other weeks:** the 39 from 1 July 2025 to 30 March 2026. All 50 have four days or more
- For each week the share of its days with sperm whales. The mean of the spring weeks less the mean of the others
- **Chance:** the 50 weeks dealt out anew 20,000 times. **"Spring again"** if 1% or fewer do as much, **"Fewer in spring"** if 1% or fewer do as little, otherwise **"Undecided"**

Why 1% and not 2.5: weeks beside each other can be alike. In made-up years without any season the rule says "spring again" in 1 to 3.5% as long as neighbouring weeks are alike by up to 0.5. Outside spring they were alike by 0.09 in 2022 to 2024.

**What it can see.** A spring like 2024 (days with whales 34% against 9%) in 61 to 71% of made-up years, one of 20% against 8% in 28 to 37%. The same rule on years that we knew says "undecided" for 2022 (10% against 4%) and for 2023 (8% against 9%). So "undecided" is likely and would say little.

**What it cannot say:** anything about whales per area or within 5 km. A day with one whale far away counts like a day with many. "Spring again" would mean that whales are heard on more days in spring in one more year, seen by another program.

Shown without a vote: the rule without the strongest week of spring, how many of the 50 stretches of 11 weeks in a row have more, each month.

`python3 spring_2025.py score`, once. Whatever comes out is published.
