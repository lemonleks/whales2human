# Plan · Do large males click at half the pace in Jordan Basin?

Written on 27 December 2026, 03:51 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the program below was run on whales. It follows the [first plan](plan.md), which was scored once at 03:49 UTC ([output](test.txt)).

## What the first test gave

**No verdict.** Five recorders inside the Gulf of Maine have 27 visits at 0.6 s or less, the plan asked for 30. Of these 27 whales 89% are 12 m or longer (70 to 100), of the strict reading 92% of 25.

**What we expected was wrong.** We thought that shallow water makes large whales click fast. In Jordan Basin, 224 m deep, they click slowly, as the rule says. At the entrance, 240 m deep, they do not.

**Found after that score, so it proves nothing yet.** Visits of large whales, read twice:

| | Entrance, 2022 to 2024 | 85 km inside | Jordan Basin |
| --- | ---: | ---: | ---: |
| Visits | 264 | 88 | 107 |
| Usual time between clicks | 0.53 s | 0.73 s | 1.08 s |
| Length, middle | 14.1 m | 15.0 m | 14.8 m |

- **In the same weeks:** 19 weeks with large whales at the entrance and in Jordan Basin, 0.51 against 1.08 s, slower in Jordan Basin in 18 of them
- **At the same loudness:** 14 to 18 dB over the noise 0.52 to 0.54 s against 0.99 to 1.06. So it is not that faint slow whales are lost, the program follows them in Jordan Basin

## The test

All these recordings had been picked because many clicks were heard in the hour. That favours whales that click fast. **So we ask recordings that a lot has chosen.** For the [count of whales per area](https://github.com/lemonleks/whales2human/tree/data/whale-distances/experiments/whales-per-area) we had heard 21,299 of them on 26 December, 6,884 at the entrance (2022, 2023, 2024) and 2,827 in Jordan Basin (AEON4-504, AEON4JOB-929), none of them among the recordings used so far. Our program follows 400 whales at the entrance in them and 63 in Jordan Basin.

**What we know of them:** how many whales, when and how far away. **What we do not know:** their pace by place and any spacing of their pulses. Pace stands in a [table](https://github.com/lemonleks/whales2human/blob/data/whale-distances/experiments/whale-distances/new/distances-new.csv) that we made ourselves, we have not looked at it by place.

**Rules,** in [rows.py](rows.py) and [places.py](places.py):

1. A whale counts if its row passes rule 1 of the first plan and the strict reading there, and its spacing is 5.0 ms or more. Read twice it cannot be, a lot rarely draws two recordings of one hour.
2. One value for each recorder and day: the middle pace of its large whales.
3. **The number:** the middle of the days in Jordan Basin over that at the entrance. Interval: 10,000 draws of whole weeks, each place by itself.

**Verdict,** with 15 days or more at both places, otherwise none:

- Lower end above 1.25: **held, large males click more slowly in Jordan Basin**
- Upper end below 1.25: **not held**
- Otherwise: **cannot tell**

**We expect** about 2, and 1.3 to 1.4 for the place 85 km inside, which is given beside it without a vote. So is the same with 317 recordings within an hour of a known whale (511 with the place 85 km inside).

The programs were tried on made-up whales: with a factor of 2 planted they give 1.93 (1.80 to 2.09), without one 0.97 (0.90 to 1.04).

SHA-256 of `places.py` `488a3d7af7614055dabd30a9a3cc30f4f00beccb017d578c39b97ce1db917dd4`, of `rows.py` `a0b137de3e623872b66bd69bfba37e7384ae0779a6a5dec635f65f0ce65c17dd`.

## What it cannot say

- They are the same recorders and seasons as before, and partly the same whales. A test on new years needs sound that is not open yet: at both places the recorders of April 2025 to April 2026.
- Why. The two places are 216 km apart and equally deep. Prey, the way of hunting, or which males go where are all open.
- A spacing read once can be an echo now and then. Echoes off the surface or the floor would hit both places.
