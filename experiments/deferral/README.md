# How robust is the shorter marked wait in #1070?

**The observed contrast is sensitive to which windows and dates count.**
All 40 original matches reproduce −226.3225 ms. Small role perturbations
preserve the sign. Omitting the largest date and then removing shared rows
reverses it to +196.925 ms in 12 pairs. This exploratory audit does not
establish faster responses, an effect of hearing another animal, or a
delay. The [original forecast](../entry-deferral.md) failed.

## Unit and attribution

One comparison matches two histories on the same day. Each projects
a landmark L from wearer starts A and B as 2B−A. The other start lies
in the last third of the projected cycle or earlier. Both windows require
no intervening wearer return by L. Compare time from L to next marked
wearer start, capped at two seconds, late minus early. This is not a
latency measured from the other animal's sound. Role relabeling can
change the landmark, eligibility, target and matching.

All 80 windows rely on local roles. The 320 key row uses refer to 289
distinct marks. The full spans, including activity rows, use 413 distinct
marks. The [S01 and S19A ledger](../../SOURCES.md) describes the two
annotations. The original loader requires a unique same-tag start and
first two gaps within 1 ms with role and focal agreement. Neither disputed
row 2100 nor 2152 survived. No included span crossed a known release
guard. We applied no conflict rate from other recordings.

- Of the 413, 126 have a shortened S19A REC string sw061b00. It is a
  prefix across multiple segments, not a speaker discrepancy. Exact-name
  exclusion is an intentionally severe stress check. Three focal marks
  (184, 1723, 2288) differ in click count after the shared opening.
  Their extra intervals include near-zero gaps. Neither issue proves
  incorrect roles.
- The original sample uses one recorder per date. Additional same-day
  views do not enter a second time. Screen equal click counts and all
  intervals within 2 ms, requiring at least three clicks. Estimate offset
  from the densest three-second cluster of at least five timing matches,
  retain reciprocal unique candidates within 0.5 s. This retrospective
  linkage is diagnostic only. It found 18 possible second views across
  three matches on March 31, no dual focal credits among those links.
  Two of 80 cue rows linked, neither credited to the other wearer.
  The single additional wearer credit (2108) is an activity mark.
  Missing links do not verify a source. No comparison had two independently
  identified incoming callers.
- 53/80 cue intervals intersect another annotated interval. Requiring
  isolated cues on both sides leaves five matches on one day. Excluding
  any overlap anywhere in the spans leaves zero original matches.
  Overlap is a measurement risk and can be real behavior.

## Date and reuse checks

| March 2015 | Pairs | Difference ms | Omit day ms | Omit day and remove reuse ms |
|---|---:|---:|---:|---:|
| 2 | 25 | −309.5 | −87.6 | +196.9 |
| 19 | 5 | +117.2 | −275.4 | −489.2 to −133.2 |
| 26 | 7 | −45.7 | −264.6 | −483.9 to −79.3 |
| 31 | 3 | −526.9 | −202.0 | −315.4 to +40.6 |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this row stays
with every click listed once. With the joined codas cut apart too the
range in the last column is −282.6 to −80.0 ms, so the sign no longer
depends on which reused rows are removed.

Equal date weighting gives −191.2 ms. Reuse refers to identical S01
rows in full history-through-return spans. Two matches share rows even
between their own arms. Remove these and find every largest subset
without shared rows, ignoring outcomes for selection. There are 24
solutions of size 28, ranging from −338.1 to −20.2 ms. Ranges across
ties are not confidence intervals. Row separation does not imply
independent encounters. Only 11 original pairs compare two cases in the
same REC (+14.9 ms).

## Sensitivity to source uncertainty

| Exclusion | Original matches retained | Difference ms | Rematched n | Rematched ms |
|---|---:|---:|---:|---:|
| Full gap disagreement | 37 | −151.1 | 39 | −209.9 |
| Any timing link across tags | 37 | −202.0 | 38 | −212.0 |
| Either of these | 35 | −164.8 | 37 | −223.0 |
| Also require exact REC names and no other start within 2 ms | 19 | +39.4 | 21 | −231.5 |

Rematching filters candidate windows before repeating the original greedy
match. It changes the sample. With either disagreement or cross-tag links
excluded, the 48 largest disjoint subsets of 23 pairs span −333.3 to
+118.2 ms. Excluding only full-gap disagreements gives an equal-date
difference of −1.7 ms. None of these alternatives supplies source truth.

Stress tests flip binary role after original quality control and rerun
selection and matching on the affected dates. They test consequences of
errors rather than estimate their probability. Choosing a different
nonwearer ID alone cannot change this binary score.

- Every single mark in the 413 original spans, one at a time: −325.1 to
  −146.9 ms. Cue-only single changes: −285.0 to −182.4 ms.
- All 3,160 ways to flip two of 80 cues: −351.3 to −141.0 ms.
- All seven nonempty subsets of the three count discrepancies: −255.2
  to −178.7 ms.

This does not bound correlated block errors, missing calls or simultaneous
changes outside the original spans. The checks cannot recover true sources.

## Replay

From the repository root with the [original inputs](../entry-deferral.md#replay-and-limits)
and Python environment, use a fresh output directory outside the checkout.

```sh
out=$(mktemp -d)
python -IB experiments/entry_deferral.py ../inputs > "$out/original.txt"
python -IB experiments/deferral/check.py ../inputs "$out"
python -IB experiments/deferral/verify.py ../inputs "$out"
```

[Audit](check.py) writes pair, row, clock, sensitivity and role-change
tables to that directory. [Verification](verify.py) recomputes all 40
wait differences using decimal source times and independently enumerates
row conflicts by connected component. It checks the original and each
date deletion against the recursive optimizer in the audit.
