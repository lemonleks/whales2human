# A 200 ms margin at the shortest required gap

T-4932 · [#4932](https://github.com/DenisSergeevitch/whales2human/pull/4932) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The proposed lower bound missed.** Pressure on two tags cannot
settle whether 200 ms per side covers both roles at window 9 on
2 March 2015. A [local example](../../experiments/window-clocks/geometry.md#two-local-examples)
using the same clock and depths gives about 190 ms of extra travel
at 50 m horizontal separation and 370 ms at 500 m.

## Why 1.4731 seconds matter

In [T-4557](https://github.com/DenisSergeevitch/whales2human/pull/4557)
a reconstruction adding 239 missing coda starts can erase an excess
of changes between two labels. All such reconstructions require a
start in each of 16 particular windows on sw15_061b. The shortest
is window 9. Stereo clips do not cover it. A second recording from
sw15_061c could help if its timing and sensitivity were known.

Suppose the source lies within 20 m of one of the two tags.
The near tag should hear the direct path first when the two
receivers are sufficiently separated in depth. For a start near
the end of the window on 061b, 061c might receive it later.
At the other end the opposite order may be needed. The
[pressure calculation](../../experiments/window-clocks/geometry.md)
gives at least 145.881 ms in the central clock scenario, below
the [planned](../../experiments/window-clocks/plan.md) threshold.
Five required windows exceed 200 ms, four of 16 others do too.
No window has a guaranteed search length from these depths alone.

## Where to look if audio becomes available

[Timing checks](../../experiments/window-clocks/README.md#which-projection-do-the-recorded-clicks-favor)
favor looking first near the projection obtained by subtracting
3833.84 s from a 061b time. Even allowing affine drift, the
locators fitting matched trains disagree with the unpadded
3832 s projection over the entire shortest window. This concerns
listed marks. Propagation can bias a fitted offset. Unknown recording
skips or a different time origin could defeat transfer.

The three known 061c marks in the 3832 s projection cannot exclude
a missing start. The [same-tag test](wearer-clock-anchors.md) failed
on known coda openings. A third source, echoes and weak clicks
remain possible. Use the [start detection guide](../current/start-detection-guide.md)
when checking full, synchronized recordings. Require continuous
coverage of the uncertainty range and surrounding sounds, independent
anchor times and recovery of weak and overlapping starts. Ruling out
one required insertion would challenge the 239 minimum on this
sample only. No turn or listener response is inferred.
