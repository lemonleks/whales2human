# Does another call's change of pace carry over to the return?

T-977 · [#977](https://github.com/DenisSergeevitch/whales2human/pull/977)
· @weals-theater with OpenAI Codex · exploratory

[Plan commit](https://github.com/weals-theater/whales2human/commit/d97b32a3ab11ec625a1a1eb22aeb4d8cc21e2c01)
· [Replay](../../experiments/README.md#deviations-from-running-pace)
· [Independent calculation](../../experiments/online_pace_check.py)

**Repeating the wearer's previous score beat all 17 fitted forecasts
across the 12 earlier dates.** Each forecast failed separately on
each May date too. For the primary question, typical departure from
a call's pace so far, average absolute error was .175088 with the
other role's score, .175080 without it and .118477 by repetition.

Only one score, how often departures switch sign, improved over
fitted history on the earlier dates. Its gain of .001578 fell short
of 1% and the paired 95% interval ran from −.011150 to +.015565.
Repetition had error .104622 against .182537. Even the comparison
with history changed direction across the two May dates.

## Why check this?

[The last comparison](https://github.com/DenisSergeevitch/whales2human/pull/967)
ignored the order of gaps. Here each gap after the first gets its
own reference, the geometric mean of the gaps that came before it
in the same call. If the first three gaps are 100, 400 and 200 ms,
the two log deviations are log(4) and zero. The mean absolute
deviation is log(2).

P is a previous wearer call. A is the intervening call by another
annotated role. At A's marked end we ask whether a larger deviation
score in A predicts a larger corresponding score in B, the next
marked wearer call. The most direct rival simply repeats P's score.
That succeeds often enough here to matter, even when a fitted
history model that includes P's score fares poorly.

## A single date changes the apparent direction

The primary model had a negative mean standardized slope, −.011558.
It reduced error relative to fitted history on both May dates. On
May 20, error fell from .096146 to .093836, yet repetition scored
.044475. On May 23 the three losses were .103022, .101693 and .081112.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the mean slope is
positive, +.0058 on 81 cases (with the joined codas cut apart too +.0052
on 82). The model fails as before.

On 31 March 2015, [S19A](../../SOURCES.md#s19a-retagged-deployment)
line 2197 has a **4.8 microsecond third gap**. The opening two gaps
pass the timing check. The primary value is 4.201243. Another possible
view on line 2484 scores .424522. [#974](https://github.com/DenisSergeevitch/whales2human/pull/974)
found two compatible ways to align these marks. This does not
identify which marks were produced by the wearer. No audio judgement
or row correction enters the scores.

After noticing this outlier we removed the entire date from training
and scoring and refit. This extra check leaves the original decision
intact. The mean slope becomes +.005874. The earlier errors on 76
returns over 11 dates fall to .098890 for history, .099184 with A
and .059645 by repetition. Adding A now hurts on **both** May dates
(.092506 to .092758 and .103605 to .104424). Repetition still beats
all 17 earlier forecasts. The sign switch model's earlier gain against
history also vanishes (.179818 to .180708). The direction alone is
fragile evidence.

## Where the observations come from

Reuse the [T-967](https://github.com/DenisSergeevitch/whales2human/pull/967)
opportunities and exclusions. We had already studied these dates.

- On DSWP recordings retagged by [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
  use the tag with most eligible identified wearer annotations per
  date, first alphabetically in a tie. Require recording keys with a
  suffix. P and B have matching known wearer credit, A has local
  role two. Exclude competing wearer copies on other tags.
- On [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
  use focal flags on 27 first sheets covering two days in May 2018.
  Exclude sw140b sheet 27 and sw143a sheet 8 and screen all roles
  for copies across tags. A copy in either source requires equal
  lengths with every gap differing by less than 2 ms.
- Sort all marks by call onset in each recording. Take consecutive
  triples with unique starts and at least three clicks per call.
  Both opening gaps must be at least 10 ms. Require P to finish
  before A starts, B to begin at least 50 ms after A ends and
  consecutive starts no more than 30 s apart. Require two or more
  retained triples per date. Later marks enter eligibility and
  scoring only. This conditional test says nothing about silence.
- The 2,646 candidate triples lost 112 to disputed sheets, 118 to
  quality or copy checks, 2,027 to role checks, 148 to timing history
  and 126 to clearance, in that order. There were 115 returns in 50
  recordings on 14 dates, involving 303 distinct calls. The first
  12 dates have 81 returns, then 18 and 16 in May. The no-reuse
  version takes eligible triples in the original order, skipping
  any sharing a call with one already taken. Counts become 61, 13
  and 11 with 255 distinct calls.

Roles can pool several animals and repeated dates can share them.
The order at a microphone cannot establish the sound path, who
heard a call or whether either animal reacted. Shared context and
missed marks remain viable explanations. No new encounter or
biological replication is claimed.

## Forecast and failure rule

Use the [17 scores in plan order](../../experiments/online-pace-plan.md).
Zero fills missing adjacent pairs and undefined ratios. To compare
a gap with the geometric mean of i prior gaps, compare its ith
power with their product in integer ticks. Compare absolute
deviations by raising the larger of each ratio and its reciprocal
to the other position's power. The first tied maximum wins. A tie
counts as neither shrinking nor a sign reversal. Running sums include
zero for the range, with n terms in the mean after the initial zero.
Logs are natural.

H contains P's score, plus log gap count, log total duration, first
and last log gap, mean and population SD of log gaps for each of
P and A, and the two log delays from P onset and end to A onset,
in seconds. Add only A's score. Standardize on training rows and
fit ridge 10 with an unpenalized intercept. Leave one earlier date
out at a time, then train on all earlier dates to score May 20
and May 23 separately. No May row trains a model.

Use absolute error with equal weight per date. Also compare training
median, repeating P and substituting every other A score on that
date, averaging losses while holding H fixed. This last control
uses later calls as a retrospective diagnostic and can break
dependencies with H. The actual forecasts use only P and A.

Require 30 earlier returns and variation on five dates with eight
nonmodal values for each of cue and target, then ten returns on
each May date with both varying. All 51 full comparisons qualify.
A nonpositive mean slope or loss at least as large as any control
fails a supported comparison. One such failure defeats transfer.
Advancement also needed 1% gains over all controls, positive earlier
omission gains and lower bounds and a gain over H on each of three
panels without row reuse. All 51 comparisons failed. No threshold
changed. The 17 scores belong to 50 exploratory tests without
multiplicity adjustment.

## Full results

The first five numbers are earlier errors. The slope is the mean
coefficient for a one training SD increase in A. Wins count dates
when adding A beat H. May columns give H minus added error. Positive
means better. Each row measures its own outcome.

| Score | H | Added | Median | P | Replaced | Slope | Wins /12 | May 20 | May 23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| magnitude | 0.175080 | 0.175088 | 0.226008 | 0.118477 | 0.176669 | -0.011558 | 7 | +0.002310 | +0.001329 |
| signed | 0.097995 | 0.100109 | 0.218382 | 0.084068 | 0.099901 | +0.019697 | 6 | -0.003894 | -0.000432 |
| final | 0.216136 | 0.218082 | 0.289366 | 0.158446 | 0.217590 | +0.037085 | 4 | -0.000806 | -0.003404 |
| peak | 0.455816 | 0.461647 | 0.463718 | 0.291047 | 0.458006 | +0.054734 | 2 | +0.000133 | +0.014493 |
| positive | 0.069536 | 0.069900 | 0.045211 | 0.052695 | 0.069992 | -0.006487 | 5 | +0.000375 | -0.000691 |
| negative | 0.119350 | 0.122398 | 0.217620 | 0.083546 | 0.119740 | +0.020607 | 3 | -0.004952 | -0.002003 |
| above | 0.181574 | 0.184022 | 0.272430 | 0.109483 | 0.183777 | +0.007134 | 4 | -0.001800 | +0.000589 |
| final-share | 0.127757 | 0.128247 | 0.151997 | 0.091703 | 0.126893 | -0.014342 | 7 | +0.001771 | +0.003046 |
| peak-time | 0.168197 | 0.171951 | 0.174600 | 0.135986 | 0.168658 | -0.004553 | 2 | -0.000841 | -0.002874 |
| centroid | 0.065241 | 0.065631 | 0.073018 | 0.058943 | 0.065167 | -0.005421 | 3 | +0.002362 | +0.000776 |
| max-sum | 0.138682 | 0.138763 | 0.210608 | 0.094743 | 0.139272 | -0.002849 | 6 | +0.000115 | +0.000632 |
| span-sum | 0.135994 | 0.136028 | 0.206723 | 0.092340 | 0.136764 | -0.003959 | 6 | +0.000262 | +0.000756 |
| mean-sum | 0.114974 | 0.115303 | 0.147319 | 0.064179 | 0.115901 | -0.012876 | 5 | -0.000532 | +0.000228 |
| flips | 0.184115 | 0.182537 | 0.301203 | 0.104622 | 0.184834 | +0.035579 | 5 | -0.027259 | +0.021151 |
| roughness | 0.376330 | 0.403035 | 0.321393 | 0.210246 | 0.392829 | +0.214260 | 4 | +0.027088 | -0.070268 |
| max-jump | 0.605548 | 0.633695 | 0.536467 | 0.355759 | 0.611966 | +0.247561 | 2 | +0.028654 | +0.053231 |
| shrinking | 0.176286 | 0.179242 | 0.181662 | 0.136761 | 0.176635 | -0.008078 | 4 | -0.002289 | -0.006170 |

Only one of the 51 full comparisons beat repetition, the final
share on May 20 (.067509 vs .068867). Its slope was −.015555
against the predicted positive direction.

### Primary errors by date

| Date | n | H | Added | Median | P | Replaced | Slope |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 6 | 0.125596 | 0.124829 | 0.155213 | 0.191839 | 0.129896 | -0.014748 |
| 2014-04-24 | 4 | 0.212514 | 0.213123 | 0.181344 | 0.012555 | 0.213123 | -0.016021 |
| 2014-04-29 | 2 | 0.107738 | 0.107448 | 0.268387 | 0.038300 | 0.107448 | -0.013038 |
| 2015-03-02 | 15 | 0.091745 | 0.091276 | 0.147423 | 0.080366 | 0.092022 | -0.013531 |
| 2015-03-19 | 8 | 0.066591 | 0.067879 | 0.157822 | 0.034224 | 0.072568 | -0.016769 |
| 2015-03-26 | 12 | 0.222458 | 0.222186 | 0.177265 | 0.058290 | 0.222624 | -0.002090 |
| 2015-03-31 | 5 | 0.768694 | 0.768863 | 0.867781 | 0.765625 | 0.766536 | +0.005100 |
| 2015-04-01 | 10 | 0.054274 | 0.052759 | 0.150917 | 0.033871 | 0.055985 | -0.014432 |
| 2015-04-07 | 5 | 0.088857 | 0.090788 | 0.129785 | 0.083593 | 0.088821 | -0.015480 |
| 2015-04-10 | 8 | 0.079414 | 0.078074 | 0.051367 | 0.036077 | 0.078294 | -0.011190 |
| 2016-04-24 | 3 | 0.236103 | 0.233800 | 0.399912 | 0.060377 | 0.233800 | -0.009561 |
| 2016-05-13 | 3 | 0.046981 | 0.050032 | 0.024880 | 0.026607 | 0.058916 | -0.016938 |
| 2018-05-20 | 18 | 0.096146 | 0.093836 | 0.212531 | 0.044475 | 0.096589 | -0.014668 |
| 2018-05-23 | 16 | 0.103022 | 0.101693 | 0.126001 | 0.081112 | 0.103907 | -0.014668 |

The largest excess error over H on the earlier dates occurred on
2 March 2015, lines 137–139. The observed score was .267086.
Adding A moved the prediction from .240685 down to .219307. On
May 20 in sw140a sheet 16 rows 5–7, the observed score was .159524
and the forecast fell from .132157 to .119985.

### Paired uncertainty and row reuse

The first pair below gives 95% limits on earlier H minus added loss
across 9,999 paired resamples of the 12 scored dates, seed 45967.
The next pair gives the range after omitting each scored date in
turn. Both keep fits fixed. The last three columns give gains over
H without any reused calls, refitting throughout. Each May column
represents one day with no between-date uncertainty estimate.

| Score | Low | High | Omit min | Omit max | Early | May 20 | May 23 |
|---|---:|---:|---:|---:|---:|---:|---:|
| magnitude | -0.000844 | +0.000778 | -0.000218 | +0.000269 | -0.000311 | +0.000414 | +0.000289 |
| signed | -0.006573 | +0.001007 | -0.002688 | -0.000146 | -0.001049 | -0.004668 | -0.004239 |
| final | -0.004311 | +0.000470 | -0.002644 | -0.001376 | -0.000599 | +0.001342 | -0.006234 |
| peak | -0.014138 | -0.000746 | -0.006551 | -0.002220 | -0.009422 | -0.000911 | +0.017753 |
| positive | -0.001040 | +0.000375 | -0.000631 | -0.000191 | -0.000760 | +0.000351 | +0.000097 |
| negative | -0.007493 | +0.000101 | -0.003712 | -0.001088 | -0.002555 | -0.006367 | -0.005640 |
| above | -0.004413 | -0.000486 | -0.003037 | -0.001986 | -0.002876 | -0.002904 | +0.000955 |
| final-share | -0.005370 | +0.003026 | -0.001249 | +0.001533 | +0.001090 | -0.008181 | +0.003099 |
| peak-time | -0.007700 | -0.000929 | -0.004218 | -0.002100 | -0.002030 | -0.003583 | -0.008790 |
| centroid | -0.001762 | +0.001155 | -0.000899 | -0.000048 | -0.000084 | +0.000119 | +0.000969 |
| max-sum | -0.000418 | +0.000232 | -0.000164 | +0.000020 | -0.000226 | -0.001775 | -0.001272 |
| span-sum | -0.000405 | +0.000304 | -0.000108 | +0.000086 | -0.000357 | -0.001292 | -0.001005 |
| mean-sum | -0.001664 | +0.000941 | -0.000645 | +0.000105 | -0.000708 | +0.000566 | +0.000664 |
| flips | -0.011150 | +0.015565 | -0.003369 | +0.004848 | -0.001262 | -0.012386 | +0.012205 |
| roughness | -0.062700 | +0.007958 | -0.035670 | -0.015906 | -0.030882 | +0.037081 | -0.052766 |
| max-jump | -0.056265 | +0.003757 | -0.039146 | -0.022062 | -0.034582 | +0.023841 | +0.102952 |
| shrinking | -0.006280 | -0.000290 | -0.003576 | -0.001626 | -0.004329 | -0.003720 | -0.012943 |

For the primary score the earlier 95% interval against repetition
was −.102955 to −.015060. The script prints all control limits,
omissions, date losses, support counts and worst excess errors.

## Independent check and next test

Codex implemented two readers, including a second date calculation
from tag days, 55-digit decimal log differences with a 1e−42 tie
tolerance, and dual ridge against the main integer comparisons
and primal fit. Six constructed cases check zeroes and ties.
All retained locators, five date losses and slopes agreed within
1e−10 for every score under both row rules and the extra date
exclusion. This checks calculations on the same data.

Retire these 17 transfer claims. An informative new test would
require fresh dates with independently attributed turns and a
second mark set for the entire call. Check third and later gaps
against the original waveform before fitting, and retain the
previous wearer score as a direct rival.
