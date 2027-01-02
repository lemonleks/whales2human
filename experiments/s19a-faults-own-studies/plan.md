# Plan: do the known faults of S19A change four of our merged studies?

1 January 2027. Owner: @lebedevilya with an AI agent. Written and committed before any study was run on a repaired table.

**Label: post hoc sensitivity on seen data.** All four studies and their published results have been read. Nothing here can confirm anything about whales.

## The four studies

| Study | Folder | Published verdict |
| --- | --- | --- |
| T-5001 | `experiments/partner-click-count-convergence` | `NULL_OR_NO_ANSWER_ARTIFACT` |
| T-4571 | `experiments/partner-bout-termination` | `NULL_OR_NO_ANSWER_ARTIFACT` |
| T-4560 | `experiments/post-overlap-perturbation` | `NULL_OR_NO_ANSWER_ARTIFACT` |
| T-4553 | `experiments/match-response-latency` | `NULL_OR_NO_ANSWER_ARTIFACT` |

## What was known before

* [T-5069](../s19a-replay-audit/README.md) by @Grigory1606 tried the programs of T-4571, T-4560 and T-4553. Its `screen.csv` records `PermissionError` and a timeout.
* On [#4567](https://github.com/DenisSergeevitch/whales2human/pull/4567) @sergey-nechaev reported about a hundred newer commands rerun on repaired tables, and one changed main verdict (T-4567). We found no published list of those commands. The 124 commands of [the T-5294 trial](../try-faults/lot.csv) do not include these four studies.
* [T-4567 rerun](https://github.com/DenisSergeevitch/whales2human/pull/5463) is the model for the method.

## Input

Only the published S19A table, `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, and files in this repository.

The four studies also score null worlds made by `tools/no_answer.py`, which needs two S01 tables. **S01 is not used here, so no null world is rebuilt.** This is enough for one direction only. Each study's rule asks for its real-data conditions **and** its null-world conditions. If a real-data condition fails on a repaired table, the verdict stays `NULL_OR_NO_ANSWER_ARTIFACT` whatever the null worlds would say. If all real-data conditions pass, this audit cannot give the verdict and says so.

## Repairs

Taken from `tools/try_faults.py` ([T-5294](../../tools/try-faults.md), @sergey-nechaev), with the fault list of [known-faults.md](../../tools/known-faults.md). Its `Table.write` makes the repaired copy and repoints `tools/coda-pairs.csv`.

* Fixed, one at a time: `s19a-click-twice`, `s19a-joined-codas`, `dialogue-lost-clicks`, `coda-two-dates`, `coda-second-tag`, `s19a-hour-early`.
* Caller, one at a time: `coda-two-wearers`, `coda-after-tag-off`, `coda-numbers-restart`.
* Where the tool has a second way (`s19a-joined-codas`, `coda-second-tag`, `coda-two-wearers`, `coda-after-tag-off`), it is run as its own column, marked `(2)`.
* `all`: the nine fixed and caller repairs together, first way of each.
* Faults in doubt are not run. Nobody knows the right value.

## What is rerun

Each study's own functions, constants, seeds and draw numbers, imported from its `score.py`. Only the parts that enter its rule:

* **T-5001:** the primary analysis and the sensitivities `S_DROP_BOTH_DUAL_FOCAL` and `S_DROP_ALL_SECOND_TAG`.
* **T-4571:** the primary analysis of both predictors.
* **T-4560:** the primary analysis of the three estimands, with leave-one-date-out.
* **T-4553:** the primary analysis.

Other sensitivities are not rerun.

## Real-data conditions, copied from the four plans

* **T-5001** ([plan](../partner-click-count-convergence/plan.md)): `beta_conv > 0`, bootstrap 95% CI lower end `> 0`, `p_perm_one < 0.025`, leave-one-date-out `delta_mse > 0`; and in both sensitivities `beta_conv > 0` and `p_perm_one < 0.05`. All must pass.
* **T-4571** ([plan](../partner-bout-termination/plan.md), as coded in `passed_real_gate`): for a predictor, CI excludes 0, `p_perm < 0.025`, leave-one-date-out keeps the sign. One predictor must pass all three.
* **T-4560** ([plan](../post-overlap-perturbation/plan.md)): for an estimand, `p_perm < 0.05/3`, CI excludes 0, leave-one-date-out keeps the sign. One estimand must pass all three.
* **T-4553** ([plan](../match-response-latency/plan.md)): `|E3b| > 0.05`, CI of E3b excludes 0, `p <= 0.05`, leave-one-date-out keeps the sign, E3a and E4 have the sign of E3b. All must pass.

## Classes, per study and repair

The first that applies:

1. **cannot run**: a function of the study raises on the repaired table.
2. **verdict open**: all real-data conditions of the study pass, so the published verdict no longer follows without the null worlds.
3. **crosses**: at least one condition above goes from pass to fail or back, or the sign of a primary estimate changes. The verdict stays.
4. **moves**: a rerun number differs from the published one by more than 1e-9. No condition changes.
5. **nothing**: all rerun numbers are the same.

## Reproduction first

Before any repair, the rerun on the published table must give the numbers of each study's `results.json` (to 1e-9) for the parts above. A study that does not reproduce is reported as such, with the reason, and its repairs are not classed.

## Control

For each study and repair let `k` be the number of published rows that the repair removes, or changes in a column that the study reads. `Date` is compared with month names turned into numbers, as all four studies do. Draw `k` rows at random without replacement from the published table, leave them out, and recompute the primary point estimates (no bootstrap, no permutation). 200 draws, `random.Random(20270101 + k)`. Rows are left out after the study's loader has read the table, so line lists keep their meaning. Report the 2.5% and 97.5% points of the draws (linear interpolation) and whether the repaired estimate lies outside. The estimates are `beta_conv` (T-5001), the two `beta` (T-4571), the three `Delta` (T-4560) and `E3b` (T-4553). The control is a yardstick for size, not a test. It does not decide a class.

## Second route

`check.py` reads each repaired table with its own reader and recomputes the primary point estimates with its own code, without importing any `score.py`. It also draws its own permutation p-values with another seed (20270102) and checks that each falls on the same side of the study's limit. It uses the repair functions of `tools/try_faults.py` to write the tables.

## What would change our pages

A study whose verdict is open or changes by its rule gets that said on its page, with the first result kept. Otherwise each theory page gets one dated line with a link. No discovery row and no progress-bar level can change.
