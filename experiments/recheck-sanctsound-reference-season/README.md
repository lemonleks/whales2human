# Can the SanctSound references validate humpback classification?

T-4329 · @SeiOkami with Codex · [#5402](https://github.com/DenisSergeevitch/whales2human/pull/5402) · 2026-12-31 · [Frozen plan](plan.md)

Station and calendar month alone reached **98.17% balanced accuracy** (95% interval 95.16% to 100%) on the released reference assignments. The original protocol set an 85% target for a separate spectral classifier. Adding the released acoustic score changed balanced Brier loss from **0.022107 to 0.022244** (gain −0.000137, 95% interval −0.001484 to +0.001518). Incremental discrimination is unresolved. Summer discrimination remains untested because the matched reference sets have no eligible comparison.

## Held-out comparisons

Both models evaluated the same 479 30-second clips across 78 UTC ISO weeks, omitting one whole week at a time during fitting. The pinniped reference set supplied 240 clips on 82 station-days and 23 weeks. The humpback set supplied 239 clips on 199 station-days and 56 weeks. The classes share one ISO week. We excluded 238 quiet references. All other rows passed the eligibility rules.

| Measure | Station and month | Add the detector score |
| --- | ---: | ---: |
| Balanced Brier loss, 95% interval | 0.022107 (0.011407 to 0.040831) | 0.022244 (0.011777 to 0.040361) |
| Balanced accuracy, 95% interval | 98.17% (95.16% to 100%) | 98.48% (95.93% to 100%) |
| Pinniped-set recall | 96.34% | 96.95% |
| Humpback-set recall | 100.00% | 100.00% |
| Missed clips, pinniped set / humpback set | 9 / 0 | 8 / 0 |

The intervals resample whole weeks of fixed held-out predictions and average equally across classes and station-days within each class. All 9,999 draws retained both classes. Deleting 2020-W25, which carried 3.66% of the evaluation weight, and refitting all folds gives Brier losses of 0.023257 and 0.023407, a gain of −0.000150. Six weeks tied for the greatest weight. The first implementation used floating-point weights and selected 2020-W28, with a gain of −0.000117. Exact station-day weights recover the planned earliest-week tie rule. The primary comparison was identical before and after this correction.

## Where both classes occur

| Site and UTC month | Pinniped clips / days / weeks | Humpback clips / days / weeks |
| --- | ---: | ---: |
| CI02, November 2020 | 6 / 1 / 1 | 17 / 13 / 4 |
| CI02, December 2020 | 1 / 1 / 1 | 10 / 9 / 5 |

These are the only site and exact month cells with both reference classes. CI02 has 20 pinniped weeks and zero humpback weeks in May–August. It has two pinniped weeks and 31 humpback weeks in November–February. Even treating each station as one deployment leaves zero exact-month cells with two weeks per class. The more restrictive deployment match is therefore unavailable. The reference CSV has no deployment ID.

The labels record how a clip entered a reference set. A humpback label comes from a day with a humpback mark, and a pinniped label comes from a logged sea lion or seal stretch. Neither identifies what sounded in each clip. The 98.17% result shows that high accuracy on this reference set can follow from its sampling design. The released detector score cannot reproduce the parent study's tree, which used several unavailable spectral numbers. The reader and classifier results from [#4329](https://github.com/DenisSergeevitch/whales2human/pull/4329) and the review-cap bound from [#4676](https://github.com/DenisSergeevitch/whales2human/pull/4676) answer separate questions. A summer check needs expert labels for clips sampled from the same site, months and recorder deployment, including locally present pinnipeds and detector-negative windows.

## Replay

From the repository root, the scorer requires only Python and Git. The checker also uses NumPy and SciPy and independently parses the source and solves the same objective with a different numerical method. It reproduced the predictions to a maximum probability difference of 9.85e-09, and verified support, bootstrap intervals and the deletion/refit. Synthetic cases checked a metadata shortcut and an acoustic-only difference.

```sh
python -I -B experiments/recheck-sanctsound-reference-season/score.py
python -I -B experiments/recheck-sanctsound-reference-season/check.py
```

Expect `gain -0.000137 [-0.001484, +0.001518]` and `CHECK PASS: 479 clip predictions`. Both read the Git-pinned [reference summaries](../seen-but-silent/references.csv) identified in the plan. [S4329S](../../SOURCES.md#s4329s-sanctsound-monterey) credits the NOAA and U.S. Navy SanctSound programme, Simone Baumann-Pickering and the Scripps pinniped annotation team, and @crimeacs for reference sampling and detector scoring.
