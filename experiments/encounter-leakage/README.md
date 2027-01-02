# A second export made even arbitrary event labels look predictable

T-5578 · [#5578](https://github.com/DenisSergeevitch/whales2human/pull/5578)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/4215e0c5a1f827337d8e707ce7e4e92388ec3af4/experiments/encounter-leakage/plan.md)
· [Replay](#replay)

**A file split understated error by 6.36 percentage points at equal
training size.** At the fifth listed click, use the four gaps so far
to find the nearest entry in the other export. Predict that the coda
ends at five if that entry did. On 2,884 of 2,886 queries the nearest
entry belonged to the same possible event. With the full reference
file this rule made 19 errors. Excluding that event made 218. Holding
out a block of dates made 255. This is a deliberately invalid file
split to measure reuse on known data. The finding concerns a lookup
rule on annotations, with no listener or behavioral inference.

## What was shared?

The Dominica Sperm Whale Project recordings underlie both
[Sharma et al.'s S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al.'s S19A table](../../SOURCES.md#s19a-retagged-deployment).
We compared the same 13 already examined dates. [#2081](../cross-export-event-correspondence.md)
checked row correspondence. [T-3074](../../tools/coda-pairs.md)
listed repeated views. [T-2990](../../theories/failed/fifth-click-ending.md)
and the [ending guide](../../theories/current/ending-guide.md)
address the information in the prefix. Our question is how much a
different file can reveal by carrying **the answer for this query**
into training. We did not reassess any earlier team's split.

* [Inventory](archive.txt) — S01 has 3,840 rows. Of these, 345 were
  shorter than five clicks and 14 failed the gap screen, leaving
  3,481 references. S19A has 3,933 rows. We excluded 134 from an
  unshared date, 325 short rows and 45 with failed gaps. Selecting
  the first eligible query per linked component removed another
  543. Of 2,886 query rows, 2,415 ended at five.
* [Onsets](alignment.txt) — within tag, a 100 ms tolerance gave
  4,134 possible cross-export links. Only 3,464 had degree one on
  both ends. Forty-one dialogue rows had no match. Moving the
  dialogue times by −30 or +30 s gave 167 or 169 links. Close
  onsets alone cannot certify the same physical call.
* [Components](graph.txt) — transitive closure with all T-3074 links
  gave 3,233 possible events including ineligible rows. Joining
  rows from each recording as well gave 173 scene components.
  The largest had 1,684 rows. These broad groups can combine
  conversations. Counts of queries, groups and recordings measure
  different kinds of support.
* [Split checks](folds.txt) — excluding an exact REC name still
  left an event match in training for 1,202 queries. Excluding
  the whole query tag left 420. Event exclusion still exposed
  2,875 queries to another row in their scene. Scene exclusion
  retained same-date support for every query. Date exclusion
  retained a date in the same three-day grouping for 992 queries.
  The ten held blocks close those paths under the [specified
  links](plan.md). Unknown connections remain possible.

## Same queries and same training size

All error rates here average query errors within each date and dates
equally. Raw counts above instead weight every query alike. The
largest day supplied 982 queries and the smallest 36. Keeping all
available references, nearest-neighbor error rose from **0.260%**
for the file split to **7.204%** after event exclusion, **7.886%**
after scene exclusion, **7.998%** after date exclusion and **8.310%**
after block exclusion. With five neighbors voting, the respective
errors were 3.937%, 4.617%, 5.024%, 5.205% and 5.297%. A majority
vote over all available labels missed 16.532%. A model that uses
several neighbors can dilute the advantage of retrieving one copy.
See [pooled misses and neighbor identities](nearest.txt) and
[date means and contributions](primary.txt).

A stricter exclusion also shrinks the reference set. For the main
test we matched its size on every query to the block-excluded pool,
2,451 to 3,444 rows. We averaged the error of the winning neighbor
over all equally likely subsets. No subset was selected by outcome.
The [rank probabilities](finite.py) use the formula in the [plan](plan.md).
The recurrence stops only when remaining mass is below 1e-17.

**File 0.858%, event 7.219%, scene 7.887%, date 8.107%, block 8.310%.**
The event penalty clears the planned five-point margin. All 13 dates
show a positive penalty, although several fall below five points.
Removing each block in turn from **both** queries and references
and refitting gives **+5.275 to +7.303 points**. Without 2 March
2015 the penalty is +6.078 points. The [planned rule](omissions.txt)
passes. These are deletion sensitivities on reused dates. They give
no population confidence interval.

## A target with no acoustic information

Assign a fresh, independent fair bit to each possible event, shared
by all its annotations. Keep the nearest-neighbor lookup unchanged.
The file split would miss only **0.00783%** in expectation with
equal date weights. After excluding each event the expected error
is **50%**. The [calculation](markers.txt) is exact over the random
labels apart from rounding. Pairs in opposite directions share the
same error, so their weights are added before computing variance.
The SD for event exclusion is 1.65 percentage points. This test
quantifies exposure to the constructed groups. It cannot verify
those links or attribute the full real-label gain to identical sound.

## Where the result weakens

* [Timing precision](resolution.txt) is a counterexample to
  generalizing the five-point threshold. With gaps rounded to 10 ms,
  1,355 queries tie for nearest in the full file. The matched penalty
  shrinks to **3.512 points**. At the original precision, reversing
  tie order changes three event-excluded winners and leaves the
  aggregate penalty unchanged.
* [Onset tolerances](linkage.txt) of 5 and 500 ms give matched
  penalties of 6.334 and 6.499 points. Changing links changes
  the anchor set. [Reversing the exports](orientation.txt) gives
  6.314 points. Taking the last eligible query instead gives
  6.546. Of 494 replaced rows, 19 have a different ending label.
* [Removing disputed components](quality.txt) leaves 1,647 queries
  on 12 dates and a 5.963-point penalty. This screen uses later
  gaps and includes [shared marks](../../tools/shared-clicks.csv),
  [T-4592 repairs](../s19a-rows/README.md), sw061b and late sw078c.
  It is retrospective. Shared annotation mistakes can survive
  this deletion.

For a new study, freeze the exposure graph before filtering. Keep
whole date blocks together when asking about new recordings.
[T-4522](../../tools/wearer-splits/README.md) and
[T-4545](../recording-split-check/README.md) explain the further
problem of repeated wearers, including paths through omitted dates.
[Small split tests](identity_tests.py) cover role changes, an
unobserved bridge and unknown identities. We cannot certify transfer
to other whales. A stronger test would annotate new continuous
recordings independently, keeping their clocks and cross-tag links
under a single custodian until scoring.

## Replay

From the repository root use CPython 3.12.16 and NumPy 2.3.5.
Keep the original S01 and S19A CSVs outside Git under D, following
the two paths and checksums in the [manifest](../coda-in-progress/inputs.tsv).
The respective teams retain their own terms. No source rows,
models or private joins are distributed. [archive.py](archive.py)
verifies both files byte for byte and the four local inputs after
LF normalization.

```sh
P=experiments/encounter-leakage
python -IB "$P/replay.py" "$D"
python -IB "$P/verify.py" "$D"
python -IB "$P/identity_tests.py"
python -IB "$P/contrast_tests.py"
```

OpenAI Codex wrote the code, ran the comparisons and checked the
replay. [replay.py](replay.py) compares all 12 analytic transcripts
and checks 1,538 exact small subset expectations. A separate
[reader](components_check.py) uses rational timing, a sliding window
and graph walks. It [matched](components_check.txt) eligible rows,
events, scenes and anchors at all three tolerances. The
[second scorer](verify.py) uses integer rank keys and binomial
coefficients. The [primary and ten deletion summaries](verify.txt)
agree to printed precision across 28,860 query and omission combinations.
The 12 synthetic tests include a guaranteed tie, a reversed penalty,
the onset boundaries and unsupported training. Independent computation
on these same observations checks arithmetic only.
