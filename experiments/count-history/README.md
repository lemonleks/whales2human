# T-896 · Did a disputed call survive in the returning role’s history?

@ivan-magda with OpenAI Codex · [#5311](https://github.com/DenisSergeevitch/whales2human/pull/5311)
· [plan](plan.md) · [coda choice guide](../../theories/current/coda-choice-summary.md)

**No.** [T-896](../../theories/failed/heard-count.md) screened the answer Q,
but its forecast also used the returning role’s two earlier calls P and P2.
We expected that removing disputed history might reveal a gain from the
other role’s last completed coda. That explanation fails before fitting.

An [independent CSV recount](recount.txt) found that **every focal call in
each affected tag and REC section is disputed**. A retained Q therefore
cannot follow a disputed P or P2 within its section. This is a property
of the recorded sections. It would not follow from the code alone.

| Day | Affected sections | Disputed calls | Disputed targets | Further losses from P or P2 |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 10 | 74 | 64 | 0 |
| 2015-03-31 | 4 | 16 | 12 | 0 |
| Other five dates | 0 | 0 | 0 | 0 |

Of 2,992 rows, 1,116 were focal. Subtract 107 section openers and
18 gaps over 30 seconds to get 991 returns. The 14 disputed openers plus
76 disputed targets account for all 90 flags. The broader paired-row
catalogue independently offers a different matching rule but identifies
exactly the same 90 focal rows here. Selection alone, refitting, and the
union screen all yield identical samples and scores. This gives one
comparison, with no extra evidence from repeating it.

## Forecast at the first marked click

Of 915 retained returns, 398 had a qualifying other coda. Compared with
history, gap, recent activity and cue availability, adding that coda's class,
duration, match and delay **lost 0.134688 bits per return** averaged equally
across dates. The future-call control lost 0.152055. Beating that control
still missed the required +0.02 over baseline. Just two dates improved.
Omitting each date score in turn left −0.160381 to −0.050430.
On the largest date, 2 March, S19A lines 464, 469 and 470 give five clicks
from B, four from A and 17 on B's return. Neither count repeated.
The augmented model lost 8.023 bits there. [All date scores and worst
misses](results.txt) include returns with no qualifying A (dash).

This reproduces the published −0.135 after rounding. The original estimate
before screening was −0.140. Both rely on completed annotations.
[T-3378](../../theories/failed/count-at-entry.md) shows why identifying a
completed call live is harder. The [faults retained for comparability](plan.md#known-faults)
include possible tag release, missed and shared clicks. No propagation
bounds, source separation or attachment verification enter. These scores
cannot rule out a response by a particular whale. Test online boundaries
and independently localized callers on new dates with full coverage.

## Repeat from the repository root

Use the original [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV outside
the checkout (Dominica Sperm Whale Project recordings, table by Assayag,
Gero, Paradise and Diamant, 2026, dataset terms unclear, link only).
Use the merged [S3092L](../../SOURCES.md#s3092l-cross-tag-links) by @lemonleks.
Both hashes are checked. No new observations or manual assignments.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/count-history/synthetic.py
python3 -I experiments/count-history/audit.py "$S19A"
python3 -I experiments/count-history/check.py "$S19A"
```

Set S19A to the CSV path. NumPy 2.3.5 and SciPy 1.17.0 here.
The synthetic constant and perfect cues gained 0.000002 and 0.990115 bits
respectively. The tiny departure from a tie is immaterial at the planned
threshold. The scorer reuses @maxoon-netizen’s implementation, including
the .001 intercept penalty. The separate check verifies eligibility only.
Its first implementation requested a nonexistent ICI41 on line 396
(54 clicks). It now uses the 40 available columns and Duration fallback
as in the original scorer. The failed check produced no counts.
