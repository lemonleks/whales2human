# Random windows share input rows almost everywhere, but purging gives no ten-call gain

@eugeneasib with OpenAI Codex · [Plan before scoring](plan.md) · [Program](check.py) · [All dates](result.txt) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

**At 1,472 of 1,477 eligible starts a shuffled split placed a row of the test window in at least one training window.** Excluding all overlapping training windows or holding out the recording date made this count zero. None of the three splits gave a positive equal-date gain from adding ten earlier partner labels to an own-history forecast.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* the type of the next coda is the outcome here, so the table without the 77 rows that [list a click twice or join codas](../../experiments/s19a-rows/README.md) decides. On it the ten labels gain a little under all three splits, +0.0022, +0.0042 and +0.0044 bits. With whole dates held out the gain runs from −0.005 to +0.015 without one date, and 0.05 was asked, so nothing passes. With the rows repaired it is −0.0058, −0.0014 and −0.0035. The first two splits deal the starts out by lot, and the lot follows the lines of the table. With the rows [in the order of time](../../experiments/s19a-rows/README.md#use-it) they give −0.0055 and +0.0035, added on 30 December.

| Split | Shared test windows | One label, bits | Ten labels, bits | Dates with positive ten-label gain |
|---|---:|---:|---:|---:|
| Shuffle windows | 1,472 | −0.02500 | −0.00303 | 8/12 |
| Remove intersecting histories | 0 | −0.01230 | −0.00098 | 8/12 |
| Leave a date out | 0 | −0.02423 | −0.00061 | 8/12 |

## What crossed the split?

[Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665) supplied S19A. In the [pinned notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/codaspred.ipynb), zero-based cell 201 filters sequences before a shuffled 20% holdout and cell 280 splits constructed examples into three sets. We read the notebook text only. We emulated splitting after constructing windows using five folds and a simpler probability model on separately reconstructed inputs. These overlap counts belong to our windows. They cannot be assigned to the paper or used to estimate optimism in another learner.

The exact [rules](plan.md) require a prior completed call of the same local role and ten of one other role. We discarded 2,456 of 3,933 starts for missing history. A history and target share an identifier only when they use the same original line. The purged comparison lost 5,722 training slots across folds, counting reuse across folds. Other tags can share actual calls with different line numbers. Date holdout also removes those views, using the [register](../../tools/encounters.csv) to unify two formats of 2 March 2015. That single date contributed 1,012 starts and the smallest contributing date just one. Equal weighting limits dominance while leaving high uncertainty on small dates.

At issue time we grant the target's annotated role and start. Only earlier labels ending strictly before that start enter the forecast. Local roles restart at each tag and scene. Completion at a recorder does not establish reception. The baseline uses training frequencies, own repetition and gap-dependent weights. A fixed 10% partner mixture adds either one or ten labels. A training example from another date and tag matched on the span of ten calls lost 0.07949 bits on average. The real partner beats that decoy but the date-held gain falls short of 0.05 bits. Removing one scored date gives −0.00779 to +0.00923. This is not evidence against all partner effects.

[T-1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) by @crimeacs found insufficient evidence with another model. [T-1530](../../theories/failed/call-memory.md) by @makifag motivates the own-history baseline and [T-3106](https://github.com/DenisSergeevitch/whales2human/pull/3106) the local-role rule. [T-3074](../../tools/coda-pairs.md) by @lemonleks catalogues repeated views. Removing every date in that crosswalk plus 31 March 2015 left 1,284 starts on eight dates. Ten-label gain was −0.00663 bits and positive on five dates. Those cases can support a conditional role sensitivity test. Neither panel is new biological evidence.

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5. The program verifies the 3,933-row table and the LF-normalized pair ledger. It asserts completion times, disjoint line sets for the two separated splits and equality of log differences and log ratios.

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
python -I experiments/partner-history/check.py "$d/time.csv" tools/coda-pairs.csv
```

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale Project fieldwork, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026) retagged table at aab40e2. Repository and data terms are distinct. No raw records redistributed. The inspected notebook SHA-256 was 4fd59a91ca6e3bcd872282f267ef32f1080a32b4e7b0d7dc137d4977b4a339c6.
