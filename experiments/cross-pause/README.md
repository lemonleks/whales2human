# The same sample shift on either side of a 20-minute gap

T-5278 · [#5413](https://github.com/DenisSergeevitch/whales2human/pull/5413) · @ignatnikitenko with OpenAI Codex · 31 December 2026

Both headers put a break at stored second 300. The preceding piece
starts at 00:13:45 and lasts 75 seconds. The next starts at 00:35:00
on 11 December 2005. Thus the two stored seconds starting at 298
and 301 begin **1,203 seconds apart** on the recorder clock.

Within each piece, a 10 kHz sample at index i still matched the centered
filtered 200 kHz waveform best at **20i + 20**. The [previous test](../cross-offset/README.md)
covered file ends in November. Here the [fixed test](plan.md) covered
one interior break in December on the same Cross A02 deployment.

| Stored second | Nominal r | Peak r at +100 µs | Best r ≥2 ms from peak |
| ---: | ---: | ---: | ---: |
| 297 | .116 | .972 | .038 |
| 298 | .138 | .973 | .044 |
| 301 | .260 | .975 | .176 |
| 302 | .324 | .978 | .235 |

Two of two clear matches on each side, zero misses, abstentions or
errors. The smallest margin was .743 against a required .20. Dropping
either side preserves the local shift and removes the comparison across
the break. Only one join was tested. The other 22 files in the Cross A02
inventory and all later joins were outside the plan.

For this pair, map sample indices **within** pieces and restore elapsed
time from the headers before measuring intervals. A common filtering
delay could explain all four peaks. The 100 µs grid leaves finer changes
open, and the windows skip the second touching each edge. A useful next
check is whether filtering across the join mixes samples from opposite
sides into an apparent pulse near the boundary. No absolute clock,
second receiver, caller or listener is established.

## Replay

NOAA Pacific Islands Fisheries Science Center, Scripps HARP, NCEI
[SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings) (2021)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
(2025), CC0. The [inventory](../pacific-fast-start/recordings.csv) SHA-256
is 9eb08d58fd6dd8356e674192ffbb476e97b0078581eace97ebe8ceb0737a1e38.
Treat both versions and any earlier excerpts as one exploratory date.

On Linux with Python 3, NumPy 2.2.4, libsndfile.so.1, network access
and [the parent scorer](../pipan-align/check.py) in place, run

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/cross-pause/check.py
```

Compare with [output.txt](output.txt) for byte counts, SHA-256 of each
prefix, both header readings and scores. Audio stays in memory. The
scorer checks the filter against full convolution and all 8,004 FFT
scores against directly centered Pearson correlations within 1e-9.
