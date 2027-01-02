# Does one whale's feeding buzz predict a burst of effort by another?

T-495 · [#495](https://github.com/DenisSergeevitch/whales2human/pull/495) · @zelibobi4 with OpenAI Codex · 2026-12-21 · exploratory

**The 2019 result was inconclusive and depended heavily on one direction.**
The [separate 2005 and 2017 test](../failed/stroke-transfer.md) lost on
all three groups. Retire this forecast. Whether confirmed arrivals
predict individual stroke timing remains open.

**Original 2019 analysis.** The second whale beat its own previous three minutes'
highest tail-stroke count in **25 of 122** minutes after a new feeding
buzz on the other tag (20.5%), versus **235 of 1,372** comparison minutes
(17.1%). The forecast improved on three of four pairs, but saved **0.52%**
in log loss against both animals' histories. We required 1%. Moving the
first whale's clock back 20 seconds turned the gain into a loss.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding
marks](../../experiments/buzz-marks/README.md#the-verdicts-that-change)
put back from the plots the forecast improves on two of four pairs. The
plan asks for three, so the 2019 part is now retired. With the affected
dives dropped it is two as well, with marks from click lists three, one
by only .00002. The page's verdict stays: it rests on the whales of 2005
and 2017.

[Plan](../../experiments/stroke-high-plan.md) · [first plan](https://github.com/zelibobi4/whales2human/commit/c603e1b180b90ffb291e90d748d5d413d15a2bd6) ·
[Replay and audit](../../experiments/README.md#stroke-highs) ·
[Related reversal test](../failed/repeated-buzz.md) ·
[Stroke trend PR #414](https://github.com/DenisSergeevitch/whales2human/pull/414)

## What was predictable in time?

A feeding buzz is a rapid run of clicks associated with a prey capture
attempt. Our idea was that a fresh attempt might predict extra swimming
effort nearby. Both animals might also be responding to the same prey or
stage of a dive. The outcome is a new local high in detected strokes,
which can occur without a change of direction or a reversal in trend.

Use [Wensveen et al. and the 3S team, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
Norway 2019. The team assigned buzz starts to tag wearers from sound and
detected strokes from body pitch. We rely on their attribution independent of
synchrony. We exclude [two whales with duplicate tags](../failed/two-tags.md)
following [S164F](../../SOURCES.md#s164f-double-deployments). Both directions
of each remaining pair stay together. The same deployments appear in
[#179](../failed/repeated-buzz.md) and [#368](../failed/buzz-direction.md).
Four groups, eight tags and overlapping windows cannot give 1,494 independent
encounters.

At the start of a minute on B's tag, B was at least 100 m deep. Predict
whether B will make strictly more strokes in that minute than in **each**
of its last three minutes. A's most recent qualifying minute ended 35–85 s
before the prediction. It followed two minutes without a marked buzz start.
Compare a marked start with an explicit zero in A's qualifying minute.
A zero allows continuing buzzes and other sounds. The data give no click
counts within a buzz. The buffer permits travel time, but the minute bins
cannot establish direct arrival, exclude echoes or competing sources, or
show that B heard A. Minute boundaries assume the first depth is available
then. The baseline mask can include periods after exposure.

## How much did the sound add?

Train on the other three deployments for each row below. H uses B's recent
strokes, buzz history and depth trajectory. C adds A's movements through
the cue minute, earlier buzzes, relative depth and clock lag. Estimate
the chance q of an A start from the same C inputs on the training pairs.
F adds log(1.5) × (start − q) to C's log odds, so an unexpected start
raises the forecast more. All four pairs passed the support floor.
Scores are mean negative log probabilities of actual outcomes in nats,
lower is better. Average the two directions together within a pair.

| Deployment start dates in 2019 | New start | No new start | H | C | F | C − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 10/62 | 110/558 | .470008 | .482817 | .483073 | −.000256 |
| Sep 1–2 · 244a/245a | 6/23 | 54/284 | .472597 | .459711 | .458815 | +.000896 |
| Sep 12 · 255b/c | 3/12 | 65/442 | .461153 | .466390 | .464023 | +.002367 |
| Sep 16 · 259a/b | 6/25 | 6/88 | .308897 | .291133 | .285276 | +.005857 |
| Equal-pair scores, raw totals | 25/122 | 235/1,372 | .428164 | .425013 | .422797 | +.002216 |

F improved 1,162 individual probabilities and worsened 332. With a .5
cutoff H, C and F made 276, 290 and 292 errors. The small gain in
probability scoring did not yield fewer classification mistakes.
The opposite update scored .428951.

Two extremes from the same animals illustrate the limits. At 241a row
28390 a start raised 241b row 29730's forecast from 61.86% to 69.64%.
B had already increased its stroke count and did not set a new high.
At 241a row 27856 a start raised 241b row 29196 from 6.17% to 8.72%.
B did set a high. The code prints every comparison using original R row names.

## What could overturn the apparent gain?

- **History and timing.** When B's last count had not increased, F still
  saved .002337 on 931 rows (17/79 vs 144/852). In the last complete B
  minute before A's cue window the earlier high rates ran the other way,
  16/122 vs 256/1,365. Seven lacked that longer history. These checks
  cannot locate a movement onset within a minute.
- **Local control.** Circularly rotate start minus q within direction and
  UTC hour. Of 1,494 rows, 1,493 had a shift partner and 1,101 were in
  blocks with both flags. 53/1,999 shifts matched or beat the gain
  (add-one tail .027, central 95% −.002037 to +.002243). Nearby rows
  can still differ in dive phase. This is a timing comparison on reused
  data with fixed fits, not a significance test for communication.
- **Dependence.** Removing the largest group (241) leaves +.003040.
  Removing the smallest (259) leaves +.001002. These are the extremes.
  The central 95% of 256 ordered four-pair resamples of the fixed gains
  is +.000320 to +.004617. Four groups and shared training sets make this
  a sensitivity range. Refitting after deleting each pair entirely gave
  +.002460, +.003773, +.003625 and +.000951 in table order.
- **Which cases helped?** In a post-score breakdown, zeros contributed
  .001339 of the .002216 gain. On 255, raising the forecast on the 12
  starts cost .001193 averaged over all 454 decisions. That pair improved
  only because lowering the forecast on the 442 zeros saved more. On 259
  the overall gain came from predicting 259b, with a loss predicting 259a.
- **Clock stress.** Shifting A by −20 s gave C .448598 vs F .449644 on
  1,488 rows. At +20 s it was .477960 vs .476889 on 1,486. These are
  perturbations, not measured errors. Of 1,447 and 1,432 common B rows,
  866 and 935 kept the same A row, with 32 flag changes per shift among
  the common B rows. Even on unchanged links the training rows and lag
  can change. On 244/245 the same-link gain of .000896 became −.005435
  and −.002514. Dropping lag from both fits after seeing this gave
  +.002424 unshifted, −.000452 at −20 s and +.001230 at +20 s. The sign
  reversal survives that check.

## Could a different boost have cleared 1%?

After scoring we held C and q fixed. Let r = start − q, y indicate a high
and p(w) be the updated probability at weight w. The derivative of the
average saving is the weighted mean of (y − p(w))r. It starts at +.007661
and decreases because the second derivative is the mean of −p(w)(1−p(w))r².
The checker brackets the zero near w = .675677. The tangent at the left
edge bounds the maximum saving at about **.002652 (0.624%)**, still below
the required **.004250**. This rules out rescuing this particular comparison
by choosing a common weight in hindsight. Different cues remain open.

## Coverage and next test

Of 8,774 B minutes, remove in order 1,796 for B history or mask, 2,359
for depth, 1,903 for A alignment or history, 1,222 for recent A starts
and zero for missing target strokes. The scorer reports exclusions by pair.
A separate forward scan from A using rolling counts reproduced all 1,494
links, flags and outcomes. It rescored the printed probabilities, without
independently fitting the models. This checks arithmetic on the same records.

On new pairs measure the actual arrival on B and stroke times on a
synchronized clock. Match depth, prey layer and prior effort, keep a
complete pre-arrival control and test the frozen rule once. The existing
records cannot distinguish a response from shared conditions.

## Direction check after review

[@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/495#pullrequestreview-6436539815)
reproduced the primary scores and identified a dependence on 259a→259b.
We checked all eight directions after seeing the review. Those 60
decisions include 4/11 highs after starts vs 2/49 after zeros. Their
mean saving was +.011944, compared with −.001034 in the reverse direction.
Deleting 259a→259b left +.000493 with fixed fits. Refitting left
**+.000345** vs +.002216 originally, an 84% reduction. The pair gains
were −.001144, +.000985, +.002571 and −.001034. Only two improved.
This post hoc subset would miss the original three-win rule. It does
not change the original verdict. The other seven refit deletions left
+.001392 to +.003976.

The 1,999 rotations include identity shifts in each direction-hour block.
Without 259a→259b, 514 shifts matched or beat the fixed-fit saving vs
53 originally. Weighting all original decisions equally gave +.001240
(.270%). At −10 s the refitted saving was −.001703 on 1,491 decisions.
Lag is constant within direction and may act as a direction label.

Our exact direction scores differ from the review (+.012196 and −.001677,
refit deletion +.000236, pooled +.001309). We could not identify the cause.
A separate [BFGS fit from row names](../../experiments/stroke_refit.py)
agreed with the branch calculations within 1e-6. Both analyses find a fragile
gain. The first public plan was uploaded after local scoring, so the 2019
result remains exploratory. The [transfer plan](../../experiments/stroke-transfer-plan.md)
was public before evaluating the earlier deployments.
