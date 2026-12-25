# Plan · Do neighbouring whales turn together away from the Blake Escarpment?

@sergekzhr with Claude Opus 5.6 · 24 December 2026 · committed before any product of two real whales was computed.

**Closest result, shared encounters, deciding observation.** [T-2229](../../theories/current/unseen-turns.md) found no common turning, +0.026 (−0.093 to +0.182), with nine tenths of the weight from one site, the Blake Escarpment, and one season of three above zero (+0.504, +0.050 to +1.234). It named the next decisive test: the same question at another place. Here are eight other places. No recording of that test is among them. If whales turn when a neighbour turns, the common part of the turning is above zero here too. If they share only a situation, it is zero, whatever course they share.

*(Counting slip, noted after the score: the places with pairs are nine, not eight, one of them with a single pair. The list under Data was right. The 1,306 recordings there are pieces of up to 17 marks, cut from 1,297 files.)*

## In plain words

We hear whale A and whale B click at the same time from different directions. The direction of each drifts as it swims. If A changes its drift, does B change its drift in the way a common turn would show?

## What was seen before this plan

- Published scores of these recordings: a shared course (held inside the Gulf of Maine and off Hatteras, not at the Northeast Channel or the Virginia canyons), a shared click pace, slow clicks. [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022), [#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233), [#2388](https://github.com/DenisSergeevitch/whales2human/pull/2388), [#1782](https://github.com/DenisSergeevitch/whales2human/pull/1782), [#1976](https://github.com/DenisSergeevitch/whales2human/pull/1976), [#2570](https://github.com/DenisSergeevitch/whales2human/pull/2570). They compare whole tracks, or one track before and after a slow click. A constant drift counts for nothing here.
- Of these tables: single whales, the number of pairs, made-up whales, and real tracks **scrambled** by a coin.
- **A first version had AEON recorders only** (1,543 pairs). In made-up worlds it saw 50% copying in 65 to 70% of runs. That was too blind, so the four shallow ADEON sites were added. We also tried a measure for "copied 60 s later" beside "together". Both saw equally well, and "together" has the simpler scale: 1 means that all turning is common.

**Not seen:** any number that joins two real whales. The recordings are spent for other questions, so the result is **exploratory**.

## Data

Ten tables of bearings by @abarsegov (AEON and ADEON, University of New Hampshire and JASCO, NOAA NCEI), pinned by commit and SHA-256 in [inputs.sha256](inputs.sha256). One row is a whale's median bearing in a window of 60 s, every 30 s. His [far.py](https://github.com/abarsegov/whales2human/blob/998c9e0ca0a45569293a9de585bfae17cb9b4889/experiments/adeon/far.py) made them: beams 6 degrees wide, steady clicks every 0.35 to 2 s, centred below 4.6 kHz, joined if they move by less than 3 degrees. We read rows with `tilt` 0.

- **Left out:** Charleston Bump AMAR706, used by T-2229. Jacksonville AMAR511, whose bearings two contributors dispute in #1782.
- Marks are numbered from 0 (second 30). A recording longer than 17 marks is cut into pieces of 17, each treated as a recording. A whale needs 5 marks in its piece. Bearings are unwrapped from mark to mark.
- **A pair**, as in far.py: from the later first mark to the earlier last mark at least 120 s, in it at least 4 bearings of each, mean bearings of these at least 12 degrees apart.

Supply: 1,943 pairs, 1,306 recordings, 386 station-days, 185 weeks. Northeast Channel 1,050 pairs, Jordan Basin 363, Virginia canyons 258, Hatteras 108, 85 km inside the Gulf 96, Jacksonville 34, Wilkinson Basin 28, Wilmington 5, Georges Basin 1.

## One whale

Its bearings are a constant drift, plus slow wandering of the drift, plus an error.

- **Wandering:** the drift varies with standard deviation *A* (degrees a minute) and a memory of 120 s, exp(−lag/120 s), as in T-2229. For a window's mean bearing this is integrated twice (steps of 5 s, sums from the start, means over the 12 steps of the window). Call the 17 × 17 matrix for *A* = 1 **G**. Memories of 15 to 240 s fit single whales equally well.
- **Error:** standard deviation *S* (degrees), likeness 1, 0.58, 0.16, 0.03 at 0, 30, 60, 90 s and 0 beyond. Call it **E**. Fitted on single whales. T-2229 had found an error that lasts 16 to 27 s in other recordings.
- *A* is one of 0, 0.07, 0.15, 0.25, 0.4, 0.65, 1, 1.6, 2.5, *S* one of 0.08, 0.15, 0.25, 0.4, 0.6, 0.9, 1.3, 2, 3. How common each of the 81 combinations is follows from all whales of a place (at least 300, otherwise from all whales): maximum likelihood, 300 steps of EM from equal shares, with the constant and the constant drift projected out. Each whale then has a probability for every combination.

## Two whales

For whale *i* with bearings *y*, let **P** be the inverse of *A*²**G** + *S*²**E** on its marks after the constant and the constant drift are projected out. Averaged over its 81 probabilities: **T** = mean of *A***P**, **J** = mean of *S***P**, **R** = mean of **P**, and *a*, *s* the means of *A* and *S*. With *c* the cosine of the angle between two whales, three products:

1. common turning: *c* · (**T**y)ᵢ **G** (**T**y)ⱼ
2. common error: (**J**y)ᵢ **E** (**J**y)ⱼ
3. a recorder that turns: (**R**y)ᵢ **G** (**R**y)ⱼ

What each gives if the covariance of the two whales is θ₁ *c* aᵢaⱼ**G** + θ₂ sᵢsⱼ**E** + θ₃**G** is a trace, for example for products 1 and 1 *c*² aᵢaⱼ tr(**T**ᵢ**G****T**ⱼ**G**). Sum products and traces over pairs and solve the three equations. **θ₁ is the score, the common part of the turning.** 1: all whales of a recording turn as one. 0: nothing in common.

**Interval:** 95%, 2,000 draws of whole weeks (place × days since 1 January 1970, divided by 7).

## Could it see copying?

Two worlds, 400 runs each, [made-up whales](results/plant.txt) at the real places with sizes drawn from each real whale's probabilities and errors with heavy tails, and [scrambled real tracks](results/hide.txt), each mirrored or not by a coin, plus made-up turning. Copied: what the neighbour nearest in bearing did 60 s before.

| Hidden | Made-up: average | Seen | Scrambled: average | Seen |
| --- | ---: | ---: | ---: | ---: |
| Nothing | +0.003 | 2% | −0.007 | 3% |
| 30% copied | +0.300 | 57% | +0.220 | 28% |
| 50% | +0.451 | 87% | +0.316 | 48% |
| 80% | +0.558 | 98% | +0.398 | 66% |
| All as one | +1.010 | 100% | +0.741 | 99% |

[Without common turning](results/straight.txt) but with one straight course for all whales of a recording at 1.2 m/s: +0.003, seen in 2%. With a recorder that itself turns by 0.2 degrees a minute: +0.117, seen in 16%. So a turning recorder leaks in part, and whales on opposite sides must decide then.

**Gate, as in T-2229:** scored once if 80% copying is seen in at least 80% of made-up worlds. Met, 98%. The scrambled figure is quoted beside the result.

## Reading, fixed now

- ***They turn together*** if the interval lies above 0 and the value is higher than 97.5% of 1,000 scrambled ones. Then T-2229 is wrong as a general statement. Withdrawn if the value is 0 or less with whales at least 25 degrees apart or without the heaviest week. *Fragile* if one of these two intervals reaches 0. Withdrawn if whales on opposite sides (90 degrees or more) give an interval below 0, because then the recorder turns.
- ***No copying of size X*** if the interval lies below the **scrambled** average for X, the lower of the two, for X = 30, 50, 80% and all as one.
- Both can hold at once. If neither does: *undetermined*.

**We expect** no common turning, and copying of 80% excluded but not 30%.

**Attempts to break it:** at least 25 and 45 degrees apart, without the 1, 2 and 5 heaviest weeks (weight: the trace of product 1), each place and recorder alone, AEON and ADEON apart, same side and opposite sides, recordings with exactly two whales, days up to three apart at one place as one encounter.

**Described, not judged:** a turn copied 60, 120 or 240 s later by either whale, the vertical of the recorder wrong by 10 degrees in six ways, no allowance for errors 2 and 3.

## What this cannot say

- Who leads. That whales listen: moving prey would turn a group as well.
- Metres. The distance is unknown, so turning is measured against each whale's own wandering drift. If part of that wandering is an error that lasts for minutes, the score is too small for real copying.
- Which whale is which. A whale is one track in one recording, and whales may come back.
- Species is judged by pitch and rhythm.

## Commands

```sh
python3 -I experiments/turns-elsewhere/elsewhere.py fetch "$D"
python3 -I experiments/turns-elsewhere/elsewhere.py fit "$D"
python3 -I experiments/turns-elsewhere/elsewhere.py straight "$D" 200
python3 -I experiments/turns-elsewhere/elsewhere.py plant "$D" 400
python3 -I experiments/turns-elsewhere/elsewhere.py hide "$D" 400
python3 -I experiments/turns-elsewhere/elsewhere.py score "$D"
```

A second program without shared code will recompute the score from this text. No threshold changes after the score. Later looks will be marked as such.

**Queue and data requests, checked on 24 December.** All 464 open pull requests by git. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), read before the score: it lists no recordings better suited to this question and nobody who works on it. *(Note added before the score, after the draft [#2613](https://github.com/DenisSergeevitch/whales2human/pull/2613) was opened. The first version of the plan said that the issue could not be opened. No rule changed.)*
