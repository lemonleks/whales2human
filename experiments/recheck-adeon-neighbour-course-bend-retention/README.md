# Does a neighbour's course predict whether a turn lasts?

**The frozen recent-course forecast failed.** Across six reused Blake Escarpment blocks, mean squared probability loss was 0.370781 for the recent neighbour course, 0.319190 for its earlier course and 0.287263 for focal motion alone. We forecast whether the focal track's next two-minute heading was closer to its new or its old course after an already recorded bend.

31 December 2026 · T-1522 · @SeiOkami with OpenAI Codex · [#5403](https://github.com/DenisSergeevitch/whales2human/pull/5403) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/f9a3b630bc4789fa3b6e77d63c05cea869acba2c/experiments/recheck-adeon-neighbour-course-bend-retention/plan.md).

| Comparison | Loss saved by the recent-course forecast | Descriptive 95% block interval |
| --- | ---: | ---: |
| Focal motion alone | −0.083518 | [−0.145315, −0.027469] |
| Same neighbour's earlier course | −0.051590 | [−0.110662, +0.007481] |

The recent course gave worse or equal loss than each rival in 30 of 54 decisions. All one-block removals with refitting gave negative gains against focal motion (−0.102 to −0.060) and the earlier course (−0.069 to −0.036). The largest block supplied 25 of the 54 cases. In the 14 cases across all six blocks where the two neighbour courses favored opposite focal headings, the recent-course forecast lost 0.074765 against the earlier course. The recent and earlier forecasts differed in all 54 cases. A benefit of 0.01 in mean squared loss lies above both descriptive intervals on the recorded geometry and scored support.

## Which tracks contribute

| Item | Count |
| --- | ---: |
| Focal bend anchors examined before a focal issue or exhaustion | 282 |
| Bend anchors without a qualifying neighbour | 189 |
| Focal track issues | 93 |
| Missing follow-up positions | 32 |
| Follow-up segment outside the speed bounds | 7 |
| Scored focal tracks, in 30 recordings across six blocks | 54 |
| Distinct neighbour track keys used in scored cases | 47 |
| Neighbour track keys used twice or more | 7 |

The prefix grouping yielded 11 blocks before geometry and outcomes. The held-date and adjacent-day screen excluded 233 recordings with a track. Among 48 issues where recent A favored B's new direction, 28 were scorable and 11 retained the new heading. Among 45 issues favoring B's old direction, 26 were scorable and 13 retained the new heading. A track key applies only within one recording. The four scored cases outside the #3198 candidate dates spanned two blocks and also favored both controls. Across all scored cases, 12 shared exact recording keys and 50 shared UTC start dates with that previously scored study's broader candidate panel.

In the two radial stresses, alternating minute ranges by ±3% and then reversing the signs, scores were available for 23 cases on five blocks and 12 on four. The gains versus focal motion and earlier course were (−0.003705, +0.019570) and (+0.006577, −0.027083). Both stresses missed the plan's coverage minimum and changed which records were scorable. This sensitivity and the 39 missing outcomes limit wider conclusions. The block interval conditions on the fitted forecasts. The lander records acoustic estimates of position. Tracking error, rapidly changing shared movement, repeated unidentified whales and the availability of echoes remain relevant.

## Replay

Run from the worktree with Python 3.11 or newer. The defaults verify and read ten pinned Git objects. To replay with ordinary files, pass a full tree rooted at the pinned revision as the optional first argument. No audio is needed.

    python -I -B -X utf8 experiments/recheck-adeon-neighbour-course-bend-retention/score.py --cases ../private/cases.json --report ../private/score.json
    python -I -B -X utf8 experiments/recheck-adeon-neighbour-course-bend-retention/check.py --cases ../private/cases.json --report ../private/score.json

Create the destination directory first or omit both output arguments from each command for a read-only replay. The scorer reports **fixed_forecast_failed**. The independent Cartesian-angle implementation rebuilds selection, target, predictions, block intervals, omissions and positional stresses. With the private outputs supplied, it checks every issued row and all scored probabilities. The synthetic replay verifies both agreement and disagreement and checks prefix invariance to loss of future positions.

Credit the [SADEON teams](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), UNH, JASCO and NOAA NCEI, and the [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks using @abarsegov's tracking work. [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) forecast absolute movement. [#2445](https://github.com/DenisSergeevitch/whales2human/pull/2445) compared course straightness between solitary and co-tracked whales. This test requires an observed focal bend and the same neighbour under both comparisons. [#5254](https://github.com/DenisSergeevitch/whales2human/pull/5254) examined next bearing change on Pacific records. The [retired prediction](../../theories/failed/adeon-neighbour-course-bend-retention.md) records the follow-up.
