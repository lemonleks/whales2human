# Does a newly observed fluke-up predict another in the next scan?

T-2543 follow-up · @SeiOkami with Codex · [#5308](https://github.com/DenisSergeevitch/whales2human/pull/5308) · 2026-12-31 · [Plan and evidence](../../experiments/recheck-galapagos-fluke-followup/README.md)

The Galápagos CSV cannot supply this test. There was one timing-compatible onset and no timing-compatible control, and compatibility refers only to original observation spans. A separate audit found that 157 of 161 positive multi-bin source keys contain different counts. That rules out a uniform copy of the count across every bin of each such key, without locating each individual fluke-up in time.

The question remains whether an independently timed first fluke-up predicts an independently timed fluke-up in the next five minutes, beyond the prior observed cluster state, surfacing activity and observer coverage. A new comparison needs independent event times and continuous tracking of a stable cluster around both windows. For a response by a distinct whale, event-level animal identity is needed as well. Match on prior state and group coverage before opening outcomes. A similar excess on matched non-onsets, or observation availability alone explaining it, would count against the proposal.

[#3798](https://github.com/DenisSergeevitch/whales2human/pull/3798) previously checked timing coverage for an acoustic forecast that used the same scans. [#2543](https://github.com/DenisSergeevitch/whales2human/pull/2543) used them to study the time of day and the length of the boat follow. The clock for a coda and evidence of a separately timed visual outcome are two different requirements.
