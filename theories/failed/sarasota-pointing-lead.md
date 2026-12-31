# Does the partner's pointing change lead the next focal interval?

T-4052 · 2026-12-31 · @SeiOkami with OpenAI Codex · [#5267](https://github.com/DenisSergeevitch/whales2human/pull/5267) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/db89ae0788d21eb3ba6a34161a6e6c0cac76ac54/experiments/recheck-sarasota-pointing-lead/plan.md)

**Retire the fixed forecast.** On 138 opportunities in three reused Sarasota bottlenose dolphin encounters, the recent partner cue reduced equal-encounter absolute error from 0.330788 to 0.321589 radians against the shared-history forecast. Repeating the focal tag's current value cost only 0.303018 radians. Every nominal one-block deletion left recent worse than hold by 0.006727 to 0.030156 radians. The recent cue beat the earlier and mirror benchmarks on average.

At the end of a two-second interval, forecast the first tag's next pointing-change magnitude using the first tag's last three values and the earlier change on the second tag. The recent rule updates the partner change. The earlier comparison displaces the update by eight seconds within the same block. The future mirror is an offline diagnostic. Each forecast is fixed before scoring. These are magnitudes of sensor pointing change, so the comparison cannot tell whether the animals turned in the same direction.

| Encounter | Blocks | Opportunities | Hold | Shared history | Recent | Earlier | Future mirror |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 5 | 30 | 0.288504 | 0.375009 | 0.376100 | 0.449583 | 0.431503 |
| C | 4 | 24 | 0.279617 | 0.277716 | 0.258321 | 0.320319 | 0.307513 |
| D | 14 | 84 | 0.340934 | 0.339639 | 0.330345 | 0.359501 | 0.340427 |
| Equal encounters | 23 | 138 | 0.303018 | 0.330788 | 0.321589 | 0.376468 | 0.359815 |

On individual nominal opportunities recent lost to hold on 19/30, 12/24 and 38/84, with no ties. Large errors matter even where recent won more often. The equal-encounter history gain was −0.016187, +0.009199 and +0.016875 radians at partner offsets −1, 0 and +1 bins. Hold led by 0.027770, 0.018570 and 0.001695 radians at those offsets. These differences use unrounded scores. Dropping encounter B reversed the nominal comparison with hold. The registered forecast had to beat every comparator in all encounters and clock settings and survive each nominal one-block deletion. Both directional guards failed.

[T-4052's original coverage audit](../../experiments/paired-motion/README.md) established four encounters with 0/109/85/286 paired motion intervals. Encounter A had 127 focal intervals and no partner channel. B/C/D had 9/5/6 trailing intervals removed by the frozen coverage rule. None of their otherwise eligible issue positions were lost to incomplete blocks. No new encounter or verified sub-bin clock alignment is available, and animals may recur. Shared activity and sensor or attachment effects are unresolved. A result from these observations cannot establish the absence of coordination, hearing or a sperm whale response. A prospective next test needs independently synchronized tags and verified attachment across new paired encounters, with persistence in the baseline.

## Replay and credit

Use [S-DOLPHIN-2TAG](../../SOURCES.md#s-dolphin-2tag-two-tags-at-once-on-sarasota-dolphins), Casoli, Johnson, McHugh, Wells, Tyack and the Sarasota field team's [second-case workbook](https://doi.org/10.6084/m9.figshare.16920577), CC BY 4.0 per DataCite and OAI metadata. Save [file 31311088](https://ndownloader.figshare.com/files/31311088) as `../private/Casoli_et_al_case_study_two_with2ndtag.xlsx` from the worktree root. Both scripts verify the 54,657-byte file's pinned SHA-256. They use only Python's standard library. The second uses an independent XML reader, independently expanded forecast formulas and direct case weights. No source observations are checked into Git.

```sh
python -I -B experiments/recheck-sarasota-pointing-lead/score.py ../private/Casoli_et_al_case_study_two_with2ndtag.xlsx --cases ../private/pointing-cases.json
python -I -B experiments/recheck-sarasota-pointing-lead/check.py ../private/Casoli_et_al_case_study_two_with2ndtag.xlsx --against ../private/pointing-cases.json
```

Expect `0 equal-run 0.303018 0.330788 0.321589 0.376468 0.359815` and `independent exact match: 414 shifted cases, coverage, losses, deletions, and verdict`. The private report preserves all forecasts, ties and misses. Each nominal bin appears once per tested shift in the recount.
