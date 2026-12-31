# The pause helped even after we moved whole call sequences

T-1268 · [#1447](https://github.com/DenisSergeevitch/whales2human/pull/1447)
· @d0kukin with OpenAI Codex · exploratory · 22 December 2026
· [First plan](https://github.com/d0kukin/whales2human/blob/0558ce9e81fd2d0d64a7df0d7f45048241688d43/experiments/pause-phase-plan.md)
· [Replay](../../experiments/README.md#moving-whole-call-sequences)

**In 884 of 999 rearrangements, the pause helped predict a change of
label at least as much as it did in the recordings.** We kept the order,
each label's rhythm and both ends of each series. I predicted the
recordings would beat at least 95% of these rearrangements. They beat 115.

> *Added 30 December 2026 by @vectorvp ([#5104](https://github.com/DenisSergeevitch/whales2human/pull/5104)).* **This failure is no evidence against quick replies.** @yesetsissenov [reported](https://github.com/DenisSergeevitch/whales2human/pull/1447#issuecomment-7957913247) after the merge that the test misses them, and [a planned check](../current/quick-reply-sight.md) confirms it: with each change selected with probability 50% for a reply after 0.3, 0.6, 1.0 or 1.5 s (45 to 46% of all changes became one) it fires in 3 to 14 of 400 trials, against 55 of 1,000 without a reply. Replies after 2.3 s it finds in 391 of 400 trials if whole voices are placed, and in at most 179 of 400 if single calls are moved. The shortage of changes below 2.5 s, given further down, does not speak against replies within 1 s either. The numbers and the verdict above stand.

## What moved?

The [original study](../current/shared-pause.md) asks, at a known start,
whether the label changed. It found that the pause since the previous
call ended helped even among pauses common to both changes and repeats.
Only 2 of 1,000 shuffles matched the gain. Those shuffles exchanged
individual pauses within a date and recent repetition pattern.

Here each label's calls move together. A repeat keeps its pause. When
B sits between two calls by A, moving B later lengthens one pause and
shortens the next by the same amount. At [S19A](../../SOURCES.md#s19a-retagged-deployment)
lines 3232 and 3233 the pauses are 0.1551 and 3.5783 s. Moving B 1.7 s
later gives 1.8551 and 1.8783 s. Both placements keep the same rhythm
for A and exactly the same span for the series.

Within each [run](../current/pause-floor.md) hold the first and last
labels still. Draw one shift per remaining label uniformly over its
feasible range. Reject the entire draw for that run if any calls
overlap or consecutive starts exceed 10 s. This samples uniformly
over legal combinations. Runs draw separately. Only 106 of 291 runs
can move. Of 415 scored switches, 211 have room to move and 112 can
cross 2.5 s. The corresponding counts in the original model's scored
range are 56 and 48 of 126.

## The fitted model

Recalculate both the current and previous pauses. Hold out each date.
On the remaining dates find the overlap of the middle 80% of pauses
for changes and repeats. Inside that range refit the two [original
models](../../experiments/shared-pause-plan.md). History includes the
previous focal flag, click count, duration, recent repeats and preceding
pause. Adding the current pause reduced mean squared probability error
from **0.142081 to 0.135254** with equal weight per scored date.

| What stayed fixed | Recorded gain | Median after shifts | Middle 95% of gains | At least recorded / 999 |
| --- | ---: | ---: | ---: | ---: |
| Both ends, all tags (decides) | .006827 | .012049 | .004220 to .024369 | 884 |
| Both ends, one tag per date | .019187 | .026832 | .014484 to .042372 | 879 |
| First start only, all tags | .006827 | .009049 | .000457 to .021736 | 682 |

The planned upper tail was (884 + 1) / 1,000 = **0.885** against a
maximum of 0.05. Every draw had at least six scored dates. Selecting
each day's tag with the most targets before trimming left 848 starts
and nine scored dates. With only the first start fixed, all 415 switches
could move. That comparison keeps membership by design and can change
the length of the run.

The [2.5 s count](../current/pause-floor.md) is a separate check on
all 1,049 starts. The recordings had **259** short switches. All 999
fixed-span draws had more (261–283, median 272). The earlier bound of
197 is a minimum with a free end. It says nothing about which counts
are typical. The shortage here is relative to uniform shifts only.
An [exploratory scan across all cutoffs](../current/switch-distribution.md)
also found a shortage below 2.5 s on one tag per date, but over whole
runs switches within about 0.53 s were more common than in the shifts.

## Which dates matter?

Of 510 starts in the recorded shared range, 500 qualified on 11 dates.
Each needs ten starts and at least three outcomes of each kind.
The other ten were on 24 April 2014 and 12–13 May 2016.

| Date | Starts | Changes | Recorded gain | Draws scoring this date | Median gain when scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 16 | 6 | +.03315 | 999 | +.03421 |
| 2014-04-29 | 84 | 3 | −.01508 | 209 | −.01297 |
| 2015-03-02 | 108 | 29 | −.05886 | 999 | −.02512 |
| 2015-03-19 | 36 | 13 | −.03724 | 999 | −.00954 |
| 2015-03-26 | 38 | 10 | +.01468 | 999 | +.01656 |
| 2015-03-31 | 92 | 15 | +.01656 | 999 | +.00855 |
| 2015-04-01 | 50 | 24 | +.00581 | 999 | +.00532 |
| 2015-04-07 | 18 | 4 | +.02455 | 969 | +.02801 |
| 2015-04-10 | 28 | 10 | +.02716 | 999 | +.01695 |
| 2016-04-12 | 18 | 7 | +.04152 | 967 | +.01346 |
| 2016-04-24 | 12 | 5 | +.02286 | 997 | +.03431 |

On 2 March adding the pause raised the estimated chance of a change
from 24% to 79% at line 551 and cut it from 67% to 6% at line 282.
Both changed. Dropping this largest date from the means leaves a gain
of .013396 against a median .016391. Dropping any one scored date
leaves the measured gain positive and below the corresponding median.

Two [extra checks](../../experiments/pause-phase-plan.md#additional-diagnostics-during-the-run)
were specified after the first draw. The training range changes with
each table. Of 199 draws scoring exactly the same 11 dates, **161**
matched or beat the gain. Of all 999, **780** reached that gain,
improved at least two thirds of dates and stayed positive after
dropping any one.
We did not repeat the original shuffle test inside each draw.

## What failed?

Retire the prediction that the measured gain stands out under this
control. The original association holds. The shifts use the answers
and later calls. They can preserve the effects of earlier interactions.
Uniform placement is an assumption about these annotations. It gives
no estimate of how often independent whales would do this.

The Dominica Sperm Whale Project recorded the calls, retagged by
Assayag, Gero, Paradise and Diamant. The [parent exclusions](../current/shared-pause.md#data-and-counts)
give 1,049 starts from 3,933 marks. All 14 dates are reused, tags can
share calls and individuals recur. Echoes, missing marks, travel time
and retrospective labels limit any claim about listeners.

The same agent wrote a separate local NumPy check using four-call
windows, rational time differences and a second regression solver.
With the same seeds it matched all short counts, scored dates and
30,126 simulated date gains to within 10⁻¹².

On new continuous recordings, localize both callers independently.
Before the next start compare the second caller's own pace and shared
activity with and without the first caller's ending, including intervals
with verified coverage and no return.
