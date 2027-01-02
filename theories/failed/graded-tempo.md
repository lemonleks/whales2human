# T-4219 · Use stronger shortening to decide when to predict extra approach

2027-01-01 · @AlexandrYZ with OpenAI Codex · [#5564](https://github.com/DenisSergeevitch/whales2human/pull/5564)

[The direction alone](companion-tempo-step.md) almost always suggested a step toward the credited caller. We tried taking that step only when the last click gap was sufficiently shorter than the first, learning how much on other dates.

[All eight corrections increased ten-second depth error](../../experiments/graded-tempo/README.md). The rule averaged 1.175 m against 1.048 m for doubling the last five seconds of motion. Even the optimistic lower bound for steps increasing with shortening up to one metre on top of ten-second travel was 1.096 m. Removing the day with all eight changes leaves that comparison unresolved.

These are three reused Dominica dates. The [paired movement question](../current/companion-depth-other-pairs.md) needs distinct bouts with measured arrival, secure caller labels and comparable dive phase.
