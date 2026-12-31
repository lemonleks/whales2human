# Which click could be shared if the clock offset is unknown?

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

**The proposed first-to-first match can accommodate at most 37
of the other 43 rows in this timing screen.** Matching the second
A mark to the first B mark instead admits all 43. The same constant
offset admits all 15 proposed pairs simultaneously. This did not
use the catalogue links or a measured clock offset.

[Plan](offset-plan.md) · [Global search](offset.py) · [Output](offset.txt)
· [Separate arithmetic and metadata](offset_check.md)
· [Earlier groups](offset_early.md) · [Physical example](radius.md)

## A necessary condition independent of the disputed rows

One reused sw15_090a/b encounter on 31 March 2015. A0 and A1
denote the first and second marks on S19A line 2164. B0 is the
first on 2452. The 15 alternative assignments are A1…15 paired
in order to B0…14. We saw them in a [local 5 ms search](cap.md#targeted-5-ms-alternative).
Here no input match is assumed. The question is whether even
one shared direct click **per other B row** could coexist with a
proposed match. Rows may share A marks. An offset can vote for
a row even when most of its clicks do not match.

Remove A lines 2164 and 2165 and every part of B line 2452.
Against the 287 other B marks in 43 rows of this bout, try
all 1,813 remaining A marks across the entire deployment.
Retain all other parts in the primary test. No role, focal
label, direction or depth is used. Use each of the two repairs
separately. They are two readings of the same data.

Let t + U(t) convert B to A in ms. The offset is unrestricted.
Allow its rate to vary within ±50 ppm. Let D be a simultaneous
receiver spacing cap in metres, c = 1,500 m/s and V = 5 m/s.
At the earlier reception, the difference in source ranges is at
most D. The later receiver travels at most V times the arrival
gap. Thus the absolute gap for direct paths from a common
point is at most 1,000 D / (c−V) ms. An error of e ms on each
local clock adds at most (2+r)e in A time, where r is the
fractional rate bound. The triangle inequality gives this
necessary interval for U at the printed B0 time y0, for any
candidate x on A and y on B.

    center = x − y
    half-width = 1000 D / (c − V) + (2 + r)e + r abs(y − y0)

Union the intervals within each B row. At any offset, count
distinct row unions covering it. Start points count before
ends at a tie. Each target pair gets the maximum count over
its own interval. This is an upper bound because the test
relaxes consistency of clock drift, paths, recording errors
and assignments between contacts. A shared offset is only a
timing possibility. Even if every row votes, the corresponding
arrivals need not be real.

## All possible partners, including off-row marks

Now put back all 1,837 A marks for the **target** scan. For each of
15 B marks, test every A mark on this table, including those outside
the bout. There are 27,555 candidate edges, 15 intended and 27,540
rivals. The primary settings are 20 m, 0.5 ms per mark and 50 ppm.
A single constant offset fitted on calibration rows alone reaches
43/43. Among ties we take the smallest, about 1,449,662.633774 ms.
This is one endpoint of an allowed set, not a clock estimate. All
15 proposed edges pass together at it. Testing their alternatives
at **any** offset with the wider rate allowance gives the following.

| Spacing cap | Drift ppm | Error ms | A0/B0 ceiling | Best rival of any of 15 | Joint 15 ceiling | Intended at first constant optimum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 m | 50 | 0.5 | 37 | 38 | 43 | 15 |
| 40 m | 50 | 0.5 | 41 | 41 | 43 | 15 |
| 100 m | 50 | 0.5 | 43 | 43 | 43 | 0 |
| 20 m | 50 | 1 | 38 | 39 | 43 | 15 |
| 20 m | 0 | 0.5 | 30 | 37 | 43 | 15 |
| 20 m | 200 | 0.5 | 39 | 41 | 43 | 15 |
| 100 m | 200 | 1 | 43 | 43 | 43 | 0 |

Both repairs give the same table. Under the primary assumptions,
**if at least 39 of 43 other rows each contain one shared marked
direct arrival, each target B mark has at most one possible marked
A partner.** This corollary uses the observed rival ceiling, not a
prespecified minimum number of good rows. An unpaired B mark remains
possible. We do not know that 39 rows qualify. At 100 m, rivals tie
the best support. There the leftmost constant optimum gives no
intended hits, even though other offsets allow all 15 together.

With the 1 ms neighbour veto the primary A0/B0 ceiling is 36,
and the strongest rival also gets 36. With original calibration
rows and the split target the primary numbers return to 37 and
38. The [restricted-domain recount](offset_check.md) checks
A0/B0 and A1/B0 without merging intervals. A [second all-partner
check](offset_rivals.py) counts individual active contacts in
each row at each endpoint and separately monitors whether all
15 intended links or at least one rival is active. It recovers
[43 and 38](offset_rivals.txt) on both repairs.

## What remains unresolved

The [one-step follow-up](jump.md) quantifies one clock alternative.
At 20 m the first match can fit all 15 ordered pairs and the other
43 rows with about +194 ms of correction added in the first B gap.
The rival ceilings above assume a continuous correction.

A late arrival, two sources, a clock jump, a true spacing above
the cap, an unmarked click or too few shared rows would change
the interpretation. The [new trajectory](radius.md) checks
the specific 251 pairs using the inherited affine clock. It is
a different calculation from the timing screen. Neither test
establishes a physical pairing. The separate [early-group fit](offset_early.md)
uses other excerpts of the same day. The [metadata audit](offset_check.md#can-the-metadata-identify-the-arrival)
did not locate an independent waveform for these clicks.

## Reproduce

Use the [shared private inputs and credits](README.md#replay).
[DSWP retagged data](../../SOURCES.md#s19a-retagged-deployment)
and [Project CETI](../../SOURCES.md#s01-dominica-dialogues)
supply annotations for the same recordings. T-4592 repairs are
read through the pinned T-5049 input adapter. The primary script
uses only the adapter's table versions. It does not invoke its
row or click matcher. Integer units cover every printed timestamp
and interval endpoint exactly. In the output, "other" includes
A0/B0 and any other rival. "Available intended" counts intended
pairs reaching the maximum constant score individually. The final
15 counts give the number of rivals reaching it per B mark.

```bash
set -eo pipefail
E=experiments/pair-stress
for test in offset offset_check offset_rivals; do
    python3 -IB "$E/$test.py" "$D" | diff -u "$E/$test.txt" -
done
```
