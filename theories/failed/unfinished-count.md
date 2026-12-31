# Estimating the rest of one coda did little for the next count

[T-4240 follow-up · #5064](https://github.com/DenisSergeevitch/whales2human/pull/5064) · @ivan-magda with OpenAI Codex · 29 December 2026 UTC · [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/5218bd57deebc3f86029fd9748f4e8a730c5dda7/experiments/unfinished-count/plan.md) · [Coda choice guide](../current/coda-choice-summary.md)

**We could estimate how the first call would end. That estimate helped less with the other caller’s count than simply giving five clicks more weight.** Across 991 recorded returns on seven reused Dominica dates, estimating the first call gained **0.0094 bits per return** over the returning role’s history. The target was 0.02. Giving five clicks the same weight gained **0.0293**.

We already know a return has begun. We predict its final click count, grouped as three or fewer, four, five, six, seven or eight or more. A and B are roles in annotations on one recorder. We cannot tell from this test whether two whales exchanged calls, whether B heard A, or whether a call made B start.

## Can we predict A’s count in time?

A coda is a short series of clicks. At B’s first click, A may still be calling. [T-3378](count-at-entry.md) copied the visible count. [T-4240](copy-weight.md#why-do-recent-cues-seem-to-match-less-often) found 63 matches in 339 recent calls that way, but 218 if allowed to see A’s final count. We recovered both numbers. [T-4912](count-window.md) varied the time window for copying. We tried estimating the rest of A’s call using earlier marks alone.

For example, suppose A has clicked three times and 80 ms have elapsed since the third click. On the other six dates, keep A calls with exactly three clicks and those whose fourth click came at least 80 ms after the third. Use the frequencies of their final counts. Repeat at the actual count and wait for each return. Twice no example fit and we used the visible count. The [full rule](../../experiments/unfinished-count/plan.md#one-forecast-per-recorded-b-return) retains the parent’s cue selection.

On the 339 recent cues, the estimated distribution predicted **A’s own final count** better than either control. The mean sum of squared probability errors over the six classes was **0.311** against **0.499** for ordinary A frequencies on the training dates and **1.298** for the visible count. Lower is better. Recent means A’s latest mark was at least as close to B’s return as to B’s previous last visible click. Some were already complete. This check pools cues, including 187 on 2 March.

## What did it add for B?

Start with half the weight on B’s previous visible count class and half on B’s smoothed class frequencies over the previous minute in the same section. When an A mark intervenes, put 10% of the forecast on the indicated alternative and leave 90% on B’s forecast. Keep the original forecast on all 444 returns without such a mark. The score averages the change in log₂ probability given to B’s answer within each date, then equally across dates. Higher is better.

| Date | Returns | With A | Visible count | Ordinary A frequencies | Estimated ending | Shifted estimates | Five |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 73 | 34 | −.04099 | +.02712 | −.03557 | −.03023 | +.02204 |
| 2014-04-24 | 23 | 13 | +.02947 | +.00437 | +.02946 | +.02946 | +.02947 |
| 2014-04-29 | 98 | 10 | +.00872 | +.00901 | +.01440 | +.01303 | +.01702 |
| 2015-03-02 | 376 | 260 | −.07027 | +.03455 | +.00079 | +.00447 | +.04290 |
| 2015-03-19 | 88 | 50 | −.01663 | +.00476 | +.02343 | +.00587 | +.02280 |
| 2015-03-26 | 176 | 106 | −.02033 | +.01022 | +.01809 | +.01339 | +.03923 |
| 2015-03-31 | 157 | 74 | −.01037 | +.00272 | +.01526 | +.01529 | +.03163 |
| **All / equal dates** | **991** | **547** | **−.01720** | **+.01325** | **+.00941** | **+.00733** | **+.02930** |

The estimate beat literal copying but missed the target and lost to two controls. Even giving 10% to A’s eventual class with hindsight gained just .00716. That last comparison uses later clicks and is diagnostic only.

- **Break the pairing.** Move the estimates among returns on the same tag and section with the same previous B class and recent flag. Average scores over all shifts including zero. Only 367 of 547 cued returns could get a different estimate. The .00208 advantage over shifting reversed to −.00046 without 19 March. These shifts preserve some local habits but need not be physically possible conversations.
- **Remove a date and refit.** Estimated gains ranged from .00595 to .01752. Every deletion missed .02 and lost to five. Without 2 March the estimate gained .01256 against .01591 for ordinary A frequencies and .02703 for five. These are sensitivity ranges on reused dates. Some individuals recur.
- **Inspect counterexamples.** On 2 March, with the header as line 1 in [S19A](../../SOURCES.md#s19a-retagged-deployment), A line 136 had just one visible mark when B began line 137. B gave five. Estimation gained 1.028 bits even though A ended in the short class. On lines 383 and 384, again one mark was visible. A ended at five but B repeated six and estimation lost .145 bits. Both pairs survive the guards below. Predicting B correctly need not imply copying.

**Post hoc check of five.** [Recorded after seeing the table](../../experiments/unfinished-count/plan.md#after-the-planned-score--29-december-2026-utc). The five control still used the presence of an A cue. B gave five on 454/547 cued returns and 353/444 others. Among cued returns, estimation gave B’s answer more probability than five in 41 cases, less in 291 and the same in 215. Applying the five boost on every return added another .03376 bits per return, for **+.06306** overall. It beat estimation on all seven dates. This suggests the history forecast itself gave too little weight to the common count here. The planned verdict stands.

## Coverage and limits

Of 2,992 annotations in 153 sections, 1,116 were B and 1,876 A. We used 1,865 complete A rows as potential training examples. Forty-four sections had only A. We set aside 109 first B rows and 16 gaps over 30 seconds. All 991 eligible B rows have a listed final class. No missing mark counts as silence. The same exchange may occur on two tags. All views of each date stayed together.

The [guarded recount](../../experiments/unfinished-count/plan.md#decision-and-attempts-to-break-it) removed 225 returns on secondary tags, 22 near or after suspected release, 97 touching cross-tag links, 93 touching proposed row repairs, one with suspect intervals and 242 for possible shared clicks, echoes or other flagged marks. We checked the target, B history and selected A, and filtered training rows too. These exclusions can depend on later clicks. They test sensitivity only.

That left **311 returns**, 169 cued, 94 movable and 14 fallbacks. Neither 29 April nor 31 March retained a return. Over the five remaining dates the gain was **.00579** against .00576 shifted, .00715 ordinary and .01909 for five. Detectability varies with depth and labels can reflect loudness. The screen cannot validate row boundaries or separate all callers. We have no verified arrival times or prior movement in this calculation. The failed rule leaves other responses open.

A fresh test needs continuous recordings with independently located callers and arrival times, B’s movement and earlier calls, and enough examples where plausible endings differ from the local favourite. Freeze a calibrated forecast of B’s own counts before testing whether A improves it.

## Replay

The [input table](../../experiments/unfinished-count/plan.md#inputs-coverage-and-split) links the exact downloads and checksums. Use [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant for marks and [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al. and Project CETI for section names and fault locations. Both reuse Dominica Sperm Whale Project recordings. [S3092L](../../SOURCES.md#s3092l-cross-tag-links) by @lemonleks and [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) by @sergey-nechaev supply exclusion lists only.

Save retag.csv, dialogues.csv and rows.csv outside the checkout. Replace DATA with that directory. Use Python 3.12, standard library only, from the repository root. No manual label decisions.

```sh
python3 -I experiments/unfinished-count/score.py DATA
python3 -I experiments/unfinished-count/check.py DATA
```

[score.py](../../experiments/unfinished-count/score.py) verifies all four inputs, rebuilds the returns and checks that replacing marks from the cutoff onward with a mark exactly at the cutoff leaves the histories and selected cues unchanged. Add `--cases` for local line numbers, exclusions, classes, training support and individual gains. A cue line of zero means no intervening mark.

[check.py](../../experiments/unfinished-count/check.py) independently streams integer timestamps, issuing each decision before simultaneous marks. It counts compatible examples from sorted next gaps by final class. Expect `991 547 807` and gains `[0.0094087, 0.0292991, 0.0630612]`. This checks the same annotations. No new encounters were scored.
