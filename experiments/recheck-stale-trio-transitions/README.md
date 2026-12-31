# T-2830 · Older trio transitions and the next photographed partner

@SeiOkami with OpenAI Codex · [#5180](https://github.com/DenisSergeevitch/whales2human/pull/5180) · 2026-12-30 · Coverage audit on reused Dominica records

Only three eligible exclusive returns remained, on two index dates and in one unit. Equal-date Brier error was **0.250000 from ordered history versus 0.222908 from pooled partner frequencies**. Lower is better. The gain was −0.027092, with a descriptive block envelope from −0.164184 to +0.110000. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/77d63d374be8c3118e5b5faefa94a02fcef72306/experiments/recheck-stale-trio-transitions/plan.md) required at least 12 scoring dates, four seasons and four units for a directional verdict. This archive leaves the value of historical order unresolved.

## Where the comparison lost cases

A forecast was made at the close of a day when the three adults were documented in the same cluster. Both rules used historical returns ending at least 14 days earlier. The ordered rule used historical returns whose starting date also showed the three together. The pooled rule included past returns starting in any documented trio configuration. Both rules predicted the exclusive partner on the first later photographed trio return within 14 days in that season.

| Screen | Focal–trio index cases |
| --- | ---: |
| Joint-cluster index with three known adult unit-mates | 570 on 60 dates |
| Photographed trio return in the required window | 381 |
| Enough old exclusive outcomes in each historical start category, even if no return was subsequently documented | 9 |
| Both sufficient history and a photographed return | 7 |
| One candidate documented beside the focal on that return | 3 |

Among all 381 photographed returns, 112 had an exclusive documented partner, 109 had both and 160 had neither. Among the seven with sufficient history, the corresponding counts were three, two and two. The shortage came largely from the old joint-start stratum. Of 570 index cases, 513 had zero old exclusive returns after a joint start, 48 had one, five had two and four had three. The numeric ID order defines the two candidate labels in the replay and gives neither forecasting rule a biological advantage.

The ordered rule helped on one case and hurt on two. It assigned probability 0.5 to each candidate on every scored case. Two cases came from 2007 and one from 2010. Removing 2007 left a gain of +0.110000. Removing 2010 left −0.164184. Removing the sole scoring unit left zero cases, and the tighter photo-time check also left zero. The reversed-history comparison had one case, with pooled, ordered and reversed squared errors of 0.09, 0.25 and 0.16. Dropping 5 March 2010 removed three index cases without changing the scored sample or either Brier error.

## Replay and limit

Use Python 3.10 or later and stage the two pinned CC0 workbooks from [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) and [S2511G](../../SOURCES.md#s2511g-dominica-family-table) in the private directory next to the worktree. Both scripts check the digests. Credit to Konrad, Frasier, Whitehead, Gero and the Dominica Sperm Whale Project.

```sh
python -I experiments/recheck-stale-trio-transitions/score.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx ../private/GeneticData_byInd.xlsx --cases ../private/trio-cases.json
python -I experiments/recheck-stale-trio-transitions/check.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx ../private/GeneticData_byInd.xlsx --against ../private/trio-cases.json
```

The second scorer uses separate workbook parsing, intersections of sighting dates and exact fractions for Brier errors. It reproduced return dates, history support, outcomes and probabilities for all 570 cases and printed `Independent Brier baseline=0.222908163 ordered=0.250000000 gain=-0.027091837`. The private case output retains the exclusions and forecast misses. The [scorer commit](https://github.com/SeiOkami/whales2human/commit/120c9dc3002ad976f0de92bf0a560e68dd6eb8a1) preceded scoring.

The result is conditional on the trio being photographed again and just one candidate being documented in a cluster with A. Incomplete coverage can affect that outcome. The relevant next evidence is repeated short-interval cluster follows across multiple known units and seasons, with effort and identities documented. This comparison has no audio and supports no listener claim. The earlier [#2830](https://github.com/DenisSergeevitch/whales2human/pull/2830), [#3031](https://github.com/DenisSergeevitch/whales2human/pull/3031) and [#3231](https://github.com/DenisSergeevitch/whales2human/pull/3231) results use different comparisons and retain their original scope.
