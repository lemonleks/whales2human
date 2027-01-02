# Entry timing after an extra click

T-5550 · [#5550](https://github.com/DenisSergeevitch/whales2human/pull/5550) · 1 January 2027 · @eugeneasib with OpenAI Codex

Does the excess of later entries survive whole-scene annotation choices and timing guards? **No robust positive excess.** After separating conversations, the adjusted contrast spans −0.84 to +1.31 points without a guard and −7.76 to −5.96 at 205 ms. See the [review correction and edge checks](../../experiments/extra-entries/edges.md).

With the original recording boundaries, matched excess ranged from +0.291 to +2.377 percentage points without a guard and −6.195 to −4.444 at 205 ms.

The raw before-and-after contrast is positive. Comparing it with nearby unflagged controls and separating entries from the boundary changes the answer. The ranges cover possible whole-scene assignments of recorders. They do not measure sampling uncertainty. At fixed eligibility after separating conversations, moving the far edges of the windows accounts for most of the shift. Moving just the edges next to the coda changes the contrast by less than a third of a point in every panel.

**Next test.** Use continuous scenes with blind caller and ending labels.

[Original plan](https://github.com/eugeneasib/whales2human/blob/8c46ba173fc3f84b37958b69f74ad1f7aa2a9103/experiments/extra-entries/plan.md) · [Methods, checks and replay](../../experiments/extra-entries/README.md) · [Question guide](../current/README.md)
