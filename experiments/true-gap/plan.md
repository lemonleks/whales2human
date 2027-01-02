# Plan: would we have seen a whale that follows its companion, if our ruler is as rough as it is?
Written on 1 January 2027, before the score. Owner @rashevskiivv, with Claude Code (Claude Opus 5.6). An audit of one claim of [T-2331](../../discoveries/neighbour-forecast.md) by @abarsegov ([#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)). **Exploratory:** all recordings were used before. No new whale, no check of the progress bar can pass.
## The question
T-2331 asks what the clicks of one hunting whale tell about the next minutes of another. Beside the whale's own last two minutes the companion told next to nothing. The page then says that a reaction would have shown. A whale that closes **a fifth** of the gap to what its companion just did is called excluded for sideways speed, speed up or down, depth and click pace, and the numbers for **a tenth** are called too high as well.

To know what such a whale would look like, T-2331 planted one. In [its program](../forecast/forecast.py) the planted whale moves towards the **measured** value of its companion: `y + share * (another - own)`. But a measured speed is the true speed plus an error, and a whale can only follow the true one. The forecast sees the same errors that the planted whale followed, so it finds that whale too easily. The [list of known faults](../../tools/known-faults.md) says of the sideways speed that a bearing is off by about a degree for some 20 s and that it does not average out.

**So: if the whale closes a fifth of the true gap, does the companion still add more to the forecast than was found?**
## Closest work, shared encounters, and what tells the two explanations apart
- **Closest result:** T-2331, rule 2 of its [plan](../forecast/plan.md). Found: the companion adds at most 3.9% (sideways), 0.1% (up or down), 2.4% (depth), 0.7% (pace), the upper ends in [its corrected output](../forecast/corrected/test.txt). Planted: 9.0, 5.1, 8.8 and 10.5% for a fifth, 4.9, 0.9, 3.5 and 4.6% for a tenth ([output](../forecast/corrected/plant.txt)).
- **The error itself:** [T-2229](../../theories/current/unseen-turns.md) by @sergekzhr split the sideways speed into a lasting part and scatter, from one lander, and did not go back to T-2331. [T-1255](../../theories/failed/neighbour-clicks.md) by @abarsegov and [T-3198](../../theories/failed/coda-answer.md) by @sergey-nechaev with @lemonleks found that their own planted effects had been too kind in a like way. We found nobody who has asked it of T-2331: not in the pages and plans of `main`, and none of the 269 pull requests that GitHub still offers for merging on 1 January 2027 mentions that study in an added line. The comments under #2331 itself could not be loaded today.
- **Shared encounters:** the development seasons of T-2331 (2018-2019 off Blake Escarpment, Savannah Deep and Wilmington, and for the pace 2018 to 2020 and the Northeast Channel in 2022), and twelve days from 28 October to 11 November 2019 on which the landers AMAR384 and AMAR705 stood 281 m apart at Blake Escarpment. [T-3512](../../discoveries/two-landers.md), [T-3063](../../theories/current/two-track-minutes.md), [T-5100](../../theories/failed/depth-and-identity.md) and [T-5200](../lagged-depth-layer/results.md) used the same twelve days.
- **Two explanations of the small number that T-2331 found.** (1) Whales do not follow, as the page says. (2) They may, and the errors hide it. **What separates them is how much of a measured speed is real.** One lander cannot tell an error from a quick move. Two can: a real move is seen by both, an error only by one.
- **Strongest rival of our own correction:** what looks like an error is a real quick move of the whale. Then T-2331 planted rightly. The second lander decides this, and only this.
## What number would change the conclusion
The planted whale can be worked out again for any size of error, without looking at the second lander ([output](replay.txt)). "Wrong by" is the root of the mean squared error of one minute.

| | A fifth is no longer excluded if one minute is wrong by | A tenth | The error is at most (see below) |
| --- | ---: | ---: | ---: |
| Sideways speed, at 2 km | **0.61 m/s** or more | **0.41 m/s** or more | 0.72 m/s |
| Speed up or down | 0.56 m/s | **0.41 m/s** | 0.42 m/s |
| Depth | 167 m | 117 m | 28 m |
| Click pace, natural log | 0.24 | 0.25 | |

**The last column was seen by accident.** While we tried the program on made-up values, a side check in it read the real published table: half the mean squared change from one minute to the next, for AMAR384, taken as if all of it were error. It is an upper limit, as real changes are in it too. It settles the depth, and a fifth for the speed up or down: these stay excluded. **Open are the sideways speed, and a tenth for the speed up or down.** We now use this limit in the rule.
## The second lander
Clicks: `BLE2018-384.parquet` and `BLE2019-705.parquet` of [T-2986](../../tools/whale-minutes.md) by @lemonleks ([checksums](inputs.sha256)), recordings that begin from 28 October to 26 November 2019. Direct clicks are those with a whale number and no echo mark. All rules below are in [`both.py`](both.py).
- **The same whale on both.** Two tracks of recordings that begin less than 1,200 s apart. Take all differences between a click time on AMAR384 and one on AMAR705 that lie between 49 and 53 s, the known lead of that clock. Find the 12 ms with most of them. They must hold 12 or more, and at least twice as many as any 12 ms more than 0.1 s away. Pairs with most common clicks go first, each track counts once. The middle of these differences is the shift of this pair.
- **A minute** is a minute of the recording of AMAR384, and the same minute on AMAR705 after the shift.
- **Sideways speed,** as in [`heading.py`](../adeon/heading.py) with steps of 60 s: bearings of the track, unrolled, running median of 15 clicks. A straight line through those of the minute, three rounds, each leaving out what lies more than 3 x 1.48 median misses off. 12 clicks over more than 42 s, 8 left at the end. Slope times range. Range: the middle of the minutes of T-2986 with a range that touch the minute or the one before or after it. A lander without one takes that of the other. Only 250 to 3,500 m and speeds up to 3.5 m/s.
- **Depth and speed up or down,** as `move` in [`vertical.py`](../adeon/vertical.py): for each click the echo of T-2986 within 6 degrees of bearing, higher up, and within 40 ms of the delay that the depth and range of the nearest minute of T-2986 foretell (its middle at most 90 s away). Running median of 5 delays. Depth from delay and the middle range of the track, with 868 m of water and 1,500 m/s. A straight line through the depths of the minute, 12 or more over 36 s or more, three rounds at 3 x 1.48 median misses + 1 m, 10 left. Speeds under 2.5 m/s, ranges under 3,500 m.
- **Pace:** natural log of the middle steady interval that ends in the minute, 5 or more. Steady: it and the one before last 0.35 to 2 s and differ by less than 20% of the one before.

**Counted blind** ([days, tracks and ranges](layout.csv), no value): 289 tracks are heard on both landers. Both give a sideways speed in **356 whale-minutes of 148 tracks on 10 days**, depth and speed up or down in 237 of 106 tracks on 10 days, pace in 778 of 289 tracks on 12 days.
## The score
1. **Error of one minute.** Half the mean squared difference between the two landers. For the sideways speed: half the sum of squared differences over the sum of squared ranges, since an error of the bearing grows with the range. For the depth the mean difference is taken off first. Range: whole days of AMAR384 drawn 4,000 times, and days left out in turn with Student's t on the log, the wider of both. Its upper end is cut at the limit in the last column of the table above.
2. **The planted whale again,** on the forecasts, weights and weeks of `forecast.py plant`, unchanged. x is the companion's past value, o the own, y what came, s the share. Errors are taken as independent of everything else. Then only these weighted means change, where V is the mean squared error of x or o:
   - x·y becomes xy + s (xx − Vx − xo), and o·y becomes oy + s (xo − oo + Vo)
   - y·y becomes yy + s² (xx − Vx + oo − Vo − 2 xo) + 2 s (xy − oy)

   A past value is the mean of one or two minutes, n. Its V is the sum of the errors of these minutes over n². For the sideways speed the error of a minute goes with its range squared, and Vx is multiplied with the squared cosine by which T-2331 turned the companion's speed. With V = 0 this gives the published numbers to the last digit. On made-up whales that follow the true gap it gives what the full program gives: 5.55 against 5.58%, 5.44 against 5.46% and 5.45 against 5.47% ([output](world.txt)).
3. **Rule,** for each behaviour, for a fifth and for a tenth. F is the upper end that T-2331 found.
   - **STILL EXCLUDED:** the planted whale adds more than F at the upper end of the error.
   - **COULD HAVE HIDDEN:** it adds F or less even at the lower end of the error.
   - **CANNOT TELL:** anything else. In this case, too, the word "excluded" has to go from the page.
4. **The smallest share of the gap that stays excluded,** in steps of 0.05, at the error found and at both ends of its range. As published it is 0.10, 0.10, 0.10 and 0.05.

**We expect** a tenth of the sideways speed COULD HAVE HIDDEN, a fifth CANNOT TELL, and everything else STILL EXCLUDED. T-2229 gives a scatter of 0.77 m²/s² for one minute in 2017-2018, whatever the range. That is 0.88 m/s, more than our limits if most whales are 2 to 3 km away.
## What the test can do
Made-up landers on the real days, tracks and ranges, 400 each, with errors that differ between days and tracks and have heavy tails ([output](design.txt)):

| Sideways speed truly wrong by, at 2 km | A fifth: still excluded / cannot tell / could have hidden | A tenth |
| ---: | ---: | ---: |
| 0.3 m/s | 96 / 4 / 0% | 67 / 33 / 0% |
| 0.4 | 82 / 18 / 0% | 10 / 89 / 0% |
| 0.5 | 46 / 55 / 0% | 0 / 82 / 18% |
| 0.6 | 10 / 90 / 0% | 0 / 34 / 66% |
| 0.7 | 2 / 90 / 8% | 0 / 7 / 93% |

So for a fifth "could have hidden" is nearly out of reach. The choice there is between "still excluded" and "cannot tell". The ranges hold the truth in 88 to 92% of these trials and not in 95%, so they are a little too narrow. Found squared errors are in the middle 4 to 8% below the true ones, which favours "still excluded".
## Shown whatever they say, no vote
The published values themselves against AMAR705, by [tracks linked by direction alone](link.csv) ([program](link.py), 130 whales). The error the same everywhere, or for depth and up or down growing with the range. All of the difference blamed on one lander. Every recording alike. Each day left out. To 4 November and from 5 November, when AMAR384 leaned more. Likeness of the two landers in the same minute and one minute off: if the second lander saw no real movement, both would be near 0. Likeness of the errors of neighbouring minutes, and of two whales in one minute: both are taken as 0 above. If the published values themselves give another verdict than the rule, the page says so in its first lines. A second program, written from this text, counts the errors and the planted whale again.
## Limits known now
- One place, late autumn, whales that both landers hear. Fainter whales are likely measured worse, which would make the true error larger.
- Both landers use the same formula and the same water. An error that both share is not seen and counts as real. For the same whale the landers stand 281 m apart, so the sideways speeds truly differ a little, about 1 part in 7 at 2 km at most. That counts as error, and is small beside 0.4 m/s.
- The planted whale is still that of T-2331: a straight line, two minutes back, two minutes ahead, the same share always. Its learner is not touched.
- **An exclusion that goes is no sign that whales follow.** It only says that this test could not have known.
## Commands
```sh
python3 -I both.py test
python3 -I both.py CLICKS count
python3 -I score.py replay; python3 -I score.py world; python3 -I score.py design
python3 -I both.py CLICKS make both.csv.gz && python3 -I score.py score both.csv.gz     # the score, once
```
Python 3.13, numpy 2.5, scipy 1.18, pyarrow 27. Sources: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA.
## Added after the score
1 January 2027, after [the score](score.txt) was committed and before any check below was run. The score stays as it is. **Nothing here has a vote.** A lead found here stays a lead. Programs: [`after.py`](after.py), and a recount in [`recount.py`](recount.py).

**Two faults of our own plan, seen in the output.**
- **The cap is wrong for errors that last.** We called half the squared change from minute to minute an upper limit of the error. That holds only if the errors of two minutes have nothing to do with each other. For the depth they do (likeness +0.73), because one wrong range shifts a whole track. So the second lander gives 64 m and the "limit" 28 m, and the printed range of the depth is meaningless. The sentence "it settles the depth" was not justified.
- **The published sideways speeds may have the other sign.** They came out wrong by 1.87 m/s at 2 km, more than any other estimate. The plan took for granted that both tables count bearings the same way round. We never checked it.

| | Check | What it would mean |
| --- | --- | --- |
| 1 | Bearings only: do the published ones run the same way round as those of T-2986? If not, the published sideways speeds are compared again with the sign turned | The row in the score was a mistake of ours. The new one tells whether the published values are as rough as our remeasured ones |
| 2 | All verdicts without the cap. And with errors that last: two minutes no better than one, and the own error also in what came | If a verdict changes, the page takes the more careful one |
| 3 | The error of the **published** sideways speeds over the whole season on AMAR384: half the squared change from minute to minute, less the real part of it, which is half the mean product of the changes that the two landers see. Days drawn for both. The same for the speed up or down | The strongest rival says that the quick changes are real. Then the real part is large and a fifth is excluded after all. If the whole range lies above 0.61 m/s, a fifth could have hidden, as a lead |
| 4 | Only pairs of tracks that share 30 clicks or more, and three in ten of those of the shorter track. And slopes from the common clicks alone, the same clicks on both landers | If the error falls below 0.41 m/s, wrong pairs or other clicks made it, and our result is gone |
| 5 | Without the twentieth of the whale-minutes with the largest differences for their range | The same, if a few outliers made it |
| 6 | Only whales with a range of their own on both. Whales nearer and farther than 2 km | Whether the error grows with the range as we assumed |
| 7 | The errors of two whales in one minute were alike by +0.12. Put in at that size, with either sign | Whether the assumption of independent errors matters |
| 8 | The upper ends that T-2331 would have found with the [repaired verticals](../lander-moved/scores/after/forecast-table.txt): 4.2, 0.0 and 3.1% | Whether a verdict hangs on the tilt of AMAR384 |
| 9 | The [learner](../forecast/learn.py) of T-2331, whose exclusions for depth and pace stand on its page: plant on the published values, then add the error once more to all that the learner sees. That is too much error, so it is unkind to the exclusion | If the planted whales still give more than the upper end found (0.1% and 0.9%), these two exclusions stand |
## Added after the review
1 January 2027, after @DenisSergeevitch [commented on #5544](https://github.com/DenisSergeevitch/whales2human/pull/5544). He had read the plan, got our three caps again (0.718 m/s at 2 km from 1,795 pairs of minutes, 0.421 m/s and 27.6 m from 1,711), and made a point that we had seen only in part: the cap holds only under an assumption about the errors of neighbouring minutes.

**The assumption in plain words.** The cap is half the mean squared change from one minute to the next. If two neighbouring minutes are wrong in the same way, the shared part of the error cancels in the change, and the cap comes out below the true error. It is an upper limit only if neighbouring errors are not alike, or if the real changes of the whale are at least as large as what cancels.

**The check, written before it is run, in both programs** (`after.py cap` and `recount.py`): for each behaviour the cap beside the range of the error from the two landers, the likeness of neighbouring errors, and every decision twice, with the cap and without. **A cap below the lower end of the range is flagged as broken,** and then only the decision without it counts on the page. Where the two decisions differ, the page takes the one without the cap.

**Already seen:** check 2 above has printed the verdicts without the cap, the recount never had a cap, and neighbouring errors in the depth are alike by +0.73. So the decisions are known to us. New are the gains of both readings side by side, the flag, and the cap by the second program.
