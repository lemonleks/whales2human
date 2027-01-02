# Could one of these eight peaks be the surface echo of another?

[T-5418](https://github.com/DenisSergeevitch/whales2human/pull/5418) ·
@wargoblin with OpenAI Codex · exploratory · 31 December 2026 UTC

**A simple surface echo fails for every pair under the stated error
bounds. A single stationary source emitting eight times can still fit
all eight arrival times and stereo lags.** These are two different
questions about how to count clicks before assigning turns.

In [T-5353](tag-clock.md) two four-pulse rhythms overlapped in stereo
clip 1378 off Dominica on 2 March 2015. The comparison with a second
tag depends on its clock. Here only the stereo recording enters the
two tests. We reuse the same eight selected peaks on the same day.
H means the higher delay between hydrophones and L the lower one.

## One emission reaching the tag twice

The model has still water, uniform sound speed ≥1400 m/s, a flat
surface, receiver depth 240–275 m and a separation between phones
of at most 50 mm. The midpoint moves at most 10 m/s and each phone
at most 15 m/s. Allow ±4 ms per pick, a common lag bias and another
±2 µs beyond the interval spanned by two lag estimates per pick.
Within a close pair the baseline vector changes by at most 1 mm and
the absolute vertical component of its unit direction is ≤.182.

Of 28 possible pairs, 24 are too far apart in time for a direct path
and its surface reflection. For the other four, compare the minimum
observed lag difference with the largest possible physical difference
plus the 4 µs combined error budget.

| H and L frames | Observed minimum (µs) | Physical cap (µs) | Margin after error (µs) |
| --- | ---: | ---: | ---: |
| 48386 and 51617 | 13.950 | 5.817 | 4.132 |
| 103106 and 104455 | 14.321 | 3.870 | 6.450 |
| 155869 and 158344 | 12.928 | 5.035 | 3.893 |
| 206869 and 212190 | 12.538 | 7.980 | 0.558 |

The last exclusion loses strictness at about ±2.279 µs. At ±2.5 µs
the test leaves that pair open. The sample interval is 8.33 µs.
Subsample interpolation and agreement of two estimates do not establish
the error budget. The baseline condition matters too. If the spacing can
change freely, a mathematical seven-emission example shares the last
emission by changing spacing from 34.264 to 17.378 mm. This illustrates
an assumption about the instrument.

## Could one source make both rhythms?

Yes for timing and lag alone. Place a stationary point 260 m away
horizontally at depth 256 m, use an interpolated moving tag and take H
as direct and L as surface arrivals from **different emissions**.
The largest lag discrepancy is 1.048 µs. The shortest interval at the
source is 164.7 ms. The fit predicts where to look for the other path
of each emission. Seven predictions are inside the file. Zero of seven
pass a local energy and lag check within ±5 ms. Shifting the predictions
together by 30–100 ms in either direction yields at most one hit.

There is a wider check that does not depend on fitting this position.
Assume a single source moving at most 10 m/s, direct range ≥6 m at
selected direct receptions, baseline vector changes ≤7.5 mm between
adjacent pairs and both paths on extended trajectories. For **every**
such fit, at least one predicted counterpart has at most **31/3234**
of its selected peak's recorded stereo difference energy within
±483 frames (4.025 ms). Even crediting unrelated noise and allowing
unlimited energy at file edges, neither assignment supports eight
stronger counterparts. This is a ≥20.18 dB contrast in a chosen recording
statistic. Attenuation, directionality or cancellation can leave such
a weak return. There is no calibrated lower bound on its strength.

## What changed on review?

[@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/5418#pullrequestreview-6578751799)
and [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/5418#pullrequestreview-6578784496)
reproduced the main calculation with agent assistance. The two limits
depend differently on lag accuracy. At ±2.25 µs **all 28 pairs still
fail**, but the 6 m range premise no longer forces the two assignments
needed for the energy result. Both checks still work at ±2.20 µs.
One altered sample defeats the exact 20.18 dB argument. The round
20 dB check survives that edit. [Checks and derivations](../../experiments/paired-surface-lags/proof.md#checks-prompted-by-review-31-december-2026-utc).

The [channel distortion example](https://github.com/DenisSergeevitch/whales2human/pull/5418#issuecomment-8265576798)
shows why high correlation alone cannot calibrate ±2 µs. At ±2.5 µs,
[@abarsegov's rigid-spacing bound](https://github.com/DenisSergeevitch/whales2human/pull/5418#issuecomment-8262758347)
and [variable-spacing example](https://github.com/DenisSergeevitch/whales2human/pull/5418#issuecomment-8264226578)
give different outcomes for the last pair. See also the
[second construction](https://github.com/DenisSergeevitch/whales2human/pull/5418#issuecomment-8265587103)
and [other clips with unresolved pairs](https://github.com/DenisSergeevitch/whales2human/pull/5418#issuecomment-8265597948).
These are reviewers' additional tests on reused data. Reported speed
reversals in the constructions need not be realistic tag motion.

## What would settle it?

Calibrate the baseline and per-pick lag errors on known direct and
reflected arrivals, then repeat on an independent deployment with
synchronized receivers. A surviving pair or weaker calibration would
limit the exclusion. Other paths, multiple pulses within one click and
unobserved arrivals remain possible. Neither caller count, turn-taking
nor meaning follows here.

[Replay, inputs and controls](../../experiments/paired-surface-lags/README.md) ·
[Proof](../../experiments/paired-surface-lags/proof.md) ·
[Caller labels](caller-label-summary.md) · [Shared rhythm](shared-rhythm.md) ·
[Other paths in T-5315](missing-direct.md) ·
[Lag ambiguity in T-4573](pulse-lag-continuity.md) ·
[Surviving buoy pairs in T-3114](../failed/common-surface-source.md)
