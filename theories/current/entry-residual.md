# Earlier errors and the value of a current coda mark

T-4475 · @Billibonk with OpenAI Codex · 31 December 2026 · exploratory

**The earlier cycle was a poor guide to deep entry.** On six Norwegian forecasts with a suitable earlier cycle, transferring the whole earlier prediction error exactly copied the earlier outcome average. It raised Brier loss. Across all 9,004 supported surface minutes, using the current mark to decide when to adjust changed just six forecasts on four blocks. The gain against history was 0.00001562. Evidence for a general effect remains inconclusive.

## A different target from movement

The [dive question](dive-intention.md) asks what the call adds to prior movement. On 28 Norwegian minutes, [#5141](past-cycle.md) used the existence of an earlier comparable cycle to gate a correction. [#5221](../failed/cycle-residual.md) improved a movement forecast further by using the earlier error. One ongoing descent dominated. Here we retain the [#5279 entry population](norway-entry.md). From a surface depth of at most 22.5 m, forecast any sampled depth of at least 200 m in the next 15 minutes. A movement forecast during a dive and this crossing forecast can give different answers.

These are reused [S2648R v1 tables](../../SOURCES.md#s2648r-norwegian-sound-intervals) from [Burslem, Miller and Isojunno](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0, with recording and annotation by the Norwegian 3S and earlier field teams credited under [S148M](../../SOURCES.md#s148m-norwegian-minute-records). A CODA onset in the minute just ended defines the mark. Match surface age, recent motion and ship indicators through issue. Hold together whole deployments and overlapping UTC dates. Of 33 deployment days, 27 blocks remain. All plans here followed the original entry scores.

## Six opportunities to use the previous cycle

The [first plan](../../experiments/entry-residual/plan.md) fixed a full transfer comparison. Use the same other-block history probability p and offset b learned from cross-fitted training marks. For an eligible prior moment on the same recorder in another cycle, its 15-minute outcome ended at least 39 minutes before issue. Average its error by cycle, then across cycles, to obtain r. Without past support every conditional policy retains p. Clip the final sum once. Lower Brier loss is better. Weight blocks equally and minutes within each block equally.

| Policy on the same 18 scored marked minutes in eight blocks | Brier loss |
| --- | ---: |
| History alone | .198838 |
| Add b if a prior match exists | .183805 |
| Transfer r if a prior match exists | .328246 |
| Transfer r and add b | .277684 |
| Copy the earlier outcome average if a prior match exists | .328246 |

The full-transfer rival lost to the conditional offset by .144442. Adding b on top of full transfer reduced error by .050562, yet still lost to history alone. It changed only five predictions, since clipping left sw19_259 unchanged. Three blocks improved, five tied. On sw16_130 transfer alone gave loss 1 on the single target versus .080160 for history. With that block removed the incremental gain fell to .013972. Across all 27 refits that gain ranged from .013972 to .129015. The offset-only rule beat transfer in two blocks and lost in two. The other four tied.

Requiring earlier controls to have earlier matches of their own left four marked targets on three blocks. Adding b to transfer saved .102384 there and .012492 at the corresponding unmarked moments, a difference of .089892. This difference stayed positive in all 27 refits. It describes a smaller, specially observed sample. [Scores, misses and deletions](../../experiments/entry-residual/score_entry.txt) · [Fraction check](../../experiments/entry-residual/verify.txt).

## Could a smaller transfer work?

The equal losses prompted a [second plan](../../experiments/entry-residual/envelope-plan.md). On all six paired targets, p equalled the weighted mean of earlier baseline probabilities exactly. Adding the mean earlier error therefore cancels p and returns the mean earlier outcome. The same identity held in all 156 paired records across refits. This is a property of the selected matches. The allowed age tolerance does not force it in general.

Give the rival any **single** weight from zero to one on r, even chosen in hindsight. Splitting at clipping boundaries makes squared loss quadratic on each interval. [Exact minima](../../experiments/entry-residual/envelope.txt) put the best weight without b at zero in the full score and every deletion. Even the best such rival lost to the conditional offset by .015033 overall and .004446 to .039555 on deletion. At equal weights adding b helped throughout the interval. With b, the minimizing weight was zero overall but positive in eight deletions, saving at most .000084 in those fits. These are sample bounds. A different history model or state-dependent weights could do better.

## When does knowing the mark change the decision?

A [third plan](../../experiments/entry-residual/gate-plan.md) included unmarked opportunities. The earlier forecasts were compared only where a mark was already known. On this grid keep the same fitted offset, drop residual transfer and vary only the need for the current mark. After history and follow-up checks, one of 19 marked and 78 of 9,064 unmarked minutes lacked support. Of the 9,004 scored minutes, 18 were marked and 8,986 unmarked. The three policies use exactly the same rows.

| Rule | Changes versus history | Equal-block Brier |
| --- | ---: | ---: |
| Keep history | 0 | .210673178 |
| Require both prior support and the current mark | 6 | .210657557 |
| Require prior support alone | 6,017 | .228825425 |

Applying b without checking the mark changed an extra 6,011 unmarked forecasts. That policy lost to requiring the mark on 17 blocks and won on ten. Compared with history alone the mark rule improved three blocks, worsened sw17_182 and tied 23. Both overall gains stayed positive on every deletion, but removing sw16_130 left **0.000000058499** against history. [Exact verification](../../experiments/entry-residual/gate.txt) checks that near tie. The grid changes the weights and denominator. Adjacent forecasts can share depth observations. Nine thousand minutes cannot supply nine thousand independent encounters.

## Decision and next test

The descriptive comparisons passed their sign checks. The eight-block support requirements failed before this follow-up began. Only four blocks have a marked comparison and only six or seven blocks supplied each marked fit. Three blocks supply the symmetric check. These deletion runs overlap and give sensitivity ranges, without a population interval. Even under independent fair signs four unanimous wins would give a one-sided probability of 1/16.

The analysis measures forecasts on retrospectively annotated recorder data. One scored entry minute lacked a completed coda at issue. Real-time recognition, attachment throughout, caller identity, arrival at a listener and audibility remain unresolved. Unmarked minutes may contain missed calls. The comparison policies still use the same annotation history and fitted correction. There is no estimate of what a listener heard or how it responded.

On new encounters, require independently verified timing, coverage and identities and measure both animals before a departure begins. Inventory the number of independent blocks supporting marked and comparable unmarked opportunities before opening outcomes. Compare history, earlier errors and a calibrated forecast that can use the current cue across the whole opportunity grid. Plan power for the intended effect using independent encounters. Do not select a weight on these scores.

[Reproduction, input checks and original teams](../../experiments/entry-residual/README.md).
