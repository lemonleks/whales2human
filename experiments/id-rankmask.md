# Split-click agreement depends on which rows survive

[Plan](id-rankmask-plan.md) · [Code](id_rankmask.py) · [Coverage and disagreements](id-rankmask.csv) · [Link and timing checks](id-rankmask-faults.csv)

Only April 29, 2014 reached ten scored series under any mask. The [transfer plan](id-ranktransfer-plan.md) requires two such dates. On that date split 1 retained six agreements, all already retained agreements in the full analysis. Split 0 increased disagreements from one to two on the same seven retained series. A zero in split 1 therefore gives no evidence that the measurements improved.

| Date | Mask | Complete | Scored | Disagreements | Both stable | Disagreements retained | High left / right retained |
|---|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | Full | 76 | 18 | 5 | 7 | 1 | 2 / 3 |
| | 0 | 70 | 12 | 4 | 8 | 2 | 1 / 3 |
| | 1 | 70 | 12 | 3 | 6 | 0 | 2 / 2 |
| 2015-04-01 | Full | 57 | 3 | 0 | 3 | 0 | 0 / 0 |
| | 0 | 55 | 5 | 1 | 4 | 0 | 0 / 0 |
| | 1 | 53 | 2 | 0 | 1 | 0 | 0 / 0 |

Neither March 19, 2015 nor May 12, 2016 supplied a scored series. The [#3321 masks](paired-profiles/views.py) require three valid measurements on each side for full. Split 0 takes even matched indices on the left and odd on the right, starting at zero. Split 1 reverses them. Both require two valid values per side. Training rows and feasible three-group cuts can change, so split scores need not be a subset of full scores. For April 1 split 1 only one scored series was common with full and none was jointly retained. No score threshold changed.

## Timing and provenance

All 205 non-sw090 links matched source line and tag keys. No exact duplicate link appeared. On sw078, 13 lines reused across links excluded 14 links under the global endpoint rule. The 191 remaining links spanned 24 of 25 original groups. Normalizing Hebrew and numeric month spellings on sw078 and sw133 gave one calendar date per deployment code. Rechecking relative-time matches against all same-tag marks removed 14 otherwise unique click pairs for within-tag collisions at ≤1 ms, leaving 854.

The [clock fault list](../tools/known-faults.csv) puts a skip at 6,432 s on sw091a. All 70 retained links there come after it. All 17 retained sw078c links precede its 16,346 s breakpoint. None straddled a breakpoint. Analysis uses relative intervals and strict earlier ordering within tags. Omitting both affected dates leaves only sw119 with scores. This cannot validate absolute clock alignment.

An additional check traced one truncated sw119 interval chain. Its zero interval stopped reconstruction at three of five marks. It contributed training data to five full predictions and no split predictions. No scored row itself used that shortened series as target. This affects comparability. Missing surface calls, echo ambiguity and uncertain IPI quality also limit interpretation. No source was assigned from wearer labels.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../experiments/s19a-rows/README.md) repaired no chain is cut short. It was line 3641 of S19A, which holds a click twice. The full fit then has four disagreements on 29 April instead of five. Split 0 still raises them from one to two on the seven retained series, and split 1 still has none.

## Replay

Use the [#3321 inputs and credits](paired-profiles/README.md#inputs) for the Dominica Sperm Whale Project recordings, Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment) table and @lemonleks' [#3074 catalogue](https://github.com/DenisSergeevitch/whales2human/pull/3074). Place the table under S19A and catalogue as `coda-pairs-62225543.csv`. Run `python3 -IB experiments/id_rankmask.py "$INPUTS"` with Python 3.11. An optional second argument specifies the [transfer helper](id_ranktransfer.py). This audit independently verifies timing matches and uses the shared forward fit and stability scorer. Common columns compare each mask to full on identical targets while allowing different training histories.
