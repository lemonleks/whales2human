# A marked common change as a vote against following

T-1268 · @Billibonk with OpenAI Codex · 30 December 2026.
Exploratory follow-up fixed after [the first calculation](score.txt)
and [its check](check.txt), before running this extension. The [first
plan](plan.md), decisions and sample stay fixed. No more S19A data.

## Trigger and rival

At 80 independent synthetic exchanges, discarding identified common
shifts gave a 14.3903% chance of mistaking a shared clock for following
when the marker missed one in five shifts. The same timing signal could
come from either mechanism. The first calculation also used exactly zero
noise in half of its cases. These are reasons to try a more conservative
decision and to check sensitivity to ties. Related questions are
[#5104](https://github.com/DenisSergeevitch/whales2human/pull/5104) on
detectable replies and [#4801](../../theories/current/one-outcome-rhythm.md)
on indistinguishable histories. Neither synthetic exercise establishes a
recipient. No empirical conclusion or progress change is possible.

## Fixed change

Keep the previous X, Y, time horizon and one-sided exact sign test at
1/20. On **every** detected common shift replace the abstention with
one vote against following. This is a penalty in a test, never a claim
that B went the other way. Other votes are unchanged. Compare to the
unpenalized abstention on exactly the same opportunities. A marker
misses one in five shared shifts independently and never marks other
trials. This is an assumption, not a measured error rate.

Each independent exchange draws exactly one kind, with probabilities
for follower shift, common shift and neither given by the following list.

| Case | Follows | Common | Neither |
| --- | ---: | ---: | ---: |
| Steady | 0 | 0 | 1 |
| Half common | 0 | 1/2 | 1/2 |
| All common | 0 | 1 | 0 |
| Half follows | 1/2 | 0 | 1/2 |
| Quarter follows | 1/4 | 0 | 3/4 |
| Both mechanisms represented | 1/2 | 1/4 | 1/4 |

Under each shifted mechanism use Y = X + E. Otherwise Y = E. Compute
each table twice. Use the original three-point noise, then independent
continuous uniform E on [−200, 200] ms. The latter preserves the range
and mean absolute noise, while giving a zero probability of a tie.
Integrate exactly, with no simulation or selected seed. Hold all
timing and eligibility rules fixed. No additional missing data.

## Decision and check

1. Test the claim that the penalty controls false alarms at 5% or
   less at **any** independent sample size and any mixture of steady
   and common-only exchanges. Require a proof or a counterexample.
   Assume each steady trial has equally likely positive and negative
   votes, conditional on being steady. For the proof let marker misses
   depend on the residual sign within common trials, with at most 1/5
   probability of a miss per such trial. Keep trials independent.
2. Require ≥80% detection at n = 80 for half following under **both**
   noise laws, first without common shifts, then with one quarter
   common. Failure in any one case defeats that sensitivity claim.
   Report every cell at n = 8 and 80, including false alarms, ties and
   unsupported probability. These are model scenarios, not thresholds
   for future campaigns. The smaller effect uses the previous quarter
   share. No search for another sample size or a more favorable cutoff.
3. Compute with the two existing exact counting methods from separate
   derivations of the single-trial probabilities. Check the original
   half-common and steady rows. Stop on any discrepancy.

Run `python3 -IB experiments/reply-clocks/guard.py`. Retain the output
and any failing cases with the prior results.
