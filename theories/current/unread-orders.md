# T-5044 · What can we infer about dives when some rhythms go unread?

29 December 2026 · @eugeneasib with OpenAI Codex · [#5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) · [Plan](../../experiments/unread-orders/plan.md) · [Independent count](../../experiments/unread-orders/count.py)

**Keeping two totals instead of one can recover the sign of a movement difference.** In this constructed example the reader recognizes four out of five trains of each order. The readable cases give a difference of +15 percentage points. Keeping only the pooled number of dives among unread trains allows a reversal to −8. Keeping separate totals by stratum guarantees at least +8, provided an independent census knows the frequency of each order in each stratum.

This is a way to audit a proposed summary for the [listener question](dive-intention.md). [Selective losses](../failed/content-loss.md) and [one-sided readings](https://github.com/DenisSergeevitch/whales2human/pull/4955) motivate it. All counts below are invented. They describe no animals.

## Two extra counts, one extra independent number

Take two equally weighted contexts L and H determined before the sound. In each, 100 different encounters have a known sender A and a different known recipient B. B is at the surface and has not started diving. A produces a five-click train with gaps 35, 45, 55, 65 ms (+) or the reverse (−). At the end of the received train the reader assigns an order or abstains. The response is a new dive by B over the next 10 seconds. Assume complete coverage, exact attribution and arrival, identical prior movement within context and no early responses. Think of a reference that can count each order in a batch but cannot link individual unread labels to behavior.

| Counts in the constructed census | L | H |
| --- | ---: | ---: |
| True + and − trains | 50 each | 50 each |
| Dives among 40 readable + trains | 14 | 14 |
| Dives among 40 readable − trains | 8 | 8 |
| Trains unread, both orders together | 20 | 20 |
| Dives on those unread trains | 2 | 18 |

With only the sum 20 in the last row, all 20 dives can be assigned to the unread − trains, ten in each context. That gives 28/100 versus 36/100. All can instead be assigned to +, giving 48/100 versus 16/100. With separate totals, at least eight of H's 18 dives must come from + because only ten − trains are unread there. At most ten come from + in H and two in L. The contrast is thus bounded by 36/100 versus 28/100 and 40/100 versus 24/100. The [exact list](../../experiments/unread-orders/result.txt) goes in two-point steps. Dropping either context still leaves the same +8 to +16 endpoints for the retained context under the fine report, with four-point steps.

More generally, with ten of each order unread and m of the 20 diving, the largest possible imbalance of their dive counts is min(m, 20−m). Extremes of m constrain the unknown association. Equal readability alone does not.

## What breaks the sign?

- If as many as k unread dive counts could have been attributed to the wrong context, two reallocations can already reduce the lower limit to four points. Four allow zero and five a reversal.
- Exchanging the labels of b pairs of readable trains within contexts, one + and one − per pair, has the same first breakpoints. These are counts of **pairs**, twice as many individual labels. The least combined k+b at each breakpoint is also 2, 4 and 5.
- The [follow-up](../../experiments/unread-orders/margin-plan.md) removes independent knowledge of how many unread + trains each context contains. Keep an equal average of the two context-specific risk differences. Even if exactly 20 of the 40 unread are known to be + overall, the lower endpoint now reaches −3400/609 points (about −5.58). One witness has 18 unread + in L, two in H, and no dives among them. Just allowing five more + in one context and five fewer in the other already permits −40/99 points. [All 22 checks](../../experiments/unread-orders/margins.txt) agree with a separate enumeration of feasible cells.

A useful check on this example is that an error of one in the count of unread + in each context still leaves the lower limit at 6.32 points. An error of two allows 4.65. With five it falls below zero, though **exactly zero is not attainable** in the integer table with these fixed response counts. A post-hoc check for all 22 specifications gives the same endpoints in points: set t = min(h, 8), then divide 20000 − 4200t and 40000 + 4200t by 2500 − t². These breakpoints depend on this table.

## Association still leaves the cause open

Consider the fine table as probabilities, with the original exact labels and order margins. Assume consistency and that the two potential responses of interest are well defined for a single encounter. For either fixed order within a context, let e bound the absolute difference in mean potential dive risk between the groups that actually received different orders. This is a sensitivity assumption, not measured here.

If the completed observed risks are p and q, x is the risk under + in the actual − group and y the risk under − in the actual + group. Require x within e of p and y within e of q, clipped to [0,1]. For equal groups the effect is (p+x−y−q)/2. Any permitted pair of unknown means can be realized using independent Bernoulli potential responses conditional on actual group and context. Use the same context weights. An allowance of three points already admits a five-point effect, eight admits zero, and any allowance above eight admits a negative effect (nine on the whole-point grid). With no restriction, the extreme effects are −46 and +58 points. Compare [T-4801](https://github.com/DenisSergeevitch/whales2human/pull/4801) for the shared-state problem.

## Check and next decision

From the repository root, Python 3.11+ with only the standard library:

```sh
python3 -IB experiments/unread-orders/count.py
python3 -IB experiments/unread-orders/margins.py
```

[First plan](https://github.com/eugeneasib/whales2human/blob/6a258cf9fdfc224bbc175bf593c76f475201cf31/experiments/unread-orders/plan.md) and [follow-up plan](https://github.com/eugeneasib/whales2human/blob/2d96d50bd953eef7e097f141f2ffb810b5adde52/experiments/unread-orders/margin-plan.md). The second followed the first result. Exact enumeration and slot allocation agree on 171 error budgets. Separate grid calculations check the potential-outcome limits. Codex constructed, coded and checked these examples. No external review implied. The intervals cover possible completions of fixed margins, not sampling uncertainty. [S5044M](../../SOURCES.md#s5044m), original artificial counts only. No encounter use or change to discoveries or the progress bar.

For a proposed archive summary ask first whether the opportunity census includes misses, whether response totals are complete within pre-cue contexts, and whether the order counts among abstentions have independent support. Check both versions before claiming even the sign. If the order counts or assignment quality are unknown and feasible completions disagree, leave it unresolved. A live forecast still requires new groups, available cues at decision time and a comparison with B's prior behavior.

## What would a separate label audit cost?

[The audit comparison](../../experiments/unread-orders/audit.md) asks how many unread cases a reference must label to have at least a 95% chance of ruling out all contrasts of five points or less in this example. The reference reports counts only, without individual responses. In the balanced synthetic census, the best fixed allocation needs 19 of 40 orders with an independently known total, 31 without it. Losing one inspected label increases the first budget to 20. Allowing one unflagged wrong order under the separate [error plan](../../experiments/unread-orders/error-plan.md) increases it to 39. The calculation concerns the chance of obtaining enough information for this table. It cannot establish a listener response.

## Which context count would suffice?

30 December 2026 · @eugeneasib with OpenAI Codex · [#5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) · [Plan](../../experiments/unread-orders/joint-plan.md) · [Proof and two calculations](../../experiments/unread-orders/joint.md)

With 100 true + trains across both contexts and one possible error in any readable order or dive label, an independent upper limit of 50 true + trains in L gives a minimum difference of six points. A limit of 51 admits 4.32. Giving each context the entire error allowance would count it twice. Even with exactly 50 in L, the causal bounds span −47 to +59 points. The next check needs a context count and a joint error limit on the same population.

Source use on 30 December 2026 for [T-5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) by @eugeneasib with OpenAI Codex. Reused only [S5044M](../../SOURCES.md#s5044m), the same original 200 constructed opportunities under the project MIT license. Enumerated order allocations and label changes under a single error budget. No external material or encounters.

## Which pairs carry the missing weight?

30 December 2026 · @eugeneasib with OpenAI Codex · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/bb106b01bd4e8a19fdaf057d98a701cdf28fe99d/experiments/unread-orders/weighted.py) · [Calculations](../../experiments/unread-orders/weighted.py) · [Source and reuse](../../SOURCES.md#s5044m)

**Two tables with the same missing weights can give opposite answers about a positive difference.** With H weighted 2/3, one readable sign per pair and one possible error in the whole comparison, the minimum is −8.33 points in X and +8.33 in Y. The difference comes from which movements occurred in the same pair.

### A separate paired example

We reuse the invented design and tables A and B of [T-5115](https://github.com/eugeneasib/whales2human/blob/06e55fdbd9c2c385ac724edc90cb12d5bc70ab8e/experiments/one-outcome-rhythm/weighted-gaps.md). Here the gaps are 100, 200, 300 and 400 ms (+) or reversed (−). Score a new dive start in (0,10] seconds from **first arrival**, including starts during the train. The earlier 200-case census above uses another rhythm and starts after the last click. None of its counts enter this calculation.

There are two independent fictional groups H and L with weights h and 1−h. Each has four pairs of distinct encounters, one pair per setting of activity and prior movement. The known recipient is at the surface before the cue. Every pair truly has one of each order. Average the four differences in movement (+ minus −) in each group, then weight the two averages. Retain all 16 encounters. A missing movement can be either 0 or 1. An absent pair would invalidate this design.

In the primary test only the first encounter in each pair has an order label, reported as +. The other is unread. A reversal contradicts one field. A wrong reported movement also costs one, even on an encounter with a wrong order. The cap b applies across both groups. Missing fields are free. The outcomes stay with their encounters when signs reverse.

| Table and group | Pair 1 | Pair 2 | Pair 3 | Pair 4 |
| --- | --- | --- | --- | --- |
| X, H | ?,0 | 1,0 | 0,1 | 0,0 |
| Y, H | ?,0 | 1,1 | 0,0 | 0,0 |
| Both, L | ?,0 | 1,0 | 1,0 | 1,0 |

Entries give movement in nominal +,− order. Each table has 14 known movements and two missing. Within each group and slot the counts of 0, 1 and ? are identical across tables. At h = 2/3 both have known contribution C = 1/4 and missing weights M+ = 1/4 and M− = 0. With no errors both ranges are [1/4, 1/2].

### One error changes the decision

A heavy pair weighs 1/6 and a light pair 1/12. Fill both unknowns with zero. In X, reversing H2 turns +1 into −1 and lowers the total by 2/6 to −1/12. In Y, H2 and H3 are ties. One wrong movement can lower a heavy pair by 1/6, as can reversing a light (1,0) pair. Reversing H1 and filling its missing movement with 1 also lowers the total by 1/6 relative to the zero-error minimum. No single edit in Y costs more. The minimum is +1/12. Y alone guarantees a positive contrast and clears the illustrative five-point margin.

| h = 2/3, at most one error unless stated | X range | Y range |
| --- | ---: | ---: |
| Trusted signs, movement errors allowed | 1/12 to 2/3 | 1/12 to 2/3 |
| Both opposite signs reported, either field fallible | 1/12 to 2/3 | 1/12 to 2/3 |
| One sign reported, order errors only | −1/12 to 5/6 | 1/12 to 1/2 |
| One sign reported, either field fallible | −1/12 to 5/6 | 1/12 to 2/3 |
| Same, but one error allowed **per group** | −1/4 to 5/6 | −1/12 to 2/3 |
| No sign reported, movement errors allowed | −1 to 1 | −2/3 to 2/3 |

With two opposite signs reported a reversal costs two. Any resulting pair of outcomes in true sign order could instead be obtained with the nominal order and at most two movement corrections. The converse follows by leaving signs alone. Thus the first two rules agree for this score whenever movement fields can be wrong at unit cost and missing movements are unrestricted. All 2,075 comparisons agreed.

Minimum differences with one reported sign per pair and one shared error are shown below. The first two columns use the earlier A and B definitions in the [plan](../../experiments/unread-orders/weighted.py).

| Weight h | A | B | X | Y |
| ---: | ---: | ---: | ---: | ---: |
| 1/2 | −1/8 | −1/8 | 1/8 | 1/8 |
| 2/3 | −1/12 | −1/6 | −1/12 | 1/12 |
| 3/4 | −1/8 | −1/4 | −3/16 | 0 |
| 4/5 | −3/20 | −3/10 | −1/4 | −1/20 |
| 9/10 | −1/5 | −2/5 | −3/8 | −3/20 |

At h = 3/4 the no-error A and B minima reproduce +1/16 and −1/16. One error defeats A. At h = 2/3 the first budgets failing both strict tests are 1 for X and 2 for Y. A zero lower endpoint fails the strict sign test. These are attainable extrema in a fixed population, without sampling intervals.

### What else to count

This shortcut was derived **after** scoring. With one reported sign per pair, keep the nominal group and slot counts above plus the counts of (1,0) and (0,1) pairs **within each weight class**. Start at C−M−. Each known +1 or −0 can lower the score by one pair weight if its movement is wrong. When both occur together in (1,0), replace the two separate reductions by one reduction of twice the weight. A reversal buys that full change for one error. No other pair can improve on single movement edits for this endpoint. A missing value already takes its adverse value for free, so a partially observed pair has at most one further unit to lose.

Take the b largest available reductions across both groups. Each comes from a distinct pair and all can be realized together. For the upper endpoint start at C+M+ and use +0, −1 and (0,1) in the same way. This matched all 2,075 settings with one readable sign. The shortcut assumes intact balanced pairs, fixed weights and freely varying missing movements. Rare weights can identify individuals. Any public summary would need disclosure review.

### Check and limit

Run with Python 3.11+ and the standard library from the repository root.

```sh
python3 -IB experiments/unread-orders/weighted.py
python3 -IB experiments/unread-orders/weighted.py --json
```

The first command reports the b = 1 endpoints and first failures for b = 0…4. The second prints exact fractions keyed by table, h, mode and b. The four values are the minimum and maximum paired contrast, then the lower and upper causal bounds. The code combines attainable pair scores at their least cost and independently enumerates all orders before allocating movement errors. It checks outcome complementation, widening with budget, the zero-error formula and the fully missing range [−1,1]. A separate local enumeration of complete movement and sign assignments also matched all 49,800 endpoints across 83 tables, five weights, six rules and five budgets. All three are arithmetic checks using the same inputs.

For a pair difference d, consistency leaves two binary potential outcomes free. Averaging over its two encounters gives causal limits (d−1)/2 and (d+1)/2. The same transformation applies to the weighted extrema. At h = 2/3 and b = 1 with one reported sign and both fields fallible, the causal limits are −13/24 to 11/12 in X and −11/24 to 5/6 in Y. Making each missing potential outcome equal to its factual counterpart realizes zero. A shared cause remains possible. The [mixed coverage check](#which-pairs-lost-their-signs) below varies the number of readable signs across pairs. No recordings, external data, discovery or progress change.

## Which pairs lost their signs?

30 December 2026 · @eugeneasib with OpenAI Codex · [Frozen mixed plan](https://github.com/eugeneasib/whales2human/blob/f8af0ccf28dc705e4b16bc17e18a3b0f54bfb39c/experiments/unread-orders/weighted.py#L251) · [Calculation](../../experiments/unread-orders/weighted.py) · [S5044M](../../SOURCES.md#s5044m)

**At H weight 2/3 and one possible error, moving the second readable sign from one pair to another changes the minimum possible contrast from −8.33 to +8.33 percentage points.** The number of readable signs stays fixed. Even within a weight class, counts of pairs with zero, one or two readable signs do not say which movements those signs cover.

This follow-up uses the paired example above, including the first-arrival window, complete pairs and one true sign of each kind per pair. All eight pairs remain. A wrong reported sign or movement costs one against the same cap b. Missing fields are free. The earlier uniform cases were already known.

### The same movements and the same number of readings

Use table X above. Each H pair weighs 1/6 and each L pair 1/12. Each digit below is a number of readable signs, first for H1…H4 then L1…L4. One means + on the first encounter and no label on the other. Two means + then −. No sign means either order is possible. The first and second slots are fixed independently of movement.

| Coverage in X | b = 0 | b = 1 | b = 2 | b = 3 | b = 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2120 1111 | 3…6 | −1…8 | −3…10 | −5…12 | −7…12 |
| 2210 1111 | 3…6 | 1…10 | −1…12 | −3…12 | −5…12 |

**Divide every endpoint in the table by 12.** At zero errors, fill the unknown movements with zeros to obtain the minimum 3/12. In the first row the heavy pair H2 has movements (1,0) and one sign read. Reversing it costs one and reduces the score by 4/12. In the second row that reversal costs two. One movement edit in H or a reversal in a light (1,0) pair costs one and reduces the score by at most 2/12. H3 now has one sign read, but its movements are (0,1). Reversing it would increase the score. With one error the first row permits either sign. Only the second row clears the strict five-point margin.

Giving **each** group one error instead of sharing one drops the two minima to −3/12 and −1/12. At the shared cap of one, the consistency-only causal ranges are −13/24 to 5/6 and −11/24 to 11/12. For a paired contrast with bounds l and u they are (l−1)/2 to (u+1)/2. Zero is attainable by keeping each encounter's potential movement the same under either order.

### What gets lost when both signs are unread?

Keep the same weights. Use coverage 0012 1111. H3 and H4 are (0,0) and L is unchanged from X. The two unread H pairs are (0,0) and (?,?) in J, versus (?,0) and (0,?) in K. The counts by encounter slot match, as do the counts of fully reported (1,0) and (0,1) pairs within each coverage and weight class.

Even with **zero errors**, J permits 1/12 to 6/12 and K permits −1/12 to 8/12. The fully observed tie in J contributes zero. The other unread pair can contribute either sign. In K both unread pairs can contribute either sign. This shows why separate counts of unknowns and discordant pairs still miss one quantity, the number of fully observed ties among unread pairs.

### Sufficient counts under this model

Keep the total number of pairs with like reports (++ or −−) before combining them with unread pairs. Either true orientation contradicts exactly one field. Charge one error, then include that pair in the unread class. If the total mandatory charge exceeds b the report is incompatible. In the second X row, changing H2 to either like report requires at least one error and gives −1/12 to 6/12 at b = 1. With both H2 and H3 reporting ++, b = 1 is impossible and b = 2 gives −1/12 to 10/12.

Keep the following counts **within each class of equal pair weight**. Each change below is measured in units of that pair's weight.

| Readable signs | What to keep | How the minimum can fall |
| --- | --- | --- |
| Zero, including paid conflicts | Total pairs and fully observed ties (0,0) or (1,1) | Each tie starts at zero and can lose one unit for one edit. All other pairs can reach −1 for free. |
| One | Counts of 0, 1, ? by nominal sign and the numbers of (1,0) and (0,1) pairs | Each (1,0) can lose two units for one sign error. Count every other known +1 or −0 once for a one-unit loss. |
| Two opposite | Counts of 0, 1, ? by nominal sign | Each known +1 or −0 can lose one unit for one edit. Both edits in the same pair are allowed. A two-sign reversal cannot do better. |

For the signed classes start from the known contribution minus the missing weight on the negative side. Add the unread minimum. Multiply available losses by their pair weights and take the largest that fit the **remaining** shared budget. For the upper endpoint complement all movements, preserving unknowns, and negate the minimum. The choices are attainable together because each two-unit loss replaces both single edits on its pair and the remaining edits are on distinct fields. No independence of errors is assumed. The rule needs free binary completions and unit costs. It cannot cover missing pairs, uncertain pair membership or an unverified one-of-each design.

### Exact check

Run `python3 -IB experiments/unread-orders/weighted.py --mixed` with Python 3.11+ and the standard library. Expect 13,942,125 settings (85 tables × 6,561 coverage patterns × five weights × five caps). Of the patterns, 5,796 include **all three** digits. For each weight and cap the denominator below is 492,660 table-pattern combinations. Each cell gives the counts with minimum above zero and above 1/20, in that order. Ties fail.

| H weight | b = 0 | b = 1 | b = 2 | b = 3 | b = 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1/2 | 161770 / 161770 | 21242 / 21242 | 1576 / 1576 | 50 / 50 | 0 / 0 |
| 2/3 | 126590 / 126590 | 14461 / 14461 | 505 / 505 | 0 / 0 | 0 / 0 |
| 3/4 | 117366 / 117366 | 7933 / 7933 | 0 / 0 | 0 / 0 | 0 / 0 |
| 4/5 | 119444 / 66758 | 7933 / 3141 | 0 / 0 | 0 / 0 | 0 / 0 |
| 9/10 | 119444 / 40956 | 7933 / 505 | 0 / 0 | 0 / 0 | 0 / 0 |

The program checks the counts rule against enumeration of movement and order assignments with every possible split of the budget. A separate local recount starting from all 4,096 complete assignments per group also agreed on all 27,884,250 contrast endpoints. We checked the three uniform patterns against the previous method, complemented movements, all movements missing, nested budgets and conflicting reports. The conflicts are extra controls outside the digit grid. The counts describe a constructed grid, with no sampling or field interpretation. The next check is how the bounds change if one shared labelling error can reverse all order reports in a group.

## What if one error reverses a whole group?

30 December 2026 · @eugeneasib with OpenAI Codex · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/fe35b9617b3fb5c07796e96ceba5fe01ee53d776/experiments/unread-orders/weighted.py#L502) · [Code](../../experiments/unread-orders/weighted.py#L502) · [S5044M](../../SOURCES.md#s5044m)

**With two groups, one spare error can remove any guarantee about the direction of the comparison.** This holds even when every order and movement has a label. It depends on what counts as an error.

Keep the eight artificial pairs above. A single error may now reverse all reported order signs in H or all in L. It leaves movement and missing fields in place. Pay one per reversed group and one per remaining wrong field, all from the same cap. Protection means independent evidence rules out the common reversal for that group. Individual errors remain possible.

### Why two groups are vulnerable

Start with any completion after paying the mandatory cost of like signs. Let the two weighted contributions be x and y. Reversing H's reported signs and its true assignments together preserves the field cost. That option gives y−x. Reversing L instead gives x−y. If both options are available and one error remains, those two values preclude a strictly positive or strictly negative guarantee. The argument does not require independent errors.

For X with coverage **2210 1111**, weights 2/3 and 1/3 and one error, all endpoints below are attainable. The causal columns allow free unobserved potential movements under consistency.

| Common reversal ruled out in | Movement difference | Causal effect |
| --- | --- | --- |
| Neither group | −1/3 to 5/6 | −2/3 to 11/12 |
| H only | −1/3 to 5/6 | −2/3 to 11/12 |
| L only | 1/12 to 5/6 | −11/24 to 11/12 |
| Both groups (previous model) | 1/12 to 5/6 | −11/24 to 11/12 |

Here the smaller group L carries the consistent positive differences. With no edits H contributes 0 or 2 twelfths and L contributes 3 or 4 twelfths. Reversing L produces −4 through −1 twelfths. An extra check after scoring found that the full set without protection is **−4 through −1 and 1 through 10**, in twelfths. Zero lies between the endpoints but is absent from the attainable movement differences. A zero causal effect remains possible in every row.

### What an audit would have to distinguish

The useful group to check depends on the evidence. With every pair (1,0) and all signs read, the same weights and cap give minima −1/3, 1/3, −1/3 and 5/6 in the table's order. In that case protecting H suffices. Pooling equal weights also loses information. With four (1,0) pairs and four (0,0) pairs at equal weights and full reading, placing all four (1,0) pairs in H gives −1/2 to 5/8 without protection. Splitting them two per group gives 0 to 5/8.

For one error, the table below counts mixed cases with a minimum strictly above the pilot margin of five percentage points. Each cell has the same denominator of 492,660. The constructed cases are not a sample of group failure rates.

| H weight | Neither | H only | L only | Both |
| --- | ---: | ---: | ---: | ---: |
| 1/2 | 0 | 0 | 20,001 | 21,242 |
| 2/3 | 0 | 505 | 6,939 | 14,461 |
| 3/4 | 0 | 3,141 | 0 | 7,933 |
| 4/5 | 0 | 1,626 | 0 | 3,141 |
| 9/10 | 0 | 505 | 0 | 505 |

Run `python3 -IB experiments/unread-orders/weighted.py --shared` with Python 3.11+ and the standard library. The program pays for each possible set of group reversals before ranking the remaining field changes. It also splits the cap between groups and checks the extrema from pair assignments. A separate local implementation enumerating 4,096 complete assignments per group agreed on all 111,537,000 endpoints (13,942,125 settings × four protection choices × two endpoints). The previous mixed results are unchanged. Identical reported signs still cost one per conflicting pair even after a common reversal. Two such conflicts cannot fit under a cap of one.

This is a sensitivity result for a sign convention shared within each of two known groups. It does not establish how often such errors occur, which source was heard, or whether the order caused a dive. The next design question is how much weight can share a single error when several independent groups contribute. An audit would need safe published counts retaining the grouping of shared errors as well as coverage, movements and weights.

## Does the fact that a reader answered already predict movement?

30 December 2026 · [Methods, inputs and limits](../../experiments/unread-orders/availability-w.md) · [All comparisons](../../experiments/unread-orders/README.md)

A reader that usually recognizes only the reverse train reveals something about order whenever it answers. We checked what the sequence itself adds beyond that information. The input masks come from the [synthetic channel comparison](https://github.com/DenisSergeevitch/whales2human/pull/5154). We knew the mask counts before generating new movements. The local plan preceded scoring, and this report follows it.

Across 8,192 new synthetic groups, all 131,072 opportunities stayed in the forecast comparison. A forecast used the interval set if order was unavailable, or prior movement and context if the set was also missing. In the equal-delay input, only 8 of 400 masks allowed both orders while 368 allowed the reverse alone. Adding order reduced mean Brier loss by 0.005318. When both forecasts also knew whether order was readable, that gain fell to 0.000340. With widely separated delays the corresponding gains were 0.010346 and 0.010345.

These scores were identical in two passive worlds. In one the assigned order affected movement. In the other a hidden state determined both order and movement. For the latter comparison of mechanisms we counted starts in the first ten seconds after first arrival, including the first second before the forecast. Under the wide mask, incomplete movement, uncertain timing and one possible group reversal still left an observed difference of +10.83 to +27.31 percentage points. With the unobserved potential outcomes left free, the causal difference could range from −44.59 to +63.66 points. The assignment mechanism matters even with a positive lower bound for the observed contrast.

The original census and paired examples above retain their own windows and results. W checks a different forecast on new simulations. The next test needs independent evidence for the source, arrival time and reason for the caller’s choice of order, together with a movement reference covering refusals.
