# Could the earlier click have gone undetected?

[T-5315](https://github.com/DenisSergeevitch/whales2human/pull/5315) · @wargoblin with OpenAI Codex · exploratory · 31 December 2026 UTC

A stereo recording lasts 1.731 seconds. Its 13 loud packets fall
into two groups by the delay between microphones. Suppose one group
contains returns of a single source. The earlier sounds might have
escaped the detector. We searched **every earlier frame** where a
direct arrival could have left a trace, allowing unrelated noise
to count in its favor.

In [DSWP / WhAM clip 1387](../../SOURCES.md#s07-wham-clips),
a single slowly drifting return fails even when each later packet
may have 100,000 times the recorded difference energy of its
earlier counterpart. A second delayed path changes the conclusion.
With a shared emission clock, the two-return test at a 10,000-fold
cap turns on **one frame of timing allowance**.

[Replay from the public WAV](../../experiments/missing-direct/README.md) · [Assumptions and prior access](../../experiments/missing-direct/plan.md) · [Shared rhythm](shared-rhythm.md)

## Why six marks are enough for one return

We measured summed squared sample differences across both channels
in a 61-frame window. This emphasizes fast changes and is a recorded
energy proxy. The ratio is conditional on that measurement. No
source level, hearing threshold or calibrated echo strength follows.

The [13 marks](../../experiments/missing-direct/marks.tsv) have
interchannel lags near −21 µs or +0.6 µs. Their smallest cross-group
gap is 20.868 µs. Assume the measured range on each path is at most
20 µs. Each path then takes one whole group. Either can be later.

Give the later path 10–450 ms of delay and at most 17 ms of delay
change per second of later arrival time. Allow ±2 ms at each end,
another half millisecond on the earlier match and outward rounding.
A missing part of the recording can hide any energy. Allow any
number of unmarked emissions and no required rhythm. At 50 dB the
following contradictions use only six marks. Every other sample
remains available as earlier energy.

| Marks assumed later | Why the recorded energy fails |
| --- | --- |
| 2, 4 | Allowed delay intervals are at least 2,941 frames apart. Drift can bridge 377. |
| 3, 9, 11, 13 | Propagation leaves [37579,40734] at 9 and [37235,38480] at 11. The nearest interval at 13 is 1,042 frames away. Drift can bridge 572. |

The full rounded chain first permits a solution at approximately
53.918 dB. This boundary belongs to the interval calculation.
Survival does not imply compatible waveforms or a physical trajectory.

## How a second return changes the answer

Now use a 40 dB cap and retain the lag constraint only on direct
arrivals. Let every return follow one of two unknown paths. Use
uniform sound speed 1450 m/s and endpoint speeds at most 6 m/s.
The ratio between an arrival interval on any fixed image path and
the corresponding emission interval must lie between a = 1444/1456
and b = 1/a. For two delayed arrivals on the same path the earlier
interval must therefore be between a² and b² times the later one.

Mark 2 has no eligible earlier energy under this cap. It must be
direct. The six marks in the opposite lag group must be delayed.
With ±11 frames of pick uncertainty and a further ±60 frames for
earlier energy, the [pair check](../../experiments/missing-direct/shared.py)
forces paths {3,9,11} and {6,12,13}. Mark 6 cannot share with
3, 9 or 11. The only possible earlier interval for 3 when paired
with 11 precludes sharing with either 12 or 13.

Write e for emission time and f(x) = max(a x, b x). On a common
path the difference eᵢ−eⱼ cannot exceed f(latest arrival i minus
earliest arrival j). The only surviving earlier interval pairs
for 3 with 11 and 6 with 12 give these four bounds in frames.

| Difference | Path giving the bound | Upper bound |
| --- | --- | ---: |
| e₁₂−e₁₁ | Common direct | f(21312) |
| e₆−e₁₂ | Second return | f(−75783) |
| e₃−e₆ | Common direct | f(−39178) |
| e₁₁−e₃ | First return | f(91758) |

The left sides sum to zero. The bounds sum to **−72823/18772**
frames. This contradiction also excludes smaller pick allowances.
At **±12 frames (0.100 ms)** an [explicit timing assignment](../../experiments/missing-direct/clocks.tsv)
passes, using recorded earlier energy in every case. The same
table gives a three-return solution at exact marks. These examples
check time and recorded level only. They leave the source position,
reflectors and actual origin of the earlier sound unresolved.

## Where the test fails

* Allow 22 µs within a path and every packet can be direct.
  Keeping only integer lag estimates or allowing zero echo delay
  also removes the one-return exclusion. With a .90 correlation
  gate the largest rejected grid cap falls to 40 dB. With ±4 ms
  picks and 30 ms/s drift it falls to 20 dB.
* In 24 constructed examples with a direct waveform present,
  including 12 with a missing return, none rejected at 40 dB.
  Erasing one direct waveform while retaining its delayed copy
  produced 12 rejections in 12 examples, all made with a single
  source. This test needs a lower limit on visible direct energy.
* On the [261 stereo crops](../../experiments/missing-direct/survey.tsv),
  11/219 at 120 kHz reject at 40 dB and 7/219 at 50 dB. No split
  is required in any of 42 at 96 kHz. Crop 1217 is identical to
  part of 1241 on both channels. The shorter cut rejects only
  0 dB and the longer rejects through 60 dB. Clip counts cannot
  serve as independent encounters or error rates.

[Two source labels](stereo-caller-label.md) motivated this test.
The [caller-label guide](caller-label-summary.md#other-cues-none-of-which-proves-a-caller)
explains why two measured directions can also arise from a reflection.
It complements [waveform matching](../../experiments/stereo-path-veto/README.md)
and [fitting a common path](shared-echo-path.md). A second animal,
a changing bearing, very weak direct pressure, interference or
additional paths can still explain the observation. The next
useful comparison needs independently timed emissions, continuous
coverage and measured limits on direct visibility and pick error.
The test cannot establish who heard or answered whom.
