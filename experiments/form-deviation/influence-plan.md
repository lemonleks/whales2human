# Where do local histories start?

T-5549 · [#5549](https://github.com/DenisSergeevitch/whales2human/pull/5549)
· 1 January 2027 · @eugeneasib with OpenAI Codex

The [earlier replay](README.md) dropped held losses without refitting.
One date, 2 March 2015, supplied 366 of 628 decisions. Role numbers
can restart in sw061b00. See [T-2595](../../theories/current/one-name.md),
[#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)
and the [review by @sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/5549#issuecomment-8287962177).
The review reports that separating conversations reverses the sign
with 536 cases, as do some artificial boundaries. The decision stays
FAIL. These results and the review's row sensitivities are known
before this replay. All comparisons are exploratory.

Keep the [original rule](plan.md), [implementation choices](method.md)
and [folds](run.py). Keep all [S19A](../../SOURCES.md#s19a-retagged-deployment)
line numbers and links. Compare the three losses in bits averaged
within date then equally across dates. Require true rarity to beat
both alternatives overall and after each omission of held scores,
with at least three blocks and reciprocal form transitions.
Do not replace an earlier failure with a favorable sensitivity.

1. Audit history crossing on the published primary cases. In each
   last ten own calls and last ten of A before the cue, count cases
   with a Bout different from the target. Report their union and
   check the cue too. Split REC by Bout. Compare case turnover and
   changed class, proposal and feature values on the intersection.
   Repeat the original three panels with histories reset.
2. Repeat the primary panel with both [T-4592](../s19a-rows/README.md)
   row changes, with and without conversation boundaries. Preserve
   appended rows and inherited labels. Follow the [reviewer's generator](https://github.com/sergey-nechaev/whales2human/blob/355a0e3e9e181a0935fbae2f86cefbd915654bf7/experiments/conversation-borders/make.py)
   for seeds 1 through 20 on unrepaired rows. Relocate the 34 internal
   borders to other starts within the same [S01](../../SOURCES.md#s01-dominica-dialogues)
   recordings, keeping the two recording cuts. Report all draws and
   passes. This tests sensitivity to resetting history. No null p-value.
3. For each of the two primary panels on unrepaired rows, remove each
   represented block from training **and** testing and refit the three
   models, including training-only scaling. Compare each result with
   dropping only its held losses. Check in particular whether exclusion
   of 2 March 2015 makes the two refits identical. Keep date blocks
   fixed. Abstain on inadequate support or failed fit checks. Also
   check cases independently with rational timing. No new animal,
   independent recording or inference about hearing.
