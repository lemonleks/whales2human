# T-5356 · Reproduce five-click train loss

[Result](../../theories/current/train-loss.md) · [Plan](plan.md)
· [Input versions](inputs.csv) · [Daily counts](daily.csv)

From the root with Python 3.12.13 and NumPy 2.6.0, run

```sh
python3 -I experiments/train-loss/replay.py
```

Expect +2.7109 and +1.2719 percentage points, then INCONCLUSIVE.
Each row in daily.csv describes 48 trains. The five miss columns count
misses at each position. Blank counts seconds with five misses.
Existing counts target frames marked before addition, already in
the misses. The last column sums the products of the five miss counts
within six consecutive eight-second blocks. Divide by 6 × 8⁵ for
their mean expected blank fraction. The printed weekly contrasts are
chronological. All weeks have seven dates.

## From the recordings

Use [NOAA ONMS and U.S. Navy SanctSound](https://doi.org/10.25921/saca-sp25),
NOAA NCEI, accessed 31 December 2026. HI01_01, chief scientist Eden
Zang ([S5316H](../../SOURCES.md#s5316h-sanctsound-hawaii)), and SB01_09,
chief scientist Timothy Rowell ([S5356S](../../SOURCES.md#s5356s-sanctsound-stellwagen-bank)).
Public archive, separate redistribution terms unclear. Keep audio
and per-second outcomes outside the checkout. No manual decisions.
Add SoundFile 0.14.0 and SciPy 1.18.1. Allow 672 MiB for the prefixes.

```sh
E=experiments/train-loss
D=$(mktemp -d)
python3 -I "$E/fetch.py" "$D"
python3 -I "$E/score.py" "$D"
python3 -I "$E/daily.py" "$D/misses.csv" > "$D/daily.csv"
cmp "$E/daily.csv" "$D/daily.csv"
python3 -I "$E/check.py" "$D"
```

The fetcher checks generations and [prefix hashes](prefix.sha256).
The scorer checks hashes again and rejects duplicate decoded excerpts.
In each external masks field, read two hexadecimal digits per second,
starting at second zero. Bit zero means the first pulse was missed,
bit four the fifth. A value of 1f means all five were missed.

The independent check reads integer PCM, applies a full complex FFT
with conjugate symmetry, projects frames onto sines and cosines and
checks each decision and daily sum. Expect 616 and 1,662 blank trains
in Hawaii and 67 and 41 at Stellwagen at +8 dB, recorded then randomized.
The reason counts are a post-score diagnostic. The first report stopped
printing Hawaii intervals when the strong control failed. We now show
the descriptive estimates even on that failure. No change to eligibility,
thresholds, forecasts or verdict.

The updated ledger listed [T-5316](../../theories/failed/hawaii-week.md)
before scoring. It inspected headers on the Hawaii deployment in
November 2018, outside the December–January sample. No matching audio
use was found. Other SanctSound work includes recordings with incomplete
public locators, so archive-wide novelty cannot be guaranteed. The
two scored groups cannot be views of the same encounters. Both sets
of dates are spent for this comparison.
