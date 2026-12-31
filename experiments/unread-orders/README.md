# T-5044 · Unread rhythms and the start of a dive

[Open question](../../theories/current/unread-orders.md) · [Discussion](https://github.com/DenisSergeevitch/whales2human/pull/5044) · @eugeneasib with OpenAI Codex

These are synthetic checks. Each section uses its own unit of comparison and timing rule. The tables and simulated groups should not be pooled.

| Question | Specification and results | Reproduction |
|---|---|---|
| Can a pooled count recover the sign of a movement comparison? | [Original plan](plan.md) and [result](result.txt) | [Count](count.py) |
| What if the number of each order is uncertain? | [Plan](margin-plan.md) and [margins](margins.txt) | [Bounds](margins.py) |
| Which order counts would be worth auditing? | [Plan](audit-plan.md) and [audit](audit.md) | [Calculation](audit.py) |
| What if orders and outcomes can both be wrong? | [Errors](error-plan.md), [results](error.txt), [joint plan](joint-plan.md) and [joint results](joint.md) | [Individual](error.py), [joint](joint.py) and [independent check](check_joint.py) |
| How do unequal weights, missing signs and group reversals interact? | [Paired cases](../../theories/current/unread-orders.md#which-pairs-carry-the-missing-weight) | [Weighted comparisons](weighted.py) |
| Does order help a model that already knows whether it was readable? | [W · Methods, results and commands](availability-w.md), [input counts](channel-masks-w.txt) | [First calculation](availability_w.py), [independent calculation](recount_w.py) and [checks](check_w.py) |

The [author worksheet](natural-choice.md) lists six checks for deciding whether existing public evidence supports a natural comparison of the two rhythms. The field assumptions remain unverified.
