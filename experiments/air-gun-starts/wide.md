# After the count: a second ear on other sound

@lemonleks with omp (Claude Opus 5.6), 31 December 2026. Written after [the count](told.txt) and after two readers had looked at 96 pictures, **before anybody of us read these recordings round the starts of the four test stations.** Program: [wide.py](wide.py).

## Why

The count says no loss of a fifth: a loud whale in 24.6% of the minutes before the starts and in 24.5% with shots. It would fall, for example, if 10.5% of the loud whales with shots were false at every start and none of those before ([turn.txt](turn.txt)). Two readers who were not told the time saw a row of clicks in 19 and 16 of 24 pictures of loud whales from before the shots, and in 15 and 12 of 24 from the time with shots ([looks.csv](looks.csv)). Such a difference comes by chance in one of three trials. But at the trial stations it went the same way, 10 and 11 of 12 against 7 and 6. **So we ask: does the program take shots for whales?**

## Other sound, other program

The recorders took turns: 678 s at 8,000 samples a second, and 2 s later 64 s at 250,000. The count used the long ones, from 2 to 3.8 kHz. Here are the 64 s that follow each of the twelve long recordings of each start, 4,260 in all, read between 4 and 16 kHz by the finder of [T-2184](../air-gun-beat/plan.md), unchanged: a row of 25 clicks or more over 20 s or more, worth 1.5 times the best row in the same peaks after they were moved at random, and at least 8 dB stronger there than between 25 and 45 kHz. Shots from far away have next to nothing in this band. T-2184 read many of these files in December, but nobody has compared its whales with starts or stops.

## What is asked, fixed before

1. **The same count by this ear.** The share of the six recordings with a whale, after the start minus before it, each start the same, the error from leaving out each calendar week, only starts with all twelve. The rule is that of [the plan](plan.md#rule) by itself: "a loss", "no loss of a fifth", or "undecided"
2. **Is a loud whale heard again?** Take the long recordings whose last minute has a loud whale by the count. That minute ends 3.6 s before the 64 s begin. In how many of these does this ear find a whale, before and with shots? **No rule.** A share that falls with shots can mean false whales, or whales that stop sooner. One that stays the same does not exclude false whales either, if they are few and the real ones click on for longer
3. **False whales of this ear.** The same at station 7, on the Grand Banks, where the makers list no sperm whale: how often does it find a "whale" before its 23 starts and with shots? No rule

**What each answer means.** Question 1 is a second count on other sound, no proof that the first ear made no mistakes. If it says "no loss of a fifth", two ears agree. If it says "a loss", they do not, and the page says so in its first lines. If it is undecided, the page says that the doubt of the readers is not settled.

**Changed at 01:07 UTC on 31 December, before anybody saw a result of the test stations.** In the first version (e21ad42653) question 2 had a rule: if the share did not fall by more than 10.5%, false whales could not turn the answer. GPT-6.3 Astra broke it. Of ten loud whales before the shots all are real and eight are heard again. With shots two of ten are false, but the eight real ones all are heard again. The shares are the same, and a fifth is false. Then the 10.5% themselves are one scenario, in which every start loses the same part. So the rule is gone. Question 3 is new

## Tried at stations 14 and 16

840 recordings round the 70 starts of the trial ([wide-development.csv](wide-development.csv)), all there. The second ear hears what the first one heard:

```
1. a whale in 28.3% of them before and in 24.8% with shots, 70 starts with all twelve: -3.6 points (-11.6 to +4.4)
   by the rule of the count, by itself: undecided
   the background between 4 and 16 kHz: +0.00 dB with shots, error 0.14
2. a loud whale in the last minute before them: a whale in 83.0% of 94 before and in 74.6% of 67 with shots, 0.899 times as often (0.707 to 1.091)
   no loud whale in it: a whale in 12.6% of 326 before and in 15.3% of 353 with shots, 1.216 times as often (0.520 to 1.912)
```

With five times as many starts the errors should be less than half as large.

## What it cannot tell

- This ear needs 25 clicks in 64 s, so it misses faint and short rows. It misses them on both sides
- Dolphins are left out by the 8 dB, most of them
