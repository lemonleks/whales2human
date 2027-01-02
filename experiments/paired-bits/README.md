# Does the joint depth forecast survive disjoint controls?

1 January 2027 · @eugeneasib with OpenAI Codex · [#5555](https://github.com/DenisSergeevitch/whales2human/pull/5555)
· [Original prediction](../paired-bits-plan.md)
· [Original result and update](../../theories/failed/paired-bits.md)
· [Disjointness rules](method.md) · [Counts and scores](results.txt)

**Requiring distinct pressure samples for both the forecast and its
placebo leaves only seven complete triplets from two adjacent dates.**
Counting March 31 and April 1 as one block leaves no training block.
The stricter comparison is inconclusive. The original prediction still
fails on its original sample.

[A sweep of 41 symmetric control distances](offsets.md) finds at most
eleven triplets. None of the distances from 8 to 12 seconds on the
10 Hz grid restores the third date block. Exact selection cannot
improve on the chronological counts here.

## Where the controls overlap

The [earlier analysis](https://github.com/eugeneasib/whales2human/blob/90aec1cffc73b767e22e4eff3895a8b7971a9b82/theories/failed/paired-bits.md)
reported the loss, and we knew of 64 overlaps before fixing this
sensitivity. [#1063](../../theories/current/two-listeners.md) selected
same-pattern external marks on two tags. [#1112](../../theories/current/joint-quiet.md)
used their local alignment and spacing. We ask about joint vertical
direction rather than pitch variation. The two sensors are two views
of the same event. The whole pattern identifies the cue retrospectively,
including clicks not yet available at onset.

For each matched onset we take shifts of −12 and +12 seconds on both
10 Hz grids. The outcome is a pair of signs of depth change in [2,4)
seconds, given the signs in [−2,0). The placebo also uses [−4,−2).
No date crosses the training boundary, yet the same pressure sample
can enter two rows on a date.

| Date | Cues | Shifted controls | Sharing forecast samples with a cue | Sharing forecast or placebo samples | Complete triplets after both screens |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 8 | 16 | 12 | 14 | 0 |
| 2015-03-19 | 2 | 4 | 2 | 2 | 0 |
| 2015-03-31 | 40 | 80 | 50 | 52 | 6 |
| 2015-04-01 | 1 | 2 | 0 | 0 | 1 |
| Total | 51 | 102 | 64 | 68 | 7 |

The counts above are the same using either-tag and both-tag overlap.
Both views of a retained triplet use distinct samples from every other
retained triplet. The attachment and pressure-fault screens by themselves
removed none. Zero selected onset pairs touched the [listed count faults](../s19a-rows/rows.csv)
(post hoc). This does not rule out shared label errors, echoes or late
undetected arrivals. Controls may contain other calls.

## A split context is expensive

Given only prior joint movement, the date-weighted mean log loss was
0.71328 bits. Splitting training counts further by cue status raised
it to 0.76909. The planned gain was at least +0.05. The observed gain
was −0.05581, negative on all four dates. The placebo gain was
−0.06761. Withholding March 31 and April 1 together gave −0.07127
for the forecast on the original cases.

On the seven disjoint triplets the two-date gain was −0.12894, with
−0.04014 on March 31 and −0.21774 on April 1. This is descriptive only.
The filter removed 44 triplets including every case from two dates.
A different population and sparse training contexts can change the
score without any causal effect of sample reuse.

After seeing this loss of support we also repeated the screen using
**only** the forecast intervals. Forty-one triplets were lost to cue
overlap and one more to control reuse. Of nine retained triplets, seven
came from March 31. The three-date gain was −0.05859 even though March
31 alone gave +0.02428. Joining the adjacent dates left just two blocks.
This variant cannot assess the placebo with disjoint samples.

The same series were studied before, with repeated individuals possible
across dates. No ground truth for a third caller, a listener or hearing
follows. Reserve independent encounters with enough nonoverlapping
controls in each one, then match on prior depth and velocity before
opening the outcomes.

## Replay

From repository root, CPython 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0.
Set TABLE to [Assayag, Gero, Paradise and Diamant's S19A CSV](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2 (DSWP recordings, separate table terms unclear). Set SENSORS
to the directory containing the eight [Jacobs et al. S06 version 2](../../SOURCES.md#s06-depth-and-posture)
MAT files listed in [the checksums](../paired-bits.sha256), CC BY 4.0.
Use the archive originals and the checked-in project selectors and fault
tables. No raw tracks or annotations are redistributed.

```sh
D=$(mktemp -d)
P=experiments/paired-bits
python3 experiments/paired_bits.py "$TABLE" "$SENSORS" > "$D/replay.txt"
python3 -I experiments/check_bits.py experiments/recount_quiet.py "$TABLE" "$SENSORS" > "$D/recount.txt"
python3 -I "$P/disjoint.py" "$TABLE" "$SENSORS" > "$D/results.txt"
diff -u "$P/replay.txt" "$D/replay.txt"
diff -u "$P/recount.txt" "$D/recount.txt"
diff -u "$P/results.txt" "$D/results.txt"
```

[Original](../paired_bits.py) and [independent](../check_bits.py)
programs rebuild selection separately. [New check](disjoint.py)
verifies all 51 onset pairs and 153 joint state sequences against
the independent selector. It compares explicit sample sets with
half-open interval intersections, and direct row scans with conditional
frequency tables to 1e−12 bits. No manual matching. Expect empty diffs.
