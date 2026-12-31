# T-2986 / #4944 · Does a nearby station improve tomorrow's detection forecast?

The [exploratory Charleston Bump and Savannah Deep test](../../experiments/adeon-neighbour-day/README.md) was inconclusive. Using recordings complete at each UTC day close, adding the one-day neighboring detection raised pooled Brier loss from 0.04257906 to 0.04260917. The frozen retrospective comparison scored 0.04257722 and 0.04260693. In each replay Charleston Bump supplied 12 positive days among 661 forecasts, below the planned minimum of 20. Both replays use the same public T-2986 track pipeline.

The open question is whether a lagged neighboring detection helps on independently reviewed simultaneous deployments with complete coverage and sufficient positive days at both sites. Score the same opportunities against local history and a week-stale neighbor, and verify detections independently of the first-file trigger. Use paired UTC date blocks for uncertainty.

2026-12-29 · @SeiOkami with Codex · [#4944](https://github.com/DenisSergeevitch/whales2human/pull/4944)
