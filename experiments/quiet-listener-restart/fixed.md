# A restart can predict later eligibility even with disjoint windows

T-2695 · 30 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Keep the [field test](plan.md) on hold.** In this synthetic record,
changing any combination of the four outcomes leaves the same match.
Yet the selected cue/control rate ratio can be **2** or **2/3** when
all four restart probabilities were equal before matching. The shifted
difference is zero in both cases. We anticipated this failure and
designed the two dependence tests to expose it. No field data entered.

[Plan pinned before enumeration](https://github.com/weals-theater/whales2human/blob/29b2ea6dfea5362b08e3fc22d026239c58f69803/experiments/quiet-listener-restart/fixed-plan.md)
· [Program](fixed.py) · [All 36 calculations](fixed.txt)

## How a control acquires a different restart probability

At 240, 480, 720 and 960 s in one continuous record, fix the
shifted control, shifted anchor, real control and real cue, respectively.
Each needs a listener start at −105 s in its own history to qualify.
Each has a possible restart at +15 s. A 90 s gap separates one
follow-up from the next history. No candidates compete for a place.

For example, a restart at **735** cannot enter the cue's history at
840–960. But it can predict a start at **855**, which qualifies the
cue. With positive dependence, that qualification has probability
3/4 after a restart at 735 and 1/4 otherwise. A fair restart at 735
then has probability **3/4 among matched records**. The cue's own
restart at 975 has no later qualification to predict.

All six laws give the same first-failure probabilities, measured
over *all* records. They are 1/2 at cue, 1/4 at control, 1/8 at
shifted anchor and 1/16 at shifted control. The remaining **1/16**
match. For each law, 16 of the 256 possible records match. They
collapse to one context after masking. All 16 refills of each
matched record preserve selection, 256 checks per law. The
[earlier check](selection.md#can-changing-only-the-four-outcomes-change-selection)
gave 0 of 2 invariant matched histories for adjacent windows and
16 of 16 for separate coverage segments, without timing jitter.
Holding later history fixed can miss a statistical dependence.

## Exact contrasts

Write p for the cue restart probability. By Bayes' rule each earlier
restart has conditional probability q = (1 + ρ)/2. The three
qualifications each depend on a different earlier outcome. Their
joint likelihood factors, so the selected outcomes remain independent
with probabilities (p, q, q, q) in cue-first order. All 16 joint
probabilities agree with the enumeration in each scenario.

Each restart earns a credit at 15 s, including a tie. When neither
member restarts, both contribute zero over 30 s. With one matched
set per component the mean rates are therefore p/15 and q/15 for
the real pair and q/15 for each shifted arm. The shifted difference
S is zero, so D and D−S both equal (p−q)/15 in starts per second.

| Cue before matching p | Link ρ | Earlier after matching q | Rate ratio | D and D−S |
| ---: | ---: | ---: | ---: | ---: |
| 1/2 | 0 | 1/2 | 1 | 0 |
| 1/2 | +1/2 | 3/4 | 2/3 | −1/60 |
| 1/2 | −1/2 | 1/4 | 2 | +1/60 |
| 3/4 | 0 | 1/2 | 3/2 | +1/60 |
| 3/4 | +1/2 | 3/4 | 1 | 0 |
| 3/4 | −1/2 | 1/4 | 3 | +1/30 |

The planted change from 1/2 to 3/4 doubles −log(1−p) at this one
opportunity. It increases the independent mean cue rate by 50%.
Positive dependence completely hides the planted contrast.

## Decisions conditional on N independent matched blocks

The [fixed count diagnostic](fixed-plan.md#diagnostic-sensitivity-fixed-before-counting)
requires a directional result on both the real and shift-adjusted
counts. A zero arm forces abstention and stays in the denominator.
The table gives percentages. The two dependent null columns show the
more frequent false direction for each sign. The independent null
has equal probabilities in either direction.

| Matched N | Expected candidates | Independent null, each | Null +1/2, opposite | Null −1/2, support | Independent planted, support |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 192 | 0.36 | 4.73 | 3.58 | 4.99 |
| 24 | 384 | 0.46 | 12.56 | 12.46 | 13.01 |
| 48 | 768 | 0.52 | 32.06 | 32.06 | 32.14 |
| 96 | 1,536 | 0.66 | 68.75 | 68.75 | 67.28 |
| 192 | 3,072 | 0.78 | 94.93 | 94.93 | 93.64 |
| 384 | 6,144 | 0.81 | 99.94 | 99.94 | 99.88 |

Both dependent nulls exceed the 5% limit from 24 matched blocks
onward. The independent planted law first clears 80% on this grid at
192. With positive dependence its support probability stays below
0.32% throughout. With negative dependence it clears 80% at 48,
where the corresponding null already gives 32.06% false support.

This diagnostic conditions on matched independent blocks and uses
integer count cutoffs. It supplies no field sample-size recommendation
or calibration of the proposed bootstrap. Replaying the full record
must preserve associations between outcomes and later qualification,
including under the null. More matched records can strengthen a
misleading result. A field design still needs separate validation
under irregular timing, linked encounters, uncertain identities,
outside censoring and the original coverage and decision rules.

## Reproduce

Run from the repository root with Python 3.11+ and the standard library.

```bash
set -eo pipefail
E=experiments/quiet-listener-restart
python3 -IB "$E/fixed.py" | diff -u "$E/fixed.txt" -
```

Expect no differences. The program checks the full conditional law,
two-block joint counts by direct enumeration, and both reference
cutoffs at each grid size. Probabilities use integer weights before
display rounding. A value too near one to distinguish at nine
significant digits is printed as one minus the remaining probability.
