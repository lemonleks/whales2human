# Independent search for pulses without a later target mark

[Result](../../theories/current/unmarked-blake.md) ·
[First plan](https://github.com/Serouce/whales2human/blob/c56233484afc83cf6b6f91665c07721e985b9e4f/experiments/unmarked-blake/plan.md) ·
[Pre-score code](https://github.com/Serouce/whales2human/tree/dc551746b583d0fb7bbf4fd3c5eef03dabb0770a/experiments/unmarked-blake) ·
[Parent #5224](https://github.com/DenisSergeevitch/whales2human/pull/5224)

In a pair of four-channel recordings, match the last five detected
times and let the witness's next interval specify one search in the
target sound. Compare to five single-window alternatives and three
negative controls. All tests are retrospective. Read the
[plan](plan.md) for the signal processing, timing, comparisons,
limitations and failure rules. The letters F and R distinguish fresh
file pairs and reused file pairs relative to prior Blake work.
Both panels are from a different array and years than Norway.

## Replay without downloading audio

Use Python and NumPy from the repository root with assertions enabled.

```sh
python -I experiments/unmarked-blake/score.py
python -I experiments/unmarked-blake/score.py --days
```

Expect F 87 vs 24 on 90, 10 vs 5 on 12 without ordinary
marks and 3 vs 2 on 3 isolated. Expect R 916 vs 249 on 956,
86 vs 25 on 109 without marks and 9 vs 3 on 9 isolated.
The verdicts in order are held, inconclusive, inconclusive for
F and held, held, inconclusive for R. [Frozen requests](https://github.com/Serouce/whales2human/blob/d89e1b7c214a92cf8edebf5cfe297b97f66bcf17/experiments/unmarked-blake/proposals.csv).

[score.py](score.py) reselects the strongest aggregate rival on
each subset, deletion and resample. The second command prints
[by-day.csv](by-day.csv) with counts per panel, date and rule,
including zero dates. Rows carry no weights before resampling.
`without` means every main search center is more than 64 samples
from any ordinary mark. `isolated` requires more than 2464 samples
at all six. `known` tests an available next detection withheld
from proposal generation, with timing and waveform both required.

## Rebuild from recordings

Tested on 64-bit little-endian Python 3.12.10 with NumPy 2.5.3,
SciPy 1.18.1 and libsndfile 1.2.2. Use a discoverable libsndfile
or point `SNDFILE_LIB` to its file. Use one BLAS thread. A fresh
run needs NOAA byte ranges, about 5.4 GB of audio downloads and about
8 GB of working space outside the checkout. No manual event labels.

```sh
python -I experiments/unmarked-blake/roster.py
python -I experiments/unmarked-blake/test.py
python -I experiments/unmarked-blake/source.py ../unmarked-out 3
python -I experiments/unmarked-blake/propose.py ../unmarked-out
python -I experiments/unmarked-blake/listen.py ../unmarked-out
python -I experiments/unmarked-blake/verify.py ../unmarked-out
python -I experiments/unmarked-blake/diagnose.py ../unmarked-out
```

1. [roster.py](roster.py) checks [versions](inputs.sha256) relative
   to `experiments` with text normalized to LF, then rebuilds
   [views.csv](views.csv) from the duration, reuse and inventory
   ledgers. Each line binds A (AMAR384) and B (AMAR705) to a single
   UTC date. Delta is A stamp minus 51 s minus B stamp in seconds.
   `listed` denotes inclusion in the site's two recording inventories.
   This is a file screen, with no verified animal identity.
2. Optional network audit using
   `python -I experiments/unmarked-blake/catalog.py`. This requests
   the public NOAA listings and short headers only. Expect 1377
   nominal pairs, 1187 outside the earlier 190, 728 covering both
   cuts. [coverage.csv](coverage.csv) contains stamps, sample counts
   and SHA-256 of the first 42 bytes. For a short B we skipped A
   and set its count to zero. A zero here is not an empty recording.
   For this run we read the first 16 KiB for FLAC seek tables and
   used the same first 42 bytes for the audit.
3. [source.py](source.py) reads only complete FLAC frames spanning
   each cut and checks the 42-byte header and decoded PCM. Worker
   count is optional. This run used the new F ranges and our
   existing [#5142](../neither-day/README.md) cache for R. To
   reuse it, set `BLAKE_CLIPS` to the folder of .clip files.
   With no cache the script retrieves both panels. For parallel
   staging one may measure R and F separately by appending their
   letter to the command, then concatenate their data rows in F,R
   order under one header as marks.csv in the working directory.
   [marks.csv](marks.csv) contains SHA-256 for interleaved signed
   little-endian int32 audio, the detection count and SHA-256 for
   ordered signed little-endian int64 times on the common clock.
   Work files contain detector times, directions and raw delay fits.
4. [propose.py](propose.py) checks these times. [flow.csv](flow.csv)
   counts individual histories, cross-recorder pairs ending within
   two seconds, aligned matches, accepted histories and issued
   searches. [proposals.csv](proposals.csv) lists t0–t4 and w0–w4,
   summed absolute residual after aligning the last samples, the
   witness's next mark and proposed centers. Times are integer
   samples at 16 kHz from the start of the **target** cut. A blank
   next_w means abstain. Keep a local median probe in those cases.
5. [listen.py](listen.py) requires the exact frozen table.
   [hits.csv](hits.csv) records one row per window. Delta is peak
   minus center. Ratio, low and top give peak power relative to
   background, minimum side correlation and correlation to channel
   four, rounded after scoring. Clip flags clipping. Below means
   the entire window was at or below the detector power threshold.
   Near means an ordinary mark in ±64, nearest gives the closest
   one even if outside. [withheld.csv](withheld.csv) gives the first
   target mark in the original direction 2400–19200 samples later
   when present, queried only after proposals were frozen.
6. [verify.py](verify.py) independently rebuilds the matches,
   proposal choices, held times, peaks, flags and outcomes. It
   shares the detector, decoded sound, filter and noise traces.
   Compare its printed counts to the quick replay. All replays must
   stop on changed inputs or disagreement. Expect 1,387 histories
   and 9,755 windows including one median search per abstention.
7. [diagnose.py](diagnose.py), added after scoring, adapts
   [the #4624 gate trace](../across-the-gap/gates.py). For the
   121 cases without ordinary marks it records the first stage
   leaving no candidate in the transfer window, then finds the
   nearest ordinary mark to the selected beam peak, earlier on
   ties. [stages.csv](stages.csv) gives closest minus peak in
   samples. Power, local maximum, peak spacing, raw fit usability,
   calibrated direction and SNR, then centroid follow the same
   detector. For raw fit rejection R, N and C indicate that all
   candidates failed residual, norm or minimum correlation
   respectively. These are diagnostics only.

## Source and roles

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI. Follow [access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Only derived tables and code here. Credit @lemonleks for inventory,
@abarsegov for lander, @wargoblin for overlap work and @eugeneasib
for [#3835](../ble-label-coverage/README.md). This uses the
[#4624 probe](../across-the-gap/probe.py), the [#5142 decoder](../neither-day/rebuild.py)
and adapts [#5224](https://github.com/Serouce/whales2human/tree/9c64d31eb1d303f9d961e689e749c87a76b25909/experiments/beyond-five).
@Serouce is accountable. OpenAI Codex designed, ran and independently
recounted the measurements.
