# T-5480 · Forecasting a two-metre rise every ten seconds

[Result and limits](../../theories/failed/rise-clock.md) · [Plan](plan.md)
· [#5480](https://github.com/DenisSergeevitch/whales2human/pull/5480)
· @khakhulin with OpenAI Codex · 1 January 2027.

[First commit](https://github.com/khakhulin/whales2human/commit/51838878dbd9816b4a20aa4c7a3f1950595808b8)
before scoring. Exploratory on six reused dates. Codex designed, coded
and checked both implementations. No manual selection or independent
biological replication. The earlier [listener work](../../theories/current/listener-summary.md)
and the coverage check are disclosed in the plan.

## Replay from the repository root

Tested with Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Set `D` to a
directory containing the 11 files in [inputs.sha256](inputs.sha256)
under `S06/` and `S19A/`. Use [these repository versions](repo.sha256)
from this revision. Both programs check the hashes. The only downloads
needed are the original archives, outside the repository.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/rise-clock/test.py
python3 -IB experiments/rise-clock/forecast.py "$D" | diff -u experiments/rise-clock/results.txt -
python3 -IB experiments/rise-clock/audit.py "$D" experiments/rise-clock/results.txt | diff -u experiments/rise-clock/audit.txt -
```

Expect five tests and empty diffs. [clockdata.py](clockdata.py) rebuilds
the grid and checks the 37 earlier start-selected lines, directions and
pre-click decisions against [#5417](../rise-prefix/reissue.txt).
[forecast.py](forecast.py) fits penalized logistic models by Newton steps.
[audit.py](audit.py) reads the archives separately, uses the pressure
fault table, assigns marks by ceiling division, counts consecutive
readings and fits via BFGS. It checks all 194 keys, cue flags and outcomes,
and all 582 main B, C and L probabilities to 0.0000002. Compare the
[day and deletion scores](audit.txt) to [the main run](results.txt).
The audit also tabulates the planned 50% decisions by mark after scoring.
No model, threshold or eligibility rule changed after scoring.

## Accounting

Of 3,933 entries, 233 failed label, count or suspect-row checks and
821 more were outside the ten tags. The 2,879 remaining entries supply
both recent marks and history. Of 37,560 grid ticks, 8,148 lacked usable
history, 23,083 failed the depth band, 4,061 exceeded the allowed range
and 2,074 had no eligible entry in the preceding five minutes ending
ten seconds before issue. Nine tags contributed, 078c had no qualifying
ticks. Neither cue class lost follow-up in any run.

I, P, A, B, C and L in the output denote the fitted constant, pressure,
pressure plus acceleration, full history, history plus recent other mark
and history plus older other mark. P+C adds just the recent other mark to
pressure. Positive B−C favours the recent mark. All scores weight dates
equally after averaging within tag and then within date. Subsets renormalize
those weights. The 60-second comparison shares a bin with the history
counts, so it is an imperfect control for activity.

Time shifts change the listed start and end together. Among the 193
ticks shared across the three clocks, shifting earlier changed two flags
and shifting later changed four. Removing 980 entries with shared marks
or views dropped 69 ticks and changed six flags among 125 retained.
On those 125, refitting with original labels gave B 0.206492 and C
0.210346, against 0.264114 and 0.264777 after removal. Filtering changes
the sample, history and training. It cannot identify true senders.

Each case gives tag, time in ten-second units from tag zero, other mark,
first crossing (+1 up, −1 down, 0 neither), low gain at both movement
checks, half-metre gain just before the earliest marked onset (0 also
when unmarked), held-out probabilities and weighted B−C contribution.
A mark is an archive classification. Processing, overlap or later
annotation decisions could influence it. We use the tag's `A` channel,
with no estimate of the animal's heading or pitch. See [drift](../../discoveries/drifting-posture.md)
and [pressure, end and axis faults](../../tools/s06.md).

## Credits and terms

- [S19A](../../SOURCES.md#s19a-retagged-deployment). Dominica Sperm
  Whale Project recordings reannotated by Maor Assayag, Shane Gero,
  Orr Paradise and Roee Diamant, [2026](https://doi.org/10.1080/09524622.2026.2684665).
  [Original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate data licence unclear. Link only.
- [S06](../../SOURCES.md#s06-depth-and-posture). Ellen Jacobs, Shane Gero,
  Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter
  and Peter Teglberg Madsen, *The active space of sperm whale codas*,
  [Mendeley Data v2, 2024](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Derived movement features, crossings and forecasts only.
- [S5064R](../../SOURCES.md#s5064r-s19a-repair-list), @sergey-nechaev,
  exclusions only. [Deployment boundaries](../behaviour-labels/deployments.csv)
  and [faults](../pressure-faults/faults.csv) from @sergey-nechaev and
  contributors, [reader](../../tools/s06.py) by @Danikanik. See [marks](../../tools/shared-clicks.csv)
  and [views](../../tools/coda-pairs.md). Builds on @a-sido's
  [manifest](../still-listener-coda/plan.md), @stanislavliepa's
  [stillness screen](../still-bouts/README.md), @ivan-magda's
  [label comparison](../still-median/README.md) and @TeaOwl's
  [pre-click check](../rise-prefix/README.md).
