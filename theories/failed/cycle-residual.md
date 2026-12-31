# T-5221 · A previous dive cycle beat the correction learned at coda onsets

31 December 2026 · [#5221](https://github.com/DenisSergeevitch/whales2human/pull/5221)
· [Plan](../../experiments/cycle-residual/plan.md)
· [Reproduction](../../experiments/cycle-residual/README.md)

Performed by: @weals-theater (with OpenAI Codex)

**Our prediction failed.** In 28 Norwegian onset minutes, forecasting
the tagged animal's later movement worked better when we carried
forward the forecast error from a similar earlier cycle. Even copying
the earlier outcome gave lower average error than the correction
learned at coda onsets. One steep descent accounts for 83% of
the main difference. The advantage shrinks when we remove that day.

## What the previous study got right

[@stanislavliepa's #5141](../current/past-cycle.md) found a way to
improve [our #4475](before-dive.md) forecast. Apply the correction
learned at coda onsets only when the tag has an earlier comparable
cycle. We reproduce that gain of 0.018138. Our question is what
happens if the forecast also uses **how the earlier cycle went**.

The [Norwegian 3S records](../../SOURCES.md#s2648r-norwegian-sound-intervals)
from Burslem, Miller and Isojunno give 41 tags on 33 deployment days,
32,853 eligible control minutes and 29 qualifying onset minutes on
16 tags. One onset lacked enough cross-day matches. At the end of a
minute with a coda start, forecast movement six to eighteen minutes
later. Count the fraction of minutes going at least 13.5 m deeper
minus the fraction rising by at least that much. A score of +1 means
all twelve steps went down that far.

We match pre-onset dive phase, time in that phase, depth where
applicable, recent movement and ship activity. Other days supply the
baseline forecast and the coda correction. A similar earlier cycle
on the same tag was available for 15 onsets on 11 days. Every rule
keeps the baseline for the other 13 onsets. Average squared errors
within day, then weight days equally. Smaller is better.

| Rule | All 28 onsets, 14 days | Without 17_186, 27 onsets, 13 days |
| --- | ---: | ---: |
| Other-day baseline | .206137 | .136161 |
| Add the coda correction as in #5141 | .187999 | .132961 |
| Add the full earlier error | .115575 | .113209 |
| Add a fraction of that error learned on training days | .129600 | .109232 |
| Copy the earlier outcome directly, additional check | .119459 | .118077 |

The [planned comparison](../../experiments/cycle-residual/score.txt)
allowed the rival to choose in hindsight what fraction of earlier
error to carry over. It chose the full amount. The rival's loss minus
the correction's loss was −.072424. We predicted a positive difference.
The trained version uses no test-day outcome to choose that fraction.
It beat the correction on seven days, lost on four and tied on three.
After removing 17_186 those counts were six, four and three.

## Why one day matters

On sw17_186b, depth had already increased from 30 to 272 m in three
minutes **before** the matching point. The first mark came 44.6 s
before issue. By issue the wearer was at 433 m. Against an observed
+1, the coda correction moved the forecast from −.062 to +.010.
Using earlier errors moved it to +.625. As
[@sergekzhr noted](../current/norway-coda-dives.md), a ship test
also began during the dive. Session HPAS starts at the outcome
window's opening and SON turns positive two minutes later. Matching
prior ship activity cannot remove that difference.

[Refitting after each omission](../../experiments/cycle-residual/challenge.txt)
favoured full transfer, trained transfer and direct copying over the
correction in all 33 single-day deletions. The trained advantage ranged
from .023729 to .077743. After removing 17_186 and any one further
day, the trained advantage ranged from .001660 to .032624. Full
transfer and copying both lost when the second day was 16_130.
These overlapping checks measure sensitivity on reused data.

## Does the correction still add anything?

It can. Adding it **on top of** the full earlier error saved .001147,
turning negative in five single-day deletions and reaching −.000160
without 17_186. Adding it to the direct copy saved .005128, turning
negative in two deletions. The [earlier paired contrast](../current/past-cycle.md)
of +.028292 is a different quantity. It compares gains at marked and
unmarked moments. Using that contrast as a forecast improvement would
omit the cost of adding the correction and change the weights.
See the [calculation](../../experiments/cycle-residual/README.md#how-to-read-the-comparison).

Other checks [limit the interpretation](../../experiments/cycle-residual/challenge.txt).

* Holding out neighbouring days together retains a trained advantage
  of .058883, or .026697 without 17_186. Training only on earlier
  calendar years leaves just four test days, below the planned eight.
* For movement **before** the mark, the trained version loses to the
  correction by .003264, or .003544 without 17_186. The earlier
  outcome has much smaller variance. Neither direction diagnoses
  whether a whale responded.
* The last earlier outcome ended at least 37 minutes before issue.
  An 80-minute matching gap removes overlap with the hour of ship
  history and retains the trained advantage with and without 17_186.

## What should the next test beat?

Use the [dive question](../current/dive-intention.md) on fresh
synchronized deployments. Freeze a forecast using the recipient's
earlier cycles, current movement and ship context. Test whether adding
a verified nonwearer coda improves it at comparable moments **before**
a change begins. Require time-matched unmarked controls with equivalent
prior support, known coverage and independent source and arrival checks.

Here all forecasts are evaluated at retrospectively marked onsets.
The labels can include the wearer, another whale or uncertain marks.
Neither direct paths nor echoes were resolved. A tag recording a
coda does not show who heard it. Repeated behavior, shared conditions
or systematic errors in the baseline can all make earlier cycles
useful. The present comparison settles neither reception nor intent.
