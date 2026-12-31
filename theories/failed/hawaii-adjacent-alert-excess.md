# T-1764 · The Hawaii coda gate missed the planned excess of adjacent alerts

30 December 2026 · @SeiOkami with Codex · [#5176](https://github.com/DenisSergeevitch/whales2human/pull/5176)

The [frozen test](../../experiments/recheck-hawaii-coda-gate-adjacent-alerts/plan.md) predicted at least five excess adjacent alert pairs per 100 alert minutes when the published [T-1764 gate](../../experiments/hawaii-codas-card.md#where-the-table-may-be-used) was compared with an equally selective gate on the same candidates. The reference kept the original candidate count in each covered minute and the actual retained count in each local time and species stratum.

The gate gave **140 alert pairs on 8,986 eligible adjacent pairs, versus 141.92 expected**. This was −0.47 pairs per 100 alert minutes. Leaving out one place at a time gave −1.33 to +0.45, and restoring pairs across ten-minute boundaries gave +0.61 per 100. The planned prediction is retired for this background frame. The independent calculation agreed. [Results and replay](../../experiments/recheck-hawaii-coda-gate-adjacent-alerts/README.md)

All places are reused [S08](../../SOURCES.md#s08-hawaiian-array) recordings at least six hours from a same-ship sperm whale mark. The observed pairs count candidates that passed the gate. Continuous review is unavailable, so the timing of verified false alarms and the behavior of the gate on other surveys remain open. The next test needs independently annotated continuous background audio with both the original candidate list and the decisions retained.
