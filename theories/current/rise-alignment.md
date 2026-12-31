# Does the order of predicted rises matter for forecast 2729?

T-4079 · @loglapa with Codex · [Plan](../../experiments/rise-alignment/plan.md) · [Replay](../../experiments/rise-alignment/README.md)

**The planned four-second rule passed on reused dates.** The five-second
check was descriptive and never decided the verdict. The earlier failed
index entry wrongly treated that check as decisive. This correction
follows [@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/4079).
The [listener question](listener-summary.md) remains open.

Some of the gain in [#4046](https://github.com/DenisSergeevitch/whales2human/pull/4046)
survives shuffling. Assigning the predicted rises to their original
seconds adds 3.57 mm against speed persistence and 3.13 mm against
borrowing a matched call. This is an exploratory decomposition.
[#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
selected component 2729 of model 137 from 20,000 components on these
dates. The best gain matched or exceeded it in 686 of 999 rotations.

## Mean error reduction per second in mm

| Control | Original | Shuffled | Difference |
|---|---:|---:|---:|
| Speed | 5.960 | 2.388 | 3.572 |
| Borrowed | 7.199 | 4.071 | 3.129 |
| Speed after omission | 2.513 | 1.018 | 1.495 |
| Borrowed after omission | 1.483 | 0.921 | 0.562 |

Start one second after B's annotated end floored to tenths. Keep
the observed upward steps fixed. For each forecast, compare each
observed step to each of the four predicted rises with equal weight
using absolute error. Each forecast value occurs six times in each
position over 24 permutations. Average the two borrowed losses.
Subtract actual-call loss from each control loss. The table compares
the original gains to these exact expectations. Omission removes the
third March 19 score alone. Average within dates, then equally over
dates held out in turn. All four differences clear 1e-10 m with support.

The main differences against speed and borrowing were 10.464 and
8.737 mm on March 19 (3 cases), 0.253 and 0.649 on March 31 (41)
and both zero on April 1 (24). The smallest date dominates. Permuting
all five seconds instead gave 1.943 and 1.613 mm, falling to 0.723
and **−0.018 mm** after omission. That sensitivity limits generalization. Permutations destroy predictable trends
within the dive too. They cannot isolate a listener response.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired it is +0.064 mm
after the omission (with the joined codas cut apart too the same), and
+0.242 mm without the 77 changed rows. The planned rule still passes.

All 68 windows reuse 2015 Dominica recordings. Wearer 5151 repeats.
DSWP via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2.
Of 5,000 rows, 4,500 inherit model support. An independent raw-data
calculation using cyclic shifts to cover each position equally matched
all 20,000 dependent contrasts within 1e-10 m. Exhaustive synthetic
tests checked both widths. Stop here pending new paired dives with
continuous synchronized depth, sound and verified source and arrival.

## What carries the difference?

Speed persistence predicts constant steps, so shuffling it changes
nothing. The speed contrast measures how much ordering helps model
137 itself. A positive difference can accompany a worse forecast.
At second one the speed contrast was +5.55 mm even though the original
forecast lost 3.28 mm to persistence. Cyclic shifts check the same
expectation arithmetically. They supply no separate biological control.

Following the review we checked influence **post hoc** without refitting.
After omitting March 19 windows two and three together the differences
are −0.719 and −0.756 mm. Excluding that entire date instead leaves
+0.127 and +0.324 mm. Only 10 and 14 of 41 March 31 cases contribute
nonzero differences against speed and borrowing respectively. These
deletions cannot replace the planned one. On fresh paired dives test
whether the difference survives matching on prior vertical trend and
dive phase, with the caller and received clicks identified independently.
