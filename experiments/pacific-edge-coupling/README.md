# Pacific coda edges had one paired comparison

[T-659 follow-up, #4964](https://github.com/DenisSergeevitch/whales2human/pull/4964) · [Frozen plan](plan.md) · [Open question](../../theories/current/pacific-edge-coupling.md)

In [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas), **1 of 525 date × area × clan × form cells** with at least six codas and defined rank coupling had both donor arms in the same donor year. The plan required at least 20 scored cells, 10 dates, 4 target years and 2 areas. The one scored cell was in the Galápagos. Omitting that date or the Galápagos leaves zero comparisons. Keeping exact repeats gives the same roster and errors.

| Forecast | Donor codas | Predicted tau-b | Absolute error |
| --- | ---: | ---: | ---: |
| Same area | 6 | −0.066667 | 0.495238 |
| Other area | 9 | 0.555556 | 0.126984 |
| Zero coupling | | 0 | 0.428571 |

The seven target codas gave tau-b 0.428571 from 15 concordant and 6 discordant pairs, with no ties. Those pairs share codas. Resampling the one target year repeats the same value in every draw and provides no information about variation between years. The observed cross-area advantage leaves the population comparison unresolved.

Of 24,237 rows, 37 failed the date check, 1,407 failed the label checks, 7,214 fell outside the click-count rule and 770 met the coarse-gap exclusion, in screening order. Four exact vectors were removed after screening. The 14,805 retained codas formed 2,450 cells, of which 1,925 had fewer than six codas. Of the other 525, 524 had no paired donors. The next test needs the same exact forms from independently identified clans on multiple dates in each of two areas during overlapping seasons and years. A coverage inventory should establish the matched support before comparing edge coupling.

## Replay

Pass the user-provided S02 v2 CSV outside the repository. Both commands check its SHA-256 against the plan. No manual selections or additional packages are needed. The checker shares input parsing and independently reconstructs tau-b from tie and discordance counts, donor picks and date-weighted losses in both repeat modes. It prints `deduplicated: 1 cells on 1 dates, 1 paired donor years` and `verdict: unresolved`. The scoring command also accepts `--audit PRIVATE_JSON` for the private cell-by-cell output.

```sh
python -I experiments/pacific-edge-coupling/score.py USER_SUPPLIED_CSV
python -I experiments/pacific-edge-coupling/check.py USER_SUPPLIED_CSV
```
