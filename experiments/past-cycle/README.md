# Rebuild the earlier-cycle audit

[T-4475](../before-dive/README.md) follow-up · @stanislavliepa with OpenAI Codex
· [Original plan](plan.md) · [Decision](../../theories/current/past-cycle.md)
· [Post-score challenge](challenge.md) · [Earlier-year fit](calendar/README.md)

## Data and versions

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Credit the Norwegian 3S field and acoustic audit teams and the derived
tables by Alec Burslem, Patrick Miller and Saana Isojunno,
[digital supplement](https://doi.org/10.17605/osf.io/g698z),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Save [version 1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
of `Pipeline/experiment_clean.RData` unchanged outside this repository.
Both programs check its 320,502,077-byte release by SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
The public branch uses base `26537f3b42a6ae776be4d55dd05fb5488e3223e5`. CPython 3.12.14 with NumPy 2.3.5. Reserve memory for
approximately 722 MB after decompression plus arrays.

Both programs use the [primitive-vector reader](../tagged-course/norway/table.py)
by @codeproger, with the extra sound offset from @sergekzhr. No R code
runs. We use deployment, minute, depth, time, ship activity and original
sound labels. The [failed depth sensor](../../tools/known-faults.csv)
sw19_255d is excluded. No coordinates or waveforms enter scoring.

## Commands

From the repository root set DATA to the absolute path of the above file.
Keep the trace private. The case entries are unnecessary for distribution.

```sh
set -eu
s=experiments/past-cycle
T=$(mktemp -d)
python3 -IB -W error "$s/test.py"
python3 -IB -W error "$s/score.py" "$DATA" "$T/trace.txt" > "$T/score.txt"
cmp "$s/score.txt" "$T/score.txt"
python3 -IB -W error "$s/verify.py" "$DATA" "$T/trace.txt" "$T/omissions.tsv" > "$T/verify.txt"
cmp "$s/verify.txt" "$T/verify.txt"
cmp "$s/omissions.tsv" "$T/omissions.tsv"
python3 -IB -W error "$s/challenge.py" "$DATA" "$T/omissions.tsv" > "$T/challenge.txt"
cmp "$s/challenge.txt" "$T/challenge.txt"
python3 -IB -W error "$s/calendar/check.py" "$DATA" > "$T/calendar.txt"
cmp "$s/calendar/result.txt" "$T/calendar.txt"
```

## Expected results

- [score.py](score.py) uses @weals-theater's [forecast](../before-dive/forecast.py)
  and [reference](../before-dive/reference.py) from #4475. It checks hashes,
  the full held-out gain −.0011097 and both original 23-onset scores before
  printing the [new results](score.txt). Days are the first eight deployment
  characters with `sw` removed, year and day of year. The 33 dates are the
  same in both reconstructions. The 28 measured onsets are on 14 of them.
- [verify.py](verify.py) separately builds minute states, counts,
  clock cutoffs and controls and computes direct weighted predictions
  without importing the first score. It checks the observed and predicted
  values, offsets and both sides of the comparison using rational equality
  on [952 rows](verify.txt) across the original, mirror and omission folds.
  Columns 3 and 4 in the omission ranges are policy gain and paired contrast.
  It then produces [all two-day omissions](omissions.tsv). Columns G and C
  refer to the changed subset, gain to the full supported roster.
- [challenge.py](challenge.py) verifies the extra diagnostics with the
  original profiles, checking all 528 rows at nine decimal places and
  [the repeated-support check](challenge.txt).
- [Synthetic tests](test.py) cover exact 54-minute boundaries, cycle and
  age ties, a depth gap beyond the cutoff, a censored recording and day
  weights. These validate the algorithms, not acoustic attribution.
  Both implementations are by Codex on one public dataset.
- [Earlier-year audit](calendar/check.py) separately refits from the earlier
  archive. Expect [seven forecasts on four days](calendar/result.txt)
  and exact agreement on 226 predictions including omission runs.

## When the rules were set

All public commits were made after scoring on 30 December 2026.
The local [plan](https://github.com/stanislavliepa/whales2human/commit/f1011623e15e99405925148c9c70b5153f6627b1)
was committed on 29 December as ecbfa7c91b, before the first scores.
Only the publishing handle was updated in that copy.
Local 45acb88251 held the [initial score and challenge plan](https://github.com/stanislavliepa/whales2human/commit/b716ea0e6eb6f1bc53518f93ea02fa8c27d95dc7).
Local 327154a1bb then verified the original calculations and the challenges.
The separate [calendar plan](https://github.com/stanislavliepa/whales2human/commit/962c9cb6f37b84991b5a3c134170e8051809d4c2)
was fixed as f3891455fc after the main results. Its reference to local
work records the status before publication. Calendar results were
recorded in 9061df6bde. These local identifiers are provided for
chronology. Use the linked public versions for reproduction. Scripts
and numerical outputs were preserved byte for byte. The original base
5093962771 and public base share the scoring dependencies and the
sw19_255d depth exclusion.
