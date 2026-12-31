# Replacing the matched coda ends

T-5300 · [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300) · 31 December 2026 · @khakhulin with OpenAI Codex
· [Question and result](../../theories/failed/still-matches.md)
· [Plan before alternate scores](https://github.com/khakhulin/whales2human/blob/1126b31956155bac50541205505d7f60dbc09a32/experiments/still-matches/plan.md)
· [Primary output](results.txt) · [Independent calculation](audit.txt)

## Repeat

Use Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0 as tested. Keep assertions
enabled. Set `D` to the external data directory with the 22 listed S06 MAT
files in `S06/` and the unchanged S19A table under its published name
in `S19A/`. See [input hashes](inputs.sha256), [repository pins](repo.sha256)
and [the parent download instructions](../still-bouts/README.md#inputs).
No network or manual annotation is needed to score. From the repository root
with Bash and an absolute `D` run

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
s=experiments/still-matches
python3 -IB "$s/test.py"
python3 -IB "$s/score.py" "$D" | diff -u "$s/results.txt" -
python3 -IB "$s/audit.py" "$D" | diff -u "$s/audit.txt" -
```

Expect six tests and empty diffs in the tested environment. The optimization
can take a minute. Solvers can return other tied witnesses across versions.
Compare objectives and verify any different witnesses before relying on
secondary numbers. The audit reads the checked-in witnesses. To check
different ones, run it with the alternate output in `results.txt` in a
disposable copy. Original study checks run separately from the root with

```sh
python3 -IB experiments/still-bouts/score.py "$D" | diff -u experiments/still-bouts/result.txt -
python3 -IB experiments/still-bouts/verify.py "$D" | diff -u experiments/still-bouts/verify.txt -
python3 -IB experiments/depth-components/check.py | diff -u experiments/depth-components/result.txt -
```

## What each line measures

[pool.py](pool.py) counts 3,933 entries. Exclude 157 without usable tag and
label coverage. Of 2,353 other-labelled and 1,423 wearer-labelled ends,
45 and 54 lack history, 775 and 476 leave the band, and 1,301 and 797
exceed the prior range. All 232 and 96 remaining have follow-up. Taking
the first eligible end and waiting at least 60 s within tag and label
leaves 38 and 24. Of those 62, 30 form the original pairs. The optimization
starts again from the 328, keeping pair counts per tag fixed.

* [score.py](score.py) checks both parent manifests first. `R` is the
  difference in signed depth residuals, other minus wearer. `D` and `U` are
  the downward and upward contributions as defined [in the plan](plan.md).
  `H` is upward minus downward. [#5240](../depth-components/) prints
  the opposite sign for that last comparison.
* [solve.py](solve.py) assigns a binary variable to each end, limits every
  half-open 60 s interval starting at an end to one selection, and fixes
  both counts. In `guard` and `trend`, each selected end must have exactly
  one selected edge to a partner. Each of three total costs is capped
  separately at its original tag value. `trend` minimizes prior movement
  mismatch without using outcomes. In `free`, counts and spacing remain,
  but only the 20 m cap binds the match. Sorted depths can be paired if
  and only if each prefix of either label has enough partners up to 20 m
  deeper. This follows by checking the two depths at each rank. The program
  checks the resulting pairs directly. It requires optimal termination,
  a dual bound within half an integer unit and agreement with the integer
  objective reconstructed from the chosen rows.
* `witness` gives each tag's means, summed mismatches in metres, metres
  and seconds, and S19A line pairs with header line 1. The optimized
  quantity is named in the schedule. Other columns can vary with ties.
  Endpoint rounding permits up to 0.000002 m difference from the continuous
  optimum. `date`, `omit` and `overall` average within tag, across tags per
  date and across dates. `stress` pairs checked and nominal scores on
  identical surviving rows. `clear` removes known ambiguities and `start`
  checks stillness at onset. Each is applied separately.
* [audit.py](audit.py) reads the original inputs with separate row,
  clock, fault-mask and sampling code. It verifies every reported schedule,
  all 328 eligible keys and residuals and the 6,885 fixed subsets. It
  enumerates the five smaller tags. For the sixth it checks the witnesses
  and uses independent dynamic programming to relax the entire matching
  requirement. In chronological order either skip the next end or take it,
  deduct one from its label's quota and skip forward at least 60 s. This
  proves the positive sign independently, leaving the sharp large-tag
  extrema to the integer solver. Both implementations are by the same agent.
* [test.py](test.py) includes a forced tie and a case with opposite signs
  after grouping. In development one synthetic check wrongly expected a
  pressure sample between grid points to affect stillness. The fixture
  now tests both the ignored sample and the measured endpoint. The study
  code and plan were unchanged.

## Sources and overlap

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm
  Whale Project fieldwork, Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Bioacoustics 2026](https://doi.org/10.1080/09524622.2026.2684665),
  [retagged coda table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate data terms unclear, link only. Used tag, label, time, duration
  and click count. No role tracking or assumptions about unmarked periods.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane Gero,
  Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and
  Peter Teglberg Madsen, *The active space of sperm whale codas*,
  [Mendeley Data v2, 2024](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Transformed
  pressure sampled at the file rate into depth changes. Only derived
  comparisons and public line references included.
* [#5072](../still-listener-coda/plan.md) by @a-sido and [#5159](../still-bouts/)
  by @stanislavliepa supply the screens and reference results. Use
  [attachment limits](../behaviour-labels/deployments.csv) and
  [pressure masks](../pressure-faults/faults.csv) from @sergey-nechaev,
  [S06 limits](../../tools/s06.md) by @Danikanik and contributors,
  [repeated views](../../tools/coda-pairs.md), [shared clicks](../../tools/shared-clicks.csv)
  and [suspect rows](../s19a-rows/rows.csv). [Known faults](../../tools/known-faults.md)
  include clock skips, detached tags and conflicting labels. We use no
  angle channel. The first 22 data rows of [results.txt](results.txt) give
  all views and 14 deployment dates. All are spent, including S01 overlaps.
  Simultaneous views count together within date. Several dates can share
  animals. No new field observations or validated assignments.
