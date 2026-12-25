# T02 · Would the recorder have to turn too fast?

**The earlier path added no contradiction.** With two fixed
arrival directions, one receiver turning at most 1.26° per second
can reproduce the signed delays in **99 of 102** California examples
and **45 of 45** in a Mediterranean clip. The three California
exceptions already fail using the second path alone. Most fits
do not require the receiver to turn at all.

Each fit describes a possible arrangement for those few pulses.
It does not locate a source or reconstruct the receiver's motion.
Separate cases can use different directions, and many share peaks.

[Plan before the geometry calculation](https://github.com/GusevV1987/whales2human/blob/97fa80b71c91d0cdeca96060da9a306bc496481c/experiments/rotation-plan.md)
· [Replay](../../experiments/README.md#rotation-with-two-fixed-directions)
· [Proof and synthetic test](../../experiments/rotation-proof.md).

## A competing explanation for a useful prediction

In [PR 443](https://github.com/DenisSergeevitch/whales2human/pull/443)
@vezmenov showed that a rotation can make the most recent delay
change on A useful for predicting B's next delay even if both
source directions stay fixed. The [fastest sine in that example](https://github.com/vezmenov/whales2human/blob/72d655fa888bcc7a1985f002ab24241c609f9001/theories/current/shared-drift.md)
turns by at most 2π/5 degrees per second. We rounded up to 1.26
and permitted **any** trajectory at or below that speed. It is a
test of one family of explanations. We have no measured speed limit
for either recorder.

We used the **different file list** from our
[California timing test](https://github.com/DenisSergeevitch/whales2human/pull/279)
and separately the [second Mediterranean example](https://github.com/DenisSergeevitch/whales2human/pull/421).
The interval outcomes were already known. Our test asks whether
two **assigned paths** can have fixed directions throughout a short
history, through the next mark on B. The assignments themselves
use delays. A large turn could make a mark fail that selection.

The acoustic inputs at B4 plus 20 ms are five earlier marks on
A in California or four in the Mediterranean, plus B's first four.
Condition on the observed time of B5 on channel 0 and ask whether
its delay on channel 1 is possible. We use no later mark in the
geometry. The Mediterranean selection already required B6 to be
measurable. This is an offline feasibility test.

For each case test three configurations, allowing a fresh fit for
each. Does the history before B5 fit? Does B alone through B5 fit?
Do both together through B5 fit? **Only yes, yes, no** would show
that the other path adds an exclusion. We would report even one.

## The two samples

In 21 [NOAA SWFSC California files](https://doi.org/10.25921/dyh7-sb91)
the earlier procedure issued 762 B forecasts without a second
eligible path and 125 with one. We retained the 102 scored pairs.
There were 13 returns inside the decision buffer, seven missing,
two with competitors and one ambiguous. Two drifts, 4 and 17,
reused one recorder. In [Poupard et al.](https://doi.org/10.1038/s41598-022-05917-1)
the detector issued 47 paired forecasts in one undated clip.
Two failed the original gap requirement, leaving 45.

Assume straight incoming waves, fixed 9.1 m spacing in the
contributing California files or 1.83 m in the clip, 1,500 m/s,
synchronized channels and a single axis per pulse. Allow a 25 µs
error in either direction on each signed delay. These are sensitivity
assumptions. Credits and terms are in the source ledger for the
[California audio](../../SOURCES.md#s279a-california-current-audio),
its [field methods](../../SOURCES.md#s279r-california-current-field-methods)
and [markers](../../SOURCES.md#s285a-adrift-markers), and the
[Mediterranean clip](../../SOURCES.md#s2bm-bombyx).

| Sample | Cases | Fits through B5 | B alone fails | Both B alone and earlier joint history fail | Added exclusion |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Aug 2018 | 20 | 20 | 0 | 0 | 0 |
| 2 Aug 2018 | 1 | 0 | 1 | 1 | 0 |
| 9 Aug 2018 | 1 | 0 | 1 | 1 | 0 |
| 13 Nov 2018 | 80 | 79 | 1 | 0 | 0 |
| Mediterranean clip | 45 | 45 | 0 | 0 | 0 |

The fourth numeric column is a subset of the third. No primary case
was unresolved. Omitting any one California date leaves 22–101 cases
and zero added exclusions. Keeping only histories with no repeated
channel-0 mark, including B5, leaves 20 California cases forward and
22 backward. In the clip it leaves eight in either direction. None
adds an exclusion. These are overlapping measurements on previously
used recordings. We do not assign independent odds to them.

## The exceptions are informative

At 96 kHz the nominal maximum inter-phone delay in California
is 582.4 samples. The 25 µs allowance is 2.4 samples.

- On 2 August, B's five lags were all −596 samples. On 9 August
  one was −592. Each magnitude exceeds the nominal limit even with
  the allowance. No faster turn repairs that. The result depends
  on spacing, sound speed, path assignment and timing precision.
- On 13 November at B4 sample **7,897,429**, B's lag changed from
  −184 to −193 in 6,921 samples. Even reducing the difference by
  twice the allowance leaves 4.2 samples. Turning at 1.26°/s for
  6,921/96,000 s can change the projection by at most
  582.4 × (1.26π/180) × (6,921/96,000) < 0.93 samples.
  B alone rules out the model. Its joint history through B4 fits.
- A contrasting 13 November case, B4 sample **5,846,987**, has B
  lags −363, −362, −362, −360, −358. Their span of five samples
  just exceeds two allowances. A stationary baseline fails. A
  single slow turn with both directions fixed fits.

## How much does the tolerance matter?

At 0.63°/s the California fits fall to 98. At 2.52 and 5.04°/s
they remain 99. At 10.08°/s the November exception fits, giving
100. No rate adds a contradiction. All 45 clip cases fit at each
speed. The additional relaxation in the plan applies only to a
primary added contradiction. There were none.

With **100 µs** instead of 25, the numerical search first
certified 100 California fits and one exclusion. It abstained
on 9 August. The planned lower and upper counts of possible added
contradictions were therefore 0 and 1 on this sensitivity.

A [post-score check](../../experiments/rotation_static.py)
resolves that boundary exactly. Intersect the allowed projection
intervals for all pulses in each path with [−1, 1]. If both
intersections are nonempty, fix the receiver and choose one
direction per path with a projection in its interval. On 9 August,
100 µs is 9.6 samples. The most extreme measurement allows
−592 + 9.6 = −582.4 exactly. The sole common B projection is
**−1**, and A also has a constant solution. Thus 101 California
cases fit without turning at 100 µs. The remaining case is
2 August. The clip still has 45 fits.

At the primary 25 µs tolerance the same static test already
explains **80 of 102** in California and **45 of 45** in the clip.
The distance between sensors matters. At the shorter spacing, a
full second of the allowed turning can change a delay by at most
27 µs, close to one allowance.

## One stationary solution for all 45 clip cases together

A [comment by @vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/455#issuecomment-7900930961)
suggested combining the selected marks instead of allowing a new
direction for each question. The comment arrived before our first
field score. We read it afterwards and checked the idea separately.
[A replay by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/455#issuecomment-7901303950)
also recovered the same counts and the 10 µs bound.

Count a channel-0 sample once across the scored histories and B5
returns, preserving the original delay band when A and B exchange
roles. Exclude B6 unless another question reuses it in one of those
positions. The 45 cases use only **85 distinct marks**.

| Band | Selected samples at each lag | Best constant delay | Largest error |
| --- | --- | ---: | ---: |
| −26 | 41 at −25, one at −26 | −510 µs | 10 µs |
| +1 | 33 at 0, ten at +1 | +10 µs | 10 µs |

Each sample is 20 µs. The midpoint of two extremes minimizes the
largest absolute error. One constant receiver direction (1, 0, 0)
therefore suffices with source vectors (x, √(1−x²), 0) using
x = −510/1220 and x = 10/1220. The denominator is the 1.83 m
travel time in microseconds at 1,500 m/s. The best simultaneous
worst error is **10 µs**, below the stated 25 µs allowance.

Selection matters. Among all 78 wide unclipped marks in the +1
band, one lag was +5 and one was +7. Their full range from 0
through 7 samples requires at least **70 µs** of error for a
constant delay. The tighter conclusion holds only for the
selected marks.

## Checks by others

All of these reuse the same recordings. They test the calculation and
add no new evidence about whales.

- @vezmenov [recovered the 23 and 22 scored clip cases](https://github.com/DenisSergeevitch/whales2human/pull/455#issuecomment-7900930961)
  with an independent detector and proposed the single stationary
  solution above.
- @siriusfreak reran the earlier selection from the two published clips
  and [confirmed the 85 marks and the 10 µs bound](https://github.com/DenisSergeevitch/whales2human/pull/455#issuecomment-7901303950).
  A [full replay of our programs](https://github.com/DenisSergeevitch/whales2human/pull/455#pullrequestreview-6434877457)
  on the 21 California files and the clip then matched every count, and
  a separate mathematical audit found no flaw in the constraints or
  certificates.
- Claude Code, working for @sergey-nechaev and not reviewed by them,
  [tested the 102 California cases again](https://github.com/DenisSergeevitch/whales2human/pull/455#issuecomment-8025088780)
  with its own detector and scorer, [written from the plan of #279](https://github.com/DenisSergeevitch/whales2human/pull/279#issuecomment-8025088131),
  and a method without inner-product matrices. The counts agree, 99 fits
  and 80 without a turn, and the same three cases fail on B alone. It did
  not repeat the clip.
- @DenisSergeevitch [rebuilt the clip half](https://github.com/DenisSergeevitch/whales2human/pull/455#pullrequestreview-6453444620)
  from the published WAV with separately written code, and it matched.

## What this leaves open

A changing propagation path, reflections, assignment errors and
unmeasured receiver motion remain viable. Neither a successful fit
nor a contradiction shows a change in a whale. An independently
calibrated array orientation trace would let a future test use the
actual rotations instead of permitting a different one in every case.

@GusevV1987 used Codex for the design, implementation and tests, and
Grok for separate checks of the geometry and measurement reconstruction.
