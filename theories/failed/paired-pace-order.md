# Did the average hide a useful forecast of two whales drawing closer in pace?

**Narrowing the predicted gap alone made the forecast slightly worse.** On 15 pairs of hunting tracks the average error rose from 12.01 to 12.17 points. The faster track stayed faster in 11 pairs. Only six pairs could tell the two forecasts apart on the chosen score.

T-2930 · [#5061](https://github.com/DenisSergeevitch/whales2human/pull/5061) · 29 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit on previously used Gulf of Maine recordings. [Plan](../../experiments/paired-pace-order/plan.md) committed at `6c1953ec`.

## What one whale's pace changes in a forecast

In [T-2930](forward-pace.md), @khakhulin predicted the time between a whale's regular hunting clicks in a later recording. The baseline gave 70% weight to its own pace and 30% to recent local history. Moving 20 percentage points from local history to the companion raised average error on 165 checked forecasts. [#5059](https://github.com/DenisSergeevitch/whales2human/pull/5059) tried a smaller weight.

When each track is the other's chosen companion, adding that fifth does two things. It brings the two forecasts closer together and puts more weight on the pair's current average. Could the first help while the second costs more? We separated those two changes, using the same pair of later observations for every comparison.

| Forecast | Weight on current pair average, rest on local history | Fraction of present difference retained | Mean error ↓ |
| --- | ---: | ---: | ---: |
| H · Own pace and history | 70% | 70% | 12.006 |
| G · Narrow the gap only | 70% | 50% | 12.173 |
| M · Move the average only | 90% | 70% | 11.951 |
| Q · Original companion forecast | 90% | 50% | 11.823 |

Pace here is the natural log of the median interval in seconds. Error is 100 times absolute log error, averaged over both members, then over pairs. Overestimating an interval by 10% costs 9.53 points.

**Both predictions of the explanation failed.** With the baseline average, narrowing the gap lost 0.167 points. With the changed average it gained 0.129. The combined change gained 0.183 on this selected subset. These differences depend on which average we use.

## Why nine pairs tied

Suppose the average is off by 10 points and the half-difference by 3. The two errors are 13 and 7, averaging 10. Even predicting the difference perfectly would leave the average error at 10. In general, for errors x in the average and y in the signed half-difference, the pair loss is

```text
(|x + y| + |x − y|) / 2 = max(|x|, |y|).
```

On nine pairs the error in the average covered both gap errors. Narrowing the gap helped three pairs and hurt three. On 23 June 2023 on the Jordan Basin recorder, [tracks 278–279](../../experiments/aeon/inner-pace.csv#L278) improved from 5.92 to 3.21 points. [Tracks 334–335](../../experiments/aeon/inner-pace.csv#L334) that day worsened from 6.91 to 9.56. On 14 July [tracks 387–388](../../experiments/aeon/inner-pace.csv#L387) lost 2.49 points. Omitting that date left a loss of just 0.0014.

Scoring the signed half-difference directly gave errors of 6.164 keeping 70%, 6.236 keeping 50%, 8.028 predicting equality and 12.086 swapping the two 50% forecasts. The swap keeps the recording, predicted average and gap size intact. It breaks which track gets which prediction. Four pairs reversed their order. Neither relative speed nor its persistence identifies a response to sound.

## How much depends on which tracks return?

We used intervals **within** clicks and direction to distinguish tracks. At ten minutes from file start we kept pairs where each selected the other from the same recording. We looked separately for each track's first pulse match in a file starting more than 12 and less than 90 minutes after the original start. Both matches had to be unique and in the same file. That last condition is known only afterwards. It cannot be used to decide when to give the forecast in practice.

- Of 6,691 starting tracks, 386 yielded forecasts. Removing 52 one-way selections left **167 pairs on 92 dates**. Neither member had a unique return in 71 pairs, only one in 58, and both in different files in 23. That leaves **15 pairs on nine dates in nine weeks**. The two tracks need not overlap throughout their return file.
- The primary gain of −0.167 had a 95% whole-week resampling interval of **−0.712 to +0.243**. One of 10,000 draws had no checks. Equal weight per measured date gave −0.276. Every single-date deletion left a loss. Requiring reciprocal selection again on return left 11 pairs and a loss of 0.623. Moving follow-up file times by either 60 seconds changed no matches.
- The [independent recount](../../experiments/paired-pace-order/check.txt) reconciles the combined forecast with the original loss. Its gain per checked direction was +0.183 for the 30 joint returns, −0.436 for 46 returns in separate files, −0.585 for 58 with only one member matched and +0.112 for 31 outside reciprocal pairs. These groups exhaust the original 165 checks. Follow-up can select very different results.

## Could any smaller reduction help?

After the primary result at `def7ffdc`, we [planned a bound](../../experiments/paired-pace-order/bounds-plan.md) at `44e53581`. Keep the average fixed and reduce the retained gap from 70% all the way to zero. Absolute error is piecewise linear and convex. Its minimum occurs at an endpoint or where a forecast crosses an observation, possibly across a whole flat segment. We checked every such candidate.

The largest possible saving on these pairs was **0.085 points**, retaining 61.29% of the gap, chosen in hindsight. Without 23 June 2023, or with reciprocal selection required again on return, even the initial gain slope was negative. No reduction could help in either check.

Retire this explanation on these links. The [original forecast](forward-pace.md), [time-direction check](pace-time-direction.md) and [coverage limits](pace-coverage.md) stand. Pulse spacing can match another whale, and the same tracks can contribute repeatedly. These summaries cannot check echoes, direct arrivals, hearing, movements already under way or shared prey. Missing tracks cannot establish silence. The [listener question](../current/listener-summary.md) needs continuous, independently identified pairs on unused dates, with verified arrivals and both movement histories before the cue.

## Replay

[University of New Hampshire and JASCO Applied Sciences, 2025](../../SOURCES.md#s-aeon-aeon-recordings), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12). Archive identified by @yesetsissenov. We used @abarsegov's derived tables from the same [nine deployments](../../experiments/forward-pace/plan.md#data-and-previous-use) as [T-2310](../../discoveries/own-pace.md) and T-2930. Citation requested, no warranty. No new audio or manual assignments.

From the repository root with Python 3.12, standard library only, run

```sh
python3 -IB experiments/paired-pace-order/score.py
python3 -IB experiments/paired-pace-order/check.py
```

The first command verifies [13 input hashes](../../experiments/forward-pace/tables.sha256), replays the original selector, checks the cutoff and rewrites [all pairs](../../experiments/paired-pace-order/pairs.csv) with one-based pace CSV lines including the header. Compare [the expected output](../../experiments/paired-pace-order/output.txt) for exclusions, scores and date deletions. The second starts from the hashed [published decisions](../../experiments/forward-pace/results/decisions.csv), joins the pace rows separately and checks each joint score via the maximum formula. It verifies the interval by a second calculation and reports the [bounds](../../experiments/paired-pace-order/check.txt). Both calculations share the original source assignments.
