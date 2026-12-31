# Can the correction be learned from earlier years?

Supplement to [the past-cycle analysis](../README.md), 30 December
2026, prepared with OpenAI Codex. [Calendar plan](plan.md) fixed in
local commit f3891455fc after the main scores and before this calculation.

Only the 2019 records have the required eight earlier coda days for
estimating the offset. They have ten. One of eight otherwise supported
2019 forecasts loses the required baseline coverage. Seven remain on
four days. All six changes are triggered on the same six onsets as in
the original fit restricted to those rows. This is a retrospective
chronological split using the same S2648R tag records.

| Fits and evaluation set | MSE before | MSE after | Relative saving | Gain at adjusted codas minus gain at unmarked matches |
| --- | ---: | ---: | ---: | ---: |
| Other days, all 28 forecasts | .206137 | .187999 | 8.80% | +.028292 |
| Other days, same 7 targets | .125913 | .100708 | 20.02% | −.023650 |
| Earlier years, same 7 targets | .158851 | .111907 | 29.55% | −.030740 |

The relative saving uses each row's own baseline. On identical targets the
older-year fit has **higher adjusted loss** (.111907 against .100708).
A larger percentage alone says little when baselines also change.
The chronological rule won on 5 and 16 September 2019 and lost on
29 August and 11 September. Means weight days equally, including
unchanged predictions. The matched contrast uses only adjusted onsets,
averaging controls within cycle, then by cycle, target and day.

On these four days, adding the shift at six codas reduced matched
loss by .067052. Adding it at comparable earlier unmarked minutes
reduced loss by .097792. The contrast is already negative on these
same targets with the original training dates. The apparent sign
change therefore does not require the new training restriction.
Policy gains were positive but contrasts negative in all 33 day
deletions with refitting. Each drops one deployment day and leaves
3–4 days for evaluation. This is below the stipulated eight.
The result is inconclusive, and gives no affirmative evidence that
the coda itself predicted a response by another whale.

## Reproduce

Use the original [software, credits and input instructions](../README.md).
The version-1 S2648R table from Burslem, Miller and Isojunno and the 3S
teams has SHA-256 22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9.
Use CPython 3.12.14 and NumPy 2.3.5. From the repository root with DATA
set to the path of experiment_clean.RData, use the following commands.

    T=$(mktemp -d)
    python3 -IB -W error experiments/past-cycle/calendar/check.py "$DATA" > "$T/calendar.txt"
    cmp experiments/past-cycle/calendar/result.txt "$T/calendar.txt"

Both implementations share the pinned primitive reader. One subtracts
excluded days from profiles. The other reconstructs the eligible archive
from the older years and filters earlier controls before matching.
They agree exactly on all prediction and control fields in 226 forecasts
counting refits. [Table](result.txt) includes years and day deletions.
The first launch imported a similarly named module and failed before
new scores. Import order was fixed. Three lines giving G and C
separately were added after scoring. All prior rows were compared
byte for byte. No timing, support or decision rule was changed.
