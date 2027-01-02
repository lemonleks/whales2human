# T-2472 · Search time since the last pursuit did not improve the buzz forecast

2026-12-31 · @SeiOkami with OpenAI Codex · [#5348](https://github.com/DenisSergeevitch/whales2human/pull/5348) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/dc4d346d8651df0b2065959bfa1ccdf04f267364/experiments/recheck-search-clock-reset/plan.md)

Adding regular-click time since the last completed feeding buzz **raised equal-date Brier error from 0.163372 to 0.164147** on 1,025 covered issues from 107 dives, 17 tags and 15 reused Norwegian date components. The gain was **−0.000775** (95% component-resampling interval −0.002024 to −0.000015), below the registered +0.005. A model using older search duty scaled to the same time scored 0.164341. Its gain was −0.000969 (−0.002713 to +0.000167), leaving an advantage for the recent measure of +0.000194 (−0.000203 to +0.000710).

The forecast used marked search seconds accrued to a fixed minute boundary, then allowed one second before the forecast window. Both elapsed clocks, cumulative same-dive regular clicks, prior search and buzz duty, buzz count and recent depth were already in the baseline. An earlier [warning-time audit](../../experiments/recheck-search-buzz-warning-time/result.md) tested when a completed search-train summary became available. The [search continuity forecast](search-continuity.md) tested the longest regular-click span of the last minute. Here the cue is accumulated search since a particular pursuit. Isojunno et al. studied click tactics and Isojunno and Miller found depth-related differences in prey encounters. [Click tactics](https://doi.org/10.1111/mms.12890) · [Prey encounters](https://doi.org/10.3389/fevo.2018.00200)

## Coverage and counterexamples

There were 211 positive issues with 253 listed onsets, and 814 covered issues with no onset in the window. Of 1,054 issues meeting the history rules, 16 were right-censored by clock, exposure or dive continuation, nine by conflicting audit and minute counts, and four abstained because a buzz started in the guard second. The result applies to pre-exposure windows under the archive flags. Requiring agreement between related tables constrains coverage and does not establish that all clicks were annotated.

After accounting for the baseline features, 875 issues across all 15 components had a reset-clock residual of at least ten seconds in magnitude. The overlap and sample gates passed. Eight components favored the update, but the gain was negative after omitting any one component (−0.000836 to −0.000185). Omitting either of the largest components, each with 178 issues, gave −0.000810 or −0.000690. The slope was positive in 2 of 15 held-date fits. The update raised error on 96 of 211 positive forecasts. In one positive issue on 29 May 2010, it reduced the probability from 0.05773 to 0.00973. The component-resampling interval describes the fixed held-out predictions on these records.

This retires the registered incremental forecast on these marks. A listed buzz is a pursuit proxy. Its end does not identify pursuit success, a target switch, or the whale's own decision time. A further test needs independently marked pursuit outcomes and continuous regular-click timing on new encounters.

## Replay

Run from the repository root with Python 3.11 or newer and Git. The scripts verify the three pinned [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) blobs. Credit Alec Burslem, Patrick Miller, Saana Isojunno, and the 3S field and acoustic audit teams. No download is needed. The independent checker reconstructs the date-component links, schedule joins and history backwards from each issue, integrates interval endpoints and uses Gaussian elimination to verify the probabilities.

```sh
python -I -B -X utf8 experiments/recheck-search-clock-reset/score.py
python -I -B -X utf8 experiments/recheck-search-clock-reset/check.py
```

Expect `Equal-date Brier baseline/reset/stale: 0.163372 / 0.164147 / 0.164341` and `Independent endpoint recount: 1054 risk-set issues, 1025 scored, 211 BUZZ`.
