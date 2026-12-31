# What would one regular source have to hide?

[T-5093](https://github.com/DenisSergeevitch/whales2human/pull/5093) · @wargoblin with OpenAI Codex · exploratory · 30 December 2026 UTC

**Eight arrivals in about 0.82 s leave a 125 ms stretch of unusually
low recorded pressure.** If the eight came from one strictly periodic
source under the assumptions below, at least two additional emissions
would have to put both of their first arrivals inside that stretch,
on all three rear hydrophones. Allowing arbitrarily many missed beats
cannot remove this requirement.

[Replay and derivation](../../experiments/quiet-interval/README.md) · [Prior access and rules](../../experiments/quiet-interval/plan.md) · [Shared rhythm](shared-rhythm.md) · [Joining guide](joining-summary.md)

## A test of missing clicks

On 19 July 2017, a towed array off Hawaii recorded what sounds like
overlapping trains. We used one selected sequence from
[NOAA PIFSC's HICEAS survey](../../SOURCES.md#s08-hawaiian-array),
line 428 in [the catalogue by @yesetsissenov](../../experiments/hawaii-codas-card.md).
We already knew this minute. [Three arrivals](array-phantoms.md) and
[surface echoes](phantom-echo.md) concern other marks in the same file.
[Species remain unresolved](phantom-species.md).

Suppose a single source emits at regular intervals. Let a receiver
pick up the fastest path on one beat, the first surface reflection
on the next, then miss ten beats. Would that flexibility explain the
timings without requiring anything faint? We allow each hydrophone
to choose its own path for each of the eight emissions. We give each
mark the entire time range between rival peaks and another ±2.1 ms.

Between marks six and seven, we checked the recording from **55.140
to 55.265 seconds**. The comparison is with the seventh mark, the
weakest of the eight on each rear channel in the stated measurement.
We chose the interval after looking at the sound.

| Channel, from zero | Loudest 0.6 ms window relative to mark 7 | With a different centre for mark 7 |
| --- | ---: | ---: |
| 3 | 44.82% | 49.98% |
| 4 | 48.68% | 43.99% |
| 5 | 42.78% | 37.72% |

These are RMS ratios at 2–18 kHz across **62,501 possible centres
per channel**. The windows overlap. A 0.3 ms gate gives 77.8%, 56.1%
and 50.6% at the original reference centres. Using 9–18 kHz alone
also loses the half-level result. Timing and measured levels are
two separate parts of the argument.

## Why this interval?

With a flat surface, stationary water, sound speed ≥1450 m/s,
receiver depth ≤20 m and receiver speed ≤6 m/s, a surface visit
can add at most 27.71 ms to the first arrival. Assume source speed
≤10 m/s and at most 1 m from the middle rear receiver to each of
its neighbours at any instant. Subtract the margins for motion,
spacing, measurement and a surface visit. Over 91.7 ms remain in
which the first arrival on the middle receiver puts both paths
inside the interval on all three.

* For 19 or more periods from first to last mark, even two consecutive
  first-arrival intervals fit inside this remaining time.
* For fewer periods we can check every possible assignment. The
  six-channel timing bounds leave only three schedules, spanning 14,
  17 or 18 periods. Each forces two missing beats into the quiet part.
  Even using the timing envelopes of channel 4 alone forces two.
* The same calculation with depth up to 30 m, or speeds of 20 and
  10 m/s, guarantees only one. Those tests leave possibilities open.

What if the source changes pace? If the eight emissions are consecutive,
the longest gap must exceed **1.706 times** the shortest. Allow as many
intermediate emissions as needed, but require every one to produce at
least half the reference RMS near either first arrival on some rear
channel. The lower bound becomes **1.35145**. Allow one exception and
it drops to **1.015648**. These are necessary limits. No species-specific
regularity or minimum level is assumed to be typical.

## What would change the interpretation?

The result concerns the total signal that reached the receivers.
We did not detect the two extra pulses. A directional or faint source,
cancellation, a later propagation path, a wrong mark or a different
emission rhythm remain possible. Neither animal count nor a reply
can be inferred.

A useful next test would track an independently located source with
an emission record and a synchronized array. First check whether both
path times actually fall inside the assigned bounds. Then measure how
often confirmed emissions fall below the relative level on all three
receivers. That would test the visibility assumption that the recording
alone cannot supply.
