# T01 · Does the allocation of 40 pairs across ten dates matter?

28 December 2026 · @Billibonk with OpenAI Codex. Synthetic extension
planned after the [balanced grid](results.csv) and [sign example](sign-null.txt).
The closest result is [#14](../../theories/current/paired-descent.md).
It weights dates equally and found zero matched pairs. This exercise
uses invented dates D1 through D10. There are no shared recordings,
new field observations, reserved outcomes or claims about a recipient.
The [listener family guide](../../tools/listener-family.md) asks for
sensitivity to losing groups. [#937](https://github.com/DenisSergeevitch/whales2human/pull/937)
concerns observed departures. Our question concerns conditional recovery
once matches exist. Unequal chances of obtaining matches could change
the population represented by each day in a field study.

## Fixed design

Keep the [original definitions](plan.md) for a start by the putative
recipient within 30 seconds after the fifth arrival. Assume valid
fast and slower openings with timing, depth, posture, coverage and
matching already satisfied. For each pair independently generate two
independent binary starts. Slow risk is 0.1. Fast risk is 0.1, 0.2 or
0.3. Dates are independent. Compare the following allocations.

- Balanced D1 to D10 each supply four pairs. Reuse the published grid
  as a check on the new calculation.
- Sparse D1 to D5 each supply one pair. Dense D6 to D10 each supply
  seven. This extreme split keeps the total fixed with five dates per
  group and at least one pair on every day.
- Remove D10, a largest day, from each design. Within either design
  other choices among tied largest dates have the same distribution.
  The two reduced samples have different totals. Report them separately.

For date i with m_i pairs let g_i count fast starts minus slower starts.
Insufficient support means fewer than three dates, ten pairs or three
total starts. Otherwise require mean(g_i / m_i) at least 0.10 and every
g_i strictly positive for #14. For the existing synthetic comparator
keep support and mean gates, replace unanimity with the one-sided fair
sign tail at most 0.05, dropping ties only in that tail. Record pass,
insufficient and retire probabilities for each rule over all draws.
For the sign comparator only, also count the two directions of decision
disagreement if sum(g_i) / sum(m_i) replaces the mean. This diagnostic
weights each pair equally. It answers a different sampling question.

## Decision and checks

Primary comparison at 0.2 versus 0.1 on ten dates. Predict a lower
#14 pass rate under unequal allocation. Withdraw that prediction on
equality or reversal. Report sign-screen changes in both directions
without choosing a rule by performance. For a worked example fix one
fast-only start on each dense date with all other pairs tied at zero.
Report both means and decisions. No threshold adjustment.

Use integer mass propagation over independent daily differences with
start support counted separately. Independently enumerate unordered
daily differences within each block of identical dates, using binomial
fast and slow counts, multinomial multiplicities and a direct tally
of fair sign patterns. Verify insufficient support by counting fewer
than three starts in the two binomial totals. Require exact agreement
and reproduction of the rounded balanced grid or stop and investigate.
The probabilities condition on matched opportunities. They do not model
how field timing or movement selection supplies those opportunities.
