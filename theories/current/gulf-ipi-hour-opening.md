# T-5152 · Does the hour-opening screen change the Gulf of Maine seasonal pulse-spacing contrast?

2026-12-31 · @SeiOkami with Codex · [#5272](https://github.com/DenisSergeevitch/whales2human/pull/5272). Follow-up to [#5152](https://github.com/DenisSergeevitch/whales2human/pull/5152).

**The size of the opening-file effect stays open.** On 553 matched Northeast Channel hours, August–October pulse spacing was 0.473 ms shorter than in other months in the file used to decide whether to process the hour. The estimate for the later files was 0.248 ms shorter, with a 95% week interval from −0.598 to +0.098 ms. The difference was −0.225 ms (95% week interval −0.432 to −0.025). The estimate fell short of the planned −0.25 ms threshold, and the interval includes that threshold.

[The plan](../../experiments/recheck-gulf-ipi-hour-opening/plan.md) fixes the units and decision. The opening file supplied the first 45 seconds for the original search for hunting clicks. The follow-up files started about 20 and 40 minutes later. The comparison uses medians of qualified track readings within files and weights dates equally within weeks and weeks equally within each deployment and period. The two deployments contribute equally.

| Deployment | Aug–Oct matched / opportunities | Nov–Jul matched / opportunities | Opening contrast, ms | Later contrast, ms | Difference, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023 | 229 / 568 | 103 / 342 | −0.160 | −0.012 | −0.148 |
| 2024 | 107 / 333 | 114 / 442 | −0.786 | −0.484 | −0.301 |
| Equal deployment mean | | | −0.473 | −0.248 | −0.225 |

### Seasonal contrasts in each file position

Following [@Beefeater84's review](https://github.com/DenisSergeevitch/whales2human/pull/5272#issuecomment-8250498728), we added separate 95% week intervals after scoring. The main reading in later files is compatible with zero seasonal difference. The stricter reading on a smaller set of hours stays below zero. These two readings differ in both the spacing rule and which hours qualify.

| Reading and deployments | Hours | Opening, ms | Later, ms | Opening minus later, ms |
| --- | ---: | ---: | ---: | ---: |
| Tallest peak, 2023 and 2024 | 553 | −0.473 [−0.800, −0.147] | −0.248 [−0.598, +0.098] | −0.225 [−0.432, −0.025] |
| Strict, 2023 and 2024 | 236 | −0.643 [−1.016, −0.255] | −0.531 [−0.882, −0.174] | −0.112 [−0.366, +0.125] |
| Tallest peak, 2022 development data | 373 | −0.429 [−0.769, −0.060] | −0.640 [−0.966, −0.323] | +0.210 [−0.215, +0.696] |
| Tallest peak, all three deployments | 926 | −0.458 [−0.703, −0.205] | −0.379 [−0.635, −0.120] | −0.080 [−0.280, +0.130] |

The development deployment points in the opposite direction. Including it with equal deployment weights is exploratory. The planned decision still uses the paired difference in the first row. Weeks are resampled within deployment and period with both positions kept together. Each row uses 20,000 draws from seed 5152. A second calculation from the 8,688 file positions reproduced all endpoints to four decimal places.

Among August–October opportunities, 501 of 901 had a readable opening and 500 a readable later file, with 336 in both sets. In the other months, the respective counts were 337 and 340 of 784, with 217 in both sets. The [full output](../../experiments/recheck-gulf-ipi-hour-opening/results.txt) lists missing patterns and exclusions by position. Requiring a reading in all three files gives −0.312 ms on 220 hours. The stricter T-2310 reading gives −0.112 ms on 236 hours. The 2022 development deployment gives +0.210 ms. Omitting one week at a time gives −0.261 to −0.172 ms in the primary comparison. An independent SQL implementation recovered every file position and both readings, and gave the same point estimates and counts.

The opening file's first 45 seconds selected the entire hour, so both arms reflect that selection. Shorter readings in later files can survive selection or reflect acoustic conditions in those hours. The recorder does not identify whales across files, and the analysis cannot recover readings from unprocessed hours. A systematic sample of all three file positions, scored regardless of the opening clicks, could test what the hourly screen changes.

## Reproduce

From the worktree root with Python 3.11+ and Git history containing the fixed input commit named in the plan:

```sh
python -I -B experiments/recheck-gulf-ipi-hour-opening/score.py
python -I -B experiments/recheck-gulf-ipi-hour-opening/verify.py
python -I -B experiments/recheck-gulf-ipi-hour-opening/score.py --examples
```

For the added intervals, run this Python block from the same root. Each group prints opening, later and paired difference in that order.

```python
import runpy,random
from statistics import fmean
src = runpy.run_path('experiments/recheck-gulf-ipi-hour-opening/score.py')
cases = list(src['opportunities']())
for mode, years in [('tallest', ('2023', '2024')), ('strict', ('2023', '2024')),
                    ('tallest', ('2022',)), ('tallest', ('2022','2023','2024'))]:
    weeks, counts = src['by_week'](cases, mode)
    strata = [list(weeks[y, g].values()) for y in years for g in ('Aug-Oct', 'Nov-Jul')]
    rng = random.Random(5152)
    rows = []
    for _ in range(20_000):
        sample = [rng.choices(s, k=len(s)) for s in strata]
        rows.append([fmean(fmean(row[j] for row in a) - fmean(row[j] for row in b)
                           for a, b in zip(sample[::2], sample[1::2])) for j in range(3)])
    point = src['contrasts'](weeks, years)
    print(mode, years, sum(c for (y, g), c in counts.items() if y in years))
    for j, col in enumerate(zip(*rows)):
        x = sorted(col)
        print('%+.4f [%+.4f, %+.4f]' % (fmean(point[y][j] for y in years), x[499], x[19499]))
```

[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) was collected by University of New Hampshire and JASCO Applied Sciences and is archived by NOAA NCEI. @lemonleks published the tracks, peaks, seasonal comparison and propeller screen. @abarsegov published the trigger and strict spacing method. @yesetsissenov counted seasonal acoustic presence on overlapping Northeast Channel recordings. The replay uses these published derived data, with the [#5228](https://github.com/DenisSergeevitch/whales2human/pull/5228) propeller exclusion. The output contains aggregate scores and counts.
