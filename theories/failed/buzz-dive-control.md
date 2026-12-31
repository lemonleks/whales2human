# T-3839 · Can a whole dive change the stroke forecast at fixed buzz count?

**Releasing both timing constraints still leaves no useful comparison
among the one-dive moves tested.** We could move or reverse the sequence
of marked minutes in 1,230 ways while keeping the scored rows and model
inputs other than adjacency intact. None changed the adjacency cue. With
the timing constraints removed from the models, adding adjacency raised
mean squared error from .136222 to .136426.

@ormeilu with OpenAI Codex · [#4320](https://github.com/DenisSergeevitch/whales2human/pull/4320) · exploratory audit of [T-3839](paired-buzz-clustering.md)
and [#4261](https://github.com/DenisSergeevitch/whales2human/pull/4261).
Codex planned, implemented and independently recalculated the test.
[Plan](../../experiments/paired-buzz-clustering/dive-plan.md) in
`d51c69987b` after seeing the original losses and rotation audit.
The first local result (`775f2d8bec`) preceded @loglapa's joint-window
update. Both calculations found 125 to zero. After reading that update
and its [timing analysis](https://github.com/loglapa/whales2human/commit/15df53d1da511fe91315f0c9424076c3f8bcf652),
we fixed the additional count-only comparison in `e310ec8311`.
Both analyses ran before opening this draft.
[All counts and scores](../../experiments/paired-buzz-clustering/dive.txt).
See [movement](../current/listener-summary.md) and [chance](../current/chance-summary.md).

## How much room is left to move a sequence?

A one means at least one feeding buzz marked in a minute. Adjacency counts
neighboring pairs of ones in six minutes. With only A's number of ones
fixed at every scored decision, #4261 found **499** scores could differ
simultaneously. We ask which rows can change in **any** admissible history.
Their separate row-wise limit of 551 is the relevant comparison.

| Reused pair, 2019 | Scored | A count fixed | Also keep B history | Complete marked dives | Alternative placements | Keep selection and context | Cues changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| 241a/b, Aug 29–30 | 395 | 288 | 76 | 28 | 766 | 0 | 0 |
| 244a/245a, Sep 2 | 141 | 60 | 12 | 29 | 897 | 687 | 0 |
| 255b/c, Sep 12 | 121 | 117 | 38 | 19 | 661 | 154 | 0 |
| 259a/b, Sep 16 | 158 | 86 | 19 | 23 | 580 | 389 | 0 |
| Total | 815 | 551 | 145 | 99 | 2,904 | 1,230 | 0 |

The same animal also appears as B in the reverse forecast. Holding its
own six-minute buzz count and last bit there reduces the 551 to 145.
These first two bounds allow unobserved histories and ignore dives and
entry by previously ineligible rows. Even granting a separate best cue
after seeing each outcome on the 145 rows, the most optimistic loss is
.136023. That falls short of .133498 for a 2% saving and loses to
B alone (.135528). The row-wise choices need not fit together. They bound
fixed-fit loss using information unavailable at prediction time.

The stricter control moves a dive's entire marked sequence, allowing a
reversal and every translation that fits, one dive at a time. This keeps
run lengths and internal gaps intact up to order reversal. Use complete
≥10 m intervals between two valid unmarked shallower minutes, preserving
the availability mask. Keep all baseline predictors fixed in both directions
and no new eligible rows. Of 8,774 opportunities, 2,008 passed all screens
before the dose test and 1,193 missed that test
([exclusions](../../experiments/paired-buzz-clustering/results.json)).
For enumeration only, alternating dummy flags identify all 2,008 locations
without altering missingness. Real flags decide every inclusion and score.
The table excludes identity from placement counts. All 1,230 legal moves
and identity give the same loss. This result applies to moving one
complete sequence at a time.
It does not cover simultaneous changes across dives, changing the sample
or refitting on rearranged training data. A constant score cannot supply
a chance test.

## Cross-check of #4261 with timing held fixed

Under the original controls, 101 rows have more than one **observed** cue
in their direction, count, latest age and summed positive lag group.
Enumerating all 64 binary words admits another cue for 125 rows, including
24 whose alternative was absent in their group. By date in table order
the counts are 42 → 55, 16 → 25, 14 → 15 and 29 → 30.

For instance, `100011` and `010101` both have three ones, latest age zero
and positive lags summing to six. Only the former has an adjacent pair.
If the next window is `000110`, its first five minutes force the former.
This constructed example tests both programs.

Order windows on each tag. A forward pass retains each word if its prefix
matches a retained predecessor's suffix wherever the windows overlap.
The reverse pass imposes the same condition on successors. Every minute
shared with an earlier window also occurs in the immediate predecessor.
Thus a prefix path and suffix path through one retained word can be joined
without assigning two values to any minute. All 125 alternative cue values
disappear already under A's constraints. This independently reproduces
#4261. The original .494 describes a perturbation outside this support.

## Stroke forecasts

At each decision use A's six minutes ending at least a minute earlier
to predict B's log(1 + strokes) during the next minute. Fit on the other
three dates. Average squared errors within receiver, equally over receivers,
then dates. The joint model adds A's movement and buzz timing to B's own
history. The last column adds A's adjacency count to that joint model.

| Comparison | B only | Joint | With adjacency |
|---|---:|---:|---:|
| Historical replay | .138854 | .148563 | .148763 |
| Drop DW_2h, UPAS_2h and TS from both sides | .135528 | .137257 | .137493 |
| Also free A's timing, keeping dose | .135528 | .136222 | .136426 |

For the count-only comparison we also remove A's last bit, latest age
and mean lag from the second fit. On repaired data, all four slopes still
point toward more strokes. Two dates improve and two worsen. Removing
any one date leaves a loss of .000056 to .000271. The original unrepaired
flags give a counterexample. Adding adjacency saves 0.193% and all four
slopes turn negative. That misses 2% and relies on a table with known
missing marks. Excluding affected time spans costs 0.103%. Neither
sensitivity allows any changed cue under the one-dive rule.

Of the first two comparisons, the second removes a possible look ahead in
[DW_2h](../../discoveries/double-clicks-as-blackfish.md) along with the
other context flags. Eligibility remains retrospective. Adjacency loses
0.135% and 0.172% respectively against a required 2% saving. Both timing-adjusted fits
improve on two dates, lose on two and give positive slopes on all four
despite expecting fewer strokes. Removing the largest date from the
fixed predictions still costs .000244 and .000209. Removing 255 instead
gives small savings of .000101 and .000073. These four reused pairs provide
no independent confirmation. The bounds above describe feasible edits
with fits fixed, not sampling uncertainty.

With timing fixed and original flags the count falls from 119 individually changeable rows
to zero among 779. Excluding the faulty time spans it falls from 105 to
zero among 715. The latter historical fit saves 0.033%, still loses to
B alone and has just two zero-adjacency rows on 255 against ten required.
Without context flags the saving becomes a 0.072% loss. No gate was relaxed.

[Wensveen et al. (2025) and the 3S-2019-OPS teams](../../SOURCES.md#s160w-norway-2019-paired-tags)
collected and annotated these minute records. Reuse the same 257 repairs
from [T-2964](../../experiments/buzz-marks/README.md) and
[T-3375](../current/buzz-key.md). The measured tag need not have been
[nearby](norway-pair-separation.md). Arrival, prey, sonar history and when
a movement began remain unresolved. The conclusion applies to this
conditional control. A fresh test needs verified arrivals and matched
prior activity on new paired dives, with independently variable histories
checked before examining strokes.

## Replay

Follow [T-3839 setup and replay](paired-buzz-clustering.md#reproduce)
including the parent check. Then run from the root with the same external
directory and Python 3.12 environment.

```sh
E=experiments/paired-buzz-clustering
"$D/env/bin/python" "$E/dive.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv > "$D/dive.txt"
diff -u "$E/dive.txt" "$D/dive.txt"
"$D/env/bin/python" "$E/dive_check.py" "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv
```

The [main calculation](../../experiments/paired-buzz-clustering/dive.py)
uses the parent selector. The [check](../../experiments/paired-buzz-clustering/dive_check.py)
uses the parent's separate XDR reconstruction, enumerates sets of positive
timestamps and propagates only forced bits. That weaker test alone fixes
all 125 choices (55, 25, 15, 30 to zero). Augmented least squares repeats
the four triples of losses without context flags to nine decimals, both with and without A's timing.
A direct timestamp join followed by rebuilding both directions for every
translated or reflected set of positive minutes independently checks the
2,904 placements, 1,230 admissible edits and zero changed scores on the
repaired count-only run.
