# Will the matcher abstain when neither recording belongs?

30 December 2026 · @Serouce with OpenAI Codex

The test uses three recordings made on different dates. Both
alternatives can already place the same visible middle mark within
4 ms. A constant delay check rejects both in 1,263 comparisons.
**An extra interval still selects one 391 times.** Both candidates
come from 2020, all targets from 2018 or 2019. The shifted checks
make 23 and 29 choices. This is a deliberately difficult comparison.

[Plan](plan.md) · [First commit](https://github.com/Serouce/whales2human/blob/51346f6523176c0fb397a52136cb4adcf204975f/experiments/neither-day/plan.md) ·
[Implementation before scoring](https://github.com/Serouce/whales2human/tree/a8630634b46391cbf35b063a96eb102a956c07df/experiments/neither-day) ·
[Question and limits](../../theories/current/neither-day.md)

## Recount without audio

From the repository root with Python and NumPy, leave assertions enabled.

```sh
python -I experiments/neither-day/score.py
python -I experiments/neither-day/score.py --days
python -I experiments/neither-day/score.py --labels
```

Expected primary lines, rounded to three decimals for percentages.

```text
n base combined early late both smaller veto
E first all 1292 29 420 52 58 65 1271 29
  rejected 1263 0 391 23 29 36 1242 0
  passed 0 0 0 0 0 0 0 0
dates 48 32
percent selected, excess over best shift [30.958 28.662]
empty draws 0 empty deletions 0
delete one range [29.138 26.638] [32.529 30.22 ]
central 95% [22.472 18.862] [39.479 37.217]
held
```

* [views.csv](views.csv) assigns a UTC date and sample origin to
  every clip. E is a new target, F a wrong year. T and S are paired
  2019 target and simultaneous views with matching numeric suffixes.
  The prior column marks reuse across panels, including #5087's
  alternative bank. [audio.csv](audio.csv) gives SHA-256 of the
  42-byte header and of each decoded cut, plus detector counts.
* [flow.csv](flow.csv) counts marks, regular trains, clean trains,
  unique middles and unique simultaneous links per target file.
  The last count is before intersection with visible target trains.
  Eligible means ready to search. Any and two refer to available
  alternatives on one or more and two or more dates. Common and
  both refer to sides shared by all views in the first comparison.
* [cases.csv.gz](cases.csv.gz) has 5,790 derived rows. One per
  target middle and ordering with two alternatives, including
  missing sides. Each view contributes its key, five 16 kHz sample
  times and two distances to the closest eligible outside marks.
  Blank means missing. For each witness subtract the target clock
  difference at a from the differences at p,b,n. Take the largest
  absolute remainder. A unique result ≤22 wins. On ties compare
  outside distances against the target, within 96 on any common side.
  Require a unique pass again. Decompressed SHA-256 with LF endings
  `b0b7620cf8cf9d997ec633fc9db7c2fa15b2f1f512561c7c464135fc02abc486`.
* [score.py](score.py) prints decisions per rule. On T each matrix
  has rows S, F1, abstention against F1. Its two columns are any
  choice or abstention once F2 replaces S. The word "held" tests
  the predicted excess of errors in E. [by-day.csv](by-day.csv)
  is the output of `--days`. Base and combined count all first
  comparisons with a common side and two wrong dates. Added,
  early, late, both and agreement count selections among double
  rejections only. Zero common means no opportunity.
* Two checks added after scoring. Agreement keeps a decision only
  if the original and two-sided rules select the same recording.
  `--labels` additionally verifies [days.csv](../whale-minutes/days.csv)
  and restricts existing E pairs to three dates tagged sperm on
  their respective devices. Expect 268 additional choices in 855
  double rejections. No refitting or new search.

## Rebuild from sound

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team, *ADEON Raw Passive Acoustic
Data*, NOAA NCEI, [DOI](https://doi.org/10.25921/0ysj-0c90).
Read [archive access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data)
before downloading. Public NOAA mirror, BLE 16 kHz four-channel
FLAC only. No audio or extracted waveforms included here.

Tested with Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1 and
libsndfile 1.2.2. Set `SNDFILE_LIB` to the installed shared library
if auto-detection fails. Use a fresh directory outside the repository.
Allow about 6 GB for local files. The optional worker count defaults
to one. We used three separate processes with BLAS threads set to one.

```sh
python -I experiments/neither-day/test.py
python -I experiments/neither-day/rebuild.py ../neither-out 3
python -I experiments/neither-day/match.py ../neither-out
python -I experiments/neither-day/verify.py ../neither-out
```

1. [test.py](test.py) covers exact limits, competing marks,
   date separation, missing sides, shifts and abstention.
2. [rebuild.py](rebuild.py) checks [input versions](inputs.sha256)
   relative to experiments, using LF for text, original gzip bytes
   otherwise. It builds the roster anew, fetches seek-aligned
   ranges of missing clips and checks headers and decoded samples.
   It reuses the [#4624 decoder](../across-the-gap/audio.py)
   and [detector](../across-the-gap/links.py). Expect 624 clips,
   849,926 retained marks. The checks cover the cuts, not whole files.
3. [match.py](match.py) reruns selection with a three-coordinate
   index. It writes and compares the complete 253 flow and 5,790
   case rows. [verify.py](verify.py) instead scans by the preceding
   spacing, reconstructs trains, simultaneous uniqueness, alternatives,
   sides and choices directly from the same marks without importing
   the matcher or scorer. Expect 57,291 alternative trains, 5,790
   identical rows and 1,263 trials with 391, 23, 29 decisions.
   This shares detection and the source with the first calculation.
   No manual labels or listening decisions are required.

OpenAI Codex designed, implemented and reran both calculations for
@Serouce. We also compared each of the 561 reused cuts and its
detected times, directions and delay vectors to earlier local runs.
All matched. No independent human adjudication.
