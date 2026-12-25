# T-2861 · Can earlier calibration recover opposite-sign coda-tempo responses?

**Open, coverage gate failed.** Only 1 of 14 S19A recording dates meets
the precommitted minimum support (needed at least 4). Of 89 disjoint
qualifying exchanges, 42 are on the one eligible date, 2015-03-02.
The synthetic detection/power study was not run. This neither confirms
nor rules out heterogeneous recipient responses.

Owner @hey-dmitri, with OpenAI Codex. [PR #2861](https://github.com/DenisSergeevitch/whales2human/pull/2861).
[Frozen plan](../../experiments/heterogeneous-tempo-plan.md), committed
as [1333e1a0](https://github.com/hey-dmitri/whales2human/commit/1333e1a0fe108d58f53afe649f2bc4bc22687a26)
before case selection or scoring. The independent SQL reconstruction,
including exact selected row IDs kept local, agrees with the primary
Python implementation. No caller-response statistic on the genuine
outcomes, nor any synthetic detection rates, were estimated.

## Why this was worth testing

A slow-down by one listener and a speed-up by another can cancel in
the average. [T-891](injected-response.md) tested common-sign movement
plants, and [T-1667](listener-map.md) explicitly bounds averages,
not rare or opposite individual reactions. [T-314](../failed/sequence-heldout.md)
tested a sequence forecast of a nonwearer's first inter-click interval
on the same dates and it lost to own-history/current-call features.
[T-770](../failed/repeat-transfer.md) tested fixed attraction. Here the
recipient is the tagged wearer, and interest is whether the direction
of a planted first-gap shift can be learned on earlier exchanges and
recovered later. The source has no independent acoustic separation,
verified hearing, or movement outcome for the eligible exchanges.

Related work identified during the result write-up:
[T-2748](slow-two-ways.md) tested absolute changes in listener activity
after slow clicks in AEON, with a synthetic sensitivity analysis.
Its average-change test was undecided and role-exchanging plants were
hard to detect. It is closest in question, but the proposed statistic here
learns date-specific response direction on earlier, nonoverlapping coda
exchange cases, not later absolute activity change. Neither test establishes
listener-specific response signs. This analysis uses S19A only, no AEON data.

## Coverage result

Input [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
Paradise and Diamant (2026), [original retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
from the Dominica Sperm Whale Project field recordings. SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Git blob 2a84f92cfd0ca4472e30b9913afc2c291b161834.
Separate dataset license unclear; link only. The 14 dates were used
by earlier studies, so any result would be a reused-data design audit,
not biological replication.

| Screen | Count |
| --- | ---: |
| Source coda rows | 3,933 |
| Rows in one selected tag per date, excluding sw133b | 3,080 |
| Groups (date/tag/REC/Bout) | 187 |
| Groups with nonfinite or tied starts | 6 (215 rows) |
| Adjacent marked nonwearer → wearer targets within retained groups | 632 |
| No earlier wearer in group | 49 |
| Invalid calls among cases with prior wearer | 0 |
| Timing rule fails | 410 |
| Pass timing and call rules | 173 |
| Cue within 10% log deadband | 58 |
| Candidate triplets | 115 |
| Reused row rejected | 26 |
| Disjoint exchanges | 89 |
| Eligible dates (at least 8 cases and both signs twice in each half) | **1 of 14** |
| Disjoint exchanges on eligible date | 42 |

1,998 rows have an English DD-MM-YYYY string and all agree with the
tag/day-of-year dates. No missing group labels on selected tags.
The rule uses the source's local Focal flag and all rows in each
REC/Bout as temporal barriers, not published future pairing labels.
A starts after the earlier wearer P finishes, B starts 0.05–10 s after
A ends, P start is within 60 s, with positive gap/duration. This is
conditional on an annotated later coda, not probability of a reply.

| Date | Tag | Candidate | Disjoint | Earlier + / − | Later + / − | Eligible |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 2014-04-16 | sw106a | 9 | 6 | 3 / 0 | 0 / 3 | No |
| 2014-04-24 | sw114b | 0 | 0 | 0 / 0 | 0 / 0 | No |
| 2014-04-29 | sw119a | 2 | 2 | 1 / 0 | 1 / 0 | No |
| 2015-03-02 | sw061b | 57 | 42 | 9 / 12 | 11 / 10 | **Yes** |
| 2015-03-19 | sw078a | 5 | 5 | 2 / 0 | 2 / 1 | No |
| 2015-03-26 | sw085a | 8 | 7 | 0 / 3 | 1 / 3 | No |
| 2015-03-31 | sw090a | 4 | 4 | 2 / 0 | 1 / 1 | No |
| 2015-04-01 | sw091b | 12 | 9 | 4 / 0 | 4 / 1 | No |
| 2015-04-07 | sw097a | 4 | 3 | 1 / 0 | 0 / 2 | No |
| 2015-04-10 | sw100b | 3 | 2 | 0 / 1 | 1 / 0 | No |
| 2016-04-12 | sw103a | 3 | 3 | 1 / 0 | 2 / 0 | No |
| 2016-04-24 | sw115b | 4 | 3 | 0 / 1 | 0 / 2 | No |
| 2016-05-12 | sw133a | 1 | 1 | 0 / 0 | 1 / 0 | No |
| 2016-05-13 | sw134a | 3 | 2 | 1 / 0 | 0 / 1 | No |

April 1, 2015 has enough total exchanges but not both cue signs in
either chronological half. The next-largest date by disjoint count has seven
disjoint cases, below the threshold. Removing 2015-03-02 leaves zero
eligible dates. The coverage table is an exact census under these rules,
not a statistical estimate of all sperm whale encounters. No simulation
intervals or observed response bounds are available. No post-score
threshold changes or alternative date selections.

## What could this study detect?

The plan would simulate 2,000 independent evaluation worlds per
condition, against thresholds from 2,000 separate synthetic nulls.
Balanced opposite date signs and a homogeneous response at a 25%
multiplicative first-gap shift were the main contrast. The null rotates
target gap within each date while retaining the shared prior-wearer
denominator and within-date target order apart from wrap. A null rate
above 7.5%, insufficient homogeneous detection, or adaptation below 80%
would all defeat the proposed detection method. With one eligible date,
a balanced opposite sign across dates is not testable; the earlier sign
learning cannot be evaluated as planned. A constructed null would not
be a natural whale null even if the simulations passed. There is no
claim about actual response magnitude, meaning, intent or causality.

## Replay and next step

Python 3.9.6, SQLite, standard library only; no manual matching.
Download the original linked CSV yourself outside the repository.
Run from repo root:

```sh
D="$HOME/whales2human-inputs/Assayag/roles.csv"
python3 -B experiments/heterogeneous_tempo.py "$D" --out /tmp/heterogeneous-tempo.json
python3 -B experiments/heterogeneous_tempo_check.py "$D" /tmp/heterogeneous-tempo.json
cmp /tmp/heterogeneous-tempo.json experiments/heterogeneous-tempo-result.json
```

[Primary script](../../experiments/heterogeneous_tempo.py) ·
[Aggregate output](../../experiments/heterogeneous-tempo-result.json) ·
[SQL checker](../../experiments/heterogeneous_tempo_check.py) ·
[Checker output](../../experiments/heterogeneous-tempo-check.txt).
The code for the planned synthetic comparisons is present but neither
simulation was executed on this input because its registered coverage
gate failed. The comparison of row IDs is in memory, not distributed.

Next: before requesting more detailed recordings, obtain a blinded
inventory of fresh date/tag groups with both cues represented at least
twice in each chronological half, and with enough unambiguous,
independently identified caller and listener exchanges to run the
control. Individual identity would need independent corroboration; a
date/tag label is not one identified whale across dates. Do not mine
alternative eligibility cutoffs in this table. Resolve the practical
coverage gap before scoring modeled response signs on fresh recordings.

No discovery or progress-bar update.

