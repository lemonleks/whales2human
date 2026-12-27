# Do sperm whales off the south-eastern USA hunt more by night? Not settled

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan-night.md) public before the count.

*Two hours after this count we made [another one](../closing-in-faint/README.md) at the same place, with 269 more hours of fainter whales. There it is 0.49 by night for one by day (0.33 to 0.87), and in both together 0.68 (0.47 to 1.06). So a difference by day is possible, a doubling by night is unlikely, and it is not settled. The rest of this page is the first count.*

**A sperm whale that closes in on prey makes a buzz. At Blake Escarpment, in 868 m of water, 0.88 buzzes are heard by night for each one by day, with 95% from 0.52 to 1.41. So in the planned comparison neither night nor day has twice as many, and a smaller difference stays possible.** For the whales of the western Atlantic the main study with tags could not compare the two, because its tags were on by day ([Watwood and others 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)).

![Eight bars, one for each three hours by the sun. 3.6 buzzes heard in an hour of following from midnight on, then 2.9, 2.4, 4.6 before noon, 3.4, 3.6, 2.6 and 2.4 before midnight. Their ranges of error overlap widely.](night.png)

*316 buzzes in 98 hours, whales followed 1,141 times on 47 dates, November 2018 to October 2020. Each buzz is one for two blind readers ([table](buzzes.md)). Lines: 95% from whole dates.*

| By night for each one by day | | Buzzes by night | By day |
| --- | ---: | ---: | ---: |
| **Planned: like recorder, month and loudness** | **0.88** (0.52 to 1.41) | 150 in 48 h | 141 in 40 h |
| Like recorder and month only | 0.76 (0.41 to 1.31) | 153 in 53 h | 142 in 40 h |
| Like loudness, distance and depth | 0.89 (0.59 to 1.30) | 94 in 32 h | 119 in 34 h |
| Like noise in place of like loudness | 0.80 (0.42 to 1.88) | 121 in 45 h | 117 in 33 h |
| Only buzzes in which the usual clicks of the whale stop | 0.75 (0.37 to 1.38) | 89 in 48 h | 86 in 40 h |
| Only nights and days of the same date | 1.34 (0.61 to 2.70) | 90 in 28 h | 71 in 24 h |
| Without the second recorder where both began within ten minutes | 0.79 (0.45 to 1.36) | 129 in 41 h | 132 in 36 h |
| Without twilight | 0.86 (0.49 to 1.41) | 128 in 41 h | 129 in 36 h |
| Without the date with the most | 0.79 (0.48 to 1.37) | 139 in 47 h | 123 in 36 h |

**Depth:** no clear difference. By night 29 m less than by day in the same month, with 95% from 153 m less to 94 m more. A depth is known in three of four minutes by night and in two of three by day.

## What it says and what not

- **A doubling is ruled out, a smaller difference is not.** A third fewer or a third more by night still fits. With made-up buzzes a doubling is recognised in 169 of 200 tries, one and a half times in 98
- **Heard to hunt. It is noisier there by night,** by some 4 dB where a buzz lies, and that matters. With 3.6 dB more noise in the sound of the day our rule would lose 35% of its buzzes, with 6.2 dB 52% ([program](night_noise.py), [output](night-noise.txt)). So the planned number compares only whales whose clicks stand equally high over the noise, and with 20 classes in place of 3 it is the same, 0.90 (0.53 to 1.42). If one takes the second line of the table and corrects it for the lost ones instead, it is 1.2 to 1.3, with 95% up to 2.2 ([output](night-after.txt)). By that way a doubling by night is not quite ruled out
- **One place, 47 dates,** mostly October, November, June and July. Off Jacksonville and in Onslow Bay, at the edge of the shelf in 168 to 366 m, a [report for the U.S. Navy](https://navymarinespeciesmonitoring.us/application/files/2217/6549/5378/Yack_et_al._2016_-_Sperm_Whale_Behavior.pdf) found that sperm whales forage "primarily at night". That is by how often they click there. Whales that come to the edge by night and hunt in deep water at all hours would fit both
- **Only whales that click.** How many of them are at the surface and silent is not counted

Program: [night.py](night.py), outputs: [the count](night.txt), [the hours](night-hours.txt), [the trial with made-up buzzes](night-try.txt). Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), kept by NOAA. Our adviser (GPT-6.3 Astra) broke the first draft of the plan before the count.
