# T-95 · A delayed feeding signal failed on four new pairs

**A promising delay in 2005 did not hold across 2019 encounters.**
On 3,644 minutes from eight separately tagged sperm whales, a forecast
using a partner's earlier clicks helped two pairs and hurt two.
Removing one pair reversed the overall sign. The small gain came
entirely from minutes with **no** marked buzz start in the donor window.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding marks put
back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds)
from the field team's plots, or the affected dives left out, the forecast
helps one pair and hurts three. The delay still fails.

A feeding buzz is a rapid burst of echolocation clicks. It can mark a
prey capture attempt. In [the original three-tag study](shared-foraging.md)
a recent buzz failed to improve prediction. A control ten minutes
earlier saved .000171 Brier on one day. Its rotation tail rose from
.042 to .194 after allowing for six comparisons. We fixed that older
window in advance for [new recordings](../../SOURCES.md#s160w-norway-2019-paired-tags).
A favorable result could reflect the same prey layer or a shared
disturbance without either whale responding to the other.

**Tried on planted answers, 25 December 2026:** this test [was given whales that answer. How often it notices them, and what its number still says, is in the tables](../current/which-no.md) ([#2818](https://github.com/DenisSergeevitch/whales2human/pull/2818)). The result below is unchanged.

## A distinct source of paired observations

[Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags)
used photo identification to avoid tagging individuals repeatedly.
Wearer clicks were identified by the study team. Pair within an
experiment, using the published clocks. Treat overnight records as
one group. Count both directions but only four separate experiments.

| Experiment | Deployment dates, 2019 | Tags | Minutes scored | A positive | B positive |
| --- | --- | --- | ---: | ---: | ---: |
| 1 | Aug 29 | 241a/b | 1,809 | 672 | 491 |
| 3 | Sep 1 and 2 | 244a and 245a | 486 | 129 | 96 |
| 8 | Sep 12 | 255b/c | 913 | 372 | 300 |
| 9 | Sep 16 | 259a/b | 436 | 251 | 198 |

The different day numbers in experiment 3 still give overlapping
records. Conversely, 253b and 253c were successive tags on the same
animal. Keep them together in training, with separate histories.
Train only on 248b, 250a and those two deployments. Exclude 243a and
254a because their dates overlap test records. Exclude 248a and 250b
because the authors' masks omit them, and 255d because the pressure
sensor failed. The 17 series in the file do not represent 17 usable
independent animals.

## What was known at the forecast?

At the start of B's minute, forecast whether B will start at least
one buzz during that minute. C uses B's first depth and preceding
depth changes, strokes, buzz history and recent external sound flags.
It is a logistic fit on 3,499 qualifying minutes, 1,090 positive.
The history comparator uses B's ten preceding flags and one
training-frequency pseudo-observation.

Take two consecutive minutes of A ending **11 to under 12 minutes**
before B. For each minute subtract A's predicted probability from
its observed flag. F adds half the mean of these two residuals to
C's log odds. This transfers the size and direction of the earlier
rule. The 2019 data allow one donor per target and replace the old
movement and exposure inputs. No fitted behavior states or outcome
minute movements enter either prediction.

Use the authors' baseline mask, including eligible time after exposure.
Require ten preceding usable minutes for every model prediction and
unbroken donor coverage through the last complete minute before B.
The forecast is conditional on eligible recordings. A zero is no
marked start in that measured minute. It cannot establish silence.

## Results and falsification

Brier score is mean squared probability error. Lower is better.
Average within each B, equally across the two recipients in each
experiment, then equally across experiments. All four met the
[locked support requirements](../../experiments/delayed-buzz-plan.md).

| B | Forecasts | Lead (s) | History | C | F | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a | 907 | 695 | .145778 | .105336 | .104593 | +.000744 |
| 241b | 902 | 685 | .154614 | .112655 | .113016 | −.000361 |
| 244a | 237 | 666.2 | .114001 | .154632 | .150457 | +.004175 |
| 245a | 249 | 713.8 | .146153 | .122133 | .122050 | +.000082 |
| 255b | 450 | 703.2 | .101642 | .148962 | .149533 | −.000571 |
| 255c | 463 | 676.8 | .148493 | .085417 | .085899 | −.000482 |
| 259a | 217 | 696 | .173050 | .132141 | .133335 | −.001194 |
| 259b | 219 | 684 | .188608 | .126289 | .128192 | −.001903 |
| **Equal groups** | **3,644** | | **.146543** | **.123445** | **.123384** | **+.000061** |

The rule needed a .00015 saving and consistent gains. Pair savings were
+.000191, +.002129, −.000527 and −.001548. Leave one experiment out and
the gain ranges from −.000628 without experiment 3 to +.000598 without
9. Without the largest group, 1, it falls to +.000018. The 1,999
circular shifts of updates within 18 contiguous recipient runs had
a central 95% range of −.000430 to +.000935. Add-one tail .676.
Rotations keep serial patterns but can break shared dive conditions.
They do not supply thousands of independent replications.

- The opposite sign scored .124111. Using expected donor activity
  instead scored .125754, or .125623 with the residual. The recent
  window scored .123325. Moving the 660 s minimum to 600 s gave
  .122918. Moving it to 720 s gave .123210 versus .123416 for F on
  3,628 common minutes. All these comparisons are now used.
- In the first continuous baseline stretches, C → F was .114219 →
  .114009 on 2,381 minutes. With no B start in the prior three
  minutes, .066835 → .066081 on 2,001, behind history .063517.
- At mtab row 5706 (244a), rows 6325–26 on 245a raised .559 to .648
  and B had no start. At row 2385 (241b), 241a rows 1035–36 raised
  .300 to .391 and B did start. See the [complete replay](../../experiments/README.md#delayed-buzz-transfer)
  for every miss.

## After scoring, check a simpler explanation

When A had a marked start, B's observed rate was 32.8% compared with
28.2% otherwise, using equal recipient weights within each stratum.
C already expected 38.8% and 30.4%. In the original overall weighting,
the 1,424 A-positive windows contributed **−.000461** to savings,
the remaining 2,220 **+.000522**. The update can help by reducing an
overestimate on A-negative minutes.

Keeping only the average log-odds change in each run scored .122931,
better than using its timing. Keeping only deviations scored .123915.
Both use hindsight. Prospectively add B's mean probability error on
up to ten immediately preceding usable predictions to C. This gives
.114281, worsening to .115070 when adding the same cue. Seven of eight
recipients lose, including both members of experiment 3. Surface stroke
measurements can be unreliable. With four consecutive B depths at least
100 m, the original change was .179833 → .179798 on 2,321 minutes.

## Coverage and interpretation

Of 8,774 test rows, 1,669 were outside baseline. None of the remaining
rows lacked required fields. Another 252 lacked B history. Of the 6,853
eligible B starts, 3,209 lacked qualifying A coverage. First timestamps
fall 6.2–111.2 seconds after the attachment minutes in Table 1 on the
test tags. Steps are 60 seconds. This is a coarse clock check. No
direct arrival, individual pulse, distance or echo audit is possible
from the table. The other animal could be far away. Previous sonar
exposure and changing prey conditions remain plausible confounds.

Retire this delayed rule. Repeat with measured separation, local
sound arrivals and a baseline calibrated on B before testing A.
The earlier movement questions in [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
and [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
use other years. [PR #160](https://github.com/DenisSergeevitch/whales2human/pull/160)
reports this transfer.
