# Plan: repeated Mediterranean codas in studies that T-3340 did not cover

@lebedevilya with an AI agent · 1 January 2027 · written before any program ran on a table without the copies

**Question.** Which of these studies change a verdict, a sign, or a p across its own limit when the second copies are left out?

This is a check of data and methods. It says nothing new about whales.

## What this builds on, and what was seen

[T-3340](../mediterranean-repeats/README.md) (@sergey-nechaev) found 33 codas that stand twice in S782M, listed them and ran the programs published until 26 December 2026 without the second rows. No verdict changed there. Its pairs, programs and rules are used here. Nothing of its work is redone.

We have read its pages, the code of the studies below and their published pages and verdicts. **We have run no program of these studies on a changed table, and the data files were not at hand when this was written.** All of it is exploratory: a reanalysis of tables used many times.

## Which studies

The list is fixed here. It holds the folders of `experiments/` whose programs name S782M or its hash, are not in T-3340's [studies.csv](../mediterranean-repeats/studies.csv) and do not name the repeated rows: 32 folders, at commit `a51690aabe`. Studies of @lebedevilya and of others are treated alike.

The 33 second rows have these `codanum`: `135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`.

**Covered by T-3340 under another name (2).** Their results are quoted from T-3340 and not run again: `recheck-file-five-six-closing` (its #3043) and `recheck-weber-timestamp-bounds` (its #3052).

**Only name S782M, no program of theirs scores a row of it (3):** `no-answer` (hands table paths to the programs of other studies), `pre-post-pause-asymmetry` and `weber-4click-audit`.

**Cannot run, they need a file that we do not have (4):** `balearic-extension` (the IDcall table of S19), `bout-menzerath-compression` (`sperm-whale-dialogues.csv`), `fifth-click-ending` and `slowdown-heldout` (the S28V workbook).

**Read S782M and are run (23).** "Own rule" is what the program itself already drops among S782M rows. Such a rule catches some of the 33 at most, so these studies are run too.

| Folder | Own rule for copies in S782M |
| --- | --- |
| `coda-copies-recount` | through the programs it starts: exact copies |
| `coda-profile-transfer-cross-ocean` | exact: date, place, type, clicks, gaps |
| `coda-transition-irreversibility` | exact: date, place, clicks, gaps |
| `cross-ocean-coda-click-count-vs-tempo-cv` | none |
| `cross-ocean-coda-duration-cv` | none |
| `cross-ocean-coda-duration-kurtosis` | none |
| `cross-ocean-coda-duration-skewness` | none |
| `cross-ocean-coda-final-lengthening` | none |
| `cross-ocean-coda-first-vs-second-ici` | none |
| `cross-ocean-coda-interior-step-asymmetry` | none |
| `cross-ocean-coda-max-ici-position` | none |
| `cross-ocean-coda-penultimate-vs-final-ici` | none |
| `cross-ocean-even-coda-first-vs-last-var` | none |
| `frequency-precision-law` | gaps within 2 ms: date, place, clicks |
| `gap-entropy-scaling` | exact to 1 µs: place, date, clicks, gaps |
| `marking-error-4click` | gaps within 2 ms: date, place (4 clicks) |
| `null-bench` (`measure_types.py` only, the other programs do not open S782M) | none |
| `opening-tempo-cross-ocean` | gaps within 2 ms: date, place, clicks |
| `recheck-interior-jitter-type` | exact: both rows of a copy go |
| `recheck-s782m-shared-type-regional-rhythm-block-transfer` | exact: both rows of a copy go |
| `recheck-tempo-shape-architecture-transfer` | none |
| `rhythm-ratio-quantization` | gaps within 2 ms: date, place, clicks |
| `within-type-tempo-bimodality` | exact to 1 µs: date, place, clicks, gaps |

The commands are those that T-3340's `again.py list` gives for the programs of these folders: every Python command in a code block of a page, as published. Report and plot programs are left out, they open no table.

## Data

| Source | File | SHA-256 starts |
| --- | --- | --- |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6e` |
| S01 | `DominicaCodas.csv` | `53dd44fb` |
| S02 | `pacific_coda_data.csv` | `96bbf264` |
| S03 | `codasp.galapagos.20260423.csv` | `7836c5e6` |
| S19A | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605` |

Only S782M is changed.

## How they are run

T-3340's [again.py](../mediterranean-repeats/again.py) and [tools/rerun.py](../../tools/rerun.md), with no change to any study's program. A check of the hash or size of the table gets the published values. The copies of S782M are written by T-3340's [repeats.py](../mediterranean-repeats/repeats.py):

| Copy | Change |
| --- | --- |
| `once` | without the 33 second rows: the main comparison |
| `nothing` | the same bytes under another path |
| `sure` | without the 26 second rows of sure pairs |
| `first` | without the 33 first rows in place of the second ones |
| `sham1`, `sham2`, `sham3` | without 33 other rows, T-3340's draws |

`once` and `nothing` run on every command. The other five run where `once` or `nothing` changes anything in what a command prints or writes. T-3340 ran them only where a word, p or sign moved. We widen this because its screen does not read p values in JSON.

- **Time:** 600 seconds a command on each table, 4 commands at once, one worker each, at most 900 MB. What stops is reported.
- **A program that stops on a number written in it** (a row count, a score of the published table) gets that number answered and nothing else, as T-3340's `answered.py` does. The result page names each line replaced. If it counts rows with `assert`, it is run without asserts, and trusted only if that prints the published table the same.
- **`measure_types.py`** reads its folder from the variable `D`. Our runner sets it.
- Some studies need numpy. Without it they are "cannot run".

## How a verdict is read, and the classes

The verdict of a study is the one on its current page in `theories/` or, if it has none, on the result page in its folder, with all later corrections. The rule for it is the one that page or its plan gives. Where the program prints the verdict, we compare the two words. Where it does not, we apply the rule to the printed numbers of both runs. A verdict that a page has withdrawn is not counted again: we judge the reading that stands.

Each of the 23 studies that run gets one class, the first that fits:

1. **cannot run:** its main program gives no result on `once` or on the published table
2. **verdict changes:** by the study's own rule the outcome on `once` is another one
3. **a number moves:** a number that its pages give changes in the digits given there
4. **only counts move:** counts of rows, or digits that no page gives
5. **nothing changes**

Beside the class we list every **sign** of a reported effect that turns and every **p that crosses the study's own limit**, also where the verdict stays. Numbers on pages are matched by T-3340's [moves.py](../mediterranean-repeats/moves.py). We read its rows before we use them.

## Controls, and what would make this fail

- **The runner sees a known move.** T-3340 published that T-858's side check goes from +2.31 to −0.48 points, and 31 July 2004 from +15.0 to −7.3. Its [one_day.py](../mediterranean-repeats/one_day.py) needs only S782M. It must give these numbers on our copies, and `repeats.py write` must leave out 33 of 5,291 rows. If not, nothing below counts. T-3340's other control (T-44) needs files that we do not have.
- **Nothing from nothing.** A command whose output changes on `nothing` is unstable. Its changes are not counted as an effect of the copies.
- **Other rows.** If a verdict, sign or p also turns or crosses without 33 other rows (any of `sham1` to `sham3`), we say that the study is sensitive to any 33 rows and do not blame the copies.
- **Coverage.** "No verdict depends on the copies" may be said for these studies only if the main program of each of the 23 ran. Otherwise it is said for those that ran, with their number. The 4 that cannot run stay open.

**Expected:** 0 to 2 changed verdicts. The copies are 33 of 5,291 rows and T-3340 found none.

A second program, `check.py`, writes the copy from the list of `codanum` above by its own code, compares it byte for byte with `repeats.py`'s, and runs again, without `rerun.py`, the main program of every study in which a verdict, sign or limit moves, and of three others drawn with seed 1.
