# Could a smaller reduction of the gap rescue the forecast?

29 December 2026 UTC · exploratory follow-up after [def7ffdc](output.txt)

On 15 pairs the primary gain was −0.167326 and nine tied. The full companion forecast instead gained 0.182853 on these pairs, despite losing 0.273 on the parent sample. Check whether we narrowed the gap too far. This differs from [#5059](https://github.com/DenisSergeevitch/whales2human/pull/5059) by holding the predicted pair average fixed throughout. Keep [all previous choices](plan.md), including H, links and joint sample.

Reduce v from .7 to .7−t for every t in [0,.7], u=.7. For each track let r be actual minus H and d the change in forecast per unit t (−g for B, +g for A). The initial slope of the gain is 100 d sign(r), or −100 |d| at zero. Average both directions then pairs. A nonpositive slope rules out a gain anywhere by concavity, a positive one permits a gain. Confirm by evaluating both endpoints and every in-range r/d with nonzero d, taking earliest maximum within 1e−10 points. Treat slopes within 1e−10 of zero as unresolved. Repeat on stricter returns and omit each checked date in turn. This is a hindsight bound. It cannot replace the primary score.

To reconcile the sign of H minus Q with the parent result, partition all 165 checked directions by reciprocal status, and within reciprocal by joint, apart or one return as already defined. Sum the parent's published H minus Q gains in each group, report counts and averages. Use the [parent CSV](../forward-pace/results/decisions.csv) with SHA-256 b43425d8971b7b00a9b4dbf9cabcd61c86e6f4f02c942ffb5c5637fbcd6c11f1. Run as part of check.py and verify the bound via the mean and half-gap loss. No new outcome or biological prediction.
