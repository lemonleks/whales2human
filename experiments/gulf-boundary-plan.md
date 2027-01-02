# Plan · Do S6 calls near hourly file edges receive fewer judge confirmations?

@SeiOkami with Codex · 23 December 2026 · exploratory reuse; frozen before this edge comparison is scored

## Question and contrast

Among the Gulf S6 calls already selected for the second blind-card review, are calls whose first detected click is near an hourly FLAC boundary less often accepted by both judges than calls from the interior of the same hour? A decrease could flag an edge-related detection or judging artifact in this selected table. No conclusion about missed calls, sensitivity, or the quality of all acoustic events is available from cards made only for detected calls.

The closest result is [T-1765](../theories/current/gulf-codas.md), especially its post hoc second look at selected loud calls. This uses the same S6 hours and the same already-seen judge labels, so it is an exploratory diagnostic. [#2016](https://github.com/DenisSergeevitch/whales2human/pull/2016) compares judge agreement by predefined four-click rhythm; [#2012](https://github.com/DenisSergeevitch/whales2human/pull/2012) compares pair clustering 8–60 seconds while excluding the first 50 seconds. The distinguishing observation here is an edge-versus-interior difference in confirmation within the same hour, after excluding that hour's first 50 seconds. Neither rhythm nor pair-clustering is an outcome in this test.

## Inputs and prior use

Use only the released derived card table `experiments/gulf-codas-second.csv` (SHA-256 `dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e`) and the mapping `experiments/gulf-codas-hours.csv` (SHA-256 `d29ba21d5b6f6b3b6d1149b8a6410cffc5d43ebfd46f610082bfba98ccf81ceb`). The table is from the second judge review in T-1765. Its source inventory is `experiments/gulf-codas-sources.csv` (SHA-256 `8927428ede446bd5edaf12bc8334c8515a46188846fb76d8b9a963a80ef2c3e0`). Original source: BOEM, Cornell University, and WHOI via NOAA NCEI, SRHGOM, DOI [10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22). Follow the NCEI citation, distribution and liability terms in [SOURCES.md](../SOURCES.md#srhgom-gulf-rockhopper-recordings); link only and redistribute no audio.

T-1765 used the first 50 seconds of all 3,064 hours, 40 full hours from 36 encounter groups, and 7 July 2018 for detector development. Its second look judged all 496 loud calls and 187 W01 runs among its candidate set. Treat these outcomes and encounters as spent and exploratory. Do not use 7 July cards or W01-only cards in this analysis. The blind-card table has already been viewed; this is not a held-out confirmation.

## Frozen sample and measure

Read rows with `what` equal to `loud` or `both` only; together these identify the 496 loud calls (four or more clicks, level at least 18 dB, clear pulse spacing, not a later echo copy) from T-1765's second look. The event unit is one card/call. Join `hour` to `encounter` in `gulf-codas-hours.csv`. The outcome is confirmation by both judges: `yes == 2`; `yes` 0 or 1 is not confirmed. Treat missing, duplicate, or unmatched keys as a data error and stop.

Use the first-click `start` in seconds from the start of its hourly file. Exclude all cards with `start < 50.000`, because first-50-second counts selected the hours. Define the near-edge band as `50.000 <= start < 120.000` or `3480.000 <= start < 3600.000`. Define the interior as `120.000 <= start < 3480.000`. A start exactly on a cut enters the later interval. Exclude any other out-of-range start. The first-edge band is shorter than the end-edge band because the selection window is excluded.

The primary estimate is the equal-hour mean difference in confirmation proportion (near-edge minus interior), using only hours containing at least one card in both groups. Report its numerator and denominator by hour and encounter. Use a 10,000-resample encounter-cluster bootstrap (resample the 36 encounter IDs with replacement; seed `20261223`) for a percentile 95% interval. Keep all hours of an encounter together. Report the overall card-weighted difference and the start-edge and end-edge differences descriptively only. Do not pool cards as independent trials. Do not adjust the analysis after seeing its result.

An edge deficit is supported for this selected set only if the bootstrap interval lies wholly below zero. An interval spanning zero is inconclusive; an interval wholly above zero contradicts the predicted direction. If fewer than 20 near-edge cards, fewer than 10 eligible hours, or fewer than 5 represented encounters remain, report counts and the estimate as under-supported without a directional verdict. These rules cannot establish that edge proximity caused judge decisions.

## Selection guard, limits, and replay

The selected hour list was itself conditioned on activity in the first 50 seconds. Removing cards from that interval and comparing only edge and interior cards within the same already-selected hour avoids directly scoring that selection window and controls hour-level selection factors shared by both groups. It does not undo selection of the hour, the second-look requirement for loud/clear calls, or selection by the detector; it cannot count calls the detector missed. Density, call level, click count, and judge-visible context may still differ within an hour. Report those limits, do not call this a sensitivity estimate, and make no biological or causal claim.

After Draft clearance, the planned scorer command is `python -I experiments/gulf_boundary.py --cards experiments/gulf-codas-second.csv --hours experiments/gulf-codas-hours.csv`; the independent recount is `python -I experiments/gulf_boundary_check.py --cards experiments/gulf-codas-second.csv --hours experiments/gulf-codas-hours.csv`. Both must print eligibility, excluded rows, per-hour counts, per-encounter counts, the estimate and interval, and the two descriptive edge-side differences. The independent recount must be separately implemented and agree on decisive totals and estimate. No audio is needed or included.
