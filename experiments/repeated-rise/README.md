# Recounting codas before a rise forecast

[T-5480 follow-up](../../theories/failed/repeated-rise.md) · [#5568](https://github.com/DenisSergeevitch/whales2human/pull/5568)
· @AlexandrYZ with OpenAI Codex · 1 January 2027
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/a08a3e73643a8bf3e03a9b0dddba32e7b277da3c/experiments/repeated-rise/plan.md)

Exploratory audit. Codex chose the test, implemented two calculations
and checked the comparisons. No changes to the rules after scoring.

## Replay

Use Python 3.9+ standard library from the repository root. Set
`CALLS` to the external
[retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
No manual selection. Leave assertion checks enabled.

```sh
python3 -IB experiments/repeated-rise/test.py
python3 -IB experiments/repeated-rise/score.py "$CALLS" | diff -u experiments/repeated-rise/results.txt -
python3 -IB experiments/repeated-rise/check.py "$CALLS"
```

Expect synthetic checks passed, empty diff and 194 verified forecasts,
74 changes. In [results.txt](results.txt), R targets repeated ends, H
leaves history unchanged, A targets any end, L targets repeats a minute
earlier and G adjusts every probability. The last table lists all R
changes. Side 1 means rise, −1 deeper, 0 neither. Join tag and seconds
divided by ten to [the parent cases](../rise-clock/results.txt) for
all unchanged forecasts and misses. The prior flag always describes
the nominal parent timing, including in the stress rows.

For selected cases with history probability p and binary outcome y,
reducing p by fraction d saves 2dp(p−y) − d²p² in squared error.
[score.py](score.py) sums the coefficients with exact rational weights.
Dividing each difference in savings by positive d leaves a linear
inequality. Intersect the four intervals, then intersect across all
challenges. Bounds in the output are rounded to eight decimals.
[check.py](check.py) independently assigns ends by ceiling division,
compares every changed row and directly averages squared errors. It
recovers the two decisive boundaries from errors at half and full
reduction. [test.py](test.py) includes a synthetic joint win.

## Sources and exclusions

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale
  Project recordings via Assayag, Gero, Paradise and Diamant (2026).
  Use labels, end times and the click count screen. Separate data terms
  unclear, link only. Exclude [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
  lines from @sergey-nechaev. Check [external](../rise-clock/inputs.sha256)
  and [repository](../rise-clock/repo.sha256) pins for the files used,
  including [shared marks](../../tools/shared-clicks.csv) and
  [duplicate views](../../tools/coda-pairs.csv).
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024),
  Mendeley v2, CC BY 4.0. Only through @khakhulin's [#5480](../rise-clock/README.md)
  case table, including pressure outcomes and date-held-out forecasts.
  Its [accounting](../rise-clock/README.md#accounting) documents 37,560
  starting ticks, 194 retained on nine tags, zero lost follow-ups.
  The [plan](plan.md) lists all ten screened tags, dates, file version,
  timing and known faults. No further exclusions in the main audit.
  We did not rebuild pressure traces or refit models.
