# Does 5R1 timing shape carry across the wearer's next coda?

2026-12-31 · @SeiOkami with Codex · T-4206 follow-up

[#4206](https://github.com/DenisSergeevitch/whales2human/pull/4206) found 5R1 shape similarity in catalogue order. [#4716](https://github.com/DenisSergeevitch/whales2human/pull/4716) recovered it by clock on overlapping dates against date-wide shuffles. A wearer's characteristic shape or short-term bout conditions could pass that test. Here the comparison preserves the wearer's local distribution. [#4183](https://github.com/DenisSergeevitch/whales2human/pull/4183) and the one-copy [#4826](https://github.com/DenisSergeevitch/whales2human/pull/4826) compare positions within each coda. [#4883](https://github.com/DenisSergeevitch/whales2human/pull/4883) relates shape to same-call duration. [#4169](https://github.com/DenisSergeevitch/whales2human/pull/4169) scores click count. [#4998](https://github.com/DenisSergeevitch/whales2human/pull/4998) assesses cross-caller slope. The target here is the wearer's next listed coda, conditional on both codas being 5R1 and assessed after the target ends. No recipient is assigned.

## Inputs and exclusions

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, with Dominica Sperm Whale Project recordings. All 14 dates in the encounter register are reused (seven development, seven spent). Use them retrospectively with one tag per date. Wearers may repeat across dates. Known results include #4206 and #4716. Metadata alone showed 247 focal 5R1 calls and three-call blocks on ten dates before quality screens. No new score or reservation. Link to the input and publish derived summaries.

Hash binary bytes before reading. Read the three annotation tables via `git show` at `34c5f5b107269ce2d2b4ea72fefae4b7247a8393`.

| Input | SHA-256 |
| --- | --- |
| S19A `retag.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| `tools/coda-pairs.csv` | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| `tools/shared-clicks.csv` | `6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2` |
| `experiments/s19a-rows/rows.csv` | `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494` |

Normalize day-month-year spellings, mapping Hebrew March and May to 03 and 05. Wearer status requires numeric `Focal = 1` and `Whale = 1`. Omit sw133b and sw106a calls ending at or after 30625 s. Drop both ends of each S19A copy link with both ends focal, and all members on the selected tag of any connected copy component with multiple members on that tag. Locators are original CSV lines, header at 1. Drop both locators in each S19A shared-click row and all locators in the joined or doubled-click audit. Apply no boundary repair. Rerun with only the shared-click screen lifted and report the effect.

## Matched comparison and decision

Pick the tag with most labeled wearer 5R1 five-click rows per date before quality screens, ties lexicographic. Within exact date/Tag/REC/Bout, order all wearer rows by `TsTo`, then line. Empty grouping fields disqualify the row. Each endpoint must pass screens, have exact `guy_coda_type = 5R1`, five clicks, four finite gaps each at least 0.015 s, and no later positive gap. Use successive wearer rows with untied starts, onset separation at most 30 s, and previous end strictly before next onset. End is start plus the four gaps. Keep excluded wearer rows in the ordering so their neighbors never join across them.

Anchor half-open 60 s blocks at the first wearer start of each group. Both endpoints must be in one block with at least three clean 5R1 slots. Compute `x = ln(ICI4/ICI1)` and score absolute distance. The rival permutes ratios without replacement among clean 5R1 slots of each block. It retains the same edge list, timestamps, tags and bout membership. Expected null distance equals the mean absolute distance over all unordered pairs of distinct slots in that block. Average edges within date, then weight dates equally. Improvement is expected null distance minus actual distance. Static local shape distributions predict zero. Repetition predicts positive improvement. Drift inside 60 s remains a competing account.

Require six or more dates with at least two edges each and at least 24 such edges total. A candidate requires improvement of at least 0.02 log-ratio units (roughly 2% on the ratio scale), one-sided block permutation p at most 0.05 (9,999 draws, add-one, seed 420631), and positive improvement after each single-date omission. Report both component means and the paired contrast with 95% intervals from 10,000 paired date bootstrap draws (seed 420632, linear quantiles). With enough coverage, an upper contrast bound below 0.02 fails the target. Other misses remain unresolved. Report the full omission range and the largest date's raw edge share. Inference conditions on the observed blocks and dates.

Replay with Python stdlib from the repository root. A separate traversal checks edges, exact null means and weights. Use a planted nearby-shape pattern and an exchangeable pattern on the same clock and block structure to check that the comparisons can disagree and agree.

```sh
python -I -B experiments/recheck-wearer-5r1-shape/score.py ../private/retag.csv
python -I -B experiments/recheck-wearer-5r1-shape/check.py ../private/retag.csv
```
