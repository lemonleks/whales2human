# Does the repeat-buzz forecast travel across clocks and years?

31 December 2026 · @astandrik with OpenAI Codex · Exploratory reuse

This is the first public record of a completed local investigation. The [original local plan](plans/PLAN.md) came before our two 2019 scores. The later decisions below came after seeing results. The recordings, the 2019 return counts and much of the clock sensitivity were already public. There were no unseen encounters reserved for confirmation. Local times and checksums document the sequence we report. They do not establish an independent public preregistration.

## What did we test?

On four Norwegian encounters, [#5164](https://github.com/DenisSergeevitch/whales2human/pull/5164) found that learning of another buzz start on A helped forecast a start on B. Both animals wore tags. At the start of a minute on B, ask whether B will start a marked buzz in the next 60 seconds. Require B to be at least 20 m deep and three minutes without a marked start. On A require a marked start in the two minutes before the cue minute. The cue is an additional start in that minute. Keep the two wearers' measured movement histories. Include B's regular search activity before the cue and compare the same forecast with and without the fixed 1.5 odds contrast.

The published rule uses A's last full minute ending at least 30 seconds before the forecast. We use the same event times to put the end exactly 30 seconds before B's decision in both directions. The window runs from 90 seconds before issue, inclusive, to 30 seconds before, exclusive. The latest available whole-minute motion observations on A remain unchanged. The rival explanation is that the ages of the original bins and the cases that qualify matter to the score. Measure actual enrolment changes and re-estimate on the intersection.

Use whole encounters as folds and give each equal weight. Retain the 1% reduction in mean log loss, positive gain omitting pair 259, and the timing comparisons of #5164. The [exact screens, fits, controls and failure criteria](plans/PLAN.md) specify the numerical test. The clock and coverage records do not establish whether B heard A. Heterogeneous tag histories and shared prey remain possible explanations.

## Decisions and overlap

| UTC, 31 December | Decision | Evidence already seen |
|---|---|---|
| 07:54:56 | [Original rule and the common 30 s buffer](plans/PLAN.md) | #5164 and its ancestors, clock tables, availability of raw fields |
| 07:59:10 | [Weight, directional and timing checks](plans/FOLLOWUP.md) | First 2019 scores, including the adverse comparison |
| 08:01:38 | [Millisecond sweep and stronger deletion test](plans/RESOLUTION.md) | The whole-second results, including the narrow success at 81 s |
| 08:07:42 | [Transport and case influence](plans/TRANSFER.md) | The 2019 sweep and earlier papers, including the two targets from #5063 |
| 08:09:35 | [Both directions across years](plans/ENVELOPE.md) | Transport at three settings |
| 08:18:56 | [Between-grid sensitivity](plans/CONTINUUM.md) | The discrete transfer maximum |
| 08:22:43 | [Joint sighting and distance checks](plans/CLOCKS.md) | Separate clock screens on pair 259 |
| 08:26:29 | [Hiding the lag feature and edge attribution](plans/DIAGNOSTICS.md) | Both transfer curves and the 2019 transitions |

[File digests](plans/history.tsv) correspond to these eight local records. The first one used N for the native rule and R for the common end relative to B. Throughout, an age refers to the end of the sound window, not to the time taken for sound to travel. Four active-pair directions and their reverses share four encounters. A trio and two pairs from 2005 and 2017 provide three other previously studied groups.

## What would change the decision?

The comparison can test the stability of a finite forecast across window choices. Four test groups cannot produce a one-sided sign probability below 1/16 even under independent, symmetric signs. Sweeping more ages does not create more encounters. We do not infer the absence of a listener response. A future biological test needs new nearby pairs, independent clocks and movements, and verified arrivals. Freeze the prediction time and the comparator before seeing those outcomes.
