# Deep search in buzz-free sonar windows

2026-12-31 · T-89 · @SeiOkami with Codex · [#5259](https://github.com/DenisSergeevitch/whales2human/pull/5259) · Exploratory measurement audit, planned 30 December.

One of two buzz-free windows during documented sonar contained substantial marked deep regular clicking in both five-minute halves. The medium-power active sonar case, from the component beginning on 10 July 2017, held **264.4 s and 148.2 s** of marked RC at depth. Removing the first scored minute left **208.6 s and 148.2 s**. Moving the tag marks by ±1 s left both original totals unchanged. Its matched pre-exposure window also showed search, with one marked buzz and 249.2 s and 203.041 s of deep RC. In the other real buzz-free window, neither half showed deep RC by this criterion. This one stable case defeats a universal interpretation of a buzz-free endpoint as continuous interruption of deep acoustic search. Recurrence across dates was not observed.

| Scored ten-minute window | All active | Matched active | Matched clean baseline |
| --- | ---: | ---: | ---: |
| Buzz and substantial deep RC | 13 | 6 | 8 |
| Buzz, criterion for deep RC unmet | 2 | 1 | 0 |
| Buzz-free and substantial deep RC | 1 | 1 | 0 |
| Buzz-free, criterion for deep RC unmet | 1 | 1 | 1 |
| Outcome unresolved | 0 | 0 | 0 |
| Total | 17 | 9 | 9 |

The real-window count is **1/17** overall and **1/2** among windows without robust positive BUZZ evidence. Both of those windows classify as buzz-free. The matched comparison is **1/9 vs 0/9** overall, or **1/2 vs 0/1** among classified buzz-free windows. The nine pairs span seven recording components. In one pair the placebo alone was buzz-free and its RC fell below the criterion. The paired frequencies are too sparse to characterize a sonar effect.

| Earliest date in component | Eligible active | Matched | Stable counterexamples |
| --- | ---: | ---: | ---: |
| 2009-06-09 | 1 | 1 | 0 |
| 2016-05-13 | 1 | 1 | 0 |
| 2017-06-28 | 1 | 1 | 0 |
| 2017-06-29 | 1 | 0 | 0 |
| 2017-07-05 | 1 | 0 | 0 |
| 2017-07-07 | 2 | 0 | 0 |
| 2017-07-10 | 2 | 2 | 1 |
| 2019-08-29 | 3 | 1 | 0 |
| 2019-08-31 | 3 | 1 | 0 |
| 2019-09-10 | 2 | 2 | 0 |

There were 81 named sonar boundaries after a prior sonar-off bin. Ten had incomplete schedule support. Of the other 71, two had unsupported clocks, 18 lacked unique history joins, one had earlier sonar in its history, 28 had no marked recent buzz, and five had shallow preceding bins. Eight eligible real starts lacked a matched control. Removing the largest component, 2019-08-29 under the frozen tie breaker, leaves **1/14** overall and **1/2** among buzz-free windows. Removing three deployments with known cross-release buzz-count discrepancies leaves **1/15** and **1/2**. Both audit-only sensitivities give the strict counts. The scorer's private output logs all exclusions, matches and outcome evidence.

The presence of deep RC establishes an annotation-level counterexample during the assayed interval. The minute marks leave exact received pulse timing, short interruptions, buzz masking, prey pursuit and capture unresolved. The release does not provide continuous audio verification. All the dates had already contributed to the Norwegian 3S research program here. The published population findings and the original [T-89](../../theories/failed/positive-control.md) coverage verdict still stand. A new test needs continuous tag audio with independently audited search clicks and buzzes, actual received pulse timing, and a depth record to distinguish a true change in pursuit from an acoustic marking failure.

## Replay

The [immutable plan](plan.md) is commit `126b2903d272c2ccd0df0181f231dda6a7dba5a5`. The prescore clarification in [clarification.md](clarification.md) states the matching distance explicitly. Both scripts verify the three SHA-256 pins by reading the Git objects at the plan's base. The scorer first checks synthetic observations representing a stable witness, agreement on no positive search evidence, and a buzz crossing the boundary under clock stress. The separate checker reconstructs each schedule window and matched control and sweeps clipped event edges, independently verifying the classification and exact supported RC durations in all three panels.

```sh
python -I -B -X utf8 experiments/recheck-sonar-search-without-buzzes/score.py --private-cases ../private/cases.json
python -I -B -X utf8 experiments/recheck-sonar-search-without-buzzes/check.py
```

Use an existing private directory beside the worktree for the case manifest. The checker prints `CHECK PASS strict: 17 eligible, 9 matched, real 1/2 vs placebo 0/1 buzz-free; deep RC ms [[264400, 148200]]` and agrees for both audit-only panels.

Credit Alec Burslem, Patrick Miller, Saana Isojunno and the 3S field and acoustic audit teams for [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), and the credited CC BY 4.0 adaptations from [#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107) and [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847). Earlier interpretations of buzz and search during exposure come from [Isojunno et al. 2016](https://doi.org/10.1890/15-0040) and [Isojunno et al. 2021](https://doi.org/10.1111/mms.12890). No source rows are included here.
