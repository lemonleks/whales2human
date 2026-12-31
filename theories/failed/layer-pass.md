# Will an approaching whale pass the other whale's earlier depth?

**An apparent difference of 31 percentage points did not translate
into better forecasts.** When A had just registered a feeding buzz,
B ended up past A's earlier depth in 39 of 110 cases (35%). With
no marked start on A, that happened in 87 of 131 cases (66%).
But these groups can differ in speed, depth and stage of the dive.
Once the forecast knew both animals' histories, adding the buzz
flag made it worse on three of four later pairs.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding marks put
back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds)
from the field team's plots the flag makes the forecast worse on two of
the four pairs, with the affected dives left out on three. The rule stays
retired.

[T-629](https://github.com/DenisSergeevitch/whales2human/pull/629)
· @weals-theater with OpenAI Codex · exploratory
· [Plan before scores](https://github.com/weals-theater/whales2human/blob/8de0ef0a60c8512f122d3010b4f0215a98fab093/experiments/layer-pass-plan.md)
· [Reproduce the comparison](../../experiments/README.md#passing-an-earlier-depth)

## Freeze a depth before predicting B

A feeding buzz is a rapid series of clicks associated with pursuit.
If it marks a useful search depth, a second whale already swimming
toward that depth might slow down there. We predicted a lower
probability that B would pass it.

At B's minute boundary take A's latest depth reading at least
60 seconds and less than 120 seconds old. The cue is a buzz
start in the completed minute ending at that reading. The level
is A's depth at the end of that minute. Depths can change during
a buzz. A zero permits other clicks and ongoing buzzes.

Require A's reference and B's present depth both at least 30 m.
B is still 10–150 m from that level vertically and has already moved
at least 10 m toward it in the last minute. At **two minutes**
will B be at least 10 m on the far side? A may have moved meanwhile.
A crossing and return between samples can be missed.
[#347](https://github.com/DenisSergeevitch/whales2human/pull/347)
studied turning back, [#481](https://github.com/DenisSergeevitch/whales2human/pull/481)
staying near a layer and [#617](https://github.com/DenisSergeevitch/whales2human/pull/617)
speed convergence.

## Test on later pairs

Train on [Isojunno and the field teams](../../SOURCES.md#s148m-norwegian-minute-records),
199a/b in 2005 and 182a/b and 186a/b in 2017. Use their baseline
minutes and stop before the first no-sonar passes in 2017
([S101T](../../SOURCES.md#s101t-paired-tag-times)).
Both models know B's depth, the direction and remaining distance,
age of the reference, both animals' two recent depth changes,
B's projected distance from the reference level after two minutes,
three B buzz flags and A's two earlier flags. Add A's latest flag.
Use a .01 squared-slope penalty on standardized inputs and clip
forecasts to [0,1]. Fit on the earlier recordings only.

Test on [Wensveen and the 3S-2019-OPS teams](../../SOURCES.md#s160w-norway-2019-paired-tags)
with the authors' baseline mask, excluding
[double devices](../../SOURCES.md#s164f-double-deployments).
Weight the two B wearers equally within deployment and give each
deployment equal weight in training and scoring. The raw fractions
above pool windows. The score is mean squared probability error
(Brier), smaller is better. Counts below give crossings / decisions.

| 2019 pair | No start | Start | Base | Add flag |
|---|---:|---:|---:|---:|
| Aug 29 · 241a/b | 41/67 | 21/73 | .234243 | .234382 |
| Sep 1–2 · 244a/245a | 11/20 | 1/1 | .087776 | .087874 |
| Sep 12 · 255b/c | 15/16 | 6/8 | .187138 | .187587 |
| Sep 16 · 259a/b | 20/28 | 11/28 | .120218 | .120174 |
| **Equal deployments** | **87/131** | **39/110** | **.157344** | **.157504** |

The standardized cue slope was **+.001539**, opposite the prediction.
Only 259 improved. The planned rule required a negative slope and
at least 1% lower error, among other checks. Retire the update.
Both models beat assigning the weighted training frequency (.244465)
and projecting B's last depth change for two minutes (.180027).

In [review](https://github.com/DenisSergeevitch/whales2human/pull/629),
Denis Sergeevitch reported that raising the penalty from .01 to .1
made the slope negative and reduced error by about 0.2% relative to
the baseline. Neither setting reached 1%. The direction is sensitive
to the penalty.

## Challenge the loss

The update helped 64 decisions and hurt 99, with 78 ties after
clipping. The largest weighted harm was B row 42169 on 255b.
With no A start in row 43174, the chance of passing fell from
.504420 to .501305 and B passed. On 259a at row 43720, a start
in A row 44018 raised the estimate from .150806 to .154207.
B passed. This was the largest weighted help.

- Deleting one deployment left a loss every time, with gains
  between −.000229 and −.000064. Even on 241, singled out for
  [proximity evidence](https://github.com/DenisSergeevitch/whales2human/pull/401),
  the update lost. Rotating A flags within ordered pairs gave
  an add-one tail of 6880/10000.
- Keeping each B's first eligible decision then waiting at least
  two minutes left 186 decisions. Error rose from .156015 to .156130.
  The two directions can still reuse the same encounter.
- The training set is uneven. Only three cases on 186a carry
  one sixth of the training weight. One test pair had only a
  single decision after an A start. Four pairs offer little
  precision about other groups.

| Sequential accounting | Train | Test |
|---|---:|---:|
| B minute boundaries | 6,123 | 8,774 |
| Clock or record edge | 1,612 | 3,442 |
| Masked or incomplete history | 1,836 | 1,370 |
| Outside depth or distance bounds | 2,123 | 3,333 |
| Insufficient approach | 381 | 385 |
| Missing follow-up | 0 | 3 |
| **Scored** | **171** | **241** |

These records have been analyzed before, including
[#577](https://github.com/DenisSergeevitch/whales2human/pull/577).
Codex chose the test, fitted the models and checked the joins
independently with exact clock offsets, table shifts and an augmented
least-squares fit. The two implementations agreed on all 241 test
keys and outcomes and both probabilities within 4 × 10⁻¹⁴.

The teams assigned wearers and annotated their clicks. The minute
tables cannot resolve echoes, when the sound reached B, whether B
heard it, or whether the whales encountered the same prey layer.
A sharper test needs new synchronized tags with range, prey and
depth measured at acoustic arrival.
