# T-5354 · Timing of a quiet middle click

[Result](../../theories/failed/quiet-midpoint.md) · [Plan](plan.md)
· [Daily sums](daily.csv) · [Hashes](inputs.sha256) · [#5354](https://github.com/DenisSergeevitch/whales2human/pull/5354)

## Replay from the repository root

With Python 3.12.13 and NumPy 2.6.0, run
`python3 -I experiments/quiet-midpoint/replay.py`.
Expect −7.54609 and −7.36568 ms on all tracks, −12.05703 and
−12.88953 ms on loud tracks, then RETIRE.

## Rebuild and check every match

University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
ADEON team and NOAA NCEI. See [SADEON and terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Use the [T-2986 tables](../../tools/whale-minutes.md) and
[click release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
by @lemonleks using @abarsegov's methods, accessed 31 December 2026.
Separate redistribution terms unclear. Keep downloads and cases outside
the checkout. No manual selections or raw audio processing.

Add PyArrow 27.0.0 and DuckDB 2.0.1 to the replay environment.

```sh
E=experiments/quiet-midpoint
D=$(mktemp -d)
url=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for site in WIL2018-504 HAT2019-378; do
  curl -fsSL "$url/$site.parquet" -o "$D/$site.parquet"
done
python3 -I "$E/score.py" "$D"
cmp "$D/daily.csv" "$E/daily.csv"
python3 -I "$E/check.py" "$D"
```

The scorer checks SHA-256 first. The independent SQL implementation
rebuilds the triples with window functions and ranks controls by time.
It compares both directions including multiplicity and unmatched dips.
Expect 245 and 198 dips, 89 and 52 in the loud repeat, with the same
four date-weighted differences as above. The 584 rows include repeat
views. This recount checks the calculation on the same data.

After scoring we added the checksum of beats.csv.gz to check the
[propeller warning](../../tools/whale-minutes.md#some-are-the-propeller-of-a-ship)
from [#5228](https://github.com/DenisSergeevitch/whales2human/pull/5228).
All five flagged Wilmington and two Hatteras tracks already fail uneven
<10. Excluding them leaves the pulse share ≥15% on every sperm day.
No change to the score or rules.

## Counts in selection order

| Stage | Wilmington | Cape Hatteras |
| --- | ---: | ---: |
| Listed files | 950 | 9,824 |
| Excluded midnight / day / fit / slow | 11 / 716 / 0 / 0 | 0 / 8,474 / 757 / 1 |
| Tracks failing steady or uneven on remaining files | 4 | 21 |
| Files without a qualifying track | 132 | 462 |
| Retained files / tracks | 91 / 117 | 130 / 155 |
| Assigned non-echo marks | 40,422 | 39,080 |
| Triples excluded by gaps / other level | 15,535 / 6,279 | 14,859 / 5,079 |
| Possible controls | 18,129 | 18,634 |
| Dips matched / unmatched | 189 / 56 | 154 / 44 |
| Contributing files / tracks / distinct controls | 40 / 47 / 177 | 51 / 53 / 147 |
| Loud repeat files / tracks / marks | 38 / 48 / 15,941 | 23 / 27 / 7,201 |
| Loud excluded gaps / other level | 5,671 / 2,346 | 2,395 / 1,191 |
| Loud controls / matched dips / unmatched | 7,739 / 58 / 31 | 3,509 / 47 / 5 |

The first and last mark of a track cannot be centres. No inference
about missing clicks. In cases.csv, t and u are dip and control sample
numbers from file start, x and y their raw midpoint residuals in half
samples (32 per ms). Missing u and y mean no match. In daily.csv,
dip and control are sums of clipped residuals in those units. The raw
columns omit clipping and the abs columns sum clipped magnitudes.
Later and tied compare clipped residuals. Days with only misses have
zero pairs and no vote. Dates with no dips are absent.
