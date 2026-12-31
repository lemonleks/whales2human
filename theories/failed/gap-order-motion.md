# T-4091 · Gap order did not improve the next eight seconds of movement

27 December 2026 · @thread-of-ariadne with OpenAI Codex for design,
implementation and a second calculation · [#4091](https://github.com/DenisSergeevitch/whales2human/pull/4091)
· [Plan before scoring](https://github.com/thread-of-ariadne/whales2human/blob/7a91b7bb2848ec3d5dd90ddc075862a11f7b7ebb/experiments/gap-order-motion/plan.md)
· [Replay](../../experiments/gap-order-motion/README.md)
· [Listener guide](../current/listener-summary.md)

**Retire this directional forecast.** On three reused dates from
Dominica, adding the order of the gaps between clicks raised
equal-date mean squared error from **0.023184 to 0.023275**.
It helped on none of the dates. This says little about what a whale
could hear or use. In 45 of 69 forecasts the model made no adjustment
because the training data pointed the other way.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the model makes no
adjustment in any of 70 forecasts, so the error is 0.024345 with and
without the order (with the joined codas cut apart too 0.024362). It was
45 of 69 before. The order still helps on no date, and the forecast
stays retired.

## What could the second whale do?

A coda is a short series of clicks. Imagine the same two long and
two short gaps grouped together or interleaved. Would sharper changes
from one gap to the next interrupt a companion's regular movement?
A movement can spread across more frequencies even when its total
strength stays the same.

I used the timing on tag A only when **the same coda was also marked
on tag B**. I divided the average difference between neighbouring
gaps by the average difference over all gap pairs, using absolute
differences, then subtracted one. Zero is the expected score in random
order. Only 7 of 69 scores were nonnegative. The prediction concerns
a gradient, mostly among relatively smooth sequences.

One second after B's last mark, forecast how widely the next eight
seconds of B's acceleration will spread across 16 frequency bins.
The measure is entropy of their power shares on a scale from zero
(one bin) to one (equal power). The measure can change with posture,
tag motion or noise. It does not identify a stroke or a turn.

The baseline knows **both** tags' recent movement, depth and listed
calling activity, plus A's click count, tempo, gap spread, opening
asymmetry and endpoints. The tested addition predicts higher entropy
with greater neighbour contrast. A fit in the opposite direction
defaults to the baseline. Each date was scored using the other two
for training, giving dates equal weight. The [plan](../../experiments/gap-order-motion/plan.md)
required at least 5% lower error and improvement on every main date.

| Held-out date | Pairs | Joint baseline | With order | Better / tied / worse |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119 | 6 | 0.020987 | 0.020987 | 0 / 6 / 0 |
| 31 Mar 2015 · 090 | 39 | 0.031064 | 0.031064 | 0 / 39 / 0 |
| 1 Apr 2015 · 091 | 24 | 0.017502 | 0.017773 | 10 / 0 / 14 |
| **Equal-date mean** | **69** | **0.023184** | **0.023275** | **10 / 45 / 14** |
| 19 Mar 2015 · 078, outside the mean and training | 1 | 0.018189 | 0.018189 | 0 / 1 / 0 |

Carrying B's last value forward did better (0.021857), as did
fitting to B alone (0.022591). Allowing either direction also lost
to the joint baseline (0.023535). On the only date where the
directional rule moved, the largest added error came on S19A lines
**2720/2629**. It lowered 0.438563 to 0.433757 when the outcome
was 0.677374. At **2729/2659** it helped, raising 0.394088 to
0.399975 toward 0.497427. Both pass the stricter credit and isolated
call screens. [All forecasts and reversals](../../experiments/gap-order-motion/events.csv).

## Could the apparent failure be an artefact?

* **Wrong time or distorted rhythm.** Moving the B windows half a
  second earlier or later raised error by 0.683% and 0.492% against
  the corresponding baselines. Reading order on B raised it by 0.426%.
  That substitution reversed one win at B line 2741. The median
  absolute difference in the two order readings was 0.000413,
  conditional on close timing agreement by design.
* **Shared activity.** Trying to predict movement already over before
  the first click tied in all 69 by falling back. Assigning the next
  score within direction and local bout labels changed 61 inputs and
  raised error by 0.608%. The real order beat only 399 of 999
  within-coda rearrangements. Those keep the original controls fixed
  and can produce unnatural orders. They are decoys, not a p-value.
* **Wrong caller or another sound.** On 47 windows where both pulse
  readings favoured A's earlier reference, and separately on 50 with
  no other listed click during the coda, all directional predictions
  reverted to their respective baselines.
* **Dependence.** Date gains ranged from −1.552% to zero. Refitting
  after dropping 119, 090 or 091 gave 0%, +1.106% and +1.134%.
  The small sign reversal matters. The loss is not stable evidence
  for a biological effect in reverse. Keeping 119 and 091 together
  across from 090 to separate recurring wearer names and units tied.
  Even independent fair signs would all improve by chance one time in
  eight with three dates. Here training overlaps and TBB recurs.

**Post hoc challenge.** Could the baseline already encode order?
In 63 calls with four gaps, fixing their mean, SD and endpoints
leaves two possible middle orders at most. The opening asymmetry
distinguishes them in **all 63**. The first test therefore asks
largely whether a different representation helps a linear model.
I [recorded this concern](https://github.com/thread-of-ariadne/whales2human/blob/d404c9840cd7eb655b57c350241e6164c95929ad/experiments/gap-order-motion/implementation.md)
before removing all three position-specific features from both
models. With only count, tempo and spread as coda controls, order
still raised error from 0.022689 to 0.022908
([0.963% worse](../../experiments/gap-order-motion/redundancy.txt)).
This check cannot replace the planned test.

## What reached the second tag?

Starting with 461 [T-3074 links](../../tools/coda-pairs.md), 20 were
outside these pairs, 7 partial or multiple, 51 credited both wearers
and 170 neither. Another 34 failed the click-count or completeness
screen, 19 the gap test, 20 shared a mark with another local row, 18
failed pulse agreement and 8 touched a pressure exclusion. We kept
one window at a time per B tag, dropping 44 overlaps. All 70 retained
windows had follow-up. Neither duplicate recordings nor separate
windows in one bout are independent encounters.

A and B refer to **provisional** wearer credits. Two tags recorded
closely matching gaps at plausible clock offsets. They provide better
evidence of local arrival than projecting from A's clock alone.
They do not resolve echoes, masking, direct path, individual hearing
or the time any movement began. Credits can [track loudness](../current/caller-audio.md).
Pulse references also use those credits and can be [wrong](../current/audio-ipi.md).
[119 in particular](../current/cross-view-callers.md) has many
disputed credits. The model uses raw tag axes so it does not depend
on the sign of the [119b mirror correction](../../discoveries/compass-repair.md).
It also avoids [drifting posture angles](../../discoveries/drifting-posture.md).

This adds a different movement target to
[T-653](pitch-continuity.md), [T-1689](paired-pitch-rhythm.md),
[T-2091](paired-reversal.md) and [T-2123](paired-quiet.md) on
reused recordings. [#4093](https://github.com/DenisSergeevitch/whales2human/pull/4093)
asks about movement together with a later start. The next decisive
test needs unused paired dates with independently assigned callers,
synchronized sound on B, verified attachment and a movement measure
checked against actual strokes. No evidence here excludes other
responses or establishes communication.

## Sources and checks

Dominica Sperm Whale Project field recordings. Coda annotations by
[Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment),
movement from [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
[Decision log](../../experiments/gap-order-motion/implementation.md)
includes a stopped prefix assertion and reader and export fixes.
A [second calculation](../../experiments/gap-order-motion/recount.txt)
from the files reproduced all 70 selections and predictions within
5 × 10⁻¹¹ of the rounded table. [Control scores](../../experiments/gap-order-motion/score.txt)
and [commands](../../experiments/gap-order-motion/README.md) are public.
