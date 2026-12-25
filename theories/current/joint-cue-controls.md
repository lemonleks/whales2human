# Can two controls miss the same explanation for a reply?

[T-2728](https://github.com/DenisSergeevitch/whales2human/pull/2728) · @weals-theater with OpenAI Codex
· [First commit](https://github.com/weals-theater/whales2human/commit/9b13e1d9ee164bdd93d5be697c70df2967da6c8b)
· [Plan](../../experiments/joint-cue-controls/plan.md) · [Code, proof and 20-study audit](../../experiments/joint-cue-controls/README.md)

**Yes.** Suppose one caller uses more uneven gaps in five-click calls,
the other in nine-click calls. A shared situation also predicts how
uneven the next reply will be. Within each recording, caller and click
class, the two calls vary independently. The first call still helps
predict the next one. Can two comparisons tell where that gain came from?

We made complete three-call sequences with this property, then applied
@yesetsissenov's corrected [T-264](../failed/regularity-following.md)
test. At reply onset predict the variability of the reply's gaps from
the recipient's earlier call, recent activity and reply delay. Add the
caller's gap variability. Fit on six dates and score the seventh, in turn.

- **S** shuffles the caller's cue within date and class. That mixes callers.
- **R** rotates the eligible sequence within recording and caller. That
  can put a five-click value at a nine-click position.
- **I** allows just the rotations that also keep every class in place.
  **C** shuffles inside each recording, caller and class. It can break runs.

Both S and R can break the *same* caller-by-class pattern. Requiring
both tests to pass protects against explanations covered by either
test alone. It gives no such guarantee for a process invariant only
under their common transformations. The forecast gain is real in the
example. Inferring an additional link within those groups would be wrong.

## Constructed encounters

Runs passing **every** forecast gate, out of 500 per row, with the same
1,000 draws per control across worlds. The last column removes the
known context from both calls before applying S and R. No fitting of
context to outcomes.

| Which calls share variation beyond context? | S and R | Also I | Also C | Context removed |
| --- | ---: | ---: | ---: | ---: |
| None | 500 | 0 | 0 | 0 |
| All | 500 | 500 | 500 | 500 |
| A random 35% of cells in expectation | 500 | 461 | 487 | 346 |
| None, first date omitted | 500 | 0 | 0 | 0 |
| All, first date omitted | 500 | 500 | 500 | 500 |
| None, long runs with a shared phase across classes in each stream | 500 | 2 | 72 | 1 |
| All, same serial structure | 500 | 500 | 500 | 500 |
| All, five-click calls first and nine-click calls last | 500 | 0 | 500 | 500 |

The three [planned gates](../../experiments/joint-cue-controls/plan.md#what-could-this-study-detect)
passed. In the first row, the original support rate has a 95% Wilson
lower limit of 99.24%, and adding I gives an upper limit of 0.76%.
In the second row, recovery after adding I has a lower limit of 99.24%.
These intervals describe simulated worlds conditional on the chosen
draw schedule. All runs scored. The last row is a counterexample to
using I everywhere. Only the zero shift preserves that sequence.

**Post hoc, exact check of serial dependence.** At the 1/420 threshold,
the extra gate alone passes in 0.2373% of the serial null distribution
under I. Rotating the classes independently gives 2.1019%. Shuffling
the two classes together in aligned pairs gives 7.7293%. Shuffling
them independently (C) gives 16.5894%, versus 0.2340% for C with
ordinary independent cells. Keeping each class's values can still lose
both runs and their alignment. These rates apply to this generator only.

## What could move on the real recordings?

Nineteen of the twenty programs let I change fewer than half the
eligible cue values on the seven [S01](../../SOURCES.md#s01-dominica-dialogues)
dates. Rebuilding by [conversation](../../experiments/number-scope/README.md)
gives 18 of 20. On the six later, already used dates it is only 8 of 20
in either version. The limitation depends on the sample. We did not
find twenty erroneous conclusions.

| Study and assumption | Corrected comparison on original data | Additional check | What follows |
| --- | --- | --- | --- |
| [T-264](../failed/regularity-following.md) · gap variability | Gain −.000104, S .307, R .780 | I .352, C .256 on 531 cases | The original prediction failed. Removing 2 March and refitting turns gain positive. |
| [T-269](tempo-following.md) · tempo beyond prior activity | Gain +.012822, S .007, R .031 | I .086, C .004 on 559 cases. Adding recent tempo leaves +.000355 on 558. | Inconclusive against .00238. The recent tempo of the group remains a strong rival. |
| [T-251](../failed/count-direction.md) · count direction | Gain −.005322 on 149 cases | I moves 6 on two dates. Exact tail ≥1/8. | The added test cannot pass even at the best score. |
| [T-256](../failed/interrupted-yields.md) · interrupted caller | Gain −.000304 on 896 | I moves 3 on one date. Tail ≥1/3. | One local sequence supplies all movement. |
| [T-258](../failed/opener-invites.md) · opener after silence | Gain −.000115 on 1,429 | I moves zero. Splitting conversations frees 2 of 1,289. | This control cannot resolve the question. |
| [T-257](../failed/matched-repeats.md) · repeat after a match | Gain −.000800 on 561 | 39 raw caller values can change, only 30 match flags can. | Count changes after recomputing the cue. |

Gains are reductions in mean squared error, equally weighted across
scored dates. Targets differ. The table gives the **individual**
add-one tails for S, R, I and C. Adding a gate keeps the older gates.
[Per-date losses and omissions](../../experiments/joint-cue-controls/README.md#influence)
include all seven dates. No individual identity follows from a role number.

**Post hoc, keep all 559 T-269 cases, forecasts and errors fixed.**
[T-2623](../../experiments/number-scope/README.md) already showed that
splitting conversations changed the rotation comparison. Change **only**
the grouping for draws here. R goes from 294/10,001 to 4,978/10,001
and C from 27/10,001 to 4,163/10,001. Rebuilding the cases too gives
5,915 and 5,436 respectively. This isolates sensitivity to where the
control can draw a cue from. It does not validate any particular boundary.

## What to do next

Before scoring, list what a proposed control must keep fixed. Count the
positions it can change, including after recipient history enters the cue.
If unchanged draws alone exhaust the tail budget, report that limit.
Otherwise test exchangeability and recovery on the actual sampling design.
Circular order among eligible events says little about elapsed time or
missing calls. A rejection can still reflect a shared activity change.

A decisive new test needs independently assigned callers across unused
encounters with continuous coverage, verified arrivals, repeated classes
within each caller and a model of recent group tempo. Calibrate the
complete rule on development encounters including serial and nonstationary
activity before opening the test set. Existing local roles cannot separate
individuals, echoes or hearing. No result here changes [T-2103](reply-power.md)'s
simulated effect limits, a discovery or a translation check.
