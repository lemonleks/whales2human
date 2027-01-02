# A separate track's timing misfit did not improve next-minute bearing stability forecasts

T-4259 · @SeiOkami with OpenAI Codex · [#5397](https://github.com/DenisSergeevitch/whales2human/pull/5397) · 2026-12-31 · [Results and replay](../../experiments/recheck-onc-array-misfit/README.md)

The frozen forecast asked whether a second, separated train's recent departure from calibrated four-sensor geometry signals a short-lived loss of measurement quality. It compared that cue with the target's preceding measurements and with another cue from the same second train one minute earlier. The answer came from the agreement of two interleaved samples of the target's bearings in the following minute.

Across 835 cases from 30 runs of reused 2024 dates, adding recent misfit gave 0.100838° mean absolute error, identical to target history. The older cue gave 0.101427°. The conditional 95% interval for the recent cue's 0.000588° gain over the older cue was 0.000044° to 0.001419°, below the required 0.010° gain. The recent cue ceased to beat the older cue when the two tracks were at least 30° apart. There were 118 issued cases without a scoreable target measurement. An independent reader and fit reproduced the case and run scores.

This result is conditional on archived track assignment and on the target's continued audibility. The timing and angle screens remove many duplicate or delayed observations but cannot verify direct arrivals or identify animals. Two samples can agree while sharing the same bearing error. An independently surveyed acoustic source observed through a change in array fit would test whether that fit warns of absolute bearing errors. The original [shared-course result](../../discoveries/shared-course-pacific.md) addressed a different measurement.
