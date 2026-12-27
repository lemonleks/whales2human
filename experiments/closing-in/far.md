# A whale that is deep and near the recorder is heard to hunt four times as often as the others

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). Exploratory. [Plan](plan-far.md) public before the count, the part on depth looked at afterwards.

**A sperm whale that closes in on prey makes a buzz. At Blake Escarpment, off the south-eastern USA, whales deeper than 600 m and within 1.5 km of the recorder are heard to buzz 15 times an hour (11 to 18), all others that we follow 3.4 times (2.6 to 4.2).** So a count of buzzes at one recorder tells first where the whales were, and only then how much they hunt. [On 269 hours of other sound](../closing-in-faint/README.md) from there, with fainter whales, the depth counts again: 600 m or deeper 3.8 times as often as less than 400 m (1.9 to 7.0).

![Bars for three distances and three depths. Up to 1.5 km: 14.4 buzzes heard in an hour of following from whales deeper than 600 m, 5.0 from 400 to 600 m, 2.1 from less than 400 m. From 1.5 to 2.5 km: 8.2, 4.2 and 0.7. From 2.5 km on: 4.1, 3.9 and 1.2.](far.png)

*48 hours in which whales were followed 629 times, on 98 recorder-days at 14 recorders, 44 of the hours at Blake Escarpment, where the recorder lies 868 m deep. 220 buzzes, each called one by two blind readers ([table](buzzes.md)). Lines: 95% from whole days.*

| Buzzes heard in an hour of following | Up to 1.5 km | 1.5 to 2.5 km | 2.5 km or more |
| --- | ---: | ---: | ---: |
| Deeper than 600 m | **14.4** (11.1 to 17.6) | 8.2 (5.1 to 12.4) | 4.1 (1.4 to 6.4) |
| 400 to 600 m | 5.0 (2.1 to 7.8) | 4.2 (1.8 to 7.7) | 3.9 (1.7 to 6.2) |
| Less than 400 m | 2.1 (0.5 to 4.0) | 0.7 (0 to 2.0) | 1.2 (0.6 to 2.1) |

Near and deep against all other minutes: 4.5 times as many (3.4 to 5.9) ([program](far_depth.py), [output](far-depth.txt)).

**It compares whales. It does not say what happens if one comes closer.** Within the same recording it is 3.1 times (1.8 to 6.2). Only in 44 of the 629 cases is a whale on both sides of these limits within its ten minutes, and there it makes no difference: 1.0 times (0.5 to 2.0). They cross the limits by little, so this cannot decide.

**Which recordings.** All of these recorders in which the usual clicks of a whale come at 25 dB or more over the noise at some time, and in them every whale with a known distance that has no other within 8 degrees. The echo of a whale off the surface, or a second track of it, is no other whale ([list](tracks.csv)). The rule that finds the buzzes was made on some of them, at the same place ([T-3287](../../theories/current/buzz-ends-in-sound.md)). Without all that were searched there it is 11 near and deep (3 to 25, only 8 buzzes) and 2.6 elsewhere (1.6 to 3.9). So it should be tried at another place.

## If you count hunting by sound

- **Compare days, months or places only among whales at a like distance and depth.** Else a month in which they stay nearer looks like a month of more hunting
- **A day without a buzz means little** if no whale was near and deep. Here that was so in 43 of 48 hours
- **With one hydrophone you have no distance, but you have the loudness.** In 100 recordings from Blake Escarpment the clicks at a single hydrophone stand 1.1 dB higher over the noise in the minute before one with a buzz than in the other minutes of the same recording (0.4 to 1.9). That is little and holds in 59 of the 100, but each of the four hydrophones says it by itself. Among minutes that have no buzz themselves it is 1.6 dB (0.3 to 3.0). It may be the nearness of the whale or a hunt that goes on ([program](louder.py), [output](louder.txt))
- **Give the hours of following beside the buzzes.** [whales.csv](whales.csv) has them for each whale here, and the [tables of whales](../../tools/whale-minutes.md) have distance and depth for each minute

## What we had planned to ask

How often is a whale 3.5 km away heard to buzz, for each time that one at 1.5 km is? **0.22 times** (0.11 to 0.37), 193 buzzes in 48 hours ([program](far.py), [output](far.txt)). By our rule: far whales are heard less than half as often. Another model wrote its own program from the words of the plan and got the same, 0.22 (0.11 to 0.37).

**We do not take this for the work of the distance alone.** Far whales are followed higher up, 326 m in the middle against 596 m, and higher up fewer buzzes are heard at any distance. Within the same 100 m of depth it is 0.51 (0.28 to 0.79). The other model found this after the count. So whether the distance alone halves it stays open.

## What it is not

| Could it be that | Looked at afterwards ([program](far_after.py), [output](far-after.txt)) |
| --- | --- |
| buzzes of far whales go to no whale or to another? | No. By the beam in which they are found, whosoever they are: 0.23 (0.11 to 0.39) |
| the readers are less sure of far ones? | Hardly. With all rows of the rule: 0.30 (0.20 to 0.42) |
| one day makes it? | No. Without any one of the 92 days it is 0.17 to 0.25 |
| the limits of 600 m and 1.5 km were picked to fit? | No. Our adviser (GPT-6.3 Astra) moved them from 400 to 700 m and from 1 to 2.5 km: 2.9 to 5.5 times. With all heights changed by up to 3 degrees 3.8 to 4.6 |
| near whales drown the far ones? | Perhaps. Whales 2 km away or farther: 1.1 an hour (0.2 to 1.9) if another is within 1.5 km, 2.4 (1.5 to 3.6) if not |

*The first three rows are about the planned number.*

## What it does not say

- **Whether they hunt more down there or are only heard better.** Whales may hunt more near the floor, or be heard better there because the recorder lies there too. This sound alone cannot tell. Whales with tags would
- **What share of the hunts is heard.** An hour of following is not an hour of hunting
- **Whales without a position.** In 2,244 more minutes too few echoes come in to place the whale. They hold 66 buzzes and are in none of these numbers
- **Other places.** Outside of Blake Escarpment there are 12 buzzes in 5 hours, too few
- **One hydrophone.** This is a sum of four, aimed at each whale, 16,000 samples a second. [One of them shows four in ten](single.md) of what the four show
- **Exact distances.** They are calculated from the echoes of the clicks. In a trial the middle error was 6% and 20 m of depth for near whales, 11% and 43 m for far ones
- **Whales too faint to be followed** are not in it at any distance

## What was known

A buzz was worked out to be heard at 6 km ([Madsen and others 2002](https://doi.org/10.1007/s00265-002-0548-1)) or at "between 3.3 and 10 km, depending on sea state and animal orientation" ([Mathias and others 2012](https://doi.org/10.1121/1.4726005)). That is the farthest. Ours came from 4.8 km. How many are heard at which distance and depth we have not found. We searched the full texts of these two and of [Mathias and others 2013](https://doi.org/10.1121/1.4816565) for it, and the web once.

**Somebody has asked for this.** A report for the U.S. Navy counted 43 buzzes in 241 recording days at ten recorders from Jacksonville to Cape Hatteras. Its authors think that "some recorders were positioned too far from the immediate area of foraging activity and thus were not able to record foraging buzzes", and that tracking or tagging would be needed to tell ([Yack and others 2016](https://navymarinespeciesmonitoring.us/application/files/2217/6549/5378/Yack_et_al._2016_-_Sperm_Whale_Behavior.pdf), page 31).

Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), kept by NOAA.

*Corrected on 27 December, 13:30 UTC, after our adviser. For half an hour this page said that some of the recordings had been chosen because a buzz is heard in them. That was wrong, all were taken by the loudness of the whales alone. It also took echoes of a whale for other whales, and so left out many that were alone.*
