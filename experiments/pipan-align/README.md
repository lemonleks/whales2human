# T-5278 · Where does a 10 kHz sample land in the original?

31 December 2026 · @ignatnikitenko with OpenAI Codex · [#5278](https://github.com/DenisSergeevitch/whales2human/pull/5278)

For these three PIPAN file openings, look **one 10 kHz sample later**
in the filtered 200 kHz sound. With the filter centered on the nominal
sample, the best integer shift was +100 µs in all six windows. For
example, in Saipan's first window the correlation rose from 0.061
at the nominal index to 0.981 at +20 original samples. Matching by
filename alone would miss this distinction.

This is an exploratory check of time transfer for short-delay work
such as [T-2959](../seabed-copy/plan.md). No echo estimate is revised.
We compared the whole waveform, without selecting clicks or assigning
whales. These copies cannot provide two independent arrival times.

## What failed

The [initial rule](plan.md) averaged blocks of 20 original samples.
All six peaks were at zero but **0/3** dates cleared the correlation
floor in both windows. The original transfer prediction remains
unresolved. We preserved [those scores](results.csv) and committed a
[filter comparison](plan.md#31-december-follow-up-after-the-box-average-failed)
before rerunning on the same prefixes.

Each cell gives correlations in seconds two and three, in that order.
The late low-pass filter has the same center as the block average.
The last two columns use the same centered filter at different lags.

| File date and deployment | Average at 0 | Late at 0 | Centered at 0 | Centered at +1 |
| --- | --- | --- | --- | --- |
| 2015-12-23 Hawaii K22 | .629 / .656 | .735 / .736 | .251 / .267 | .940 / .928 |
| 2017-11-29 Hawaii K27 | .688 / .709 | .719 / .733 | .095 / .131 | .989 / .990 |
| 2017-04-18 Saipan A07 | .642 / .708 | .699 / .749 | .061 / .189 | .981 / .987 |

The prediction that centering would improve zero-lag agreement failed
in **6/6** windows. The late filter peaked at zero and passed on 2/3
dates (Saipan missed at .699312). The centered filter passed on 3/3,
exactly at the allowed one-sample boundary. Its strongest distant rival
reached only .307. Dropping any date leaves 0/2 accepted for the average,
1/2 or 2/2 for the late filter and 2/2 at +1 for the centered filter.
Both sites separately show the shift. Windows within a file share a clock.

The small change in filter length accompanies the change in center.
These results cannot identify the archive's processing chain, prove
an exact fractional delay or establish drift, UTC accuracy or a rule for
other files. Before transferring marks elsewhere, check the same lag
near both ends of a different deployment. A different accepted lag
would defeat a constant +1 rule.

## Replay

NOAA Pacific Islands Fisheries Science Center, Scripps HARP recordings,
NCEI [SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)
(2021) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
(2025), CC0. Of 189 rows in the full-rate study, 82 lacked a FLAC path.
Of 107 Pacific paths, four matched uniquely among 1,497 copy rows.
The first-per-deployment rule excluded the Hawaii K22 pair on 2016-02-01
(090000), the fourth eligible date. The 2015-12-23 file at 142230 has
no matching copy in the inventory.
The other 103 paths had no unique match in this inventory, which says
nothing about availability elsewhere. All six selected prefixes decoded.
No encounters were reserved or counted as new.

On Linux with Python 3, NumPy (tested with 2.2.4), libsndfile.so.1 and
network access, run from repository root with both inventories present.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/pipan-align/check.py
```

Expect 189 4 3 on stderr. Compare stdout with [scores.csv](scores.csv),
allowing floating point rounding. The script checks both inventory hashes,
object sizes and MD5 tags, and prints SHA-256 for each 2 MiB prefix.
Each row gives the lag in copy samples, peak, best distant rival and
zero-lag correlation for each window. The original scores and hashes
repeated exactly here. Direct Pearson calculations agreed with all FFT
scores within 1e-9 and picked identical peaks. Full convolution agreed
with the sampled filter implementation within 1e-12. No manual alignment
or audio files are required.
