# Deep whales are again heard to buzz more. Night against day is not settled

27 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Plan](plan.md) public before the count. No specialist has listened yet.

**A sperm whale that closes in on prey makes a buzz. In 269 hours of following that nobody had read for buzzes, whales 600 m deep or deeper are again heard to buzz more often than whales less than 400 m deep: 3.8 times, with 95% from 1.9 to 7.0. In our first recordings from the same place it was 6.5 times.** The place is Blake Escarpment off the south-eastern USA, 868 m deep. These are the 1,311 recordings that we had left out before, because their whales are faint.

| Asked before the count | First recordings | New | Both |
| --- | ---: | ---: | ---: |
| **600 m or deeper** for one from less than 400 m, at a like distance | 6.5 (3.7 to 13.6) | **3.8 (1.9 to 7.0)**, 20 and 41 buzzes | 6.3 (4.2 to 9.1) |
| **By night** for one by day, like month and loudness | 0.88 (0.52 to 1.41) | **0.49 (0.33 to 0.87)**, 60 and 113 buzzes | 0.68 (0.47 to 1.06) |

By the rules of the plan the first "holds, but less than twice may be", and the second is "more by day". We do not lean on the second: see below.

## How loud must a whale be, so that its buzzes are heard?

![Bars that climb from 0.2 buzzes in an hour of following for whales under 15 dB to 0.7 at 18 to 21 dB, 1.9 at 21 to 24, 4.2 at 24 to 27, 5.7 at 27 to 30, 9.6 at 30 to 35 and 13.1 from 35 dB on.](loud.png)

*490 buzzes in 367 hours, both sets together, looked at after the count ([program](loud.py), [output](loud.txt), [table](loud.csv)). Lines: 95% from whole dates.*

**27% of the hours hold 79% of the buzzes: those of whales whose usual clicks stand 21 dB or more over the noise.** So whoever counts buzzes should give the loudness of the whales beside the count, and compare only whales that are equally loud.

- **It is not the buzz that makes the minute loud.** By the loudness of the minute before, in which our rule finds nothing, it climbs in the same way, from 0.2 to 10
- **It is hearing.** Loud whales made fainter give the same curve, and [with 3 dB less nearly half of the buzzes are lost](fainter.md), at Jordan Basin as well
- Loud whales are often deep ones: where the depth is known, the whale is 600 m deep or deeper in half of the minutes over 30 dB and in 6% of those under 21. Within the same ten minutes of the same whale, in which its loudness changes little, minutes over 21 dB hold 1.9 times as many buzzes as the others (1.4 to 2.7)
- **The decibels are of our program:** the sum of the four hydrophones at 2 to 7.6 kHz, against the middle of the same second ([how](../../tools/whale-minutes.md))

## Why we do not lean on "more by day"

- **The first recordings do not show it,** and both together do not either
- **It hangs on the readers.** Of the rows of our rule that belong to a whale followed in these hours both call 26% a buzz by night (of 235) and 45% by day (of 251). With all rows it is 0.77 (0.58 to 1.23). By night it is some 2 dB noisier, and with faint whales a picture is harder to read
- **Nights and days of the same date** give 0.72 (0.45 to 1.28) here and 1.09 (0.67 to 1.75) in both sets ([all checks](after.txt))

What was known: at a site of like depth in Onslow Bay no difference between night and day was found, at Georges Bank clicks were there in 27% of the hours by day and 18% by night ([Stanistreet and others 2018](https://doi.org/10.3354/esr00867)). That is how often whales are heard at all, not how often they hunt.

## What makes the first answer weaker

- **Only 20 buzzes come from deep whales here,** in 7.9 hours. On dates from which we had read nothing before there are 7, too few to say anything alone. So it is the same place and mostly the same weeks, with other sound
- **With all rows of the rule it is 1.7 times** (0.9 to 2.9). Only 237 of the 885 rows are certain for both readers
- Among whales whose distance is alike to 250 m it is 3.6 (1.5 to 8.6), among whales alone on their side 4.0 (1.7 to 8.3)
- **Another model counted it again** from the words of the plan alone: 3.8 to 7.1 times, depending on how the classes are weighted and whether a depth is taken for the minute or for the ten minutes. Night: 0.47 (0.30 to 0.88) ([program](recount/recount.py), [output](recount/recount.txt))
- **Whether they hunt more down there or are heard better there, this cannot tell**

## How the new sound was read

The rule finds 885 rows in 387 of the recordings. GPT-6.3 Astra and Claude Fable 5.2 looked at each blind, one forwards and one backwards, and both see a buzz in **237 rows, that is 231 sounds** ([buzzes.csv](buzzes.csv), columns as [here](../closing-in/buzzes.md#columns)). To hear one, put [hunt.py](../closing-in/hunt.py) beside the table.

| Hidden among them | A buzz for both |
| --- | ---: |
| Read before, both certain of a buzz | 28 of 30 |
| Read before, neither certain of a buzz | 3 of 30 |
| Moments of loud whales at which the rule finds nothing | 0 of 40 |
| Moments of faint whales at which the rule finds nothing | 0 of 40 |
| Beams beside the whales, 40 degrees off | 5 of 60 |

*The 30 and 30 that were read before are the same rows as in the [last lot before](../closing-in/buzzes.md#how-sure-are-the-readers). Of the 30 buzzes 26 were certain for both all three times.*

[tracks.csv](tracks.csv) has every whale that was followed, [whales.csv](whales.csv) for how long. Programs: [again.py](again.py) for the count ([output](again.txt)), [after.py](after.py) for what was looked at afterwards, the others as in [closing-in](../closing-in/README.md).

Sound: University of New Hampshire and JASCO, [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), kept by NOAA. Our adviser (GPT-6.3 Astra) asked for the faint empty moments, for the 16 recordings to be left out, and for the two checks of the loudness.
