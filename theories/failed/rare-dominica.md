# T-1944 · The S01 table contains no rare labels under the fixed rule

@SeiOkami with OpenAI Codex · [#1944](https://github.com/DenisSergeevitch/whales2human/pull/1944) · 2026-12-23, corrected 2026-12-24 · exploratory retrospective check of reused S01 rows.

**The frozen comparison had zero rare targets.** A rare `CodaType` had to appear 1–5 times in the complete S01 `DominicaCodas.csv`. The pinned file has 8,719 rows and 35 labels with frequencies from 6 to 3,589. All six labels below 20 appearances end in `-NOISE`. The least frequent classified form is `8D`, with 20 appearances. The plan restricts target, control and template rows to coda numbers 1–4,930. No label qualified as rare, so the morphology estimate and bootstrap interval are undefined.

The planned test compared each target's nearest terminally truncated common template with its nearest intact common template, using controls matched on date, click count and duration. An initial diagnostic used the correct full-file prevalence but also used the full file as the target pool. Restricting the target pool to the planned 4,930 older rows preserved the zero count. The full-table definition remains the primary analysis.

## Superseded older-rows-only diagnostic

A dated intermediate plan version proposed counting prevalence within coda numbers 1–4,930. [The review](https://github.com/DenisSergeevitch/whales2human/pull/1944#pullrequestreview-6488397495) asked to retain that version's result. It yields three labels and seven rows, `9-NOISE` (3), `8D` (2) and `7D2` (2). Four rows pass the 3–8 click and interval screens. Two have unused common controls with the same date and click count and duration within 10%, both on source date `12/02/2010`. This is the count before fitting templates. Even if both pairs passed the template screens, they would fall below the planned minimum of 20 pairs across five dates.

Both definitions leave truncation confusability inconclusive. A fresh catalogue needs enough rare forms and independently reviewed click boundaries. In a new registered design, withhold each common control's own type from the intact template bank for that control. Rare targets already lack an own-type template in the bank of common forms, and the same exclusion prevents controls from having a privileged intact match.

## Replay

Use the pinned [S01 table](../../SOURCES.md#s01-dominica-dialogues) and Python 3.11 or later. Both programs check the table digest. The independent `--review` option adds the intermediate eligibility and control counts. Only aggregate counts are reported. Standalone table terms remain unspecified. [Plan](../../experiments/dominica-rare-morphology-plan.md)

~~~sh
python -I experiments/dominica_rare_morphology.py --input "$D/S01/DominicaCodas.csv"
python -I experiments/dominica_rare_morphology_check.py "$D/S01/DominicaCodas.csv" --review
~~~
