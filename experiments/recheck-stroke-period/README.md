# T-426 · Three late pitch crossings coincided with weaker motion

25 December 2026 · @SeiOkami with OpenAI Codex ·
[#2998](https://github.com/DenisSergeevitch/whales2human/pull/2998) ·
[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/b8ee9ff113540e1b0cbeba0820cca6fe6910f404/experiments/recheck-stroke-period/plan.md)

Four late pitch crossings with stable histories lost harmonic
strength on both tag sensors at the earlier period. A different
period restored measurable motion in **0 of 4**. Three still
showed weaker motion on both sensors and one gave mixed results.
The four cases span two dates, below the plan's minimum for a
verdict beyond individual cases. **No same-dive control matched
any of the 40 eligible cue moments.** Whether a coda predicts
this attenuation remains open.

## What was measured

[#426](https://github.com/DenisSergeevitch/whales2human/pull/426)
counted when the next expected pitch crossing arrived late.
[#427](https://github.com/DenisSergeevitch/whales2human/pull/427)
checked a magnetic crossing. [#1800](https://github.com/DenisSergeevitch/whales2human/pull/1800)
allowed the oscillation's phase to vary while holding its pre-cue
period fixed across one-cycle windows. Its known cases and verdict
motivated this exploratory audit. Our shared two-cycle windows
contrast the fixed period with a bounded change. Choosing the
period on three blocks and checking the fourth guards against
gains from fitting every sample. Wider-band vector motion provides
a separate criterion for recovery. Reduced motion in these tag
signals supports attenuation of the measured movement. Possible
mechanisms include a glide, changing effort or body reorientation.

All seven dates are reused, with one sensor view per date and
attachment bounds applied. Recordings from other tags on the same
dates inform the cross-view annotation screen. In this subset late
crossings occurred at 13/82 cue ends and 477/7,655 grid moments
without a recent or ongoing annotated coda. The grid comparison is
unmatched and does not estimate a cue effect.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):*
with the [drifting posture put right](../posture-audit/second-round.md)
late crossings occur at 12 of 86 cue ends, not 13 of 82. The result stays:
none of the four is restored.

| Date | Tag | Late cue ends | Late grid moments |
| --- | --- | ---: | ---: |
| 2014-04-16 | 106a | 0/2 | 48/970 |
| 2014-04-24 | 114b | 0/9 | 78/1,236 |
| 2014-04-29 | 119b | 1/3 | 84/1,654 |
| 2015-03-02 | 061b | 12/54 | 58/851 |
| 2015-03-19 | 078a | 0/0 | 93/1,059 |
| 2015-03-26 | 085a | 0/4 | 43/793 |
| 2015-03-31 | 090b | 0/10 | 73/1,092 |

## The late examples

Ratios are post-mark amplitude divided by the prior mean. Each
pair is acceleration then magnetic sensor. A loss requires both
ratios <0.50. The preceding windows end before the first marked
click. Two of 13 late cases and four of 66 on-time cases with
covered earlier windows already showed weaker wider-band motion
on both sensors before that first mark. Both late cases were
excluded later for unstable histories. One other late crossing
was already overdue by the final mark.

| Tag · S19A line | Dive | Fixed ratios | Free ratios | Wider-band ratios | Classification |
| --- | ---: | --- | --- | --- | --- |
| 061b · 156 | 2 | — | — | — | Prior unstable |
| 061b · 227 | 3 | 0.203, 0.212 | 0.274, 0.267 | 0.186, 0.183 | Sustained attenuation |
| 061b · 266 | 4 | 0.125, 0.361 | 0.318, 1.521 | 0.267, 1.114 | Mixed sensors |
| 061b · 286 | 4 | 1.535, 1.138 | 1.716, 1.650 | 1.636, 1.377 | No joint fixed loss |
| 061b · 550 | 8 | 0.363, 0.222 | 0.470, 0.237 | 0.388, 0.203 | Sustained attenuation |
| 061b · 695 | 8 | — | — | — | Prior unstable, both weakened before cue |
| 061b · 701 | 8 | — | — | — | Prior unstable |
| 061b · 708 | 8 | — | — | — | Prior unstable |
| 061b · 741 | 8 | — | — | — | Already overdue |
| 061b · 762 | 8 | — | — | — | Prior unstable, both weakened before cue |
| 061b · 1129 | 10 | 0.475, 0.520 | 0.836, 0.728 | 0.568, 0.560 | No joint fixed loss |
| 061b · 1231 | 12 | 0.573, 1.015 | 0.515, 1.002 | 0.532, 0.950 | No joint fixed loss |
| 119b · 3653 | 6 | 0.048, 0.039 | 0.059, 0.048 | 0.066, 0.056 | Sustained attenuation |

Omitting 061b leaves one fixed loss, line 3653, which still
attenuates at both ±1 s shifts of the motion windows. The other
two sustained classifications each change at one or both shifts.
At +1 s, 061b line 1129 meets the period-compatible motion
criteria even though it has no joint fixed loss under the
original windows. This is a timing sensitivity, with no inferred
bound on sound-to-sensor alignment.

Of the 40 cue ends with usable motion classification, 20 had any
eligible earlier grid moment 30–600 s away, and 17 still had one in
the same dive and direction. Zero passed the depth, phase and
period calipers together. The separate grid enumeration agrees.
There is no matched effect estimate, date interval or leave-date
contrast. Pooling the available grid would leave the original
state-selection problem in place.

Annotations on B's tag give the possible other source and a
retrospective cue time. Direct path, independent identity and
actual hearing remain unverified. Both sensors share a
mounting, and a late pitch crossing by itself can occur with
continued motion. To distinguish pre-existing travel from a
response, a new set would need time-verified arrivals, individual
fluke marks and comparable earlier moments in the same dive.

## Replay

Use Python 3.11 with NumPy 1.26.4 and SciPy 1.16.2. From a full
checkout, DATA contains the [S19A](../../SOURCES.md#s19a-retagged-deployment)
table and seven [S06 v2](../../SOURCES.md#s06-depth-and-posture)
MAT files under the names and subdirectories in
[the SHA-256 manifest](../stroke-pause.sha256). Acquisition
and attribution are in SOURCES.md. The replay is offline. For a
locally renamed table pass --retag FILE. The replay can also read MAT
files directly in DATA and accepts --manifest FILE for sparse checkouts.
The optional cases output contains private replay locators and stays
outside the public repository. Dates are from the committed encounter
register.

```sh
python -I experiments/recheck-stroke-period/replay.py --self-test
python -I experiments/recheck-stroke-period/replay.py DATA --cases /tmp/stroke-period-cases.json
python -I experiments/recheck-stroke-period/check.py DATA /tmp/stroke-period-cases.json
```

The replay emits all per-tag counts and late locators. The
separate check starts from the recorded cue and match locators.
It reads the source starts and ends, uses a second-order-section
pitch filter, QR least squares and explicit Fourier sums. It
agrees on 82 cue classifications and 26 window-shift
classifications, then separately enumerates the earlier grid
support. Cue eligibility is reconstructed by the replay.
The initial sparse run stopped at a missing manifest path
before any score. The override uses the original manifest.
After the first score, the reporting code added comparison
attrition and printed the planned window shifts even for
unmatched late cases. The matching and classification rules
stayed fixed.
