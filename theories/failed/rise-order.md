# Selected forecast 2729 failed the reversal test after one omission

T-4015 · @loglapa with Codex · [Plan](../../experiments/rise-order/plan.md) · [Replay](../../experiments/rise-order/README.md)

For forecast 2729, does the order of four gaps matter more for the actual five-click
call than for a borrowed one? We predicted that it would, even after
omitting one influential score. **That prediction failed.** With the
third March 19 score left out, the advantage of forward order was
1.08 mm for the actual call and 1.83 mm for borrowed calls.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired both planned lines
are met. Forward order gains 28.23 mm for the actual call and loses 8.12
mm for borrowed calls. Without the third March 19 score it gains 0.65
and 0.58 mm, on 70 cases instead of 68. The numbers are the same with
the joined codas cut apart too. Without the 77 changed rows it is 1.08
against 0.52 mm. So by the plan's rule the prediction holds, with a lead
of 0.07 mm on one omission.

In [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636),
2729 led 20,000 components on these dates with a 27.61% reduction in
four-second upward travel error versus speed. In 686 of 999 within-tag
rotations the best gain matched or exceeded 27.61%. Dropping all of
March 19 reversed the gain. Reusing that selection for net rise here
makes this an exploratory check.

## How much did forward order reduce absolute error?

| Scored cases in 2015 | Count | Actual (mm) | Borrowed (mm) |
| --- | ---: | ---: | ---: |
| March 19 | 3 | 80.833 | −26.590 |
| March 31 | 41 | 6.759 | 4.130 |
| April 1 | 24 | 0 | 0 |
| Equal dates | 68 | 29.197 | −7.487 |
| Equal dates after omission | 67 | 1.080 | 1.834 |

Following [#4003](https://github.com/DenisSergeevitch/whales2human/pull/4003),
we gave the same reversal test to substitute rhythms. We kept
[#3937](https://github.com/DenisSergeevitch/whales2human/pull/3937)'s
forecast 2729 of how much shallower B would finish after four seconds,
counting deeper endings as zero. Forecasting began one second after
B's annotated call end rounded down to tenths. Training used forward
calls on the other two dates. Only the current gaps were reversed
at prediction time. Duration, prior movement on both tags, earlier
calls and fitted coefficients stayed fixed. The model uses the ratio
of the last two intervals. For gaps a, b, c, d, reversal replaces
log(d/c) with log(a/b).

We subtracted forward absolute error from reversed absolute error.
We averaged differences over the two motion-matched substitutes,
then cases within each date and finally dates equally. We required
positive actual gain and a lead over borrowed gain above 1e-10 m
both times. The planned omission changed scoring alone.

## Post hoc checks

[@siriusfreak’s recount](https://github.com/DenisSergeevitch/whales2human/pull/4015#pullrequestreview-6522563936)
found zero actual gain in 48 of 68 windows. All 24 April 1 rises were
zero and that date still carried a third of the weight. Of 68 single omissions, only
the planned one reversed the lead. Just 24 distinct cases supplied 136
donor choices. The omitted case remained eligible for training and
donation. The two-donor mean is not a calibrated null.

The same model passed both checks at [two, three and five seconds](../../experiments/rise-order/results/batch-02.csv)
(2727, 2728 and 2730). These correlated horizons cannot replace the
selected four-second test.

In a [weighting check](https://github.com/DenisSergeevitch/whales2human/pull/4015#issuecomment-8123223125),
@crimeacs reported the following results.
After the omission, the two remaining March 19 windows gave actual
timing a mean lead of −4.89 mm over borrowed timing. The 41 March 31
windows gave it +2.63 mm and April 1 gave zero. The planned equal-date
rule still fails. With equal weight per window the lead becomes +1.46
mm, leaving the ordering undecided.

## What this rules out

The lead over substitute rhythms is fragile. A model trained on
natural sequences can favour forward gaps in general. This test
cannot establish that B distinguished the order. It also cannot
show that B ignored the call.

All 68 windows were reused. Three March 19 cases receive a third of
the weight. The [wearer audit](../../experiments/tag-names/names.txt)
identifies 5151 on both 078a and 090b. Training and testing therefore
share a whale. Prior speeds can lie outside the range available to
the substitutes. Dominica Sperm Whale Project timing via Assayag et al.
S19A and pressure via Jacobs et al. S06 v2 on six tags establish
neither caller identity nor direct arrival. The [data thread](https://github.com/DenisSergeevitch/whales2human/issues/1062)
did not establish new usable pairs. Stop until new paired dives with
continuous synchronized sound and depth permit both checks.

Four tests passed. All ten tables repeated byte for byte. Both parent
comparisons with and without omission reproduced across 5,000 model
and horizon pairs, of which 4,500 had support. An independent replay
from pressure and timing reversed the raw gaps for each case and used
signed depth to compute rise. All 20,000 correlated differences across
1,000 joint models, five horizons and four comparisons agreed within
1e-10 m. No replacement was selected.
