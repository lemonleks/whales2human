# T-1268 · The pause and the next listed role on the same tag

31 December 2026 · @SeiOkami with OpenAI Codex · [#5342](https://github.com/DenisSergeevitch/whales2human/pull/5342) · exploratory annotation audit on spent encounters

**The short-pause contrast survived when S19A supplied the next listed role for the same S01 anchors on the same tags.** On 429 anchors across 11 dates, the S01 difference in switch shares was **+37.40 percentage points** for short versus long pauses. Assigning the nine unresolved S19A endpoints either role gives an alternate contrast of **+37.19 to +45.03 points**. All 420 resolved endpoint labels agreed as same or different relative to the anchor. This supports portability of that contrast across these two releases on this selected panel.

## What was compared

The [frozen plan](../../experiments/recheck-same-tag-pause-endpoint/plan.md) holds the [S01](../../SOURCES.md#s01-dominica-dialogues) band fixed at 0.6 to under 2.5 s or 2.5 through 10 s after the last listed click. The [#686 bridge](../../experiments/galapagos-ocean/extensions/DOMINICA.md) links anchors carrying a wearer label in both releases on the same tag. [S19A](../../SOURCES.md#s19a-retagged-deployment) supplies the very next mark in the same recording, within the same allowed range, or an unresolved outcome. It can be in a different pause band. This follows [T-1268](shared-pause.md) and [#3086](who-calls-next.md). [#1316](pause-across-tags.md) instead changed recorders while linking the target. [#4971](w01-next-role-transfer.md) audited next-start agreement for a slowdown warning.

| Fixed S01 pause band | Anchors | S01 other | S19A other | S19A same | S19A unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.6 to under 2.5 s | 115 | 78 | 78 | 33 | 4 |
| 2.5 through 10 s | 314 | 105 | 102 | 207 | 5 |

These counts are pooled. The contrast first subtracts the two shares within each date and then averages dates equally. The S19A bounds assign all unresolved outcomes in opposite directions in the two bands. Its lower bound exceeded half the S01 contrast by 18.49 points overall, by at least 15.34 points after any one date was removed and by 18.68 points after removing both 31 March and 1 April 2015. Two dates with especially few short pauses illustrate the influence of equal-date weighting: 24 April 2014 gave +100 points with one short pause, and 24 April 2016 gave zero in S01 with two short pauses. On 19 March 2015 the S01 contrast was −4.03 points and the alternate bound was −4.03 to +0.32, a direct exception to treating the contrast as a rule for every day. The most represented date, 2 March 2015, supplied 115 anchors. With that date removed the lower bound still exceeded half the comparator by 18.66 points.

Resampling dates gave descriptive 95% intervals of +21.80 to +54.80 points for S01, +21.64 to +54.76 for the lower S19A bound and +30.87 to +60.64 for the upper bound. The bounds address missing alternate endpoints on the kept roster. Resampling addresses the influence of date sampling on those bounds. Among the 420 complete pairs the contrast is +39.95 points in both releases. Three short-band S01 anchors moved to the long band under S19A timing. Restricting to the 417 same-band pairs gives +40.67 points in both releases.

## Selection and scope

Of 3,840 S01 summary rows, 2,757 lacked a qualifying workbook bridge and six more lacked a retag counterpart. The workbook bridge requires a focal label and a recorded binary ship-noise field, so these totals mix unlinked wearer rows with other roles and say nothing about their missing counterparts. Of 1,077 shared anchors, 319 were withheld for cross-tag duplicate or credit risk, 41 for attachment or clock bounds, six for invalid anchors, 50 for S01 recording edges and 231 for S01 gaps outside the fixed bands. One additional short-band anchor had no long-band comparison on its date. The 429 remaining anchors came from 73 recordings on 17 tags and mapped to 429 different S19A successor-row locators. Two S19A endpoints were unresolved due to close starts, three had malformed trains also flagged by #4592, and four more were withheld by the #4592 list. The independent raw scan matched all 430 eligible per-anchor selections and alternate endpoint classifications, including the one outside the paired-date analysis.

Both releases describe the same field recordings and can share labelling decisions. Agreement concerns the local label relative to the anchor, so it cannot establish that both releases found the same physical successor, identify a listener or show that a call prompted the next start. The bridge and exclusions leave open what happens outside this panel. The next test needs continuously marked recordings with independently identified callers and an estimate of each caller's own repeat intervals, as in the [parent question](shared-pause.md#what-would-settle-it).

## Replay

Use Python 3.10 or newer with Git and the original S19A CSV at `../private/retag.csv`. Its SHA-256 is `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. The scorer checks the pinned source and uses checked-in summaries of S01 and S82R. Credit Sharma et al., Assayag et al., Diamant et al., Project CETI and Gero and the Dominica Sperm Whale Project for their source data and field annotations. The first command prints `primary contrasts +37.40 +37.19 +45.03 pp` and `verdict retains-half`. The second independently prints the same contrasts and 420 resolved outcomes with zero disagreement.

```sh
python -I -B -X utf8 experiments/recheck-same-tag-pause-endpoint/score.py --retag ../private/retag.csv
python -I -B -X utf8 experiments/recheck-same-tag-pause-endpoint/check.py --retag ../private/retag.csv
```

For a row-by-row check, pass the same `--details` CSV path outside the repository to both commands, running the scorer first.
