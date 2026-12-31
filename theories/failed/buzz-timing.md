# T-1006 · Can a feeding buzz predict which minute another whale starts buzzing?

**Adding whale A's buzz start increased the error in predicting which
of the next two minutes would contain a buzz start by whale B.**
The forecast worsened on all four test pairs. In 480 windows after a start on A,
B started a buzz in the first minute alone **70 times** and in the
second minute alone **70 times**.
The [Norwegian tags](../../SOURCES.md#s160w-norway-2019-paired-tags)
recorded starts in both minutes 162 times and neither minute 178 times.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding marks put
back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds)
from the field team's plots the forecast worsens on three of the four
pairs, with the affected dives left out on all four. With the marks put
back it still loses on average, .0013 instead of .0016, so the rule stays
retired.

| A's earlier minute | Windows | B first only | Second only | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Buzz start | 480 | 70 | 70 | 162 | 178 |
| Recorded zero | 943 | 151 | 141 | 202 | 449 |

**Activity and timing give different answers.** Counting the 162 windows
with starts in both minutes, B started in 232/480 windows (48.3%) in
each minute after A started. After a recorded zero on A the rates were
353/943 (37.4%) and 343/943 (36.4%). Both rates were higher after an
A start. That raw association weights each window equally and could
reflect shared prey. The forecast compares the two minutes after
accounting for recent behavior and gives the four pairs equal weight.

@artkruglov with OpenAI Codex · [PR #1006](https://github.com/DenisSergeevitch/whales2human/pull/1006)
· [plan before scoring](https://github.com/artkruglov/whales2human/commit/b53a38cb074cb90fdaf480efc8818ce06063863a)
· [decisions, exclusions and directions](../../experiments/buzz-timing/decisions.md)
· [replay](../../experiments/README.md#which-minute-has-a-buzz-start).

## What the forecast knew

A feeding buzz is a rapid series of clicks used here as a marker of
a [possible prey capture attempt](../../SOURCES.md#s160w-norway-2019-paired-tags).
We use the researchers' annotations of starts on separate tag wearers. A zero allows ongoing buzzing or
other sounds. This extends [T-95](shared-foraging.md) and
[T-368](buzz-direction.md) on reused encounters. [#581](https://github.com/DenisSergeevitch/whales2human/pull/581)
tested agreement between B's minutes and [#613](https://github.com/DenisSergeevitch/whales2human/pull/613)
tested order on A. Here the order is on B.

At even minute indices from the first record on B (index zero),
require B to be at least 20 m deep. Use the latest A minute
ending at least 30 seconds earlier, with a lag under 90 seconds.
Predict the chance B starts a buzz in the next minute minus the
chance it starts one in the minute after that. Score against +1 for
first only, −1 for second only and 0 for both or neither. Including
ties avoids choosing windows by later behavior.

Use five minutes of depths, vertical movement, tail strokes and
prior starts on B. Add A's movement through the cue minute, its four
earlier start flags, the depth gap and the clock lag. With these
histories estimate both B's timing and the chance *q* of an A start.
The update adds 0.10 × (A's start flag − *q*) to the timing forecast.
It raises the forecast most for an unexpected A start. The
[plan](../../experiments/buzz-timing/plan.md) specifies both ridge fits.

We trained on 1,214 windows in the 2005 trio and two 2017 pairs
from [Isojunno and the field teams](../../SOURCES.md#s148m-norwegian-minute-records).
When we held out each earlier group in turn, adding the flag raised
mean squared error from .241784 to .241859. We [froze the test](https://github.com/artkruglov/whales2human/commit/35d0b6dd0287a0020d7f6729c4e00dfa9b4ba5a9)
before scoring four separate 2019 pairs from
[Wensveen et al. and the 3S crews](../../SOURCES.md#s160w-norway-2019-paired-tags).
Both directions and all overnight minutes stayed together.

## The four test pairs

Lower squared error is better. Gain is the error using both histories
minus the error with the latest A flag. A zero forecast gives both
minutes equal chances.

| 2019 pair | Windows | First or second only | Zero | B alone | Both histories | With A flag | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 638 | 217 | .340125 | .339150 | .342505 | .343584 | −.001078 |
| Sep 2 · 244a/245a | 232 | 76 | .327586 | .334502 | .332684 | .336066 | −.003382 |
| Sep 12 · 255b/c | 362 | 74 | .204420 | .205989 | .206476 | .208200 | −.001724 |
| Sep 16 · 259a/b | 191 | 65 | .340314 | .331970 | .336122 | .336201 | −.000079 |
| **Equal pairs** | **1,423** | **432** | **.303111** | **.302903** | **.304447** | **.306013** | **−.001566** |

All four had both cue values and both timing outcomes. The plan
required 200 windows, 40 non-ties and three such pairs. The update
helped 634 windows and hurt 789. It needed to improve at least three
pairs and reduce mean error by 1%. **Retire the rule.**

For example, on 241b row 29543 a buzz raised the forecast for 241a
rows 28207–28208 from +.141 to +.232. B started only in the second
minute. On 245a row 33778 a buzz raised the forecast for 244a rows
33147–33148 from +.179 to +.253 and B started only in the first.
These are original R row names. On 259 a gain of .009977 from b to
a disappeared against a loss of .010031 in the opposite direction.

- Omitting each pair in table order gives gains of −.001728, −.000961,
  −.001513 and −.002061. The middle 95% of all 256 ordered resamples
  of four pairs spans −.002806 to −.000491. Deleting one of 189
  ten-minute blocks of forecast times gives −.002001 to −.001030.
  These describe sensitivity to the observed groups. There are only
  four test encounters.
- Rotating the cue adjustment within each uninterrupted run for a
  given direction did at least as well **508 of 999** times. This
  preserves local activity but can break alignment to movement.
- B had no marked start in the three minutes covering A's cue and the
  wait in 551 windows. The update lost on every pair, mean gain −.002452.
  An earlier buzz might still be underway. The earlier archive reports
  some ongoing buzz time in 23 of 702 such windows. The 2019 table
  lacks that duration field.
- After development we also added the same adjustment to zero, the
  strongest earlier benchmark. It saved .000392 in development and
  lost .001939 in 2019. Neither version improved on any test pair.

## Could the starting minute explain the failure?

**Shifting every window by one minute reversed the average.** On
1,436 overlapping alternatives the planned check saved .002212.
The gains in table order were +.001138, −.000841, −.000105 and
+.008655. Without the smallest pair, 259, the mean was +.000064.
Averaging the two grid scores gives +.000323. Both grids use the
same fitted models and much of the same recording time.

After scoring, we let each recipient begin on either even or odd
minutes for its entire record. Across [all 256 choices](../../experiments/buzz-timing/grids.py)
the gain ranged from −.002485 to +.003156. Of these choices, 131
improved the mean and four saved at least 1%. **None helped three
pairs.** The 244a/245a and 255b/c pairs lost under every choice.

Could a different weight also help? For each pair let *e* be the
observed contrast minus the context forecast, and *r* the A flag
minus *q*. Adding weight *w* times *r* saves

```text
G(w) = L w − Q w²
L = 2 mean(e r)       Q = mean(r²).
```

On the planned grid the equal-pair coefficients are −.00281416 and
.12844541. Every positive weight therefore loses. For any grid,
each pair needs 0 < *w* < *L/Q* to improve. To improve three pairs
the weight must stay below the third largest of the four ratios.
We maximized the mean quadratic up to that boundary, allowing equality
as an upper bound. Even with hindsight, the relative saving under
this constraint is at most **0.981%**. The [separate check](../../experiments/buzz-timing/check.py)
found 17 grids that could reach 1% with some positive weight. At the
smallest weight reaching 1%, none helped three pairs. This only bounds
the specified update on the fixed forecasts.

## What the fixed update can detect

[Independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1006#pullrequestreview-6447427427)
prompted two [post hoc checks](../../experiments/buzz-timing/scope.py)
on the frozen primary forecasts.

- **Expected improvement below the threshold.** If the expected remaining timing
  error were 0.10 × *r*, the planned weight would save 0.01 × *Q*,
  about **0.42%** of the observed baseline loss. The threshold was 1%.
  With zero association the same weight costs .001284 in expected error.
  The observed loss increase was .001566 and the fitted slope
  *L*/(2*Q*) was −.01095. Retiring this update leaves smaller effects open.
- **Much of A's activity was predictable.** The model using both whales'
  histories and movement ranked A's start minutes above its zero minutes
  with within-pair AUCs of .807 to .964. On pair 255, subtracting *q*
  left 34.2% of the original flag variance. The update tests the extra
  information in the unexpected part of A's start.

## What remains open

We followed [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks),
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) and
[Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags) for
wearer groups through [T-368](buzz-direction.md). We excluded the
[double deployments](../../SOURCES.md#s164f-double-deployments).
[The separation audit](../../SOURCES.md#s1006p-norwegian-pair-separation)
motivated a separate check on 241. The update lost in both directions
there. The minute tables give no direct path, individual click
assignments, echo checks or measured arrival at B. Simultaneous
recording cannot establish hearing. Shared prey, dive stage and
earlier sonar exposure remain plausible influences.

This test is exploratory because other analyses already used these dates.
Codex wrote and ran both implementations. They agree on the source
locators and forecasts for both grids, a check of the calculation
on the same recordings. Test the timing question on new close
pairs with synchronized audio, verified arrivals, measured prey
and movement, and a clock anchored to the arrival on B.
