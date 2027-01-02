# Do Pacific identity codas identify a clan across recording campaigns?

T-1334 · [#5346](https://github.com/DenisSergeevitch/whales2human/pull/5346) · @SeiOkami with OpenAI Codex · 31 December 2026 · [Frozen plan](plan.md)

A codebook learned in other areas and years improved the probability assigned to the archived clan label. Revealing the identity of marked types at the same click count reduced campaign-balanced log loss from **0.388321 to 0.354972 nats**. The gain of **0.033349 nats** exceeded the frozen 0.02 threshold. The conditional 95% interval was **0.008932 to 0.067121**. Both arms missed the same three labels, with no top ties. The difference is in the probability assigned to the true label.

The rival had the same recording context, click counts and ordinary coda identities. It also knew how many markers occurred at each length. The revealed model additionally knew which marker of that length occurred. Each codebook used only the donor campaigns. Test area, year and linked repertoire records were withheld together for donor fitting. The retrospective roster of supported candidate clans was available to both models.

| Input screen | Dates | Campaigns | Areas | Masked loss | Revealed loss | Gain | Conditional 95% interval for gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen primary | 84 | 9 | 5 | 0.388321 | 0.354972 | +0.033349 | +0.008932 to +0.067121 |
| Coarse campaign range omitted | 66 | 7 | 4 | 0.386605 | 0.366599 | +0.020006 | +0.002887 to +0.040784 |
| Exact vectors deduplicated within panels | 84 | 9 | 5 | 0.397627 | 0.364968 | +0.032659 | +0.009004 to +0.065291 |

The primary test scored 84 panels containing 12,369 typed marks. Of those marks, 1,483 carried a fold-defined marker. Some marker identities differentiated the supported candidates on 67 dates across all nine campaigns. Revealing the markers improved 51 panel scores, tied 17 and worsened 16. The 109 screened panels without a supported candidate comparison were outside the scoring denominator. The donor pool included 193 distinct panels across folds, with 13 to 27 eligible markers in a fold. The exact-vector sensitivity excluded 725 donor or target marks without losing any panels.

| Held-out campaign | Masked loss | Revealed loss | Gain |
| --- | ---: | ---: | ---: |
| Northern Chile 2000 | 0.387960 | 0.372156 | +0.015803 |
| Ecuador 1991 | 0.761853 | 0.609299 | +0.152554 |
| Galápagos 1985 | 0.271682 | 0.269191 | +0.002491 |
| Galápagos 1989 | 0.269779 | 0.265061 | +0.004718 |
| Galápagos 1995 | 0.252037 | 0.251863 | +0.000174 |
| Galápagos 2013 | 0.489694 | 0.481519 | +0.008175 |
| Galápagos 2014 | 0.620215 | 0.606762 | +0.013453 |
| Peru 1993 | 0.216120 | 0.177531 | +0.038589 |
| Papua New Guinea 2001 | 0.225546 | 0.161363 | +0.064183 |

Ecuador 1991 had the largest gain and contributed two of the three misses. The other miss was in Galápagos 2013. Omitting Ecuador left +0.018448 nats, the smallest of the single-area and single-year omissions. Omitting Galápagos left +0.067782. Omitting the first date among those tied for most panels left +0.033354. The conditional intervals for the primary masked and revealed losses were 0.278789 to 0.516962 and 0.254456 to 0.466230. The resamples respect target-year grouping and keep fitted donors fixed. Shared donors, recurring animals and unmeasured acquisition effects may add dependence.

## Replay

Use Python 3.11 or later and the pinned [S02 Pacific v2](../../SOURCES.md#s02-pacific-codas) archive from Hersh, Gero, Rendell, Cantor, Weilgart and the field and archive teams. Both scripts verify the archive SHA-256. Replace the adjacent external source path as needed.

```sh
python -I -B -X utf8 experiments/recheck-pacific-identity-codebook/score.py --synthetic
python -I -B -X utf8 experiments/recheck-pacific-identity-codebook/score.py ../private/pacific_coda_data.csv
python -I -B -X utf8 experiments/recheck-pacific-identity-codebook/check.py ../private/pacific_coda_data.csv
```

The scorer and original verifier were committed before running the archive. The verifier rebuilds panels, candidate sets, weighted codebooks and every probability from the pinned source using rational donor counts, a joint masked likelihood and a spherical chord distance. It checks the 84, 66 and 84 scored panels in the three runs and the separate baseline and full-model losses. The interval and omission verification was extended after scoring without changing the primary scorer or plan. To save a private case table, pass `--audit` and a path outside the checkout to the scorer. No source rows or precise coordinates are included here.

## Limit

The data were already used. In addition, the roster of plausible target clans comes from the same acoustic catalogue that supplies the outcomes, and the archived clan assignments can depend on the codas being scored. The result establishes an advantage in recovering those labels under this holdout and rival. It leaves biological recognition open. [Next test](../../theories/current/pacific-identity-codebook.md)
