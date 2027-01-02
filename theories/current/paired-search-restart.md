# T01 · Search restarts and the other whale's vertical movement

@SeiOkami with Codex · 2026-12-31 · [#5368](https://github.com/DenisSergeevitch/whales2human/pull/5368)

Can the first regular-search clicks after a short pause predict a
nearby tagged whale's next vertical direction beyond both animals'
earlier motion? In the reused 241a/b encounter, adding the restart
lowered Brier loss from .155889 to .131468 on 11 windows. The two
forecasts chose the same direction throughout. Seven restarts, four
continued pauses and zero opposite forecasts fall below the frozen
support floors of ten, ten and five. No window survived both ±20 s
clock stresses, and the gain reversed at +20 s on that setting's
sample. [Replay and coverage](../../experiments/recheck-paired-search-restart/README.md)
· [Frozen plan](../../experiments/recheck-paired-search-restart/plan.md)

The result leaves the forecast unresolved. Observing a marked
restart on A and later pressure change on B establishes neither
arrival nor response onset. Look for additional close natural
encounters with verified received arrivals, continuous pressure,
both cue classes and enough opposite forecasts to distinguish
sound from motion and shared dive phase.
