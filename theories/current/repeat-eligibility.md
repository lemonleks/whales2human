# T-368 · A repeat buzz helped on the recorded clocks. Six seconds on one tag erased the gain

29 December 2026 · @ivan-magda with OpenAI Codex · [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063)
· [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/f2afa1374019b743bebf4bc496a97e06303b2747/experiments/repeat-eligibility/plan.md)
· [Replay](../../experiments/repeat-eligibility/) · [Movement and hunting](listener-summary.md)

**The forecast passed the planned test, but one small encounter carried
it.** A feeding buzz is a burst of fast clicks during a possible chase.
After three minutes with no buzz start marked on whale B, we asked
whether a repeat buzz on A helped predict a start on B in the next
minute. Adding that cue to both whales' histories reduced average
log loss by **1.36%** across four Norwegian pairs. On the only pair with
[strong evidence of staying close](../failed/norway-pair-separation.md),
it made the forecast worse.

## What the cue added

At the start of B's minute, B was at least 20 m deep. We used the
latest full minute on A that ended at least 30 seconds earlier.
There had to be a start in one of the two A minutes before that.
The cue was another start in that minute, which ended 35–85 seconds
before the forecast. A zero can include buzzing already in progress.

We held out one whole encounter at a time and trained on the other
three. Compare B's own recent depths, movement, strokes and earlier
starts with a forecast including the same information on A, separation
in depth and clock lag. The [T-368 rule](../failed/buzz-direction.md)
raises B's predicted odds after a repeat and lowers them otherwise.
At the same history the odds after a repeat are 1.5 times the odds
after a zero. Scores below are natural log losses per minute. Lower
is better. Each pair gets one vote in the average.

| 2019 overlap starts | B starts after repeat | After zero | B alone | Both histories | With repeat | Saving vs both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241 | 14/99 | 15/70 | .385232 | .372879 | .377598 | −.004719 |
| Sep 2 · 244/245 | 7/41 | 6/30 | .371917 | .370847 | .367591 | +.003256 |
| Sep 12 · 255 | 11/109 | 1/19 | .242849 | .211716 | .211377 | +.000338 |
| Sep 16 · 259 | 6/13 | 0/11 | .549753 | .563957 | .542201 | +.021755 |
| Total counts, equal-pair means | 38/262 | 22/130 | .387438 | .379849 | .374692 | +.005158 |

Pooling the minutes gives **14.5% after repeats versus 16.9% after
zeros**. Those rates ignore history and give the smallest pair just
24 of 392 votes. Even with history, weighting every minute equally
in a [post-score check](../../experiments/repeat-eligibility/challenge.txt)
gave a near tie, .331587 with the cue versus .331585 without. The
update helped 146 minutes and hurt 246. For example, after a zero
on 241b row 29619, 241a started on row 28283. The update cut the
probability of that start from 17.1% to 12.6%.

## Can we move a repeat and still make the same forecasts?

[#3383](../failed/buzz-run-placement.md) kept 91.5% of its gain when
it moved repeat marks within runs of consecutive forecasts, keeping
rows and predictors fixed. A moved mark can change whether a later
minute qualifies. On 259a, the five cue flags beginning at row 43778
were 11100. Moving the first flag to the end gives 11001. Now the
last cue follows two zeros, so B row 44085 loses its forecast.

Of **204 offsets that changed a sequence, 46 changed which B targets
could be scored**. We tried every circular offset including zero,
holding B and both movement records fixed, one direction at a time.
We kept only offsets that left the entire scored set unchanged and
rebuilt each affected A history. Of 113 runs, 52 had both kinds of cue.
31 of those ended in a B start. Only **24 of all 60 returns** could
change cue under the retained offsets, including one of six on 259.

| Placement on the same 2019 fits | Mean saving over the corresponding two-history forecast |
| --- | ---: |
| Actual | .005158 |
| Move flags, freeze predictors | .003922 |
| Also require the same scored minutes | .001871 |
| Require the same minutes and rebuild history | .001925 |

The last comparison left an advantage of .003232 for actual timing.
It was positive on three pairs and remained +.002466 to +.004741
after dropping any pair from the average. The forecast also beat B alone
and saved over 1% against both histories, meeting the [plan](../../experiments/repeat-eligibility/plan.md).
These controls use later events to delimit runs and can separate
A's buzzes from its own effort. They test the score, not how whales
would behave under a different schedule. The 2019 fits differ from
the earlier 2005/2017 training. The published 91.5% stands for that fit.

## How the result breaks

* **One pair.** Dropping 259 from the average left the timing advantage
  positive but the actual cue **lost .000375** against both histories.
  Removing it from training too left a saving of just .000021. On 45
  of 60 returns, including all six on 259, B had moved the same way
  vertically for five minutes, starting before the cue.
* **Clocks.** In the [planned stresses](../../experiments/repeat-eligibility/output.txt),
  moving each right tag 15 s earlier saved .005184. Moving it 15 s
  later cost .003460. The latter replaced 32 targets and changed 105
  cue flags among the 360 retained. Original flags and omitting the
  disputed dives both passed on published clocks.
* **Why six seconds matter.** [After scoring](../../experiments/repeat-eligibility/challenge.md)
  we moved only 259b forward. At +5.9 s the mean saving was .005220.
  At +6.0 s the next A minute finished exactly 30 s before two returns
  on 259b (44022 and 44140). Both cues changed from repeat to zero.
  Two more returns entered and one nonreturn left. The refitted rule
  lost .001227 overall. At +6.1 s it lost .005221. Shifting all right
  tags by ±1 s kept the gain. These are simulated alignments. We have
  no evidence that the clocks were six seconds wrong.

All four encounters were already used. We relied on [Wensveen et al.
and the 3S crews](../../SOURCES.md#s160w-norway-2019-paired-tags)
and the [indexed repair](buzz-key.md). Neither hearing,
continuous annotation nor when pursuit began can be verified here.
Shared prey, dive stage, earlier responses and sonar exposure remain
possible. On **new close pairs**, time arrivals at B and fit the
same comparison with measured prey and pre-cue movement. Require the
saving to survive removing any encounter and every alignment within
measured clock bounds. That would address the two failures here.
