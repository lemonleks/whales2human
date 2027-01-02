# Can SB02 supply context for the Stellwagen pulse test?

@ignatnikitenko with OpenAI Codex, 31 December 2026 UTC.
[Whole train loss](../../theories/current/train-loss.md) asks for a second
synchronized sensor to distinguish competing arrivals. We share all 56 spent
SB01_09 dates of [#5356](https://github.com/DenisSergeevitch/whales2human/pull/5356).
A missing segment on SB02_09 could defeat even a search for common timing
anchors despite both deployment records saying continuous. I saw those records,
the older result and the SB01 name format only. No listed fault found for
S5356S or these stations. This is a coverage audit for
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), with
no animal, behavior, prediction split or acoustic scoring.

Take every _SB01_09_ row in [inputs](../train-loss/inputs.csv)
(SHA-256 8ab06102ba7081b663f4844413559520fab7a5c91074626a6b9f3a19b9416c9b).
Treat final YYMMDDhhmmss in both stations' FLAC names as the same nominal
clock in 20YY, zero correction. At each start t compare [t,t+48 s) with
[t−300 s,t+348 s), allowing five minutes each way to seek timing anchors.
Predict all 56 extended windows fit on SB02 as implied by its continuous
quality interval. One uncovered sample defeats that inventory prediction.
Also report how often requiring one file instead of a union would exclude a date.

List the full NOAA SB02_09 audio prefix. For each window take the last
start at or before its left edge and all subsequent starts before its end.
Reject ambiguous names or duplicate starts. Use only these local files,
no bridging from older files. Read generation-pinned FLAC STREAMINFO,
require mono 48 kHz 16 bit and positive total samples, stop on bad or missing
input. Merge touching or overlapping intervals with those exact lengths.
Repeat after trimming one second from each file end and beginning to
stress whole-second timestamps. Report each date and deletion of one date.
One deployment pair, no independent encounters or inference about clock
agreement, shared sounds, decoding integrity or whale presence.
