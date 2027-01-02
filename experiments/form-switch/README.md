# Retrospective response forecasts and power for a specified switch

[T-5358 · Result](../../theories/current/form-switch.md) ·
[Rules and prior access](plan.md) · [Expected output](expected.txt) ·
[Input hashes](inputs.sha256)

Tested with Python 3.12.16, NumPy 2.3.5 and xlrd 2.0.2.
Run from the repository root with assertions enabled in an environment
containing those dependencies. The program reads original tables in place,
verifies the manifest before scoring and prints aggregate counts only.

```sh
python3 -IB experiments/form-switch/check.py s19a.csv may
```

* [S19A](../../SOURCES.md#s19a-retagged-deployment). Save the unmodified
  [retagged CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as `s19a.csv`. Dominica Sperm Whale Project field data. Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, [Bioacoustics, 2026](https://doi.org/10.1080/09524622.2026.2684665).
  The project [cross-tag table](../../tools/coda-pairs.md) by @lemonleks
  with Claude Code, [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074),
  is read at its repository path for credit disputes and donor exclusion.
* [S04](../../SOURCES.md#s04-may-recordings). Put the thirteen original
  XLS files in `may/` under their listed names. [Annotation folder](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K).
  Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant,
  [Scientific Reports, 2025](https://doi.org/10.1038/s41598-025-97009-z).
  DSWP and CETI collection, Gero and Mevorach annotation and Gubnitsky
  processing. We use a previously selected subset of the launch inventory,
  excluding overlapping views and disputed sheets 140b 27 and 143a 8.
  The original plan named a different study in error. The explicit list
  and hashes were correct from the start. [#5095](https://github.com/DenisSergeevitch/whales2human/pull/5095)
  used other sheets. No cross-panel independence is inferred from filenames.
* No separate permission to redistribute the external inputs is assumed.
  Obtain originals from the source links. No recordings are used.

## Reproduction notes

[records.py](records.py) implements the two eligibility checks with common
time and role definitions. In the first table, credit, prior, scope, form
and time are sequential exclusions from focal onsets. Kept is the switch
sample. Size and scored count nested ending-test subsets. One response can
supply history for another. Templates exclude the entire linked date group,
yet other training dates can be chronologically later. This is a retrospective
comparison. No May data enter the templates. Gaps without annotations provide
no evidence of silence.

[check.py](check.py) recomputes ending forecasts and controls. The control
replaces a single share, preserving the receiving row's two-gap total. Each
of the cell's shares occupies a given slot once across all circular shifts.
Mean score over donors therefore suffices. The disjoint check keeps the
original control set. The earlier thresholded prediction failed. Its
coefficient sensitivity was calculated afterwards.

[switches.py](switches.py) uses integer counts and rational probabilities.
For each outside count there are two labels, nine eligible target forms
and ten distinct preceding forms per target. The two labels are dependent
directions of the same comparison. A constant cell adds a fixed value to the
score. Dropping that value cancels a common factor from all assignment weights.
With the score T, the alternative-to-null likelihood ratio increases as
4^T. Taking the largest ratios first, randomizing at the threshold to spend
exactly 5% under the null, maximizes the probability of detection. This
grants foreknowledge of the tested rule and direction. Searching among 900
rules is not a test of that size.

The bound with arbitrary binary labels enumerates every nonconstant label
count per variable cell. It even allows different definitions across cells.
One can ignore an extra cell, so constant labels cannot improve the maximum.
The assumptions include independent uniform placements **under the working
null**, not actual independence of successive animal behaviors.

For @wargoblin, OpenAI Codex replayed the two original local analyses and
their independent audits, checked the 13 sheet hashes against the launch
inventory, consolidated the eligibility code and recomputed power using
exact fractions. The comparison of all positive weights and the illustrative
three-group example followed inspection. These are aggregate reproduction
targets on reused recordings.
