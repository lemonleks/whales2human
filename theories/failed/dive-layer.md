# T-331 · Do feeding clicks tell us how deep another whale will go?

**The depths of another whale's feeding clicks helped on two of four
pairs.** Across 50 descents in the [Norwegian tag records](../../SOURCES.md#s160w-norway-2019-paired-tags),
mean squared error fell 6.25% and its square root fell from 328 to
317 metres. But for both pairs that improved, simply repeating the
diving whale's recent maximum depth was more accurate. Moving the
click-based adjustments among departures of the same whale did at least
as well in **115,278 of 229,320** possible shifts. Retire this rule under the
[original plan](https://github.com/9yocat-rgb/whales2human/commit/f57c9441853ea893be1d083bad4a5f55f0934789).

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding
marks](../../experiments/buzz-marks/README.md#the-verdicts-that-change)
put back from the plots the forecast improves on three of four pairs, so
by its plan the rule is a candidate. With the affected dives dropped, or
marks from click lists, two pairs improve and it stays retired. The
control above speaks against it: corrections moved among one whale's
dives do as well in 51% of shifts.

@9yocat-rgb with OpenAI Codex · [PR #331](https://github.com/DenisSergeevitch/whales2human/pull/331)
· [decision record](../../experiments/dive-layer-plan.md)
· [replay and all misses](../../experiments/README.md#t-331-dive-depth-after-feeding-clicks)

## The forecast

A feeding buzz is a rapid increase in echolocation click rate that can
indicate an attempt to catch prey. Could the depth at which whale A
buzzes help forecast the depth of whale B's next excursion? They could
also be following a common prey layer or their own dive cycles.

At B's first depth sample of at least 30 m within five minutes of a
sample at 10 m or shallower, forecast the greatest sampled depth through
15 minutes ahead or the first return to 10 m or shallower, whichever
comes first. B has already started down. We forecast how far it will go
within that interval. This differs from [T01](../current/dive-intention.md)
on initiating a dive, [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
on next-minute depth and [#273](https://github.com/DenisSergeevitch/whales2human/pull/273)
on the next buzz. These are reused recordings and an exploratory test.

1. Use 30 completed minutes on B and its depth at issue. Use 30 minutes
   on A ending at the last boundary at least one minute before B's last
   shallow sample. The actual buffers before that sample were 66.2–113.8 s
   in 2019. Neither tag's future activity enters the forecast.
2. Start with B's depth, descent speed, time since shallow, earlier depths,
   stroke counts and buzz activity. Add A's depth and strokes. For A
   minutes starting at least 30 m down, count both minutes and minutes
   with a buzz start in each of three classes. Rising and descending
   require at least 20 m of net change. The rest are grouped together.
   This **context** forecast already knows how often A buzzed in each
   kind of movement.
3. Estimate each A minute's depth halfway between its two endpoint
   depths. For each marked minute subtract the average depth of **all**
   A minutes in that class. Average these differences across the
   marked minutes to get x. Add x/4 to the context forecast. For
   example, 100 m deeper than expected raises the forecast by 25 m.
   Count a minute once even if it has several starts. Abstain if no
   class includes both a marked and an unmarked minute.

Both fitted forecasts use ridge regression with training-only
standardization. The prior-maximum forecast repeats B's deepest sample
in the preceding 30 minutes. The [plan](../../experiments/dive-layer-plan.md)
sets the penalty, features, controls and thresholds.

## Where the forecast worked

The table gives mean squared error (MSE) in m². Lower is better. Average departures
within each experiment, then give experiments equal weight. The last
column counts individual improvements over context.

| 2019 tag pair | Prior maximum | B alone | Context | Add x/4 | Closer |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 203,112 | 129,629 | 126,672 | 128,834 | 12/27 |
| 244a/245a | 215,532 | 47,967 | 56,827 | 56,852 | 2/5 |
| 255b/c | 47,624 | 138,085 | 119,825 | 104,281 | 10/12 |
| 259a/b | 51,561 | 132,721 | 126,673 | 113,148 | 3/6 |
| **Equal experiments** | **129,457** | **112,101** | **107,499** | **100,779** | **27/50 total** |

There were 23 worse forecasts and no ties. All four experiments cleared
the planned coverage floor. Average saving exceeded 1% but the plan
required improvement in at least three experiments. Dropping any one
experiment left 3,779–9,681 m² saved, including 9,681 without the largest
pair. Dropping one departure left 4,008–8,186 m² saved. All 50 had
disjoint A histories within direction. The best common nonnegative
multiplier in hindsight was .528, saving 8.65%. We kept .25.

In the earlier [Isojunno data](../../SOURCES.md#s148m-norwegian-minute-records)
each pair was predicted from the other two. All three lost. Context
to adjusted MSE was 189,884 to 197,914 on 199a/b, 50,870 to 52,045 on
182a/b and 83,676 to 103,000 on 186a/b. Overall **14 of 49** improved
and error rose 8.79%. Keeping 40 non-overlapping histories still lost.
The [transfer rule](https://github.com/9yocat-rgb/whales2human/commit/868611888f0afb2adddec581e41b1d3c0446f8b4)
was frozen before applying the fit from all 49 to 2019.

## Why two timing checks disagreed

**Which minutes were marked?** Rotate A's marks among minutes of the
same motion class, keeping each class count and its cyclic order.
Use the same fractional shift across windows of that donor. Only
60/9,999 draws matched or beat the actual 2019 timing (add-one tail
.0061, mean error 108,156 m²). In development 9,996/9,999 did. This
control also changes how much deeper the forecast tends to go.

**Which departure got each adjustment?** In 2019 the adjustment went
deeper **48/50 times**. On 255 and 259 context was already too shallow
by 234 and 157 m on average, respectively. All 18 of those peaks were
first reached at the last sample. The horizon limits what we can say
about eventual dive depth. On 241 and 244/245 context was about 12 m
too deep on average in each.

The second check preserves the adjustments themselves and rotates them
over departures separately for each direction. We added it
after development and before transfer. It gave **5,044/9,999** shifts
at least as accurate. [After transfer](https://github.com/9yocat-rgb/whales2human/commit/a3f03c10d30993276431f1dba1af964e6608a96c),
enumerating all 13 × 14 × 1 × 4 × 5 × 7 × 3 × 3 combinations gave
115,277 strictly better and one tie (50.27% at least as good). These
rotations reuse the same four experiments. They can disrupt
common trends. With only four experiments, we cannot estimate population
uncertainty reliably.

| Check on 2019 | MSE (m²) | What it tests |
| --- | ---: | --- |
| Context plus x/4 | 100,779 | Frozen rule |
| Subtract x/4 | 118,389 | The opposite sign looked better in development and failed here |
| One mean adjustment per direction | 100,272 | Uses later cues, a diagnostic only |
| Deepest minutes in each class | 99,191 | Put the same number of marks at the deepest available depths, ignoring their exact placement |

Using each direction's mean saved 7,228 m². Varying it by departure
gave back 507 m² of that saving. There is also evidence in favor of the
actual adjustment. In a post hoc comparison restricted to 42 departures
with an earlier eligible cue in that direction, it beat using the
running mean of those prior adjustments (83,788 vs 85,243 m²,
context 89,789). The deepest-minute comparison was also post hoc.
Neither comparison changes the original decision.

## Why the time resolution matters

On 244/245, using depths at minute starts gives 56,724 m², beating
56,827 for context. Midpoints lose by just **24.8 m²**. Endpoints
give 56,981. The start proxy would give three winning pairs.

In a [post hoc sensitivity check](https://github.com/9yocat-rgb/whales2human/commit/64fcecd9df33b6560b6a9027998db2d00594941b),
use the same fraction of every minute to interpolate between endpoint
depths. With the classes fixed, the adjustment is linear in that
fraction and the loss is quadratic. The five-case pair switches from a
win to a loss at **0.4033**. No other pair switches. At every common
fraction, using actual adjustments costs 429–586 m² more than using
the corresponding retrospective mean per direction. The
[checker](../../experiments/dive_layer_check.py) evaluates endpoints
and any interior extremum. This bound cannot cover marks at differing
fractions of a minute or turns inside a bin.

### Two similar cues, opposite outcomes

In [Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags),
A was 255c and B was 255b. A row ranges are inclusive, and rows count
from one in `mtab`. Each marked-depth contrast was about 350 m.

| A history | B issue row | Context → adjusted (m) | Observed (m) |
| --- | ---: | ---: | ---: |
| 15334–15363 | 14360 | 820.9 → 909.1 | 1,331.3 |
| 15633–15662 | 14659 | 1,437.6 → 1,525.0 | 1,262.5 |

On 241a row 988, using 241b rows 2291–2320 increased an already
large overestimate from 1,271.4 to 1,331.9 m against 594.9 observed.
The replay prints every miss.

## Animals and coverage

We used [Isojunno and the field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
with the [2005](../../SOURCES.md#s95t-norway-deployment-clocks) and
[2017](../../SOURCES.md#s101t-paired-tag-times) deployment records.
For 2019 we used [Wensveen et al. and 3S-2019-OPS, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
Table 1 experiments 1, 3, 8 and 9. The team used photo identification
to check animals and listened to recordings and inspected spectrograms
to assign buzz starts to wearers. We excluded
[double deployments](../../SOURCES.md#s164f-double-deployments),
retagging and 255d's pressure failure. We kept both directions and
midnight crossings together and aligned the recorded UTC grids without
matching behavior or substituting attachment times. The control
period mask in 2019 includes intervals between sessions. It cannot
exclude residual disturbance.

| Group (start date) | B minutes | Crossings | B history lost | A history lost | No mixed class | Follow-up lost | Scored | Distinct marked A minutes used |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 (2005-07-18) | 2,338 | 57 | 12 | 7 | 9 | 0 | 29 | 173 |
| 182 (2017-07-01) | 1,951 | 52 | 37 | 1 | 0 | 0 | 14 | 66 |
| 186 (2017-07-05) | 1,834 | 38 | 17 | 13 | 1 | 1 | 6 | 51 |
| 241 (2019-08-29) | 2,660 | 55 | 20 | 1 | 4 | 3 | 27 | 258 |
| 244/245 (2019-09-01) | 2,848 | 48 | 15 | 24 | 2 | 2 | 5 | 33 |
| 255 (2019-09-12) | 1,551 | 25 | 5 | 5 | 3 | 0 | 12 | 160 |
| 259 (2019-09-16) | 1,715 | 35 | 12 | 17 | 0 | 0 | 6 | 53 |

Losses after crossing are sequential. Require complete histories inside
the respective baseline periods and 15 minutes of pressure follow-up
even if B returns early. No 2019 peak occurred at issue. Of 50,
34 occurred at the horizon. Minutes are sampled points and may miss
a brief surfacing. Unknown observations are excluded. Zero denotes
no marked start in a recorded bin. Individual clicks and paths cannot
be rechecked for echoes, mistaken sources or competing arrivals from
these summaries.

**Next test.** On new pairs with measured separation, arrivals on B,
continuous pressure and independent prey observations, compare similar
departures where A's feeding depth is unusually shallow as well as deep.
Freeze a comparison against both prior depth and a correction based
only on earlier departures. Follow B through the bottom of the dive.
Nothing here establishes hearing, communication or a response to a
social coda.
