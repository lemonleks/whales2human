# A waveform check beyond the last matched mark

[Result](../../theories/current/beyond-five.md) ·
[First plan](https://github.com/Serouce/whales2human/blob/a56082ca46e4c83d86d9ae55edbdebd9744c8adc/experiments/beyond-five/plan.md) ·
[Locked windows and scoring code](https://github.com/Serouce/whales2human/tree/c3fa0e26ce290b83178a3f55dc76be1dc8079242/experiments/beyond-five)

After five matched marks, use the first suitable interval on another
buoy to point to one small search window on the target. There is no
later target flank in the match. The [plan](plan.md) contains the
constants, eligibility, scoring and two decisions.

## From the tables

At the repository root, with Python and NumPy and assertions on, run

```sh
python -I experiments/beyond-five/score.py
python -I experiments/beyond-five/score.py --days
```

* [score.py](score.py) should print 21 abstentions, 4 local median
  hits on these and 66 issues across 12 dates. Transfer, last,
  median, mean, linear trend, mirror, earlier, later and reversed
  direction should give 63, 19, 17, 22, 18, 10, 3, 3 and 0.
  Expect `held` for all proposals. The subset with no ordinary
  mark has counts 7, 1, 2, 3, 1, 1, 2, 1 and 0 on 8 cases,
  `inconclusive`. The second command prints [by-day.csv](by-day.csv).
* [flow.csv](flow.csv) includes all 32 cuts. The view ID without its
  final buoy letter names a cut. Histories count individual sequences.
  Next come pairs within two seconds, aligned pairs, pairs passing
  the distance screen, histories kept across all buoy choices and
  searches issued. [proposals.csv](proposals.csv) gives absolute
  sample numbers from the start of each slice at 16 kHz. t0–t4 and
  w0–w4 are target and witness times. Residual sums the absolute
  errors after alignment. Blank next_w means abstain. In that case
  record only the local median. Early and late shift by 120 ms,
  reverse changes the direction at the transfer time.
* [hits.csv](hits.csv) uses (target, t4, method) as key. Delta is
  winning peak minus search center in samples. Ratio, low and top
  are the energy ratio, minimum side correlation and Top correlation,
  rounded after deciding the hit. Clip flags clipping, below flags
  an entire window at or below the usual detector power gate, near
  flags any ordinary mark within the window, in any direction.
  Excess in metres is the travel distance minus receiver separation,
  maximum over five times in proposals, sixth peak only in hits.
  A positive excess can flag a timing inconsistency.
* [edges.csv](edges.csv), **after scoring**, locates the closest
  ordinary detection to each transfer center among the eight cases
  without marks in the six main windows. Break distance ties by
  earlier time. Report its signed offset from center and beam peak.
  Count other buoys in the cut with at least one compatible five-mark
  history using the same time, alignment and geometry rules against
  this target, irrespective of letter. No selection or score changes.

## Rebuild from recordings

Tested with Python 3.12.10, NumPy 2.5.3 and SciPy 1.18.1 on a
little-endian system. Use one BLAS thread and keep work directories
outside the checkout. Allow about 8 GB for converted recordings and
space for temporary data. A fresh run needs access to the public ETH
files and downloads many GB of compressed audio. For our run the
verified converted audio and 1 Hz position slices from
[#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213) were already local.
We did not redownload the archive. No manual event selection.

```sh
python -I experiments/beyond-five/test.py
python -I experiments/beyond-five/source.py ../sound ../measurements
python -I experiments/beyond-five/propose.py ../measurements
python -I experiments/beyond-five/listen.py ../sound ../measurements
python -I experiments/beyond-five/verify.py ../measurements ../sound
python -I experiments/beyond-five/edges.py ../measurements
```

1. [test.py](test.py) checks timing limits, altering the target's
   future, abstaining, geometry and overlap. [source.py](source.py)
   checks [input hashes](inputs.sha256) relative to `experiments`
   with LF endings for text. It derives [views.csv](views.csv) from
   [P](../third-buoy/slices.csv), [U](../third-buoy/supplement/slices.csv)
   and [T](../tie-break/views.csv) with [T receipts](../tie-break/audio.csv).
   Caches use ID.npy for converted waveforms and ID-xyz.npy for U/T
   tracks. Missing files use the [T-5099 reader](../tie-break/rebuild.py)
   and [T-4664 range code](../third-buoy/ranges.py). A changed digest
   must stop the replay.
2. Archive names and hashes identify the source files. Raw hashes
   cover the selected four little-endian float32 100 kHz channels,
   Top,A,B,C, and converted hashes cover A,B,C,Top after resampling
   and scaling. Use [P positions](../third-buoy/paths.py) or byte
   offsets and digests from the [U](../third-buoy/supplement/tracks.csv)
   and [T](../tie-break/tracks.csv) ledgers. The program rebuilds
   [marks.csv](marks.csv), counts and SHA-256 of ordered little-endian
   signed int64 sample numbers. Expect 121 views and 44,587 marks.
3. [propose.py](propose.py) reconstructs 87 rows.
   [listen.py](listen.py) uses [pulse.py](../third-buoy/pulse.py)
   on the verified target recordings. Compare 615 search rows,
   including 21 local-only searches. Each script checks its output
   against the committed table. [verify.py](verify.py) enumerates
   the histories independently and checks every center, peak,
   ordinary detection flag and hit. It shares detected marks,
   filtered audio and noise traces. [edges.py](edges.py) reproduces
   the eight later diagnostics.

## Credit and terms

[S09](../../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues,
[WhaleSonic, hydrophone array recordings of cetaceans in northern Norway, 2023–2024](https://doi.org/10.3929/ethz-b-000722140),
ETH Zürich (2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Derived timings and scores only. Credit @rskvazh for the
[#2110 tracks](../s09-wideband-rows/README.md) and @raphaelorlev
for [#4710](../../theories/failed/buoy-votes.md) and the separate
[warning test](https://github.com/DenisSergeevitch/whales2human/pull/4908). Adapted measurement code
from [#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213) and [#4664](../third-buoy/plan.md).
OpenAI Codex designed, implemented and verified this analysis for
@Serouce. The independent calculation is a code check on shared inputs.
