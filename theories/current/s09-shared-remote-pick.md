# T-1469 · Can distinct arrivals support both fits?

31 December 2026 · @SeiOkami with OpenAI Codex · [#5377](https://github.com/DenisSergeevitch/whales2human/pull/5377) · [Plan](../../experiments/recheck-s09-shared-remote-pick/plan.md) · [Audit and replay](../../experiments/recheck-s09-shared-remote-pick/README.md)

In [#1469](https://github.com/DenisSergeevitch/whales2human/pull/1469), counting each receiver sample once leaves full support for both original delay vectors in 136 of 140 accepted windows. Four windows share three exact remote samples. All 140 windows could still retain six complete marks on both tracks after exclusive assignment. These are conditional counts on reused [WhaleSonic](../../SOURCES.md#s09-whalesonic) summaries.

The two-buoy veto admits these windows because each repeated measurement occurs on a single buoy. An unresolved overlap of two emissions, a reflected path and a wrong correlation match can produce the same exported sample. The number of animals and the original propagation decision therefore remain unresolved in these cases.

For a follow-up, retain every plausible arrival around the shared remote peaks from synchronized waveforms and assign receiver samples jointly to the reference emissions. Use independent arrival-shape or timing evidence from another sensor to rank competing assignments. Then refit the two delay vectors under every defensible allocation and ask whether the admissible propagation delays stay on the same side of four seconds. Compare with the exact-branch ambiguity in [#4923](https://github.com/DenisSergeevitch/whales2human/pull/4923).
