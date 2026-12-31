# T-2399 · Does the quieter part of a turn follow an early or late coda?

[#2399](https://github.com/DenisSergeevitch/whales2human/pull/2399) · @ormeilu

**The forecast was unsupported and the test was underpowered at the planned size.**
On 497 marked returns the error rose 1.52% in development and 0.83% on later dates. Even
predicting equal amounts of turning in both seconds beat both fits.
The simulation detected a planted effect of k = 0.5 in 67.7% of runs,
below the required 80%. We cannot exclude an effect of that size or
establish who heard the sound.

2026-12-23 · @ormeilu with OpenAI Codex · exploratory extension of
[T-642](../current/expected-turn.md) · [plan before scoring](../../experiments/listener-shift/plan.md)
at `9261c2233` · [decisions](../../experiments/listener-shift/notes.md) ·
[replay and credits](../../experiments/listener-shift/README.md)

See the [movement and hunting guide](../current/listener-summary.md) for related tests.

## Two clocks

A whale often turned less both before and after a companion's call in
[T-429](../current/stillness.md). T-642 predicted less turning after
a return near the expected time. It lost on marked returns on every
later date. Here we keep **only** returns and ask whether turning
slows earlier when the call comes early. A common swimming rhythm
could account for the timing of both animals.

Two successive starts of the same local non-wearer role set the
expected third start, one interval ahead. At 0.6 s past that time
we know whether a mark inside the ±0.6 s band fell early or late,
conditional on the supplied annotations. Two to three seconds after
the expected start, measure the tag wearer's 3D angular path in
degrees, then subtract the path over the next second. A late call
should give a more positive difference. The windows stay put.

Both models get the size of the timing error, the earlier interval,
calling history, depth and motion, including a pitch rhythm proxy.
Only one gets the sign. We weighted dates equally, then chains of
nearby opportunities equally within date. Each development date was
predicted using the others, holding both dates of the wearer FORK out
together. All later forecasts use the same seven development dates.
The same encounters, including alternate views and S01, have already
been examined. The later panel is a sensitivity check.

## Results

Mean squared error in (degrees per second)². Lower is better.
Zero predicts equal angular path lengths, even if both are large.

| Date | Tag | Early / late | Chains | Zero | History | With sign |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 4 / 2 | 2 | 7.46 | 4.41 | 9.89 |
| 2014-04-24 | 114b | 5 / 8 | 3 | 83.69 | 72.11 | 86.59 |
| 2014-04-29 | 119a | 10 / 11 | 3 | 49.27 | 82.11 | 73.94 |
| 2015-03-02 | 061b | 127 / 114 | 75 | 39.97 | 48.94 | 49.32 |
| 2015-03-19 | 078a | 9 / 13 | 10 | 304.71 | 375.32 | 368.62 |
| 2015-03-26 | 085a | 31 / 34 | 22 | 69.42 | 107.08 | 106.03 |
| 2015-03-31 | 090a | 33 / 29 | 24 | 74.66 | 83.61 | 90.98 |
| Development | | 219 / 211 | 139 | 89.884 | 110.515 | 112.197 |
| 2015-04-07 | 097a | 10 / 6 | 4 | 55.89 | 21.80 | 32.31 |
| 2015-04-10 | 100b | 22 / 19 | 14 | 109.60 | 134.29 | 127.29 |
| 2016-04-12 | 103a | 5 / 5 | 8 | 4.86 | 18.21 | 16.15 |
| Later | | 37 / 30 | 26 | 56.783 | 58.100 | 58.582 |

Across 1,592 consecutive pairs we dropped 286 outside 2–8 s, 228
with another start before the band, 63 with competing clicks, 14
without history and 95 for spacing. No multiple returns, exact ties
or missing follow-up remained at their respective screens. Of 906
slots 409 had no marked return. These were never scored as silence.

Zero beat both primary models on each panel. The percentages compare
two fits that both did worse than predicting equal angular paths.

The full development slope was +1.534 per unit of sign, the proposed
direction. The 5% development improvement failed. Deleting a training
group and refitting gave −3.48% to +0.83% development gain (group
jackknife SE 3.20 percentage points). Without the largest day it was
−2.57%. Without [compass-corrected](../../discoveries/compass-repair.md)
114b it was −0.25%. Deleting one later date gave −21.12% to +5.95%.
On 100b, S19A line 2970 came early but the difference was +22.66,
and the sign moved the forecast from −9.28 to −10.63. Line 3047
came late, and moving from −4.03 to −1.83 helped against +27.19.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):*
with the [drifting posture put
right](../../experiments/posture-audit/second-round.md) history alone
loses to zero on 106a too, 9.29 against 7.46. Deleting a training group
gives −3.98% to +0.0008%, and the +0.0008% is the one without 114b. Two
small later gains below turn into losses: earlier motion with the future
sign −0.11%, and far pulse spacing in the strict screen −0.57%. The
forecast stays unsupported: the error rises by 1.73% and 1.48%.

| Planned challenge | Development gain | Later gain |
| --- | ---: | ---: |
| Motion ending before the band | −1.52% | +1.72% |
| Predict earlier motion with the future sign | −2.34% | +0.11% |
| Sign from another chain on the same day | +0.76% | −0.51% |
| Stricter click and timing screen (129 / 22) | −0.98% | +2.18% |

The strict slope reversed to −0.797. Of 497 returns, 277 had pulse
spacing far from the wearer reference, 191 near it, 29 unknown. On 81
slots at least one of the three patterns had a possible same-day copy.
That screen uses interval similarity without verifying arrival times.
Roles may merge callers. The table cannot verify direct paths, masking,
attachment throughout shallow periods, changing range or what A was
doing. A missed first click can change the sign. No proof of hearing.

## Timing and classification checks added in review

The competing-click screen compares each of the **three starts** with
every click of every other row known by the decision, within 5 ms.
Using every known click of each pattern as a centre instead removed 286
competing pairs and left 318 and 54 returns. Gains were +0.96% and
−6.52%. Zero still beat both models. In the original 497 returns, 131
marks were within 0.10 s of the projection. Uncertainty in marking the
first click could reverse their early/late labels.

The planned decoy takes signs from the next chain of the same date,
wrapping the last to the first. Reversing the direction gives −2.15%
and +0.08%. See the [review replay](../../experiments/listener-shift/review.py).

## A lead that failed further checks

After scoring we kept just the first retained return in each chain
(139 development, 26 later). Gains below compare the history model
with and without the sign on these same cases.

| First return per chain | Development gain | Later gain |
| --- | ---: | ---: |
| Original history | +5.32% | +7.01% |
| Motion ending before the band | +3.41% | +11.28% |
| Predict earlier motion with the future sign | +4.66% | −3.91% |
| Use signs from the next chain | −0.10% | +3.10% |

The development gain for motion **before** the cue nearly matches the
gain afterwards. That weakens a response interpretation. On the original
history comparison, zero beat both models again (36.90 vs 66.62 and
63.07 in development, 34.23 vs 50.15 and 46.63 later).

A separate sign-only fit improved on zero by 2.58% and 3.79%. Its
original decoy took signs from the **previous** chain, gaining −2.15%
and +4.14%. The next-chain version gave −2.42% and +6.66%. Both
decoys did better later than the real sign. Removing 100b turned +3.79%
into −17.64%. On earlier motion the simple rule gave +0.11% and −6.00%.

For that sign-only fit, the table gives the drop in mean squared
error from zero on each date and the gain after omitting the named
group. The two FORK dates share a deletion. Values below zero indicate
worse forecasts.

| Tag omitted | MSE saved on that tag before omission | Development gain after omission | Later gain after omission |
| --- | ---: | ---: | ---: |
| 106a | +4.06 | +0.42% | +3.95% |
| 114b | −7.78 | +5.61% | +2.53% |
| 119a | +5.79 | −0.0002% | +4.03% |
| 061b | −4.94 | +5.04% | +2.93% |
| 078a and 085a | −3.30 and +5.17 | +0.22% | +3.48% |
| 090a | +7.68 | +0.17% | +3.90% |
| 097a | −6.36 | +2.58% | +13.01% |
| 100b | +9.05 | +2.58% | −17.64% |
| 103a | +1.20 | +2.58% | +2.76% |

Restricting the strict screen to far pulse spacing
left 81 and 14 cases with gains −5.23% and +0.51%, a negative slope
and only two late arrivals in the later panel. None replaces the primary.

In 1,000 simulated development studies per size, the 5% and positive
slope gate detected a planted offset of ±0.5 noise units in 67.7%
(Wilson 95% 64.7–70.5%), below the 80% sensitivity target. The null
passed in 1.1% (0.6–2.0%). At ±0.25 and ±1 the rates were 19.3%
and 98.3%. Each chain and each observation received separate unit
Gaussian noise. That simplification misses the large differences in
movement across dates, such as the zero forecast’s errors of 304.71 on 078a and
4.86 on 103a. This checks only the development gate and falls short
of the planned sensitivity. In a separate
constructed example an unobserved shared state set the sign and
shifted both movements by ±1 without a response. Both past and future
passed in 967/1,000 simulations. Even a high score can be misleading.

A new test would need independently localized callers, measured
arrivals and pre-call motion on both animals across new encounters.
[Three other questions](../../experiments/listener-shift/README.md#coverage)
lack the necessary observations in the sources checked.
