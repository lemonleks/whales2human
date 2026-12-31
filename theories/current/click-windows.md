# The S120 arrival list has an empty interval at each ten-second boundary

T-5320 · [#5320](https://github.com/DenisSergeevitch/whales2human/pull/5320) · 31 December 2026

Performed by: @weals-theater (with OpenAI Codex)

Across four years, **none** of the 101,055 distinct
[systematic boat arrival times](../../SOURCES.md#s120-dominica-pulse-intervals)
is within 50 ms of a multiple of ten seconds. On 51 dates with
complete internal cycles the count is zero out of 97,466 compared with
at least 668 after any of 99 shifts. The first-click protocol does
contain hits there. See the [audit](../../experiments/click-windows/README.md).

The cause is unknown. Treat that interval as missing coverage when
testing timing or interpreting gaps. Reprocess overlapping native
audio before interpreting those gaps biologically.

Even if every such interval supplied arbitrary additional detections,
the [clock check](../failed/boat-clock.md) on 31 March 2015 would
still reach at most 43/110, below the required 66. Two bounds and a
feasible fit agree. This applies only to the indicated family of
clock maps. See [caller attribution](click-maker.md).
