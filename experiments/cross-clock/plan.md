# Can a recorder pause turn a slow opening into a fast one?

T-2639 · @ignatnikitenko with OpenAI Codex · 1 January 2027

[The Pacific study](../../theories/current/pacific-fast-start.md) times
the first click in UTC but takes the next four gaps in stored samples
([scan](../pacific-fast-start/scan.py), [collection](../pacific-fast-start/collect.py)).
[#5413](https://github.com/DenisSergeevitch/whales2human/pull/5413)
found a 1200 s gap on 11 December 2005. On these same Cross recordings,
only a join inside an opening could distort its duration that way.
A pause before it could instead spoil a naive lookup of the entire call.

Exploratory source audit. Seen the studies, first example rows, file names
and FLAC magic. Use all 32 crosssm_01 and crosssm_02 files and every
matching calls.csv row from [T-2639](../pacific-fast-start/), including
weak assignments in that table. Group by filename date (2005–06, full
list in the output), pool both rates and any other views as reused, no
training or held-out encounters. Read only the 10 kHz NOAA PIFSC
[SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)
copy, CC0. No matching SPIPAN fault found in the known fault list.
No caller, listener, behavior, echo assignment or progress check tested.

Run python3 -I experiments/cross-clock/check.py. Require inventory SHA-256
9eb08d58fd6dd8356e674192ffbb476e97b0078581eace97ebe8ceb0737a1e38
and calls d3bd65afdd09a06cc2a58aec93f205ba53b7772e3e18ae5b8b7e981acf3c0e92.
Read first 65536 bytes by Range, verify inventory length and MD5 via
ETag. Use riff harp payload after its size, little endian count u16 at
36 and 32-byte rows at 56. Start = year since 2000, month, day, hour,
minute, second (bytes), milliseconds u16. Duration = u32 at 12 divided
by 20000 bytes/s. Require rate u32 at 20 of 10000 and complete positive
pieces covering the mono FLAC sample count. Stop incomplete on any
missing input, mismatch or out-of-range start.

At at_s take the last piece starting at or before that cumulative
duration and add elapsed seconds to its timestamp. Expect every listed
utc within 1 ms (rounding), compare with first piece start plus at_s.
Report all failures of the piece rule and largest errors by file.
Flag any absolute clock step over 50 ms (same scale as #5413) in
[at_s − 1 ms, at_s + opening_ms/1000 + 1 ms] to cover rounding.
Expect zero exposed openings. One flag defeats this safety check,
even if the opening was already slow (fast means under 500 ms).
Also count starts with such a boundary within ±60 stored seconds
as a wider exposure control, regardless of block cuts. This does
not show a fitted echo crossed it. Show date sensitivity by removing
the date with most rows. Verify independently using integer samples
and a linear pass. No inference outside this census.
