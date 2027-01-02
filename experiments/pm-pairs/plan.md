# Can one clock correction find both files all season?

1 January 2027 · @ignatnikitenko with OpenAI Codex · exploratory archive audit

[Hawaii](../../theories/failed/hawaii-week.md) found nearly aligned duty cycles over a week.
[PM05](../../theories/failed/pm05-joins.md) lost schedule phase late in a deployment.
Neither shares these station deployments or dates. Here a common constant offset
predicts a pair at every corrected slot. A changing offset or missing file breaks
that lookup even if the two instruments stay aligned with one another.

Preflight saw NOAA SanctSound PM01 and PM02 deployment 02 JSON and the first
FLAC header at each station. Both names start 2020-10-01 00:00:02 UTC versus
CHANNEL_START at :38 and AUDIO_START at :46. No other starts inspected.
Use October 1 for calibration only. Test every complete common UTC calendar
day after it through July 8 2021 inclusive (PM01 ends July 9). Keep both
stations, any excerpts and any reannotations together by date. No known
fault entry for these sites. No independent biological encounters claimed.

List all current .flac objects under each sanctsound/audio/pm0X/sanctsound_pm0X_02/audio/
prefix in noaa-passive-bioacoustic. Parse final YYMMDDhhmmss before extension
as 20YY UTC. Count each object. Abort on incomplete requests or malformed names.
Use 48 half-hour bins per day starting at midnight. A pair succeeds if each
station has exactly one start in that bin and both are within one second
(inclusive, filename precision) of bin start +2 s (AUDIO_START minus 44 s).
Even one miss defeats universal lookup. Compare +46 and +38 without correction.
Separately count singleton pairs within one second of each other irrespective
of phase. Report empty and multiple bins separately, misses by date, worst
example by maximum absolute offset from +2 among singleton pairs (earliest tie),
and range after deleting one date. Check by direct timestamp sets and recount
using a separate listing API. Pin sorted names and generations by SHA-256.
Read FLAC STREAMINFO bytes 0–41 on first and last test starts at each site
for format only. Missing or invalid headers leave format unresolved.

This resolves a retrieval rule for environmental controls. No sound detection,
animal, recipient forecast, absence inference, physical clock synchronization
or progress check. Only recorder logs or independent timing references could
explain offsets. An empty bin means no listed start there.
