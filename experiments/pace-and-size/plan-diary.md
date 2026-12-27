# Plan · Does one male change his pace?

Written on 27 December 2026, 04:58 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before 666 of the 864 recordings below were heard.

## What we have seen

Large whales click fast at the entrance of the Gulf of Maine and slowly in Jordan Basin. We thought that this is about two places 216 km apart. **At the recorder between them it is about two sides of one recorder:** large whales heard from the north and northwest (270 to 30 degrees) have a middle pace of 1.12 s (76 readings), all others 0.61 (477). On the 13 days with both it is so on every one, 1.69 times (1.47 to 1.94), in 2022, 2023 and 2024.

And it seems to be **the same animal.** From 11 June to 25 July 2022 a whale with 7.96 ms between its pulses, 15.7 m, was read on 23 days. In 30 cases it was read from the north and from elsewhere within 24 hours: 1.67 times slower in the north than itself elsewhere (1.43 to 1.94). On 20 and 21 July it passed the recorder:

| UTC | Pace | Heard from | Distance |
| --- | ---: | --- | ---: |
| 22:41 | 1.58 s | 298° | |
| 23:01 | 1.52 s | 299° | |
| 00:01 | 0.98 s | 289° | 7.7 km |
| 01:01 | 1.08 s | 279° | 3.3 km |
| 02:01 | 0.57 s | 82° | 1.4 km |
| 02:21 | 0.67 s | 67° | 2.1 km |
| 05:01 | 1.49 s, then 0.47 | 41° | 5.8 km |
| 05:21 | 0.60 s | 38° | 7.0 km |

These numbers were found by looking, so they prove nothing yet.

## The test

**Recordings:** every one that AEON2-507 made from 13 to 24 July 2022, 864 of nine minutes, one every twenty. Nobody here has listened to 666 of them. The other 198 ([diary-used.csv](diary-used.csv)) are read again for the picture and do not count.

**He is read** in a recording if blocks of 30 clicks from one direction agree on a spacing, as in [plan-blocks.md](plan-blocks.md), and it is 7.96 ms within 0.05. His pace is that of these same blocks ([diary.py](diary.py)). No return is asked for and no side.

**What decides,** with 30 readings or more on five days or more, otherwise nothing:

1. **Both paces.** 0.7 s or faster in at least 20% of the readings, and 0.9 s or slower in at least 20%
2. **The side.** Middle pace from 270 to 30 degrees over that from elsewhere, whole days drawn 10,000 times. Lower end above 1.25: held. Upper end below 1.25: not held
3. **Within hours.** Ten times or more from one pace to the other between readings that follow within three hours

**One male or two of a size?** If two whales had this spacing they would now and then be heard from two sides at the same time. The program counts recordings in which it comes for a minute or more from two directions 15 degrees apart.

**We expect** 1 and 2 to hold, 1.4 to 2.2 times. Made-up diaries: with two paces by side 58 and 34%, 2.18 times (1.91 to 2.39), 21 changes. With one pace of 0.8 s 23 and 16%, 1.01 times (0.96 to 1.12), 5 changes.

**It is counted once.** SHA-256 of diary.py `0d2c325ea7895272eee42179cdba65dd74131e52b0b6b82956f245b08f8fa0a9`, of blocks.py `34eaf8723119adf774c64bc1562484f20b96b41fc5ca904748eefeadf5274641`, of diary-used.csv `70c6bf1ceed22c63e02d880825137b0c8d6fb8a5d0a4b1c5dc56654395511977`. In blocks.py a rounding fault was put right since plan-blocks.md, our adviser found it: 5.700 less 5.640 is more than 0.060 for a computer.

```sh
python3 diary.py list AEON2-507 2022-07-13 2022-07-24 LIST.json && python3 diary.py read LIST.json OUT 7
python3 diary.py join OUT diary.csv && python3 diary.py count diary.csv diary-used.csv diary.png
```

## What it cannot say

- It is one male, and the days are the best of his that we know. How many males do this is another question
- Why. North of the recorder and south of it are different grounds. We do not know what he hunts there or how deep

**Corrected after the count:** the time at the top was a guess. The commit that made this plan public is of 04:55:40 UTC.
