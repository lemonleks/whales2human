# Which extra count is enough when order and movement labels can both fail?

30 December 2026 · @eugeneasib with OpenAI Codex · [T-5044](../../theories/current/unread-orders.md) · [Plan before this calculation](https://github.com/eugeneasib/whales2human/blob/ae2d198b2c7297b2fd440722e735ec3f709480fa/experiments/unread-orders/joint-plan.md)

**One possible label error changes which count a reviewer needs.** In this invented census, knowing that at most 50 of the 100 trains in context L have order + guarantees a difference of at least six percentage points. Allowing 51 drops the guarantee to 4.32 points. This defeats the proposed five-point guarantee with any upper limit of 51 or more. Knowing only the pooled count leaves even the sign unresolved.

## What was counted

Reuse the [same artificial margins](plan.md) from [S5044M](../../SOURCES.md#s5044m). The five clicks from A have gaps of 35, 45, 55 and 65 ms (+) or the reverse (−). At the last received click a reader labels the order or abstains. The outcome is a new dive by B within the **next** ten seconds. B is a different known recipient at the surface before the cue. There are no early starts, missed trains, missing follow-up, timing errors or attribution errors in this example. There is no test here of a response during the train.

| Pre-cue context | Dives / read as + | Dives / read as − | Dives / unread |
| --- | ---: | ---: | ---: |
| L | 14/40 | 8/40 | 2/20 |
| H | 14/40 | 8/40 | 18/20 |

All 200 encounters count once. Hold prior movement and setting fixed within context. Assume an independent count of 100 true + trains across both contexts. Let k be their number in L, so H has 100−k. The old [inspection calculation](audit.md) concerned wrong labels from a separate reference. Here a wrong readable order or a wrong dive label anywhere costs one against the **same** total B. Two wrong fields cost two. Fill any unread order freely. The reference supplying a bound on k must itself be reliable.

## Where the decision changes

Each entry is the smallest possible difference in dive rates after + versus −, in percentage points, weighting L and H equally. The pilot decision requires **strictly above +5**. Each column keeps the pooled count. An upper limit concerns all trains in L, including unread ones.

| B | Pooled only | k ≤ 52 | k ≤ 51 | k ≤ 50 | k = 50 | k = 50, B allowed twice |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | −5.58 | 4.65 | 6.32 | 8 | 8 | 8 |
| 1 | −6.77 | 2.64 | 4.32 | 6 | 6 | 4 |
| 2 | −7.96 | 0.64 | 2.32 | 4 | 4 | 0 |
| 4 | −10.34 | −3.37 | −1.68 | 0 | 0 | −8 |

With zero errors the largest sufficient upper limit in 50…100 is 51. With one it is 50. With two or more, every limit in this family fails. The last column gives each context its own full B. It spends up to twice the budget and can change the decision. With k = 50 the first nonpositive minimum occurs at B = 4 for order errors or both types together, at 8 for dive errors alone and at 2 under the doubled allowance. With just the pooled count it occurs at zero in every case.

At B = 0 the pooled range is −5.58 to +30.21 points, reproducing the last row of the [pooled order sensitivity](margins.txt). The earlier −8 to +32 range pooled **dives** instead and kept exact order counts in each context. At k = 50 the original +8 to +16 returns. With B = 1, k ≤ 50 gives +6 to +31.40, whereas k = 50 gives +6 to +18. An upper limit can protect the lower endpoint without determining the upper one. With k ≤ 51 and only one dive error the minimum is 5.30 points. One order error breaks it.

## Counterexamples and a direct bound

For B = 1 and k = 51, give + eleven unread stays in L. In H correct one reported − stay to + and give + six unread dives and two unread stays. The resulting rates are 14/51 versus 10/49 in L and 20/49 versus 20/51 in H. The average difference is 36/833, or 4.322 points. This same completion works under every looser upper limit.

For k = 50 give + ten unread stays in L. In H correct two reported − stays to + and give + six unread dives and two unread stays. The rates are 14/50 versus 10/50 and 20/50 versus 20/50. Two errors admit four points. Four corrected − stays in H with four unread dives and two unread stays on + give zero.

Here is a separate check derived after scoring. Write x and y for the costs in L and H. In L there are at least 14−x true + dives and at most 10+x true − dives. In H there are at least 32−y true − stays and at most 28+y true + stays. Subtract the rates using x+y ≤ B. The mean difference is at least

```text
((46 − k − B) / k + (62 − k − B) / (100 − k)) / 2.
```

This decreases with k throughout the grid. At k = 50 it gives 0.08 − 0.02 B. For B from 0 to 8, change B reported + dives in L to −, give + exactly 10+B unread stays there, and give + eight unread dives and two unread stays in H. This attains the bound. The same lower endpoint therefore holds under k ≤ 50. At k = 51 and B = 1 the first example above attains the formula.

## What the bounds mean

For n true + trains, a dives on + and b on −, the within-context difference is a/n − b/(100−n). Under consistency alone the causal difference can range from (a−b−n)/100 to that value plus one. Set every unobserved potential outcome to its adverse or favorable value to reach each end. Optimize these endpoints separately across feasible tables. Even at k = 50 and B = 1 this gives **−47 to +59 points**. With the pooled count alone and B = 1 it gives −54.5 to +66.5. Zero is always possible by making both potential outcomes equal to the observed one for each encounter. Shared causes remain possible as in [T-4801](https://github.com/DenisSergeevitch/whales2human/pull/4801).

These are attainable extremes in a finite constructed census. Some values between them can be unattainable because the counts are integers. There is no sampling model, validation of a real error budget, test of a forecast, biological replication or claim of no response.

## Reproduce the check

[Enumeration](joint.py) starts at every free completion and moves one count along one binary coordinate per step. Every real correction has such a path. Conversely, follow a count through its steps and cancel reversals. An unread order can take its final sign for free. Thus every reached table is feasible within its path cost. For each k, try every split of the budget before combining the two contexts.

[Independent allocation](check_joint.py) chooses how many orders in each original cell are wrong, splits unread dives and stays separately, then spends remaining dive errors first where the denominator is smaller. Each such edit moves the consistency endpoint by the same amount. Both methods check sign reversal, the earlier 29/624 minimum at k = 52 with no errors and a zero contrast when each readable arm has 11 dives and each gets half the unread dives and stays.

From the repository root with Python 3.11+ and the standard library, run the two commands in the [plan](joint-plan.md). For an exact comparison on a Unix shell run

```sh
python3 -IB experiments/unread-orders/joint.py --json > first.json
python3 -IB experiments/unread-orders/check_joint.py --json > second.json
cmp first.json second.json
```

Expect no differences. Both programs return the same 7,488 rational endpoints across four error rules, nine budgets, 51 upper limits and one exact count, with four endpoints per setting. Each row gives the 51 limits in increasing order then k = 50. Each entry gives the minimum and maximum rate difference followed by the two causal bounds, all in units of probability. Codex implemented and compared both calculations on Python 3.12.7. This checks arithmetic on the same tables. No thresholds changed.

The next useful evidence is an independent, published aggregate bound on the number of + trains within a pre-cue context, with the pooled count, complete opportunity coverage and a joint limit on wrong orders and movements for that same population. Counts of correct labels among readable trains alone cannot provide it.
