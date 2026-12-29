# Plan: is the large male that we hear later the same one? Off Monterey, by the length of the whale

29 December 2026, @lemonleks. Written before the length of any whale of 2016 or of 2023 to 2026 was measured. It builds on [the lengths of T-4622](../monterey-lengths/README.md).

**Why.** At known gathering places males stay [from a few days to a few weeks](https://doi.org/10.1139/z02-102), 10 to 30 of them at a time. This was seen with photographs of flukes. For the whales that pass the hydrophone off Monterey we know of no such number. The hydrophone sees no flukes, but it can tell the length of a whale from the pulses inside its clicks. Whoever counts whales by sound needs the answer too: if we hear a large male again after some hours, is it a new one?

## What the open years show

733 trains of clicks with 7 ms and more from pulse to pulse, on 183 days of 2015 and 2017 to 2022. We take two trains and look at the difference of their times. If one whale made both, it is small. If two whales did, it is as between trains that lie weeks apart. A mixture of the two tells what share of the pairs fits one whale:

| Between the two trains | Pairs of days | Fit one whale (95% limits) | Differ by less than 0.15 ms |
| --- | --- | --- | --- |
| less than 5 minutes | 63 | 88% (78 to 96) | 90% |
| 0 to 1 hour | 120 | 81% (71 to 89) | 76% |
| 1 to 3 hours | 97 | 80% (71 to 89) | 68% |
| 3 to 6 hours | 83 | 77% (62 to 88) | 64% |
| 6 to 12 hours | 67 | 81% (67 to 91) | 69% |
| 12 to 18 hours | 32 | 65% (45 to 82) | 59% |
| 18 to 24 hours | 18 | 49% (26 to 82) | 46% |
| 24 to 36 hours | 23 | 18% (0 to 46) | 29% |
| 36 to 48 hours | 15 | 24% (0 to 55) | 28% |
| 48 to 72 hours | 23 | 4% (0 to 23) | 20% |
| 72 to 120 hours | 42 | 0% (0 to 8) | 12% |
| 10 to 400 days | 3,806 | taken as 0% | 15% |

**So within half a day the large male that we hear seems to be mostly the same one, and after two days another one.** 6 to 18 hours apart 78% of the pairs fit one whale (65 to 88), 2 to 5 days apart 0% (0 to 6). This is a model of many pairs. It does not say who made a single pair, nor that a male was there all the time. The two halves of the years give 78 and 77%, and 0 and 3%. With other choices, such as one hydrophone, one season, every second train, or 7.5 ms and more, the first lies between 72 and 92% and the second stays at 0% (`python3 stay.py try`).

The fit also tells how much the time of one whale wanders: two trains of the same five minutes differ by 0.05 ms (standard deviation), trains hours apart by 0.12 ms. That one whale varies by some 0.2 ms [is known](https://doi.org/10.1121/1.5047657).

We had looked at these days before we had the question, so they cannot prove it.

## The rules

1. **Within half a day most pairs fit one whale:** 6 to 18 hours apart the share has a lower 95% limit over 50%
2. **After two days most do not:** 48 to 120 hours apart the share has an upper 95% limit under 40%. We take 40 and not 50% because the fit finds fewer pairs of one whale than there are, as the made-up males below show

A rule that does not hold is open, not proved wrong. It is open too if its pairs come from fewer than 10 clusters of days (defined below). In the open years they come from 39 and 21. Told beside them, without a rule: the table above for the new days, and the two shares with the other choices.

## The days

The [347 days of 2016](days-2016.txt) and the [1,159 days from 1 January 2023 to 1 December 2026](../monterey-sizes/new-days.txt) that have a recording, 1,506 in all. **One count on all of them together, when all are there.** The program stops if one is missing. It is published whatever it says. Until then we look at no length of these days.

The clicks of these days are being found now with [our copy of the authors' detector](https://github.com/lemonleks/whales2human/blob/4b199c8a16/experiments/monterey-2016/detector.py), 2016 too with the settings of the other years. The finds of 2016 are first used for [their own count](https://github.com/lemonleks/whales2human/blob/4b199c8a16/experiments/monterey-2016/plan.md).

## The whole method

**From finds to trains** ([`monterey_pace.py`](../monterey_pace.py), T-1651, unchanged). A find is a sound of 8.125 to 32.5 ms in the band 1.4 to 4 kHz. A train is a chain of finds with 0.35 to 2.5 s between them that maximises one point for each find less (change of the logarithm of the distance / 0.15)². We keep a train if

- it has 20 finds or more, and the median change of the logarithm of the distance is below 0.05
- there is less than one other find a second in it, and in less than 40% of its distances a find lies halfway
- it does not keep an even beat, as a machine does: its finds lie less than 5 ms off (standard deviation). No train of that day within 1% of such a beat is kept either

Of a day with more than 24 trains we take 24, evenly by their order.

**From a train to the time between pulses** ([`lengths.py`](../monterey-lengths/lengths.py), T-4622, unchanged). MBARI's sound at 16,000 samples a second, 1.5 to 7.6 kHz. In each click we take the loudest place from 5 ms before to 30 ms after the find. The click counts if this place, over 1 ms, is more than 12 dB louder than the mean of the sound from 64 to 38 ms before it. A train needs 16 such clicks. For each we take 26 ms of sound from 4 ms before the loudest place, and the cepstrum of its spectrum from 1.8 to 7.4 kHz. We take the mean of the odd clicks and that of the even ones, less a running median over 1.2 ms. Each has a most prominent peak between 1.9 and 12 ms. If the two lie less than 0.08 ms apart, their middle is the time of the train, else it has none. **Only trains with 7 ms and more go on,** 14.5 m or longer.

**From the trains to the share that fits one whale** ([`stay.py`](stay.py)).

- We take all pairs of trains on the same hydrophone. It was changed on 13 June 2017, 7 August 2024 and 10 April 2025. The difference is that of their times, without its sign
- **Each pair of days weighs the same,** however many trains it has. A day with itself is such a pair too. So a pair of trains weighs 1 / (pairs of trains of the same two days with this distance in time)
- **One whale:** its differences follow a normal curve around zero, without the sign. Their standard deviation σ, before the sign is dropped, is free, from 0.02 to 0.15 ms in steps of 0.01
- **Two whales:** their differences are those of trains 240 to 9,600 hours apart, all hydrophones together, on a grid of 0.005 ms and smoothed with a normal curve of 0.05 ms
- **The share p that fits one whale,** 0 to 100% in steps of 1%, and σ are those with the highest sum of weight × log(p × one whale + (1 - p) × two whales) over the pairs. This is done anew for each distance in time. If p is 0, σ is not estimated
- **Limits:** a cluster is a row of days with a large male, and ends if the next one is more than 5 days later. We draw as many clusters as there are, with repeats, 2,000 times (numpy, seed 1230), and work out everything anew each time, also the differences between two whales. The limits are the 2.5% and 97.5% places. If more than 5% of the draws have no pair, there are no limits and the question is open. They are limits of this model

```sh
python3 stay.py pull TABLES OUT days-2016.txt && python3 stay.py pull TABLES OUT ../monterey-sizes/new-days.txt
python3 stay.py tell TABLES OUT
```

## Would the program see it?

We made up four years of males, 60 times for each line. 65 males come at random moments and each gives six trains on average, about as in 2019 to 2022. Each can be heard for the days in the first column, a fifth more or less. The time between his pulses wanders by 0.08 ms from hour to hour, and 7% of the trains are measured wrong (`python3 stay.py plant`).

| Days that a male is heard | 6 to 18 hours apart: from one male in truth | found | 2 to 5 days apart: from one male in truth | found | Rule 1 holds | Rule 2 holds | Both |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | 55% | 47% (0 to 100) | 0% | 4% (0 to 29) | 0% | 12% | 0% |
| 0.5 | 95% | 83% (73 to 94) | 0% | 11% (0 to 57) | 100% | 15% | 15% |
| 1 | 96% | 84% (75 to 93) | 0% | 6% (0 to 25) | 100% | 23% | 23% |
| 1.5 | 95% | 83% (75 to 93) | 0% | 7% (0 to 30) | 100% | 38% | 38% |
| 2 | 94% | 82% (73 to 90) | 7% | 11% (0 to 41) | 100% | 47% | 47% |
| 3 | 92% | 80% (70 to 88) | 43% | 36% (20 to 61) | 100% | 2% | 2% |
| 4 | 89% | 78% (66 to 87) | 56% | 50% (35 to 65) | 100% | 0% | 0% |
| 7 | 83% | 72% (61 to 83) | 69% | 60% (48 to 72) | 88% | 0% | 0% |
| 14 | 67% | 58% (42 to 72) | 61% | 53% (40 to 65) | 23% | 0% | 0% |

- **Both rules hold together only if a male is heard for about half a day to two days.** With three days or more rule 2 almost never holds
- If a male is heard for a short time, rule 2 often stays open, because few other males come within two to five days
- The fit finds about 87 of 100 pairs of one male

This tests the arithmetic. It does not prove that real males come at random.

## With the same days

We repeat the count of [T-4622](../monterey-lengths/plan.md) on 2023 to 2026, its rules unchanged: `python3 ../monterey-lengths/lengths.py tell TABLES OUT 2023-01-01 2026-12-01`.

## What it cannot tell

- **How long a male stays off Monterey.** We only know whether the male that we hear later is the same. One that stays but is silent, points away or is out of hearing for some days looks as if it had left. One that leaves and comes back within hours looks as if it had stayed
- **Whether a whale is new after a silence.** Between nearly all pairs of trains other trains were heard. The question is about time, not about silence
- **Which trains are from one male.** On 15 January 2021 the times go 8.66, 7.65, 8.59, 7.60 ms within four hours. These may be two males that take turns, but we do not know
- **Two males of one length.** If males of one length came together, the share would be too high
- **Females and young,** and males whose clicks are mixed with those of others
- **Whether a male comes back after weeks.** The length is too weak a name for that

GPT-6.3 Astra checked this plan before it was public. It found that an earlier measure of ours hung on how close two times must be to count as the same, that the program left out 2016, and that we had said "stay" where we only know "the same".
