# Which earlier tracks matter for click pace?

[T-5128 · result](../../theories/failed/pace-labels.md) ·
[#5128](https://github.com/DenisSergeevitch/whales2human/pull/5128)
· 30 December 2026 · @khakhulin with OpenAI Codex

## Replay

From the repository root with Python 3.12.14 and NumPy 2.3.5 as tested.
No download, manual annotations or additional packages. Keep assertions
enabled. The hashes are relative to `experiments/whale-minutes/`. Each
program with archival inputs verifies those files first.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd experiments/pace-labels
python3 -IB test.py
python3 -IB score.py | diff -u results.txt -
python3 -IB local.py | diff -u local.txt -
python3 -IB audit.py | diff -u audit.txt -
```

Six tests should pass and the three comparisons should print nothing.
The [earlier recount](../own-other-adeon/second.py) is separately
replayable from this same directory with
`python3 -IB ../own-other-adeon/second.py | diff -u ../own-other-adeon/second.txt -`.
The new calculations use the published tables directly.

## What to verify

1. [First plan](https://github.com/khakhulin/whales2human/blob/cb283a185762efc8fb02c9e80e195f26833250c8/experiments/pace-labels/plan.md)
   and [implementation note](plan.md) before scoring. The note briefly
   replaced the file in `8b0feb4b`. The full original plus note was
   restored at `769cbc05` before computing the new scores.
2. [rows.py](rows.py) reconstructs the corrected [T-4429 comparison](../own-other-adeon/plan.md),
   then removes its two-sided centring. [score.py](score.py) fits on other
   weeks or the other archive. The outcome is hidden log interval, conditional
   on the later track's quality and matching features. The squared error is
   in units of (100 × log interval ratio)². A gain is a reduction in that
   mean loss. A gain of one is not a one-percent change.
3. [First scores](results.txt) at `e3d80965`. Expect slopes +0.506 and
   +0.170 on 501 ADEON tracks, 61 recorder-weeks. The new split pools
   all instruments on a UTC date and thus has 48 weeks. Mean gain from
   revealing the selection is +0.876894 on those targets and −9.021238
   on 384 Gulf targets. The last table has one row per target date,
   with the count, number with a choice, four mean losses and the gain.
   A bootstrap draw resamples held-out weeks jointly for the models.
   It does not refit or assume each repeated track is another whale.
4. [Local comparison](local-plan.md) planned at `e5a1b64f` after seeing
   that result. [local.py](local.py) refits within each archive and
   checks the mean over all earlier tracks. Expect [−1.620978](local.txt)
   for the Gulf contrast using local training.
5. [audit.py](audit.py) builds the primary panels independently before
   importing the main programs. It uses separate UTC parsing, candidate
   lists, inclusion probabilities and centred normal equations on O, M
   and F in place of least squares on O, M and F−M. It checks keys,
   inputs, dates and case losses. Agreement within 1e−7 for each of
   the four model losses is required. [Output](audit.txt). The local
   anonymous mean comparison is also recomputed. This second implementation
   was written by the same agent, with no independent analyst claimed.

## Credits, shared recordings and terms

* [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
  University of New Hampshire and JASCO Applied Sciences (2020),
  *ADEON Raw Passive Acoustic Data*, ADEON team, NOAA NCEI,
  [10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90).
  [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New
  Hampshire and JASCO Applied Sciences (2025), *AEON Raw Passive Acoustic
  Data*, NOAA NCEI, [10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12).
  Respect archive access and citation terms. AEON requests attribution,
  with no warranty. No original recordings or external data republished.
* [T-2986](../../tools/whale-minutes.md) by @lemonleks using @abarsegov's
  tracking work. [64 files](inputs.sha256) at `26537f3b`, comprising
  31 pairs of recording and track tables, the day classifications and
  the [half-click checks](../whale-minutes/strict.md). The first panel
  shares the [T-4429](../../theories/current/own-other-adeon.md) recordings
  and uses its corrected six-decimal spacing comparisons. The second
  shares Gulf material with [T-2310](../../discoveries/own-pace.md),
  [T-2930](../../theories/failed/forward-pace.md) and
  [#5059](../../theories/failed/pace-weight.md). Their different tables,
  signatures and follow-up rules give different denominators. This is
  a transfer between reused archives, without new field observations.
* Dates with targets run from 25 November 2018 to 11 December 2020 and
  17 May 2022 to 11 December 2024 respectively. History can cross
  midnight. Simultaneous Blake views stay together. The Gulf panel
  comprises the three entrance series and AE22023-705. No tag, animal
  or direction is linked across recorders. Echoes, aliases, bearing
  error, co-occurring species and uneven audibility remain plausible.
  We compare paces in completed files with no arrival-time inference.
  The [plan](plan.md) records the clock, assignment, coverage checks,
  known equipment problems and exclusions. Missing detections are
  never scored as silence.
