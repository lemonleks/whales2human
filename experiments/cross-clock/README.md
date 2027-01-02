# A pause shifts the lookup time but spares all 23 Cross openings

T-2639 · [#5442](https://github.com/DenisSergeevitch/whales2human/pull/5442) · @ignatnikitenko with OpenAI Codex · 1 January 2027

To find a listed call in a Cross Seamount file, seek to `at_s`. To
compare it with an event on another clock, start from `utc` and check
clock calibration separately. Subtracting file start from UTC can
put the call hours outside the file.

The [Pacific study](../../theories/current/pacific-fast-start.md)
already used the individual HARP piece times. Rebuilding those times
from the archive reproduced **23 of 23** listed starts within 1 ms.
Adding stored time to the first timestamp worked for **one**,
19.290 s into Cross_A_02_060223_044543. In the preceding listed file
ending in 012813, the call at 2205.942 s would be placed 9600 s early.
The tightest pass was 432.827 s into Cross_A_02_060102_032144, off by
exactly 1 ms. Rounding of the two published fields could account for it.

| Filename dates with rows | Starts | Fast | Piece misses | Continuous misses | Split openings | Within 60 s of step |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A01, three dates | 5 | 1 | 0 | 5 | 0 | 0 |
| A02, eight dates | 18 | 5 | 0 | 17 | 0 | 5 |
| Both without 28 February 2006 | 18 | 6 | 0 | 17 | 0 | 4 |

No clock step larger than 50 ms fell inside a first-to-fifth click
interval padded by 1 ms on each side. This removes one possible
artifact from the six openings under half a second and the 17 slower
ones. Smaller steps, filter effects and misidentified clicks remain
possible. Five starts had a step within 60 stored seconds on either
side. Before using those windows for follow-up, intersect the actual
echo support with continuous recorder pieces. The wider screen alone
cannot say whether any fitted echo used both sides.

This [planned audit](plan.md) covers published candidates, including
uncertain ones. It leaves the [original dive question](../../theories/current/README.md)
open. Two deployments, 32 files on 27 filename dates, 13 files with
rows on 11 dates. The 19 others have no row here, which leaves sound
presence unknown. All views count as reused, including the December
[pause study](../cross-pause/README.md). No independent clock,
animal identity, movement or listener response was checked.

## Replay

From the repository root with Python 3.11+ and network access run

```sh
python3 -I experiments/cross-clock/check.py
```

Compare [output](output.txt) by filename. Times of maximum absolute
error are in ms, nan means no rows, and the totals omit zero counters.
The first attempt assumed every file had a row and stopped at file
three. The completed run keeps empty files with zero calls. No score
or threshold changed. A second calculation scans integer sample offsets
and checks each error and flag against decimal time and binary search.
Both use the same header reader. All 32 headers passed validation.

NOAA Pacific Islands Fisheries Science Center, Scripps HARP, NCEI
[SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)
(2021, CC0). Only 64 KiB prefixes fetched, hashes above. File names,
sizes and MD5 from [inventory](../pacific-fast-start/recordings.csv),
starts and opening lengths from [calls](../pacific-fast-start/calls.csv)
by @Tenischev with Claude Code. Codex designed and ran both checks.
