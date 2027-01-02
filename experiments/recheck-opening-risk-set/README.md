# Does the opening predict who calls next at a common observation time?

2026-12-31 · T02 · [#5369](https://github.com/DenisSergeevitch/whales2human/pull/5369) · @SeiOkami with Codex · [Frozen plan](plan.md)

A fixed observation time of 750 ms after the opening started retained **41** next marks. Issuing 100 ms after the third click retained **86**, including all 41. When both clocks forecast the same marked starts, the repeat indicator reduced date-weighted Brier loss by **0.00554** at fixed time and **0.00522** at the third-click landmark. Both estimates include zero in their date-resampling intervals. Only two dates met the planned joint support, against three required. The fixed-time forecast remains **inconclusive**.

## Which starts each forecast could see

The two forecasts had the same 4.750 s cap from the anchor onset. The checked list held 174 usable two-role histories after screening 1,770 assigned nonwearer anchors. Of these anchors, 646 failed the prefix quality or activity rules, 348 lacked sufficient prior calls, 327 had an active or unresolved recent earlier mark, 242 had a disputed anchor, group or time tie, and 33 failed the attachment or native clock window rule.

At fixed time the prefix was ready in 89 cases, the third mark was pending in 67, and the 100 ms buffer was still running in 18. The variable landmark had a usable opening in all 174. Thirty-seven anchors had no mark by the common cap on either clock. The raw-next-mark check found 48 starts at or before fixed issue and 47 at or before variable issue. Cue and endpoint exclusions can overlap. The fixed clock had 2 uncertain endpoints and 1 tie. The variable clock had 3 uncertain endpoints and 1 tie.

Of the **45** variable-only scored starts, **29** followed an opening whose third mark was still pending at fixed issue and **9** fell in the buffer category. The other **7** had already started by fixed issue. No start was scored only by the fixed cue model. The 45 variable-only cases include 25 wearer and 20 nonwearer targets. The common cases include 22 wearer and 19 nonwearer targets, spanning 23 tag/record/bout groups and using 205 distinct history marks. Variable issue uses 35 such groups and 384 distinct history marks. There is one distinct target per scored row in each panel.

For example, at S19A source rows 52→53 the wearer started 0.3215 s after the anchor. Variable issue could forecast it, and the fixed clock had already passed it. At 35→36 the next mark was still ahead at fixed issue, even though the 100 ms cue buffer had not cleared then. The history-only model gave an equal-date Brier loss of 0.23118 [0.20926, 0.25260] on the 45 fixed-view scored endpoints where the acoustic cue was unavailable. This is a separate history-only estimate from a fit to all 86 usable fixed-view endpoints.

## Like-for-like forecasts

Brier loss is smaller when the forecast is better. History includes both marked roles' previous onset cadence and opening gaps. Opening adds the current first two gaps. Repeat adds the indicator that both current gaps lie within the stipulated ratios of the previous same-role opening.

| Clock and panel | Starts / dates | History | Opening | Repeat | Gain over opening (95% date-resampling interval) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed, native or common | 41 / 11 | .32738 | .32644 | .32090 | +.00554 [−.00376, +.01483] |
| Third click, native | 86 / 13 | .23184 | .23068 | .22277 | +.00790 [+.00230, +.01521] |
| Third click, common | 41 / 11 | .32343 | .32408 | .31886 | +.00522 [−.00419, +.01461] |

The fixed common opening and repeat loss intervals are [.26563, .39886] and [.25831, .39643]. The third-click common opening and repeat intervals are [.25938, .39497] and [.25212, .39327]. The paired clock difference in gain, third-click minus fixed, is −.00032 [−.00087, +.00018].

With the native third-click fits held fixed, the gain was +.00812 on the original cases from the 11 common dates and +.00569 when those same fits were scored on just their common cases. Refitting on those common cases then gave +.00522. The size of the gain depended on which starts entered the evaluation. The clock estimates on the common starts were close, with uncertainty about their difference. Repeat had a positive coefficient in all 11 fixed folds. The fixed gain ranged from +.00225 to +.00830 under single-date removal of fixed scores. Refit without 2 March (16 common marks) and the gain shrank to +.00096. Refit without the four potentially linked March–April dates gave +.00928. The planned support floor remained unmet.

| Date | Usable histories | Fixed scored | Third-click scored | Fixed gain on common starts | Third-click gain on common starts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 1 | 1 | +.01741 | +.01797 |
| 2014-04-24 | 0 | 0 | 0 | — | — |
| 2014-04-29 | 15 | 1 | 10 | −.00898 | −.00937 |
| 2015-03-02 | 68 | 16 | 32 | +.01506 | +.01352 |
| 2015-03-19 | 9 | 0 | 5 | — | — |
| 2015-03-26 | 25 | 4 | 11 | +.00943 | +.01017 |
| 2015-03-31 | 18 | 4 | 7 | −.02211 | −.02297 |
| 2015-04-01 | 8 | 5 | 6 | +.00653 | +.00669 |
| 2015-04-07 | 5 | 4 | 4 | +.03840 | +.03808 |
| 2015-04-10 | 5 | 1 | 3 | −.01190 | −.01229 |
| 2016-04-12 | 10 | 2 | 3 | +.00714 | +.00492 |
| 2016-04-24 | 3 | 2 | 2 | +.00823 | +.00847 |
| 2016-05-12 | 4 | 1 | 1 | +.00171 | +.00225 |
| 2016-05-13 | 2 | 0 | 1 | — | — |

At rows 233→234 the wearer was next. The repeat model lowered its probability from .764 to .661, the largest common fixed-case increase in error. At 695→696 another role was next, and the same change from .814 to .725 improved the forecast. Locators count the header as line 1.

## Replay and scope

The initial [scorer commit](https://github.com/SeiOkami/whales2human/commit/f970ea41a915401ecad06625230eca1871dcc5b5) yielded zero usable tags because the register names include a year and the release names do not. The [alias correction](https://github.com/SeiOkami/whales2human/commit/19af3b999834343d1b559fe44b98da71838ca40a) restored the planned names and made missing planned views an error before the first eligible score. The plan and numerical rules were preserved.

Use Python 3.11+ with NumPy, Git and the [S19A input in the source ledger](../../SOURCES.md#s19a-retagged-deployment). With the pinned CSV named retag.csv in a sibling private directory, run from the repository root:

```sh
python -I -B experiments/recheck-opening-risk-set/score.py ../private/retag.csv
python -I -B experiments/recheck-opening-risk-set/check.py ../private/retag.csv
```

The second script independently walks the raw onset list backwards, finds the same 174 base opportunities and the same 41 fixed, 86 variable and 41 common endpoints, then refits the common fold probabilities with Newton's method. Maximum probability disagreement is 1.12e−9. The synthetic checks cover equal times, differing eligibility, a pending cue and mutations after the decision. The scorer's optional --cases and --summary store case locators, private feature vectors and full aggregate flow outside the repository.

These are published S19A annotation marks from Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. Their overlap with Sharma et al.'s S01 and other views leaves zero independent test dates. The intervals resample fixed date scores conditional on observed marks, with repeated animals and unequal coverage. Missing marks and source attribution remain uncertain. To test an actual receiver, obtain synchronized continuous tracks with independently localized callers and prior movement to compare on both clocks.
