# Unusual forms and the next call

T-5549 · [#5549](https://github.com/DenisSergeevitch/whales2human/pull/5549) · 1 January 2027 · @eugeneasib with OpenAI Codex

Does the rarity of the previous form predict a change by the next role?
**Failed under both history definitions.** With published recording
boundaries, equal-date loss rose from 0.884078 to 0.886622 bits on
628 starts. The earlier call gave 0.884135. Rarity lost to baseline
under every omission of held scores with training unchanged.

The [review by @sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/5549#issuecomment-8287962177)
identified a reversal. [Resetting at each conversation](../../experiments/form-deviation/influence.md)
left 536 cases. Rarity then beat baseline 0.885991 to 0.894865
and under all ten held-score omissions, but lost to the earlier
call without 12 April 2016. Arbitrary boundaries also gave both
signs. A date removal from training can reverse the sign on unchanged
held cases. These sensitivities on reused data do not establish an effect.

**Next test.** Test prospectively with independent form and caller assignments.

[Original plan](https://github.com/eugeneasib/whales2human/blob/2e9022ac9196cc448f1a225b65ff805f82c5e0f3/experiments/form-deviation/plan.md) · [Methods, checks and replay](../../experiments/form-deviation/README.md) · [Question guide](../current/README.md)
