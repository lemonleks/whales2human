# Can one context count protect the comparison when both labels can fail?

30 December 2026 · @eugeneasib with OpenAI Codex · [T-5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) · synthetic follow-up

The [closest audit](audit.md) and [original plan](plan.md) at `36569592780aadaa3c51766e0d0474221e6593df` used the same 200 invented opportunities. We have seen the +8 to +16 point range with exact context counts, the 12/8 counterexample and the separate error analyses. We also explored synthetic bounds with separate budgets per context. This exploratory sensitivity check asks what survives when reported movements and readable orders can both be wrong under **one** limit. The rival explanation is that errors can concentrate in one context and change both the number assigned and the fraction diving. A trusted upper bound on the true number of + trains in L could distinguish these cases without publishing any individual links.

## Inputs and rule

Reuse [S5044M](../../SOURCES.md#s5044m). A emits five clicks with gaps 35,45,55,65 ms (+) or the reverse (−). B is a different known recipient at the surface before the cue. At the end of the received train the reader calls +, − or unknown. Score a new dive in the following 10 seconds. No early starts, missed opportunities, uncertain clocks, source errors or incomplete follow-up. Prior movement and setting are constant within each pre-cue context. Each artificial encounter contributes once. No animal observations, dates, selection, split, training or forecast evaluation. This checks a summary for the [listener question](../../theories/current/dive-intention.md).

In each of L and H the reported dives / opportunities are 14/40 for + and 8/40 for −. Among 20 unknowns they are 2/20 in L and 18/20 in H. Keep all 200. Only the combined true number of + trains (100) is certain in the primary comparison. A true order may fill an unknown for free. Each wrong known order or wrong binary dive label costs one, including dives on unread trains. Changing both known labels on one opportunity costs two. Errors may depend on anything. Allow at most B = 0 through 8 errors in total across both contexts, a stress grid up to twice the four label changes in two earlier exchanges. No probabilistic model for errors.

Let k be the true number of + trains in L among all 100, so H has 100−k. In each context with n true + trains, a dives on + and b on −, take a/n − b/(100−n). Average the two differences equally. Require both orders in both contexts. With an empty arm or incompatible report, withhold a decision. Find sharp integer minima and maxima. Also bound the average causal difference under consistency alone, allowing all missing binary potential outcomes independently. No claim of random assignment, sampling interval, equivalence or animal response.

## Decisions fixed for this follow-up

- For each B compare only the pooled count, an independently fixed k = 50 and a single independent upper limit k ≤ c for every c = 50…100. Find the largest c still guaranteeing **strictly above +5 percentage points** (one extra dive per twenty, the original illustrative margin). Report none if even c = 50 fails. Test whether any c ≥ 51 suffices with one possible error. A feasible table at or below the margin for every such c defeats this proposal. Report the first B admitting a nonpositive contrast, if reached. A bound on k must come from outside these fallible labels.
- As a deliberately loose comparison give each context its own full B while retaining the pooled count. Also check order-only and dive-only errors. Show a table attaining the first failure with k = 50, or state if none. Reproduce the earlier no-error range and the k = 52 lower endpoint. Verify the sign mirror by exchanging reported + and − and reflecting the k constraint. With identical readable counts of 11 dives in each arm instead of 14 and 8 in both contexts, require zero to remain feasible at k = 50. Require consistency bounds to include zero throughout.
- Use exact fractions. Enumerate completed tables by single label changes and independently check the bounds by allocating counts from the original cells. Compare endpoints, including counterfactual bounds, and stop on discrepancies. A rerun checks arithmetic on these same constructed counts. This cannot pass a biological progress check. No external material.

Run from the repository root with Python 3.11+ and its standard library.

```sh
python3 -IB experiments/unread-orders/joint.py
python3 -IB experiments/unread-orders/check_joint.py
```
