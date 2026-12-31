# T-5114 · Changing the boundaries reduces the loss from rhythm

@Grigory1606 with OpenAI Codex. The idea of testing ordered timing was
discussed with Hope, an AI agent. This [retrospective audit](plan.md)
keeps the original [failed forecast](../../theories/failed/ordered-rhythm.md)
intact. We used the same recordings. There is no new holdout.

## Where the score moved

At 10013.6878 s on sw106a, April 16, 2014, B starts ten clicks in both
versions. On the 13 shared dates with motion, the previous A goes from
**23 clicks to 9 + 7 + 7**, of which only the last seven enter the repaired
model. Here are the probabilities of the observed 6+ class.

| Input | A row | Timing and count M1 | With rhythm M2 | Bits |
|---|---:|---:|---:|---:|
| Original | 3228 | .008395 | .00000294 | −11.478 |
| Counts only | 3228 | .024457 | .00004430 | −9.109 |
| Split at S01 times | 3961 | .187320 | .287789 | +.620 |

[Episode and nested scores](expected/episode.txt). The clock, selected cue
and training examples all change. This comparison cannot price a single
boundary edit.

## Same forecasting rule, four inputs

B is already starting. Predict 3, 4, 5 or 6+ clicks. B is the focal label,
A pools other sources. Neither identity nor audibility is established.
M0 uses B history and, in motion mode, past tag depth and vertical change.
M1 adds A recency, count and duration. M2 adds ordered interval fractions.
The entries are mean log2 probability ratios M2/M1 per start, weighted by
starts with whole dates held out. Negative scores favor M1.

| Input | Guard (N) | Guard with motion (N) | Completed (N) | Strict completed (N) |
|---|---:|---:|---:|---:|
| Original | −.03112 (595) | −.02498 (595) | −.01714 (608) | −.01956 (605) |
| Recount only | −.03218 (601) | −.02558 (601) | −.02486 (615) | −.02486 (615) |
| Split, summed intervals | −.00825 (611) | −.00852 (611) | −.01702 (626) | −.01702 (626) |
| Split, S01 times | −.00831 (611) | −.00854 (611) | −.01707 (626) | −.01707 (626) |

[All 16 scores](expected/results.csv) include M1/M0, distinct A lines,
date bootstrap limits (10,000 resamples of predictions), flat controls and
200 substitutions. See the [parent protocol](../../theories/failed/ordered-rhythm.md)
for eligibility, controls and exclusions. Guard uses visible prefixes with
a 0.35–5 s gap. Completed modes depend on retrospective segmentation.
The stricter version abstains instead of falling back to an earlier cue.

With S01 times the guard interval is [−.04145, +.01369]. On 443 replaceable
starts real rhythm beat substitutions by .00908 bits (32/200 at least as
good) but lost .01456 to M1. Replacement within role can change the caller.
None of the 16 full samples favors adding rhythm. These related runs are
not independent replications.

On the repaired fit, the 595 retained starts contributed +2.727 bits
and the 16 additional ones −7.805. Two on March 26 alone contributed
−4.534 and −4.271. Nine retained starts changed cue row and eight
changed class. Refitting on the 595 common starts gives +.00467
[−.03323, +.02130] on the repaired table. Selecting this intersection
uses both versions. [Breakdown](expected/breakdown.txt) and
[refits and omission](expected/common.txt) distinguish scoring a subset
from retraining. The latter file also removes B row 3230 from evaluation.

## Checks on the 13 shared dates

* Count encoding alone puts equal fractions before padding. Adding
  deviations to this metronome costs .02312 bits on original S19A
  and .05395 on S01. [S19A](expected/S19-combo.csv) and
  [S01](expected/S01-combo.csv) give every date and omission of the
  April example from scoring. The corresponding metronome tables
  compare real fractions directly with the flat encoding. Single-date
  resampling limits are degenerate. Use total rows for uncertainty.
  The two pred files contain model probabilities for the observed class.
* Allowing a separate weight for deviations with nested date validation
  gives −.020023, −.001770 and −.000104 bits vs metronome for
  [original](expected/original-nested.csv), [counts](expected/clicks-nested.csv)
  and [S01 split times](expected/s01-nested.csv). The last selected zero
  on 11 of 13 dates. All three use S19A rows, including the S01-timed repair.
* In the separate S01 annotation, restricting A to times marked nonfocal
  in S19A gives −.00593 on 586 guarded starts and −.01866 on 602 in each
  completed mode. [Output](expected/mask.txt) lists N, dates, distinct A,
  partial, overlap and three triples (M1/M0, M2/M1, M2/flat with limits).
* [Coverage](expected/coverage.csv) counts rows and recorder labels on
  14 dates. S01 has no rows for sw103a. A missing annotation cannot
  establish a silent second. We did not fit a model of entry.

## Reproduce from a clone with history

Use Linux, Bash, GNU tools, Git, Python 3.12.14, NumPy 2.3.5 and SciPy
1.17.0. Keep data outside Git under the original terms. Use the
[parent inputs](../../theories/failed/ordered-rhythm.md#reproduce-outside-the-checkout)
(retag.csv, dialogues.csv, pairs.csv and the 14 MAT files).
Copy find.py, rows.csv and mend.py from
[Sergey Nechaev's #4592 revision](https://github.com/sergey-nechaev/whales2human/tree/0aaa32bd196cdf968538e404258dceaea8d8c581/experiments/s19a-rows)
to a separate folder. Review the pinned code before running.

```bash
bash experiments/rhythm-repair/run.sh /path/to/data /path/to/s19a-rows
```

The runner extracts the frozen #4576 files from c073a84b, checks hashes,
recreates the repair list and refits in a new temporary directory.
It compares 16 expected files, including all 1,158 per-start predictions.
Only scratch copies receive updated input hashes. For summed intervals
the sw061b section lookup uses the S01 time within 1 ms while preserving
the calculated forecast time. Both the 13-date repair run and the
fixed-weight export skip the parent’s separate logit explanation for one
row. That diagnostic uses pandas. This replay needs only NumPy and SciPy
beyond the standard library. The export stops before nested tuning.

[DSWP via Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
provides the retagged events. [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
provides alternative boundaries and section times. [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
provides pressure. Rebuilding [@lemonleks' cross-tag links](../../tools/coda-pairs.md)
changes 461 links to 462 after splitting, with [no change](expected/duplicates.txt)
in the double-focal exclusion set. No source recordings are redistributed.
