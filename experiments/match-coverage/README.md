# T-5436 · Missing returns and a fixed timing score

[Plan](plan.md) · [Result](../../theories/failed/match-coverage.md) ·
[All output](result.txt) · [Independent check](check.txt) ·
[#5436](https://github.com/DenisSergeevitch/whales2human/pull/5436)

Use Python 3.11 or later, standard library only (tested with 3.14.0).
From the repository root, save the original researchers'
[S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues) outside
the checkout. The program checks its SHA-256 before reading.

```sh
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o ../sperm-whale-dialogues.csv
python -I experiments/match-coverage/analyze.py ../sperm-whale-dialogues.csv
python -I experiments/match-coverage/check.py ../sperm-whale-dialogues.csv
```

There are no manual assignments. Expect 1,256 issued decisions, 598
scores sharing 397 targets, and 658 unresolved. The program reproduces
history MSE 0.53126503 versus 0.53285994 with match. It tests 593
admissible one-start insertions, three of which change the gain's sign.
Minimum and maximum gains are -0.0098458482 and +0.0013890586.
`SIGN NOT ROBUST` refers only to that fixed score under synthetic
outcome changes. The failed biological prediction is not rescued.

`check.py` reconstructs decisions with decimal-to-nanosecond source
times using T-380's separate implementation, fits by Cholesky instead
of the scorer's elimination, and merges full start lists independently.
It then compares every forecast and the bounds/extrema. Expect
`CHECK OK`, with maximum prediction difference below 1e-7. This checks
calculation on identical recordings, not independent biological evidence.

`result.txt` includes the unchanged decision fingerprint, a prediction
fingerprint rounded to seven decimal places, all dated losses and
outer bounds, all three positive synthetic cases and both extremes.
Row locators count the CSV header as line 1. Times ending `_ns` are
nanoseconds on the named REC clock. `match` means A and P have equal
shape, not a source identity. `base` and `full` are mean squared natural
log-second errors. `gain` is base minus full; positive favors adding
match. Date deletions and the first-forecast-per-target subset keep
the original full-sample out-of-date fits fixed. They are not refits.
All inserted calls are hypothetical three-click calls (20 ms gaps),
disjoint from recorded same-role spans. No audio was inspected.

## Recorded-onset reproduction

[Preserved plan](recorded-onsets-plan.md) ·
[Full derived output](recorded-onsets-result.json) ·
[Independent check](recorded-onsets-check.txt) ·
[Argument and date table](../../theories/failed/match-coverage.md#recorded-starts-removed-by-cleanup)

This follows @abarsegov's reported cleanup distinction, with credit
and the pinned report linked in the plan. Outcomes were known before
this reproduction. Keep the same external S01 file and save Assayag,
Gero, Paradise and Diamant's DSWP [S19A table](../../SOURCES.md#s19a-retagged-deployment)
outside the checkout. The exact releases and checksums are in the plan;
both programs reject changed inputs. S19A's code notices conflict and
its separate table licence is unclear: no source CSV is redistributed.

~~~sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o ../retag.csv
python -I experiments/match-coverage/recorded_onsets.py ../sperm-whale-dialogues.csv ../retag.csv
python -I experiments/match-coverage/recorded_onsets_check.py ../sperm-whale-dialogues.csv ../retag.csv
~~~

Expect 1,256 unchanged offer keys, 598 originally scored forecasts,
397 original targets and 658 originally unresolved. Line 3514 changes
one scored target (A/P 3512/3511), while line 129 supplies a marked
return for one unresolved decision (A/P 128/126); line 52 changes none.
All three have unique same-tag S19A onset/role support. The fixed-score
gain changes from -0.00159491 to -0.00375730, history error 0.47642852
versus 0.48018581 with match. Expect EXCLUDED ONSET REPRODUCED and
CHECK OK. The biological forecast remains failed.

The JSON includes each changed case, unchanged denominators, REC/date/
match-class breakdown, all anchor failures, date losses and fixed-fit
date deletions. Original opportunities and model fits are kept fixed.
One restored unresolved window remains outside that score. Fields ending
in ns use recording-clock nanoseconds; gap deltas are derived annotation
comparisons. The independent program computes all targets and Cholesky
predictions before importing the primary program for comparison. No
manual scoring, audio, new encounters or full-history refit is involved.
Use Python 3.11+ standard library only.

## Full-history replay

[Preserved plan](history-replay-plan.md) ·
[All derived output](history-replay-result.json) ·
[Independent check](history-replay-check.txt) ·
[Argument and nine-policy table](../../theories/failed/match-coverage.md#full-history-reconstruction)

This new exploratory cycle independently checks the nine full-history
readings reported by @abarsegov. Only the same external, checksum-pinned
S01 CSV is an input. S19A and audio are not acquired or scored anew.
Published project evidence supplies the rounded alternative marks.
The plan records the prior known results, exact policies, source credit,
overlap, limits and complete comparison rules before the new score.

~~~sh
python -I experiments/match-coverage/history_replay.py ../sperm-whale-dialogues.csv
python -I experiments/match-coverage/history_replay_check.py ../sperm-whale-dialogues.csv
~~~

Expect REPRODUCED and CHECK OK: nine all-score gains range from
-0.00304608 to -0.00159491, all first-target gains are also negative,
and 596 scored keys are shared. Restricting both training and scoring
to those common keys gives +0.00314701 with April omitted versus
-0.00304608 with April retained. Omitting April from training and
grading makes every common-key result -0.00474465. This selected subset
does not replace the failed original prediction.

Each policy rebuilds eligibility, features, outcomes and date-held-out
fits. The JSON includes per-date MSEs and counts for all/first/common
comparisons, fresh largest-date and common-date deletion fits, source
and cutoff counts, original-to-policy changes and every changed locator.
The independent program reconstructs decimal-to-integer mark times and
fits all comparisons before importing the primary implementation.
Expect 47,976 compared prediction pairs, maximum prediction difference
below 1e-7 (observed 1.05e-11). No manual scoring, new encounters or
claim that missing annotations are silence. Python 3.11+ standard library.
