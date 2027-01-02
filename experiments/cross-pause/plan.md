# T-5278 · Can we carry a sample correction over a recorder pause?

31 December 2026 · @ignatnikitenko with OpenAI Codex

[#5340](../cross-offset/README.md) matched the ends of a November file.
Here the deployment is shared but the second of 23 Cross A02
[inventory rows](../pacific-fast-start/recordings.csv) is dated 11 December
2005. A different clear lag immediately after a recorded break would
expose an interior change that endpoint checks can miss.

One exploratory instrument audit. Group all excerpts and both rates as
one date even if previously searched. No training, reserved encounters,
caller, recipient, behavior or progress check. I saw the inventory,
earlier scores and availability, FLAC and harp markers and ETags only
for this pair. Use NOAA PIFSC [SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
Cross_A_02_051211_001000 with .d20.x.flac (7a4e94ff9224a08e88cdb0a5798abe1f)
and .x.flac (002f04968aa173bdabd8951e16bd09fa) respectively.

From byte zero decode mono FLAC at 10 and 200 kHz. As in
[rests.py](../deep-callers/rests.py), take the first harp marker plus
8 bytes as origin, read little-endian count (2 bytes at 36), then
32-byte entries from 56. Start time is year since 2000, month, day,
hour, minute, second (one byte each), then two bytes milliseconds.
Divide 4-byte length at 12 by twice the rate for stored seconds.
Take the first positive gap over 0.05 s between next start and
computed end at full rate. Require whole stored second B at the join,
at least four seconds in each adjacent piece and B <= 400 for download
cost. Report the copy header as a cross-check, use identical stored
indices regardless of its clocks. Missing eligible join means inconclusive.
Input or decode errors stop the run.

Run python3 -I experiments/cross-pause/check.py. Apply the
[#5278 scorer](../pipan-align/check.py) separately to four seconds
on each side. At each 20i in full rate use a unit-sum Hann times
sinc(0.04d) for d = −200…200 (normalized sinc, zero padding).
First difference both series. For each second starting B−3, B−2,
B+1 and B+2 maximize signed Pearson r over 10000 differences against
shifts −1000…1000 at 10 kHz (earliest tie). Compare zero and +1.
Clear means r ≥ .70 and ≥ .20 above the best rival at least 20 steps
from peak. Any clear peak outside +1 defeats fixed +100 µs. Require
all four clear at +1 to pass, otherwise unresolved. Check each side
alone and recompute all correlations directly. Processing delay could
persist across an actual outage. This cannot establish UTC accuracy.
