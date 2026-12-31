# Scoring the next minute on California click tracks

2026-12-31 · T-1979 follow-up · @SeiOkami with Codex · [#5287](https://github.com/DenisSergeevitch/whales2human/pull/5287)

**Using the published whole-record pace as the target enlarged the advantage of a track's own history over its companions' history by 0.018004 in mean squared log interval.** The corresponding advantage was 0.090149 with the whole-record label and 0.072145 with the next-minute label. The two forecasts were fixed at 60 s and compared on the same 189 tracks. Own history had lower aggregate error under both labels, and 36 tracks switched which forecast was better.

## Comparison

| Target pace | Own first minute | Companions' first minute | Own-history advantage | Own history better / worse / tied |
| --- | ---: | ---: | ---: | ---: |
| Published whole recording | 0.00480723 | 0.09495644 | +0.09014922 | 145 / 44 / 0 |
| Second minute only | 0.01571720 | 0.08786237 | +0.07214517 | 109 / 80 / 0 |

Errors are averaged over tracks in a recording, recordings in an encounter, then over encounters. The last column counts tracks equally. The increase in advantage was **+0.01800405** with a 95% encounter bootstrap interval of **+0.00727444 to +0.03012124**. Single-encounter omissions ranged from +0.01401914 to +0.02034061. Encounters 24 and 29 supplied 137 of 189 scored tracks. The other seven encounters gave +0.01496616. One encounter, 77, leaned the other way, at −0.00068842 on two tracks. Reconstructing the whole-record label from the rounded click list gave +0.01809935. The largest difference between a reconstructed whole-record pace and its published value on these cases was 5.700 ms.

| Encounter | Source tracks | Issued | Scored | Missing second-minute pace | Contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23 | 13 | 4 | 4 | 0 | +0.04988332 |
| 24 | 78 | 64 | 53 | 11 | +0.04566988 |
| 29 | 124 | 97 | 84 | 13 | +0.01160344 |
| 59 | 39 | 10 | 4 | 6 | +0.00130431 |
| 60 | 134 | 19 | 9 | 10 | +0.02809957 |
| 74 | 26 | 15 | 13 | 2 | +0.01068085 |
| 77 | 4 | 2 | 2 | 0 | −0.00068842 |
| 81 | 23 | 18 | 13 | 5 | +0.01155414 |
| 83 | 103 | 19 | 7 | 12 | +0.00392933 |
| Other ten encounters | 43 | 0 | 0 | 0 | Unavailable |
| Total | 587 | 248 | 189 | 59 | +0.01800405 |

The source list has 163 tracks with too few qualifying prefix intervals and 176 with a usable prefix but no eligible companion. The #2829 alias was absent. The common cases span 34 recordings and nine encounters. The material-change rule passed on those cases. On all 248 issued tracks, allowing the 59 missing regular paces to fall anywhere from 0.35 to 2 s gives a contrast from **−0.03628389 to +0.11629625**. A measurable pace may not exist in all those windows. The interval shows why the sign on the common cases does not settle the sign across all issued cases.

## Scope and reproduction

This is a measurement audit of a forecasting extension of [T-1979](../../discoveries/pacific-pace.md). The parent's reported same-file pace likeness of +0.53 was a description of whole recordings. The output here measures how a target that reuses first-minute data changes a forecast comparison, conditional on the parent's offline tracks. It supplies neither incremental companion information beyond own history nor evidence of a listener response. The tracks can contain echoes and source assignment errors, especially in crowded files. A prospective test needs independent track assignments at issue, documented second-minute detection coverage and a comparison adding companion history to the same own-history and local-context model.

[Plan](plan.md) frozen at `40639c32dbe877e22f24b0d86c222fa6300ed116`. Scorer and checker frozen at `f1bffb0adba1b8e8c8a53b10401d7812d7ccb768`. Both verify the [NOAA SWFSC PASCAL](../../SOURCES.md#s285p-pascal-recordings) and [CCES](../../SOURCES.md#s279a-california-current-audio) project-derived inputs pinned in the plan. Rankin et al.'s [S285A marks](../../SOURCES.md#s285a-adrift-markers) supplied file selection, @yesetsissenov supplied encounter grouping, @abarsegov supplied tracks and @siriusfreak independently checked the original counts. All encounters are reused. No new source rows are reproduced here.

Run from the repository root with Python 3.11+ and Git. Both commands use the standard library. The scorer uses the pinned Git objects if the files are outside the sparse checkout. The separate implementation reads those objects directly, rebuilds the eligible tracks and gaps, and agrees on all 587 decisions, 189 case contrasts and weights. The scorer's guard replaces the suffix of every track, including adding a mark exactly at the decision boundary, and finds identical forecasts. A constant-pace planted train produces identical labels and a pace step after issue produces different labels.

```sh
python -I -X utf8 experiments/recheck-california-pace-label-window/score.py --cases ../private/cases.json
python -I -X utf8 experiments/recheck-california-pace-label-window/check.py ../private/cases.json
```

With the sibling private directory available, expect `Label contrast: +0.01800405` and `Independent agreement: 587 tracks, 189 paired cases, contrast +0.01800405`. Without a case path the scorer prints the same estimates, and the checker generates its comparison file in a temporary directory.
