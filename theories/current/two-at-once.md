# T-5600 · The shared pace off eastern Canada, rebuilt from the sound: is it two whales?

**A second program read 16,179 recordings again and finds it too: trains of clicks heard hours apart have a similar pace.** With all our clear trains the likeness is +0.13 (0.11 to 0.15), weaker than the published +0.23. With only those trains that clearly beat shuffled clicks it is **+0.21 (0.18 to 0.24)**. That stricter choice also leaves out crowded recordings, so we do not know why it is higher. The [forecast of the next train](../../discoveries/next-train-pace.md) comes back as well, but much smaller.

**Whether two different whales share the pace stays undecided.** If two trains really sound at the same moment, they are not one whale heard twice. We found 1,453 **candidate overlaps**. We cannot call them two whales: in made-up sums of unrelated recordings our program built both trains mostly from one recording in 9% of such pairs. The candidates are alike, but by our rules not surely enough, and nothing is surely left where one of the two is clearly louder. A reviewer also found a mistake in the check behind this row, after the score.

@solucas1 with Claude Code · 1 January 2027 · [Plan](../../experiments/two-at-once/plan.md), public before any pace was compared and changed three times before the score · [gates](../../experiments/two-at-once/gates.txt) · [score](../../experiments/two-at-once/score.txt) (it prints T2 as undecided, but T2 had lost its vote) · [checks without a vote](../../experiments/two-at-once/after.txt) · [added after the score](../../experiments/two-at-once/more.txt) · [replay](../../experiments/README.md#two-trains-at-once)

**These are the recordings of T-4020 and T-5150.** No new whales, no listening test, no check of the progress bar.

## Why it matters here

A claim that one whale's clicks change another's pace has to beat the pace they share anyway. [T-4020](../../discoveries/pace-hours-canada.md) and [T-5150](../../discoveries/next-train-pace.md) call two trains different whales when the spacing of pulses inside their clicks differs. Both say that this is not certain and that no second program had rebuilt the trains from the sound. So two questions were open. Is the likeness real, or a fault of the program? And is it two whales, or one whale heard again with its spacing misread?

## Rebuilt from the sound: yes

| Row | Ours | First program |
| --- | --- | --- |
| **R** Clear trains with different spacing, 0.5 to 3.1 h apart | **+0.13 (0.11 to 0.15)**, 85,259 pairs, 522 weeks | +0.23 (0.20 to 0.25) |
| that less pairs 1 to 3 days apart | +0.09 (0.06 to 0.11) | +0.15 (0.12 to 0.17) |
| **RS** Only trains that clearly beat shuffled clicks, a stricter choice | **+0.21 (0.18 to 0.24)**, 40,656 pairs, 514 weeks | |
| that less pairs 1 to 3 days apart | +0.15 (0.12 to 0.18) | |
| **F** Squared error that the earlier pace takes off the forecast, T-5150's own program on our trains | **1.5% (0.2 to 3.1%)**, 3,298 forecasts | 5.7% (4.3 to 7.2%) |
| the same with sure trains only, chosen after the score | 4.4% (2.1 to 7.0%), 2,574 forecasts | |

1 is the same pace, 0 that of strangers. All three planned rows say yes. All 16 deployments are above zero in R, 11 of them surely.

**The stricter choice is a sensitivity result, and its reason is open.** We moved every click by up to 3 s at random and looked at how good the best chance train was. RS keeps only trains clearly better than that. The trains it drops are alike by only +0.05, and not surely more than on other days (+0.03, -0.01 to 0.06). Two explanations fit, and we cannot choose between them:

- **False trains.** In a crowded recording a program can string clicks of several whales into a steady train, and such trains dilute the likeness.
- **Other situations.** RS also drops every recording with more than 600 clicks. Whales in quiet recordings may behave differently and share a pace more.

Crowding alone goes some of the way. With all clear trains, R is +0.15 (0.13 to 0.18) in recordings of up to 600 clicks and +0.21 (0.17 to 0.25) in those of up to 300, a split @cheack [chose and counted first](https://github.com/DenisSergeevitch/whales2human/pull/5600#issuecomment-8291891908) after our score. F is also higher with the stricter choice, and that was tried after the score.

**F is weak with all trains.** At station 19 the earlier pace makes the forecast worse (-1.9%), and without station 5 the saving is 0.7%.

## Candidate overlaps: undecided

We took pairs of trains that overlap by 10 seconds or more in one recording, and removed what looked like echoes, split trains and whales in step. 1,453 pairs were left. They are candidates for two whales at once, not shown ones. The plan and the outputs, written earlier, still say "two animals at once".

| | Likeness |
| --- | --- |
| Candidate overlaps | +0.24 (0.18 to 0.30), 1,453 pairs, 333 weeks |
| Taken off, as planned, for what our program makes by itself | +0.06 |
| **T1** The first less the second | **+0.18 (0.10 to 0.26)** |
| Trains 1 to 3 days apart at the same hour | +0.07 (0.02 to 0.12) |
| **T1 less those** | **+0.11 (0.02 to 0.20)** |

For a yes both lower ends had to pass +0.05. The first does, the last does not. For a no the upper end of the first row had to stay below +0.10, and it is far above. **Undecided.**

**How close this is, said openly.**

- **The rule.** Until a few minutes before the score the plan asked only that the last lower end is above 0, and then this would be a yes. We raised the limit because in made-up worlds with a slow common level the old rule said yes in 30% of cases.
- **Our mistake.** To see what the program makes up by itself we laid unrelated recordings over each other. Their pairs were alike by +0.06, and we took that off. A separate reviewer found after the score that we had measured these paces from the wrong mean: recordings with one train hold slower trains than the rest. On their own means the pairs are alike by -0.05 (-0.10 to 0.01) in sums of two recordings and +0.01 (-0.03 to 0.05) in sums of three. So most of the +0.06 was no fault of the program, and too much was taken off. The corrected check misses its limit once, on the other side (0.04 below the trains read alone, allowed 0.03). Nothing taken off, the last row is +0.17 (0.10 to 0.24), which would pass.
- **Against a yes.** Where the two differ by more than 7 dB, +0.03 (-0.10 to 0.17) is left over other days, nothing taken off. Where they are equally loud it is +0.26. There the program can most easily give clicks of one whale to the other. In 9% of the made-up pairs both trains came mostly from one recording, and those were alike by +0.26 to +0.36.

We do not count a shared pace as shown, and we have no right to repair the rule after seeing the number.

**Hours apart we cannot tell.** We also wanted to compare one of the two with a later train that reads like its companion. That needs the spacing to tell companions apart. But the two trains of a candidate overlap read alike in 30% of the cases, and trains ten days apart in 7%. Either companions are alike in size, or the clicks of the two are mixed. The check failed before the score, so this row has no vote (+0.18, 0.04 to 0.31, 230 pairs).

**It also touches the word "different".** In our trains the likeness is the same whether the spacings agree (+0.12) or differ by 1 ms or more (+0.13). Spacing did not separate anything here. That fits a pace that all whales at the place share, and also a spacing that is too often misread.

## Tried to break it

None of these votes ([output](../../experiments/two-at-once/after.txt)). For candidate overlaps the numbers are to be set beside +0.24, before anything is taken off.

- **Echoes left in.** With a stricter limit for copies the candidate overlaps are more alike, not less (+0.30), since it takes out pairs with unlike pace too. Pairs within 3% of each other's pace left out: +0.20.
- **A loud and a quiet whale.** Trains more than 7 dB apart: +0.14 (0.03 to 0.26), little of it left over other days. Up to 3 dB: +0.30.
- **Crowds.** Two such trains in the recording +0.19, three +0.28, four or more +0.35. Part of this may be clicks dealt to the wrong train.
- **Same minute or hours apart.** The same trains 0.5 to 3.1 h apart, whatever their spacing, are alike by +0.23 (0.20 to 0.27). Being heard in the same minute adds nothing.
- **Echoes that lose most of their clicks** would pass our rule as a second whale. We tried echoes that lose a quarter.
- **Place and time.** Without station 17's second year +0.21, the lowest. Less the mean of each deployment and hour +0.20, less that of 28 days +0.20.
- **Distance in time.** R falls from +0.14 (0.5 to 1.6 h) to +0.06 (3 to 6 h) and is +0.04 after one to three days.

## What went wrong on the way

- Our first rules for a train at once were too soft. Laid over each other, two unrelated recordings sometimes gave a real train and a second one out of its leftover clicks. Our check had left such pairs out, and we saw it only because another check failed. Anyone who compares whales heard at once on one hydrophone should look for this.
- The wrong mean, told above, found after the score.
- The plan promised a look at twenty pairs before the score. We did not do it.
- One side row printed real numbers from the first program's table before the score ([said in the plan](../../experiments/two-at-once/plan.md#changed-before-the-score-1-january-2027-while-the-sound-was-being-read)).

## What it does not show

- No listening. Food, depth, noise or a habit of the group would all give a shared pace.
- The recordings were chosen by the first program. In 1,000 others of the same days ours finds trains in 76.
- Our reader is another program, not another kind of evidence. A candidate overlap is two chains of clicks, not two proven whales, and one hydrophone cannot tell who they are.
- Weeks next to each other are not independent, so the ranges are likely too narrow.

**Next test:** two whales with tags or tracks of their own off one coast, each one's pace compared with its own earlier pace and with the other's. Then the spacing is not needed.

## Recordings

[S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO Applied Sciences for the Environmental Studies Research Fund, kept by NOAA NCEI. 17,179 recordings of 64 s, 144 GB (16,179 of the first program and 1,000 others of the same days as a check), each checked against its MD5 ([list](../../experiments/two-at-once/recordings.csv.gz)) and not kept.

**Tables to recount from**, all derived numbers, no sound: [every counted train](../../experiments/two-at-once/trains.csv.gz) with its score and class, [every overlap](../../experiments/two-at-once/overlaps.csv.gz) kept or left out and why, the [made-up sums](../../experiments/two-at-once/sums.csv.gz) and [their pairs](../../experiments/two-at-once/sum-pairs.csv.gz), and the [clear trains](../../experiments/two-at-once/our-clear-trains.csv.gz) in the form of T-4020's table. [`tables.py check`](../../experiments/two-at-once/tables.py) gives R, RS and T1 again from these alone ([output](../../experiments/two-at-once/tables.txt)). The [SHA-256 of 24 recordings](../../experiments/two-at-once/sample.csv), accepted and rejected, is pinned, and `tables.py sample` reads them again ([output](../../experiments/two-at-once/sample.txt)).
