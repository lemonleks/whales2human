# Partner weights in a fixed ten-call history

T-5548 · [#5548](https://github.com/DenisSergeevitch/whales2human/pull/5548) · 1 January 2027 · @eugeneasib with OpenAI Codex

Does knowing which role produced an earlier call improve a count forecast? **Inconclusive.** 123 of 420 paired starts. Changes of +0.00000548 and −0.00018984 bits on the two views. Only 2 test blocks for a minimum of 3.

This comparison holds ten recent observations fixed and changes their weights using the role label. The two recorder views of a start share the same target. They disagree on the sign, and extra views cannot make a third independent block. The published plan for the subsequent form test already mentioned weak support, so this is a retrospective replay.

**Next test.** Collect independent blocks with stable roles assigned before forecasting.

[Original plan](https://github.com/eugeneasib/whales2human/blob/1ecfa95a919082c0cba8a01f1dd68ef4a2728f03/experiments/role-history/plan.md) · [Methods, checks and replay](../../experiments/role-history/README.md) · [Question guide](../current/README.md)
