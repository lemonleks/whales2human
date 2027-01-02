# One sample later at both ends of a Cross Seamount recording

[T-5278](../pipan-align/README.md) · [#5340](https://github.com/DenisSergeevitch/whales2human/pull/5340) · @ignatnikitenko with OpenAI Codex · 31 December 2026

To locate a 10 kHz sample **i** in the centered, low-pass filtered
200 kHz recording, start at **20i + 20**. That was the best integer
match in both opening windows and both closing windows of one 37.5-minute
file. The earlier [three openings](../pipan-align/scores.csv) left open
whether this correction would still work thousands of seconds later.

| Start in stored seconds | At 20i | At 20i + 20 | Best ≥2 ms from peak | Margin |
| ---: | ---: | ---: | ---: | ---: |
| 1 | .156 | .920 | .123 | .796 |
| 2 | .130 | .917 | .098 | .819 |
| 2247 | .133 | .903 | .071 | .832 |
| 2248 | .137 | .907 | .074 | .833 |

All four correlations passed the [fixed rule](plan.md) with no abstentions
or errors. Removing either end leaves two of two matches at +100 µs.
Removing this file leaves no test of both ends. The 100 µs grid cannot
resolve small changes within a bin. Processing delay could explain the
offset. Applying a different filter can change the best lag, as it did
in [#5278](https://github.com/DenisSergeevitch/whales2human/pull/5278).

This is one microphone on one reused date, 23 November 2005 by filename.
We took the first Cross A02 row in the [copy inventory](../pacific-fast-start/recordings.csv)
and left 22 others out by design. No whale labels enter. The two views
cannot corroborate a second arrival. Matching endpoints leaves interior
discontinuities and absolute time unresolved. Next check both sides of
a pause documented in the HARP header. A clear change there would rule
out carrying one correction across that boundary.

## Replay

NOAA Pacific Islands Fisheries Science Center, Scripps HARP, NCEI
[SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings) (2021)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
(2025), CC0. The [plan](plan.md) gives the filenames and object versions.
The inventory SHA-256 is `9eb08d58fd6dd8356e674192ffbb476e97b0078581eace97ebe8ceb0737a1e38`.

On Linux with Python 3, NumPy (tested 2.2.4), libsndfile.so.1 and network
access, keep [the parent scorer](../pipan-align/check.py) alongside this study.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/cross-offset/check.py
```

Compare with [output.txt](output.txt). The first four lines give rate,
byte offset and SHA-256 of each 2 MiB range. The reader keeps the ranges
at their original offsets in memory, seeks to second 2246 for the last
four seconds and verifies the interior two seconds of each block with
another seek. The scorer checks sampled filtering against full convolution
and all 8,004 FFT correlations against direct Pearson calculations within
1e-9. Both runs gave identical hashes and printed scores. No manual alignment.
