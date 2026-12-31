# Does a 10% reduction help specifically at a slow-click onset?

29 December 2026 · T-3946 · @ivan-magda with OpenAI Codex · exploratory audit

**Closest result.** [T-3946](../../theories/current/quiet-baseline.md) found 10.22% fewer hunting clicks than expected with earlier references alone in 753 cases on these same Northeast Channel recordings (AMAR511 and AMAR370), and a 10% reduction should save more squared error at the real onset than at a false earlier onset with comparable history if the timing adds predictive value beyond general overprediction.

[T-3274](../../theories/current/slow-click-summary.md) found a 10.29% drop with one baseline. T-3946 found 5.31% using both sides of the file. Its separate range checks allow two ordinary counts that never go together. Can the **same weights** on earlier windows reproduce both counts? We will partition the reported shortfall by that test, then check the prediction with a common reference for real and false starts. A shared change in conditions or detector masking can still mimic a timed drop.

## Split and prior knowledge

Use [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences (2025), NOAA NCEI [10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12). Use only @abarsegov's [T-2038](../../discoveries/slow-click-listeners.md) recording, bout and listener tables on main `e900bfa6`. Verify all nine [SHA-256 values](../slow-click-guide/plan.md#data) before reading. The archive lists no license on its landing page. Publish original code and summaries only.

| Table season | Recorder and UTC file dates inclusive | Use |
| --- | --- | --- |
| 2023 | AMAR700, 2023-02-14 to 2024-02-12 | published coefficients only |
| 2022 | AMAR511, 2022-01-09 to 2023-02-09 | audit |
| 2024 | AMAR370, 2024-04-09 to 2025-04-15 | audit |

Use all files within each release. Bind all views by recording, UTC date and epoch week (floor Unix seconds at file start divided by 604800). Check scored files do not cross dates and no contributing week crosses splits. No refit, reserve or new encounter. All seasons spent. We have seen the parent scores, methods, example rows and checks, including [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) on 15 s continuation, [T-2874](../../theories/failed/slow-cue-forecast.md) on finished bouts and [T-4582](../../tools/onset-state.md) on shared activity. Checked the log, sources, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No new scores yet.

## Rebuild the comparison

Follow [T-3946](../quiet-baseline/plan.md) and its [earlier-only check](../quiet-baseline/checks.md).

1. Within each recording sort all listed bouts by begin time. Take first or strictly over 90 s since the immediately previous listed start, including rejected starts. Require 60 ≤ start t ≤ file seconds − 60. Cross with each row marked listener. Expect 591 and 456 cases. Keep other bouts in the real span for the replay.
2. Use integer hundredths of seconds, half-open windows and file-relative bins of 5 s from zero. Decode each character of clicks_in_5s in base 36 (capped at 35). In seconds let j = floor(t/5), a = ceil((t + listed gap + 2.70)/5). Sum bins [j−8,j−4) for E and [j−4,j) for L. At bin a predict Y, the count in [a,a+4). Require all bins present. Span [j−8,a+4) in bins. The gap estimates the second slow click from the whole bout.
3. Controls shift t by every integer multiple of 5 s, retaining gap and the same 60 s guard. Require complete spans disjoint from the real span and all listed [begin,end+30 s) in the file. Retain only controls having another disjoint control. Expect 906 cases with retained controls. For each real target take all retained controls ending by the beginning of its E. Expect 753 cases with any. Use these earlier controls as references.
4. For a reference set R predict F = mean(Y) + 0.242362 (L − mean(L)) + 0.094333 (E − mean(E)), means over R, using [published weights](../quiet-baseline/output.txt). Reproduce 100 (sum Y / sum F − 1) within 0.01 percentage point, no clipping. Give the counts and sums of F − Y inside and outside **joint support**. This means that (E,L) is a weighted average of the reference pairs with nonnegative weights summing to one, boundaries included. One exact match suffices. Count pairs inside both separate ranges but outside joint support. No use of target Y in that screen.

## Challenge the prediction

Take the latest of the earlier controls as the false start, without searching for a better match. From the same earlier controls keep as common R only spans ending by the start of the false E. Abstain if none, if another bout's [begin,end+30 s) intersects the real span or if either target lacks joint support in R. Report exclusions in that order, real then false. Retain zero counts. No weight fitting by case. The support test screens histories, the formula above still predicts. Record how often both targets have no clicks across E and L.

For each target let B = max(0,F). Compare B against 0.9 B, the rounded earlier-only drop. Saving = (Y − B)² − (Y − 0.9 B)². Average equally over paired cases. Apply the identical discount at the false time. **Require positive mean saving at real starts and positive mean real minus false saving**, with both lower 95% limits above zero, both point differences positive in each season and after every deletion of one pooled week. If either pooled point estimate is nonpositive the prediction fails here. Otherwise unresolved unless all guards pass. Under 12 pooled weeks or either season missing means insufficient. For each interval sample the sorted pooled weeks with replacement, same number as observed, 9,999 rows with NumPy default_rng(394629).integers, aggregate case sums over sampled weeks and divide by sampled case count. Use linear percentiles 2.5 and 97.5. Keep weights fixed. As challenges report the same point scores with [L alone](../quiet-baseline/one_count.txt) (0.285818, E weight zero), and excluding pairs with both histories empty. Neither can rescue the decision.

Report real and false errors, wins/ties/losses, date and season totals, influential week, first real win and loss by recording, start and numeric bearing when available. Independently rebuild the counts and scores. Run `python3 -I experiments/slow-onset-support/score.py` from the root.

## What could this study detect?

This audit can distinguish a useful fixed reduction from a discount that also helps without a bout on the available comparisons. It cannot exclude any listener effect. Even the 753-case estimate used the outcomes that suggested 10%. Support and paired coverage may reduce this substantially. No probability of detecting a biological response is known.

A and B are directions on one four-channel 16 kHz clock. The [detector](../slow-listeners/slow.py) uses at least five slow marks and removes detections within 15° of any caller before seeking hunting sectors (within 6°, ≥30 detections and ≥20 gaps strictly between 0.25 and 1.6 s). Selection uses later marks. Predictions are conditional on the archived labels and timing, unavailable live. No tag, path, propagation or filter delay bound verifies arrival at B. We assume no between-channel correction beyond the published extraction. Reflections, beam motion, changing company and activity already falling are unresolved. [Known faults](../../tools/known-faults.csv) include mirrored angles, faint trains missed and loss in the half second after a loud click. We keep the file and direction fixed, use no compass and wait beyond the estimated second mark, but later slow clicks can still mask Y. No interpretation as silence, identity or response. New work needs synchronized independent tracks and received click times.
