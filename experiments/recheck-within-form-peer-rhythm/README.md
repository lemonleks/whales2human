# Recorded company and within-form coda rhythm

T-4531 follow-up · [#5280](https://github.com/DenisSergeevitch/whales2human/pull/5280) · @SeiOkami with OpenAI Codex · 31 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/43b56133dc9ed45d5e3b35ec6c0556e4bd1ec74b/experiments/recheck-within-form-peer-rhythm/plan.md)

**A returning caller's own latest timing gave the lowest error.** On 316 codas in 23 caller/form/day profiles across 14 dates, weighting recent peer changes by prior date co-cataloguing gave **0.195618** mean absolute log-ratio error. The caller's own latest profile gave **0.178939**, equal peer weights **0.195211** and cyclic peer weight rotations **0.194977**. The fixed benchmark required a gain of 0.01 over equal weights. The measured gain was **−0.000407**, with a 95% calendar-year resampling interval of **−0.002898 to +0.003850**.

| Comparison | Gain from weighting by co-cataloguing | Year resampling interval | Adverse or tied dates | Adverse or tied profiles |
| --- | ---: | ---: | ---: | ---: |
| Own latest timing | −0.016679 | −0.034633 to +0.001472 | 9/14 | 14/23 |
| Equal peer weights | −0.000407 | −0.002898 to +0.003850 | 7/14 | 15/23 |
| Rotated peer weights | −0.000641 | −0.004347 to +0.005840 | 7/14 | 15/23 |

The same 23 profiles enter all comparisons. Focal caller, target date and supplied five-click form are conditional. A peer contributes its latest same-form change from its own earlier mean. That correction is added to the focal's latest same-form profile. Every prediction uses strictly earlier dates. The peer weights draw from the caller pair's history of shared catalogue dates.

## Coverage and influences

Screening retained 1,500 of 8,719 catalogue rows. The historical key window excluded 3,789, the named ID screen 3,311, labels 107, gaps eight and repeated fingerprints four. Of 83 eligible target form profiles with at least two codas, 37 lacked focal history, 21 lacked enough peer profiles and two had equal co-cataloguing weights. The 23 cases span ten supplied caller codes, three units and four years. The 20 profiles of 1+1+3 span 13 dates and the three profiles of 5R1 share a single date. Both forms have negative descriptive gains versus all three rivals.

Omitting any single unit keeps the equal-weight gain negative, between −0.000635 and −0.000333. Omitting any single date or year keeps the gain versus the focal's own latest timing negative. Removing EC1/F, the unit with the most profiles, gives −0.008393 versus own timing and −0.000635 versus equal weights. Removing 2010, the largest year, gives −0.022166 and −0.000080 respectively. The [aggregates](result.json) contain every adverse and tied date, full date gains, influence ranges and the coverage funnel.

The result retires the [specified forecast](../../theories/failed/within-form-peer-rhythm.md) on this reused archive. Shared catalogue dates can cover separate encounters. The form labels depend partly on timing, the same callers recur across dates, and call detection, annotation and activity may vary. The dates have no independent recipient or verified opportunities for contact. The 5R1 sample is too concentrated for a form-specific inference. A new test would use independently localized returners on timed encounters with documented companion presence and comparable activity.

## Replay

Use the original [S01 catalogue](../../SOURCES.md#s01-dominica-dialogues) at the plan's SHA-256 and the pinned [T-3074](../../tools/coda-pairs.md) repeated-view links. Credit Sharma et al., Project CETI, Gero and the Dominica Sperm Whale Project. The archive supplies the rows.

~~~sh
python -I -B experiments/recheck-within-form-peer-rhythm/score.py ../private/DominicaCodas.csv
python -I -B experiments/recheck-within-form-peer-rhythm/check.py ../private/DominicaCodas.csv
~~~

Use a different local CSV path if needed. The score reports `FAILS_BENCHMARK`. The checker accumulates histories one day at a time and reconstructs the row filters, forecasts, case membership, date weighting, losses, interval and verdict. It verifies the matched and rotated weights against examples that agree and disagree, and changes target-day peer calls and later histories to check the forecast cutoff. The archived replay gave `CHECK PASS | 23 caller-form-days | 14 dates | FAILS_BENCHMARK | max_abs_difference=2.22e-16`.
