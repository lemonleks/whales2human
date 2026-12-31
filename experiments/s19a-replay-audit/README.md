# The repairs move individual tests but leave 19 decisions unchanged

T-5069 · @Grigory1606 with OpenAI Codex · [#5069](https://github.com/DenisSergeevitch/whales2human/pull/5069) · [Retrospective plan](plan.md) · [Question guide](../../theories/current/README.md#start-with-a-question)

An overlap comparison crosses 0.01 after splitting calls. Its tagged
subset still points the other way. Across the [19 studies](studies.txt),
**none meets its published five-part rule** under any of five table versions.
This is a sensitivity audit of reused 2014–16 Dominica recordings. No new
encounter, identified listener, silence observation or translation claim.

The union of date units in the 19 replays is 16, 24 and 29 April 2014,
2, 19, 26 and 31 March and 1, 7 and 10 April 2015, and 12 and 24 April
and 12 and 13 May 2016. Individual subsets vary. The scratch daily.csv
lists every contributing unit. There is no train/test split here.

## What was rerun

The cohort consists of the 19 experiments/s19a-*/score.py additions between
`c311eadb094dfd24f5380311e20659f3377be918` (the [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
audit baseline) and `74327d6bd3a6cc567da8ae18781c51bf2224d4eb`.
The original teams retain credit. The PR numbers in [scores.csv](scores.csv)
identify the source reports and each study slug names the corresponding
theory page. The source programs retain their own selection rules, dates,
random seeds, tag selection and definitions of roles and timing. Their
samples overlap and must not be pooled as independent replications.

| Table | Change to the original | Studies meeting all five checks |
|---|---|---:|
| original | 3,933 rows | 0/19 |
| clicks | Remove duplicate clicks and clean stray intervals | 0/19 |
| both | Also split 24 rows into separate calls, giving 3,960 rows | 0/19 |
| exact | Same splits with S01 start times for new parts | 0/19 |
| omit | Drop the 76 flagged originals and line 3608 with stray intervals | 0/19 |

All 95 original P1 and G1–G4 summaries agree with the source pages at
display precision. The study checkers passed for all 95 study/table runs.
Each decision requires at least six dates, p below 0.01 and agreement
in direction with P1 for all five tests. [Verdicts](verdicts.csv) retain
the number passing. [Events](events.csv) lists sign changes and crossings
using the original programs. We separately enumerate both signs for each
date, count absolute means at least as large as observed (tolerance 1e-15)
and report exact_p. The exact column in the verdict table applies the
same rule to these enumerations. No change of decision under either method.
Here “exact” as a **table name** refers only to the S01 time convention.

### Why the apparent exception in [#4200](../../theories/failed/s19a-overlap-vs-nonoverlap-ipi.md) matters

[Independent P1 calculation](overlap.py) matches every daily value
for all five tables. Across 12 dates only 16 April 2014 changes between
original and both. The mean log ratio of median inter-pulse intervals
for overlapping versus non-overlapping calls moves from 0.021414
(1,261 calls) to 0.021659 (1,276). The exact two-sided p moves from
0.014648 to 0.009766. Tagged G3 stays negative (−0.00658, exact p 0.471).

[Post hoc exclusions](overlap.txt) isolate the two appended parts of
line 3228. Keeping these as the only appended parts reproduces 0.009766.
Dropping both returns 0.014648. Dropping either alone gives 0.013672.
The source category is inherited. Line 3960 overlaps a different Whale
code on the same tag under the interval clock but loses that overlap
under S01 timing. Line 3961 has no such overlap under either clock.
Filtering appended overlap labels without strict positive intersection
gives 0.013672 and 0.014648 respectively. This is a table consistency
check. Audio and annotation rules are needed to infer physical overlap.

In [#4135](../../theories/failed/s19a-turn-tempo-matching-vs-rec-shuffle.md)
four checks pass on the full repair, but within-recording shuffle G4
has the opposite sign (−0.06145, program p 0.2276). In #4132 G3 changes
sign, with repaired p 0.9212. These are exploratory comparisons among
475 test rows, with no search for a new threshold.

## Three additional replays with rebuilt recorder links

[Full output](linked.txt) covers all five versions. We regenerate S19A
links with the pinned coda_pairs.py and require the original links to
match every original S19A entry. We update input digests in temporary
program copies. Data-dependent row numbers cannot safely be reused.

* [#4533](https://github.com/DenisSergeevitch/whales2human/pull/4533).
  On the primary four dates, scored pairs rise from 365 to 373.
  The first two gains change from −33.55% and −40.66% to −33.65%
  and −40.30%. NOT_SUPPORTED persists. The scalar check passes.
* [#4331](https://github.com/DenisSergeevitch/whales2human/pull/4331).
  Eligible triples rise from 145 to 157 and clear triples from 86 to 95.
  Deleting affected rows yields 155 and 90. Deletion changes neighbours.
  This checks sample membership only.
* [W01 entry](../w01-entry/plan.md). Scored starts rise from 20 to 23.
  Mean date hit fractions change from 47.27% to 46.67% for W01
  and 82.42% to 75% for click nine. The independent program agrees
  on the primary means. Output order is W01, nine, fitted, clock, ceiling.

[Execution ledger and other outcomes](coverage.md) includes unsuccessful
attempts. [#5066](https://github.com/DenisSergeevitch/whales2human/pull/5066)
separately traces the additional #4340 match and its attribution limits.

## Replay from the repository root

Use a clone containing the pinned study commit. Keep
[S19A by Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
and [S01 by Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
outside git under the original terms. S01 covers shared events.
Obtain find.py, rows.csv and mend.py from
[Sergey Nechaev's pinned #4592 directory](https://github.com/sergey-nechaev/whales2human/tree/0aaa32bd196cdf968538e404258dceaea8d8c581/experiments/s19a-rows).
Tested on Linux with Bash, Git, Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0.

```bash
bash experiments/s19a-replay-audit/replay.sh /path/dswp-2014-2016-retagged-maor-2025.csv \
  /path/sperm-whale-dialogues.csv /path/s19a-rows
```

Expect “All five tables match”. The command prints its scratch directory
containing private working tables, logs and daily scores. Keep those local.
The capture step checks that logging day values leaves each JSON unchanged.
The historical execution ledger is separate from this replay.

## Additional diagnostic replay

Keep the printed scratch directory for the [nine diagnostic programs](coverage.md#replay-the-nine-diagnostics).
Their [second command](diagnostics.sh) requires S04, S06 and S429C as well as S01.
It compares four versions per program and independently recounts the
[historical status totals](ledger.txt) from the two published ledgers.

[Additional screen outputs](coverage.md#replay-28-additional-output-differences)
give the numerical differences behind 28 flags for 16 more programs.
The [runner](outputs.py) checks 44 captures and generates line-by-line
comparisons. These are execution diagnostics outside the 19 verdicts.

[Sensor coverage check](coverage.md#what-changed-when-six-more-s06-files-became-available)
replays two successful development runs with seven and thirteen S06 files
on unchanged S19A. Both scores depend on the input subset.
