# Can a different annotation file teach the answer to a fifth-click test?

1 January 2027 · @eugeneasib with OpenAI Codex · exploratory audit

[T-2990](../../theories/failed/fifth-click-ending.md) studied timing
at click five, [#2081](../cross-export-event-correspondence.md)
linked Dominica exports and [T-4545](../recording-split-check/README.md)
checked recording splits. We share the 13 dialogue dates below.
Here the decisive observation is a change in **prediction error on
the same queries** after removing just the other annotations of their
events from training, even at matched training size. This tests what
can go wrong if an export is mistaken for an independent sample. It
does not allege such a mistake in those studies. See the [ending
guide](../../theories/current/ending-guide.md) and [prefix
limits](../prefix-limit/README.md).

## Scope

All dates were used before, including in checks of linked counts
and histories. Their outcomes and the above work are known. No
reserved sample, new stage check or claim about animals. The target
is whether the **listed coda ends at five**, given that the fifth
click has occurred. The same sound source supplies the four earlier
gaps. No recipient, new call, response window, caller identity or
hearing is inferred. This is retrospective. The archive's grouping
can use later information. Never treat missing annotation as silence.

Use the original [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
by Sharma et al. as reference and [S19A](../../SOURCES.md#s19a-retagged-deployment)
by Assayag et al. as queries. Both reuse Dominica Sperm Whale Project
recordings. Use [the manifest](../coda-in-progress/inputs.tsv)
and no other release. Map tags (first six REC characters in S01,
Tag in S19A) through [the register](../../tools/encounters.csv).
Use the dates common to both exports, all views and full listed spans.
They are April 16, 24 and 29 of 2014, March 2, 19, 26 and 31 and
April 1, 7 and 10 of 2015, April 24 and May 12 and 13 of 2016.
Exclude the S19A-only April 12 of 2016. Group consecutive listed
dates at most three days apart transitively, even if a date has
no eligible calls. A block never implies distinct animals.

## Links and eligible rows

1. Build graphs **before** screening. Connect all rows on the same
   tag across exports when absolute TsTo difference is at most
   100 ms. Subtract 7446.3 s on S01 sw133a only as in the
   [clock audit](../../theories/failed/recipient-pace.md#may-12-clock-check).
   Count competing links and repeat link counts after shifting
   every S01 onset by −30 or +30 s as accidental-match controls.
   Use only within-tag time. No UTC, microphone lag or motion.
2. Add every [T-3074](../../tools/coda-pairs.md) edge within each
   export (dialogues and S19A, both line numbers include header).
   Components of all links define possible shared events. Do not
   resolve competing edges by looking at the label. For scenes
   additionally join all rows of the same (export, tag, REC).
   This conservative union can link entire conversations. It need
   not capture every shared sound. Assert containment in dates.
3. Require a listed count of at least five and four finite initial
   intervals of at least 15 ms each. Round each interval to integer
   microseconds, nearest with ties to even. Never read a trailing
   gap to construct a feature. For each event use the first eligible
   S19A line as query. Keep every eligible S01 line as reference.
   Unlinked singletons qualify. No role, order in a conversation,
   post-tag assignment, Focal or IPI is used. Retain the published
   labels for the main audit despite [known faults](../../tools/known-faults.md).
   A separate exclusion below tests them.

## Comparisons

For each query, rank eligible references by sum of absolute differences
in the four intervals, resolving ties by smaller CSV line. Predict the
nearest reference's binary ending label. This deliberately sensitive
memorization rule uses neither row time nor metadata as a feature.
Report mismatch rate, sharing of the chosen neighbor and training
overlap. Compare the same queries with the following reference removals.

* **File** removes nothing. This deliberately invalid split is the
  positive control. Also try excluding just exact REC names and just
  the query tag, to expose weaker safeguards.
* **Event, scene, date, block** each exclude the corresponding entire
  query group. Only the last two hold out recording dates. Report
  each loss and the training ending fraction's majority error (ties
  predict an ending). Also test the majority of five nearest labels.
* **Equal size.** For file, event, scene, date and block average the
  one-neighbor errors over uniform training subsets without replacement
  of size m equal to that query's block-excluded pool. In a pool of N,
  the probability rank i wins is C(N−i,m−1)/C(N,m), starting at i=1.
  Average errors, not probabilities before classification. This rules
  out one rival explanation, different training counts. Similar
  prefixes in a shared repertoire can still genuinely predict endings.
* **Negative control.** Replace every event's label in both exports
  by one independent fair bit per event. Under a fixed one-neighbor
  lookup, expected error is half the fraction of different events.
  Compute its exact SD over bit assignments for each full-pool split.
  Sum weights for each unordered non-self pair first. Distinct XOR
  indicators are pairwise independent, so variance is one quarter
  the sum of squared pair weights. Verify on a toy graph.

Average queries within date then dates equally. Show raw error counts
and date contributions. The primary penalty is **event minus file**
error at equal size. Predict at least **five percentage points**
(one extra miss in twenty) and a positive penalty after every
single block omission with both sides removed, pools and weights
refitted. If either fails, the proposed material inflation fails.
Abstain for fewer than five scored blocks or any required pool
below five, missing input verification, broken containment or failed
cross-checks. Show the deletion range as sensitivity, without
a population interval. Secondary results cannot rescue the rule.

## Challenges and replay

Repeat file, event and block comparisons, including size matching,
under each change separately. Rebuild anchors where appropriate.

1. Reverse the two export roles. Also try taking the last eligible
   query line instead of the first on the primary orientation.
2. Change linkage tolerance to 5 then 500 ms. Separately round each
   microsecond feature to 10 ms, nearest with ties to even. Also try
   reversing line order for distance ties only.
3. Exclude from both sides every event touching [a shared click](../../tools/shared-clicks.csv)
   in either export, a [T-4592 row](../s19a-rows/rows.csv) in S19A,
   any sw061b row (including disputed clicks 52 and 129), a row on
   sw078c at or beyond 16346 s or a row with an absent, nonfinite
   or sub-millisecond gap among the first nClicks−1. Use this last
   screen only for retrospective quality sensitivity.

Verify component closure independently, direct nearest errors and
equal-size probabilities, including a toy exhaustive subset check.
Use Python 3.12 and NumPy 2.3.5 from the repository root with external
D containing the two manifest paths. The final replay and independent
check will run as follows.

```sh
python -IB experiments/encounter-leakage/replay.py "$D"
python -IB experiments/encounter-leakage/verify.py "$D"
```

## What the block check cannot certify

[T-4522](../../tools/wearer-splits/README.md) shows that date
separation alone can leave a listed wearer in training.
[T-4545](../recording-split-check/README.md) also traces paths
through unused dates. Include a synthetic split test with two
wearers linked through an otherwise discarded date, the same
wearer in opposite analytical roles and an unknown identity.
Close known links before exclusions, flag crossing in either role
and leave missing identities unresolved. This tests the distinction
between a date split and transfer to new individuals. No split
here is certified as new animals.
