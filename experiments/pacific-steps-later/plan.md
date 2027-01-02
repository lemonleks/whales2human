# Plan: coarsely timed Pacific codas in the studies that T-3399 did not cover

@lebedevilya with an AI agent · 1 January 2027 · written before any program of these studies was run on a changed table

**Question.** 2,276 of the 24,237 rows of S02 have gaps measured in steps of 12.5 ms ([T-3399](../pacific-steps/README.md), by @sergey-nechaev, first seen by @yesetsissenov). For studies that T-3399 did not cover: does a verdict change, a sign flip, or a p cross its own limit when these rows are left out?

This is a check of data and methods. It says nothing new about whales. It does not change any study's program or page.

## Seen before this plan

- The results of T-3399, and its rows: 2,276 rows on 21 days.
- The published numbers and verdicts of the studies below, and of [T-5203](../clan-packing-resolution-dates/results.md) (@antonakulov), where one verdict of @lebedevilya does not survive.
- [T-5052](../coda-shape-table/README.md) (@egbred) already scores, without the coarse days, the correlations that many of these studies measure. Its table was not opened for this plan, but its statement that many gaps go together was read. It does not rerun the studies' own rules.
- No program of the studies below was run on a changed table by us. **This is exploratory.**

## The list

A text scan of `experiments/*/*.py` at commit `a51690aabe` finds 193 folders that name S02 by file name or SHA-256. 87 of them are not in the [studies list](../pacific-steps/studies.csv) of T-3399 and never mention the grid. We sorted the 87 by reading their code and command lines.

| Class | Folders |
| --- | ---: |
| Small study with the same pair of programs, `score.py` and `check.py`: run | 60 |
| Other study that reads S02 as data and needs only files we have: run | 12 |
| Needs other files: not tested | 10 |
| Covered by T-3399 under another name | 2 |
| Only names S02 | 3 |
| **All** | **87** |

**Small studies (60), most by @kviz781:** `cross-ocean-coda-click-count-vs-tempo-cv`, `cross-ocean-coda-duration-skewness`, `cross-ocean-coda-final-ici-share-vs-nclicks`, `cross-ocean-coda-final-lengthening`, `cross-ocean-coda-first-ici-share-vs-nclicks`, `cross-ocean-coda-first-vs-second-ici`, `cross-ocean-coda-half-pace-ratio`, `cross-ocean-coda-interior-cv-vs-duration`, `cross-ocean-coda-interior-step-asymmetry`, `cross-ocean-coda-max-ici-position`, `cross-ocean-coda-penultimate-vs-final-ici`, `cross-ocean-even-coda-first-vs-last-var`, `cross-ocean-seq-duration-lag1-perm`, `cross-ocean-seq-ici-last-lag1-perm`, `cross-ocean-seq-ici1-lag1-perm`, `cross-ocean-seq-mean-ici-lag1-perm`, `cross-ocean-seq-nclicks-lag1-perm`, `s02-4click-cv-vs-duration`, `s02-4click-ici2-vs-ici1-ratio`, `s02-4click-ici21-vs-dur`, `s02-4click-ici3-vs-ici2-ratio`, `s02-4click-ici31-vs-dur`, `s02-4click-ici32-vs-dur`, `s02-4click-last-vs-first-ici-ratio`, `s02-5click-cv-vs-duration`, `s02-5click-edge-vs-interior-ratio`, `s02-5click-ici2-vs-ici1-ratio`, `s02-5click-ici21-vs-dur`, `s02-5click-ici3-vs-ici2-ratio`, `s02-5click-ici32-vs-dur`, `s02-5click-ici4-vs-ici3-ratio`, `s02-5click-ici41-vs-dur`, `s02-5click-ici43-vs-dur`, `s02-5click-last-vs-first-ici-ratio`, `s02-6click-cv-vs-duration`, `s02-6click-edge-vs-interior-ratio`, `s02-6click-ici2-vs-ici1-ratio`, `s02-6click-ici21-vs-dur`, `s02-6click-ici3-vs-ici2-ratio`, `s02-6click-ici32-vs-dur`, `s02-6click-ici4-vs-ici3-ratio`, `s02-6click-ici43-vs-dur`, `s02-6click-ici51-vs-dur`, `s02-6click-ici54-vs-dur`, `s02-6click-last-vs-first-ici-ratio`, `s02-7click-cv-vs-duration`, `s02-7click-edge-vs-interior-ratio`, `s02-7click-ici2-vs-ici1-ratio`, `s02-7click-ici3-vs-ici2-ratio`, `s02-7click-ici4-vs-ici3-ratio`, `s02-7click-ici5-vs-ici4-ratio`, `s02-7click-ici61-vs-dur`, `s02-7click-ici65-vs-dur`, `s02-8click-cv-vs-duration`, `s02-8click-ici71-vs-dur`, `s02-final-ici-share-vs-duration`, `s02-final-step-ratio-vs-duration`, `s02-ici-cv-vs-nclicks`, `s02-ici1-share-vs-duration`, `s02-nclicks-vs-mean-ici`.

**Other studies run (12):**

| Folder | Commands |
| --- | --- |
| `blake-calls` | `after.py` |
| `clock-bound` | `score.py`, `verify.py` |
| `coda-click-count-transitions` | `score.py`, `check.py` |
| `gap-contrast` | `audit.py`, `audit.py --posthoc`, `check.py` |
| `gap-factorization` | `factor.py`, `precision.py` |
| `pacadj` | `verify.py`, `support.py`, `score.py`, `review.py` |
| `pacific-overlap-lock` | the Pacific part: `load_pacific` and `score_pacific` of `score.py`, then `recount.py`. The Dominica part needs worlds that are not in the repository |
| `recheck-nearby-clan-contrasts` | `score.py`, `check.py` |
| `recheck-pacific-identity-placement` | `score.py`, `check.py` |
| `recheck-s02-local-tempo-scale` | `score.py`, `check.py`, `review_checks.py` |
| `step-mixture` | `fit.py`, `sign.py`, `census.py S02`, `pairing.py` |
| `t2018-circularity` | `score.py`, `check.py` |

**Not tested, needs other files:**

| Folder | Missing |
| --- | --- |
| `adeon-run-types` | S28V and the S01 dialogue table |
| `chirrups` | click lists of S429C |
| `galapagos-ocean` | sea temperature and optics tables |
| `hunting-rows` | click lists of S429C and tag files |
| `hunts-in-sound` | sound and click lists of S429C |
| `null-bench` | the S01 dialogue table |
| `photo-forms` | the tables of Cantor et al. 2016 |
| `recheck-closing-disjoint` | S05 (Haifa annotations) |
| `slowdown-heldout` | S28V |
| `when-done` | S05 and saved model inputs |

**Covered, or only names S02:**

| Folder | Why it is not run |
| --- | --- |
| `fair-chance-replay` | T-1488, run by hand by T-3399 |
| `runs` | the pace rule of W01, run by hand by T-3399 |
| `mediterranean-repeats` | names S02 only as a path in its own runner |
| `one-day-two-names` | a runner of other programs; T-3399 leaves it out by name |
| `fault-audit` | a runner of other programs |

## Inputs and copies

| Source | SHA-256 |
| --- | --- |
| S02 `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| S782M | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| S01 `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| S03 `codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` |
| S19A | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |

Only S02 is changed. The copies come from [coarse.py](../pacific-steps/coarse.py) of T-3399, unchanged, with its rule and seeds. A row is coarse if it is dated from 1 June 1992 to 30 April 1993 and every gap of it is a multiple of 5 ms within 0.051 ms.

| Copy | Change |
| --- | --- |
| `plain` | none |
| `without` | the coarse rows are left out |
| `loose` | each coarse gap is moved evenly by at most 6.25 ms, and the stored duration follows (seed 20261226) |
| `sham1`, `sham2` | whole other days are left out, drawn with seeds 1 and 2, until about as many rows are gone |
| `sham3` to `sham20` | the same with seeds 3 to 20, only for a study where `without` or `loose` moves a verdict, a sign or a p across its limit |

[times.csv](../pacific-clock/times.csv) of T-4403 (@crimeacs) points at rows of S02 by their number. In a copy with rows left out, the entries of these rows are dropped and the others renumbered. Three studies use it.

## How the programs run

Each program runs unchanged, in a copy of the repository made from the commit under test, one copy for each table. Hash and size checks are answered as T-3399 answered them, by the child process of [tools/rerun.py](../../tools/rerun.md) (T-2643, @Danikanik): it gives a changed file the digests and size of the published one. On macOS the sandbox of that tool closes the network and writing outside the work folder. Assert statements stay. **One command gets 600 seconds.** Longer is "too slow" and the study is not tested.

We do not use the runner `again.py` of T-3399. It starts the control copies only when its text reader flags a change, that reader does not see a p written as `"p_val": 0.01`, and it does not renumber `times.csv`.

## How a verdict is read

**First, the published table.** For a small study the verdict on `plain` must be the word on its result page. If it is not, the study is "not reproduced" and gets no class.

**Studies that write JSON** (the small studies and `coda-click-count-transitions`):

- **Verdict:** the field `verdict` differs from `plain`.
- **Sign:** a statistic (a decimal number whose name does not start with `p` and is not part of an interval) is above 0 on one table and below 0 on the other, and larger than 0.0001 on one of them.
- **Limit:** a p (a field whose name starts with `p`) is at most L on one table and above L on the other. L is every constant against which the study's `score.py` compares a p. If the program has none, .01.
- **Gone:** a number of `plain` is missing or empty.

**Studies that print text:** we compare the lines with `plain`. Lines where a verdict word, a sign or a p across .05, .025 or .01 moves (the reader of `tools/rerun.py`) are read by hand against the rule of the study's page, and every line read is listed.

**Classes, as in T-3399:**

1. The verdict changes on `without` or `loose`, and on neither `sham1` nor `sham2`.
2. The verdict changes there, and on a sham too.
3. A number moves, the verdict stays.
4. Nothing moves.

Beside the class stand the moved signs and limits. For each moved verdict, sign or limit we say in how many of the 20 sham sets the same statistic moves the same way.

**Expected:** few verdicts change. **The check counts as complete** if at least 75% of the 72 studies to run are tested. Below that the page says "incomplete" first.

## Reporting

One CSV holds every study and every compared statistic on every copy. The page names only the studies where a verdict, a sign or a limit moves, with the control beside each.

**These studies are not independent.** Many measure nearly the same thing, a ratio or spread of gaps against duration, on the same rows ([T-5052](../coda-shape-table/README.md), @egbred, puts 173 such studies in one table). A count of studies that move is not a count of independent findings.

A second program, `check.py`, rebuilds the coarse rows from the rule with its own code, reads the saved outputs again by the rules above and compares with the CSV. The studies' own `check.py` programs run on the same copies, as a second computation of their numbers.
