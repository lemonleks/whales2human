# The fifth match depends on two assigned labels

T-1443 · [#5066](https://github.com/DenisSergeevitch/whales2human/pull/5066) · @Grigory1606 · [Plan](plan.md) · [Counts](result.txt) · [Question guide](../../theories/current/coda-choice-summary.md)

All four matches from [@aklto's #3481](../../theories/failed/foreign-type.md)
and [@ormeilu's #4340](../foreign-history/README.md) survive
[@sergey-nechaev's repairs in #4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
One more qualifies on 2 March 2015. The same recordings supplied every
comparison. This is a retrospective sensitivity check, with no new test dates.

| S19A version | Matches / returns | With earlier same-tag B form among hits | Matches with rival / opportunities | Uniform expected hits |
|---|---:|---:|---:|---:|
| Original | 4/162 | 3/4 | 1/75 | 2.176 |
| Duplicate clicks only | 4/161 | 3/4 | 1/73 | 2.033 |
| Full repair | 5/163 | 4/5 | 2/76 | 2.617 |
| Full with S01 start times | 5/163 | 4/5 | 2/76 | 2.617 |
| Full with both first-part labels hidden | 4/162 | 3/4 | 1/75 | 2.567 |
| Full with all 104 repaired-row labels hidden | 4/152 | 3/4 | 1/65 | 2.033 |
| Delete 77 affected original rows | 4/153 | 3/4 | 1/66 | 2.533 |

A is the immediately preceding nonfocal role. B is the focal role.
The form must be absent from B's last two to five labelled codas.
The prior column uses completed same-tag focal marks before A, a
narrower history than the full role checks in #4340. We did not rerun
its third-role forecast.

## What produced the extra match?

Lines 175 and 176 (header is line 1) on sw061b each split from ten
clicks into five plus five. The first parts are about 462 ms apart
from end to start. For each, all five nearest reference patterns
vote for 1+1+3. The repair assigns this type from the gaps. The old
decision-tree column still describes the unsplit series.
S01 helps locate the boundaries but supplies no independent confirmation
of the assigned types in this test.

Hiding either first-part label keeps the times and rows intact and
restores exactly the four original hit identities. This removes
eligibility by construction. It cannot tell us whether the assigned
labels are correct. Equal counts after masking do not imply equal
comparison sets. Without sw061b alone, the original gives 4/92 and
the full repair 4/91. The broader screen in #4340 already excludes
this mixed tag. Deleting rows can also change which calls are neighbours.

**Correction to the [plan](plan.md) after scoring.** Its reciprocal
sum (total_weight) was 29.82 originally and 30.30 after repair.
That counts weight even where B's actual form was unavailable.
Following [the original scorer](../foreign-history/score.py#L195),
the expected column gives zero for those cases and 1/k when B's
form is one of k options. This recovers 457/210 and gives 157/60
after repair. Neither observed count exceeds its reference. These
are descriptive comparisons with repeated roles and few hits.
There is no evidence here of a new exchange or copying.

## Three post hoc checks

* **Earlier use.** On sw061b, 36 of 86 focal rows ending strictly before
  A started already carried 1+1+3. All 36 are unchanged source rows.
  This counts the whole tag history in the full repair. The eligibility
  rule uses only the last two to five labelled focal calls within the
  recording. A familiar form can therefore qualify as locally absent.
* **Other dates.** An initial local check excluded only the 324 rows
  dated `02-03-2015`. Another 946 use `02-מרץ-2015`. Excluding all
  1,270 rows from the original donor pool leaves five votes for 1+1+3
  out of five for each first part. Only the two votes were recomputed
  using other dates. This tests label stability, not annotation accuracy.
* **Which pairs changed?** Matching by recording and both start times
  retains 158 eligible pairs, adds five and loses four (162 to 163).
  These are changes in eligible pairs, distinct from the one additional
  matching pair and zero lost matches. A shifted start counts as a
  different key. The code checks that keys are unique in both tables.

## How common was the form? Further exploratory checks

Among the 86 earlier focal rows, 57 had five clicks in the repaired
table. **36/57 (63.2%)** had the target form. This conditions on length
after seeing the hit. It is not a forecast of the next form.

We also applied the same four-gap distance and five-neighbour vote to
all eligible original five-click rows on 2 March. The reference pool
contained 2,138 rows from other dates. Of 832 test rows, 738 already
carried 1+1+3. The vote unanimously selected 1+1+3 for 735 rows.
**733/735 (99.73%)** agreed with the source, and two were labelled 5R3.
This is agreement conditional on a unanimous vote for one common class.
It does not measure overall accuracy or validate the two split fragments.
Multiple rows can share a recording or donor and the labels may reflect
similar rules.

Following [#4340's role rule](../foreign-history/score.py#L131), we looked
for completed nonfocal calls in the same tag and bout with a different
Whale code from A. Two such C calls on the same recording started
31.4308 and 23.5882 seconds before A. Line 166 changed from 6i to
1+1+3 during repair. Line 168 already carried 1+1+3 and was unchanged.
Only the latter is an unchanged example of the form in that role.
The table cannot establish three distinct individuals or who heard whom.

## Two further controls and cross-checks

**Mask every repaired row.** In the full table we blanked the form on
all 77 modified originals (including rows whose form did not change)
and all 27 appended parts. Each row keeps its place and time. A blank
form cannot supply a labelled neighbour, a prior form or a rival.
The same four original hits remain among 152 eligible returns. With
a rival, we get 1/65 against 61/30 expected. Deleting the 77 originals
instead gives 4/153 because deletion can change adjacency.

**Restrict donors to the earlier history on this tag.** Both targets
use the same 70 eligible original five-click rows on sw061b, across
roles, starting and ending strictly before A started. The five nearest
neighbours of each fragment all vote for 1+1+3. This differs from
the 57 earlier focal five-click rows in the repaired table. Donors
may share the encounter. We still need independent labels for both
fragments to confirm their types.

**Cross-check against [#4340](../foreign-history/score.py).** After
the independent count, the replay checks every eligible pair and hit
identity in all five versions against the parent implementation.
Of 158 pairs retained under full repair, 12 have different candidate
sets. The extra pair has four options. B's two recent forms were 6i
and 6R. The result file includes the changes by version, label
distributions and the other-date neighbours' Euclidean distances
in milliseconds across four gaps.

**Clock check.** For the four parts starting between 7181 and 7185 s
in the same recording, nearest starts in S01 identify four distinct
five-click rows with matching role codes. The largest start difference
is 0.27 ms. All four gaps per row agree. This checks table alignment
only. These checks are exploratory and use no new recordings.

## Replay

Python 3.10+ standard library, from the repository root. Obtain
[S19A by Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
and [S01 by Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
under their source terms. Keep both outside the checkout.
Use the [pinned repair directory](https://github.com/sergey-nechaev/whales2human/tree/0aaa32bd196cdf968538e404258dceaea8d8c581/experiments/s19a-rows)
from #4592. Only mend.py and rows.csv are needed from that directory.
Keep this checkout’s experiments/foreign-history/score.py for the cross-check.

```bash
set -o pipefail
d=experiments/foreign-boundary
python3 -I "$d/recount.py" /path/dswp-2014-2016-retagged-maor-2025.csv \
  /path/sperm-whale-dialogues.csv /path/s19a-rows |
  diff -u "$d/result.txt" -
```

The program checks all four SHA-256 digests, runs the repairs in a
temporary directory and independently enumerates the returns without
using the original scorer. It then runs the parent cross-check. Expected diff is empty. The omission
includes line 3608 in addition to the 76 listed rows, following the
repair's handling of stray intervals.
