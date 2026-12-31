# How many unread orders must an independent reference recover?

29 December 2026 · @eugeneasib with OpenAI Codex · [T-5044](https://github.com/DenisSergeevitch/whales2human/pull/5044) · [First plan](plan.md) · [Order margins](margin-plan.md) · [Listener question](../../theories/current/dive-intention.md)

**Already known.** We saw the [constructed counts](margins.txt) and tested order uncertainty and hidden differences together offline. An error of two in each stratum permits a minimum movement contrast of 4.6474 percentage points. A hidden difference of five points then admits zero effect. Those calculations are exploratory. This follow-up compares fixed-cost ways to gather counts. It shares the same artificial table, zero observations, with the original T-5044. The earlier sensitivity calculation does not give the probability that a particular audit will certify the margin. We have not scored these audits.

Keep the [original](plan.md) two independent sets of 100 opportunities, prior context and movement, known A and B, received five-click order assigned or refused at the last pulse, new dive in 10 s and complete coverage. In each context 40 readable + have 14 dives, 40 readable − have 8. Among 20 unread there are m=2 dives in L, 18 in H. No overlap, misread, uncertain source, prior response or missing outcome. This is retrospective verification, never a live predictor. No acoustic trace is requested.

## Rule before enumeration

Within each context a separate reference is given a simple random subset without replacement of its 20 unread cases. Draws are independent across contexts. Its readers see no movement labels. Release **only** the number inspected k and the count a called + for each context, never a link to the response. Suppose first all its labels are correct. Then p, the unknown number of unread + in that context, ranges from a to a+20−k. Intersect both sets with the constraints below. For each p let the number x of unread + dives run from max(0,p+m−20) to min(p,m). The context contribution is

    (14+x)/(40+p) − (8+m−x)/(60−p).

Average the two contributions equally. Certify the margin only if **every** feasible completion has contrast strictly above 0.05. An inconsistent report or a single counterexample with contrast ≤0.05 means withhold. This threshold also protects a positive average effect under the specific five-point hidden-difference assumption in [the study](../../theories/current/unread-orders.md), if that assumption is defensible. An audit never establishes that assumption.

## Primary comparison

For scoring the design only, the constructed truth is 10 unread + in each context. The decision maker is told the pooled unread + count of 20, never the split. Compare all fixed allocations (kL,kH), 0…20 each, by the **exact chance of certification** over the reference draw. Probability of each count is choose(p,a) choose(20−p,k−a) / choose(20,k). Multiply probabilities across contexts. For each total budget 0…40 keep the best chance and all maximizers. Compare to balanced (budgets differ by at most one, choose the better orientation if odd) and concentrated in L first (up to 20, then H). Include the reverse concentration. Report first budget attaining at least 95% for each rule. We predict an allocation can save at least four labels versus the balanced rule at 95%. A smaller saving fails. No tuning to an observed draw. These probabilities concern reference sampling alone. They do not measure error probabilities for whales.

## Limits and checks

Repeat under three individual changes. (i) Remove the known pooled count and keep the same truth. (ii) Retain the pooled count but require the best **worst** chance over true splits (9,11), (10,10) and (11,9), without revealing these restrictions to the decision maker. (iii) Under the primary truth and known total, permit one ambiguous inspected order anywhere, chosen adversarially after the draw. Remove one of the returned labels, decrementing k and a if positive, only k otherwise. Require certification for every possible removal and also the intact report. This is an erasure, not a secretly incorrect label. An empty draw has no removal.

Independently count subset weights by adding positive and negative slots one at a time. Compare direct completion with an independently computed set of bad count pairs and check each allocation, including zero and complete inspection. Verify no certification on any feasible completion with contrast ≤0.05. Stop on inconsistency. Report the first 95% budgets, adjacent probabilities, ties and any unattainable target. No animal effect, independent replication or discovery change. The next step is to check whether a reference can count orders on cases refused by the original reader.
