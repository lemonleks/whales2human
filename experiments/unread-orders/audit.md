# What does one wrong label cost?

29 December 2026 · @eugeneasib with OpenAI Codex · [T-5044](../../theories/current/unread-orders.md) · [Fixed audit plan](audit-plan.md) · [Wrong label plan](error-plan.md)

**For this constructed census, concentrating an independent review on one context can cut the workload from 37 labels to 19. One possible unflagged error pushes the optimum back up to 39.** The apparent saving needs a trusted pooled total and a reference that is correct when it returns an order. These are counts out of forty unread trains. They are not sample size advice for a recording study.

The setting is [the same](plan.md). The response is a new dive by B within ten seconds of the end of A's five clicks. Before the calls we have two equally weighted contexts L and H. In each, 14 of 40 readable + trains and 8 of 40 readable − trains precede a dive. Among twenty unread trains, two precede a dive in L and eighteen in H. We want to know whether the full contrast (risk after + minus risk after −, averaged across contexts) must exceed five percentage points. A hidden difference of five points in the [specified sensitivity model](../../theories/current/unread-orders.md#association-still-leaves-the-cause-open) would then still leave a positive effect. The reference does not measure or justify that assumption.

## The reference sees no movement labels

Choose the number to review in each context before drawing. Sample unread trains uniformly without replacement, separately by context. Suppose the reference can identify their orders. For each context return only the number reviewed and how many were +. Do not join the orders to the individual dives.

If a of k reviewed orders are +, the total p among that context's unread trains can be anything from a to a+20−k. For m unread dives the smallest possible number of + dives is max(0,p+m−20). More + dives only increase the contrast. Compute the worst contrast for every feasible pair of order totals as in [the earlier calculation](margin-plan.md). Withhold if the report is inconsistent or even one completion gives five points or less.

For the design calculation, each context really contains ten unread + and ten unread − unless stated otherwise. The analyst deciding whether to certify is never told that split. The probability below is over which trains the audit happens to sample. **95% is the chance of obtaining enough information under a specified census**, not confidence in an animal effect. A complete audit can still legitimately withhold the conclusion for a different census.

## Fixed budgets

The table gives the smallest number of reviews for at least 95% chance of certification. Balanced allocates within one label of equality. L first and H first exhaust one context before starting the other. The last column gives the best probability with one fewer review and at the first successful budget.

| Information and error model | Best | Balanced | L first | H first | Best chance before → at |
| --- | ---: | ---: | ---: | ---: | ---: |
| Trusted total of 20 unread + | 19 | 37 | 19 | 19 | 76.32% → 100% |
| No pooled total | 31 | 37 | 38 | 31 | 91.06% → 96.51% |
| Trusted total, worst of 9/11, 10/10 and 11/9 | 20 | 39 | 20 | 20 | 55% → 100% |
| Trusted total, any one returned label erased | 20 | 38 | 20 | 20 | 50% → 100% |
| Trusted total, up to one silent error | 39 | 39 | 39 | 39 | 76.32% → 100% |
| No total, up to one silent error | 39 | 39 | 40 | 39 | 76.32% → 100% |

With a trusted total the only bad splits have **at least 12 unread + in L**. Ruling them out requires seeing at least nine − in L or nine + in H, provided the report is consistent. With ten of each order, inspecting nineteen in one context guarantees this. Inspecting eighteen leaves two unknown. Failure means both missing labels have the needed sign, with probability 45/190. Splitting 36 evenly makes failure (45/190)², still above 5%. Thus the planned saving of four or more is met, with a saving of eighteen. A fixed audit of nineteen also avoids relying on a succession of favorable draws.

Without the trusted total the two sides no longer determine each other. The winning allocation is eleven in L and all twenty in H. Swapping the two counts loses the guarantee. The asymmetry comes from the actual response margins, so this is not a general rule to prioritize high-response contexts.

## A wrong answer differs from an erasure

After seeing the fixed audit results, we [specified](error-plan.md) a separate test. One inspected order may be reported with the wrong sign anywhere, with no error flag. The decision must allow every feasible true report within one change of the returned counts. For each actual draw, we require success for every allowed report, including an honest one. A true report and a bad one can produce the same message if their two counts differ by at most two single-label changes. Equivalently, test whether the minimum sum of absolute count differences from any bad report exceeds two. This includes errors selected adversarially after inspection. It is not a measured error rate.

For example, consider the bad split 12/8. Inspection of nineteen in L can return eleven +. If one is called −, the reported ten + suggest at most eleven in L. Ignoring the possible error would certify despite a completion with a contrast of just 29/624 (4.6474 percentage points). The robust rule withholds. With a trusted total, either 19/20 or 20/19 inspections succeeds for the balanced design truth. Without the total only 19/20 reaches the 95% goal at 39.

A compact cross-check for the balanced design truth uses i observed − in L and j observed + in H. With the total known, distance to the nearest bad report is max(0,i−8)+max(0,j−8). A bad split can have at most eight of each needed sign, and the 12/8 split realizes that bound. Since i and j cannot exceed ten, exceeding distance two needs at least nine of each and all ten of one. Without the total the additional bad split 10/7 forces all ten in H. Enumerating all remaining bad splits confirms nine in L and ten in H suffice.

## Check the calculation

Run with Python 3.11+ from the repository root:

```sh
python3 -IB experiments/unread-orders/audit.py
python3 -IB experiments/unread-orders/error.py
```

[Audit code](audit.py) · [All winning allocations](audit.txt) · [Silent error code](error.py) · [Counts and counterexamples](error.txt). All six scenarios cover 441 fixed allocations each. Codex checked subset weights by adding one slot at a time and verified the bad tables by allocating orders separately among divers and nondivers. A separate sequential-draw calculation reproduced all 1,764 allocation probabilities for the first four scenarios. For the last two we checked reversible one-label changes against distance to the nearest bad count rectangle.

All examples are synthetic [S5044M](../../SOURCES.md#s5044m). The exercise presumes complete response counts, no incorrect readable labels, independent context assignment before the cue and no selection by the reference after sampling. A separate unreturned label is allowed only in the erasure test. A reference working from the same weak waveform could systematically fail exactly where it is needed. Before proposing this audit for recordings, establish an independent reference, its coverage of abstentions and the reliability of the pooled count. Without those checks, leave the question open.
