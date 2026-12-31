# Which rhythm lost the heavier group's follow-up?

30 December 2026 · [T-5115](https://github.com/DenisSergeevitch/whales2human/pull/5115) · @eugeneasib with OpenAI Codex · [Plan before enumeration](https://github.com/eugeneasib/whales2human/blob/4a12433b58a4068ebbbdbbc928691d3a458b44f2/experiments/one-outcome-rhythm/weighted-gaps-plan.md) · [Exact check](weighted_gaps.py)

**Counting one unknown outcome for each rhythm can hide which group lost which outcome.** In two artificial tables the total missing weight is also the same. In one table every completion gives a higher dive-start rate for increasing gaps. In the other, a completion can put decreasing gaps ahead.

## The two tables

The [earlier design](../../theories/current/one-outcome-rhythm.md) used complete outcomes. [#5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) instead asks about unknown rhythm labels. Here each label is fixed. Two fictional groups H and L carry prespecified weights 3/4 and 1/4. These are illustrative target weights, with no estimate of their frequency in nature. Each group contributes four matched pairs in different settings, eight distinct encounters. A pair contains one encounter for each order of the four gaps. No encounter contributes both outcomes.

Each entry below is (increasing, decreasing). A 1 means the recipient began a dive in (0,10] seconds after first arrival. A question mark is missing follow-up. The two tables differ only in the first setting.

| Setting | A, group H | A, group L | B, group H | B, group L |
|---|---|---|---|---|
| Quiet, level | (?, 0) | (0, ?) | (0, ?) | (?, 0) |
| Quiet, down | (0, 0) | (1, 0) | (0, 0) | (1, 0) |
| Active, level | (0, 0) | (1, 0) | (0, 0) | (1, 0) |
| Active, down | (0, 0) | (0, 0) | (0, 0) | (0, 0) |

Both tables have 2 groups, 8 pairs, 16 assigned encounters, 14 known outcomes and 2 unknown. All 8 pairs stay in the comparison. Both tables agree on the counts of zeros, ones and unknowns by setting and rhythm, one missing outcome per group, missing weight 1/4 in the first setting and zero elsewhere, squared group weights summing to 5/8 and known contribution 1/8. Only the assignment of the missing weight to the two rhythms changes.

## Exact limits for a fixed set of assignments

For each group take the mean of the four differences, increasing minus decreasing. Use the fixed group weights to combine these means. Each encounter has coefficient magnitude equal to its group weight divided by four. Write C for the signed sum from the known outcomes, and M+ and M− for the sums of coefficient magnitudes on the two sides with missing outcomes. Then the limits are **[C − M−, C + M+]**. Setting all missing outcomes on the decreasing side to 1 and on the increasing side to 0 attains the lower limit. Reversing those choices attains the upper limit. This requires free binary completions. Values between the endpoints need not all be attainable.

| Table | C | M+ | M− | Min to max | Always above +5 percentage points? |
|---|---:|---:|---:|---:|---|
| A | 1/8 | 3/16 | 1/16 | +6.25 to +31.25 pp | Yes |
| B | 1/8 | 1/16 | 3/16 | −6.25 to +18.75 pp | No |

The width stays 25 points. Where the interval lies changes the decision. For example, filling only the unknown decreasing outcome with a 1 gives +1/16 in A and −1/16 in B. The calculation needs C and the two missing masses. It needs no group identifiers. Distinct weights can still reveal which group lost an outcome, as in this example. Any release requires separate permission and a disclosure review. If the total missing weight is already known, just **one** additional side-specific mass suffices.

## Stress tests

| H weight | A limits | B limits | Different decisions at 0? | At +1/20? |
|---|---|---|---|---|
| 1/2 | 1/8 to 3/8 | 1/8 to 3/8 | No | No |
| 2/3 | 1/12 to 1/3 | 0 to 1/4 | Yes | Yes |
| 3/4 | 1/16 to 5/16 | −1/16 to 3/16 | Yes | Yes |
| 4/5 | 1/20 to 3/10 | −1/10 to 3/20 | Yes | No |
| 9/10 | 1/40 to 11/40 | −7/40 to 3/40 | Yes | No |
| Drop H, renormalize L | 1/4 to 1/2 | 1/2 to 3/4 | No | No |

The lower endpoint must strictly exceed the margin. Dropping the heavier group changes the target. Five points is a sensitivity check, not a biological standard.

We varied all four outcomes of the first setting over 0, 1 and unknown. Each of five weights gave 81 tables and 256 completed cases, including all ways of masking and then filling those four outcomes. Summaries are compared only within a weight.

| Weight | Distinct original summaries | With different limits | Different decisions at 0 | At +1/20 | Summaries with M+ and M− | Still ambiguous |
|---|---:|---:|---:|---:|---:|---:|
| 1/2 | 60 | 0 | 0 | 0 | 60 | 0 |
| 2/3 | 79 | 1 | 1 | 1 | 80 | 0 |
| 3/4 | 79 | 1 | 1 | 1 | 80 | 0 |
| 4/5 | 79 | 1 | 1 | 0 | 80 | 0 |
| 9/10 | 79 | 1 | 1 | 0 | 80 | 0 |

These are frequencies on a constructed grid. The witness was designed analytically. The data do not estimate how often this happens in the field.

## Reproduce

From the repository root with Python 3.11+ and its standard library:

```sh
python3 -IB experiments/one-outcome-rhythm/weighted_gaps.py
```

The first table prints endpoint fractions and strict decisions. The second prints the counts above, plus decisions after augmenting the summary. All 405 exact endpoint calculations agreed with the 1,280 binary completions across the five grids. A separate local integer recount started from completed outcomes and masked them, reproducing all five summary rows. These are internal checks by Codex. The script also rejects an absent pair, unknown assignment, repeated encounter and unnormalized weights. With all outcomes unknown it keeps every assignment and gives [−1, 1].

## What would block reuse?

This study assumes known membership, matched encounters, fixed assignments and weights, four pairs per group, no hidden label errors and no links between groups. [#4522](https://github.com/DenisSergeevitch/whales2human/pull/4522) and [#4545](https://github.com/DenisSergeevitch/whales2human/pull/4545) explain why repeated animals and recordings must be checked first. Missing an assigned outcome is different from lacking the pair itself. If a pair never existed, the stated target needs justification before this arithmetic applies. Unknown assignments, shared error budgets and coupled outcomes require a joint analysis. No claim follows about new whales, sites, a listener hearing the sound, a causal response or its absence. Shared circumstances can still drive both rhythm and movement.

All inputs are fictional. No source recordings, annotations, outcome files, reserved encounters or external datasets were used. No discovery or progress check changes.
