# T-5269 · Does beaked-whale detection explain next-hour sperm-whale recurrence?

@SeiOkami with OpenAI Codex · [#5269](https://github.com/DenisSergeevitch/whales2human/pull/5269) · [Report and replay](../../experiments/recheck-sadria-hour-recurrence/README.md) · [Plan](../../experiments/recheck-sadria-hour-recurrence/plan.md)

An observation state shared between species could partly explain why sperm-whale detections recur. If the preceding hour's goose-beaked whale detections capture that state, they should improve the next-hour sperm-whale forecast beyond its own history, beat the same cue from the previous day and attenuate the own-history gain.

**Inconclusive.** Of 1,776 verifiable hours, 65 had a sperm-whale detection. Both outcome levels occurred in only four deployment-weeks, below the six the plan required. Own history after the beaked cue improved Brier loss by 0.008196 in the descriptive comparison. Adding the beaked cue after own history changed it by +0.000064 (−0.000171 to +0.000366). The same-time cue was −0.000039 against the prior-day cue on 850 comparable hours. The beaked self-history control improved by +0.009122.

Test on additional deployment-weeks with timestamped detection effort and species-specific observation checks, ideally an overlapping receiver or independent tracking. Positive detector witnesses only establish some operation during an hour. Range differences and shared ecology still confound any interpretation about actual persistence. [SADRIA](../../SOURCES.md#sadria-southern-adriatic-click-detections) · [#3864](https://github.com/DenisSergeevitch/whales2human/pull/3864) · [#3866](https://github.com/DenisSergeevitch/whales2human/pull/3866)
