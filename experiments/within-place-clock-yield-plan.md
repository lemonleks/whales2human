# Plan: clock variation in far-Hawaii detector yield

**Question.** In the far-Hawaii negative sample, does the number of rows that pass the existing coda detector rule per one-minute file vary across UTC clock periods after accounting for place, date, and whether NOAA listed another species in that minute? This is about the detector's yield only. It cannot show that an alarm is a coda, noise, or a call from any species.

**Closest work and distinction.** The Hawaii false-alarm study (#1539; correction and reuse in #1764) established that the rule has many alarms in minutes at least six hours from sperm-whale detections; the 80 judged rows and the all-minute table are the same previously examined HICEAS 2017 sample. Current-run slot 51 considered a noise explanation and found no linked noise variable. This test instead asks whether alarm counts vary by recorded UTC clock after conditioning on the available place, date, and NOAA other-species-overlap indicator. A clock association would be a detector-yield pattern, not evidence for noise or species identity.

## Data and groups

Use only the committed derived file `experiments/hawaii-codas-false-alarms-minutes.csv`, one minute/file per row, from NOAA/PIFSC HICEAS 2017 towed-array material (S08). The file is reused and all results will be labelled exploratory; its minutes are not new or independent encounters. Its SHA-256 at plan freeze is `669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28`. The linked source path and detector rule are documented in `experiments/hawaii-codas-card.md` and `experiments/hawaii-codas-false-alarms-plan.md`; those plans and source history were read. Original archive terms and credits remain in `SOURCES.md` (S08); no original files or rows are added.

The unit is one sampled one-minute file. Retain its existing `place` group and `unit` date. The known extra sample around the 9 November 2017 01:55 UTC sighting is deliberately over-selected; exclude all rows with reconstructed time from 2017-11-09 00:55:00 through 02:55:00 UTC, inclusive. Do not infer independence from minutes or places.

## Frozen variables and comparison

Reconstruct UTC timestamp as midnight UTC on the first ten characters of `unit` plus `start` seconds, matching `hawaii_codas_false_alarms.py::moment`. Clock bins are four fixed six-hour periods: `[00:00,06:00)`, `[06:00,12:00)`, `[12:00,18:00)`, `[18:00,24:00)`. The reference bin is `[00:00,06:00)`. No local-time or solar-day interpretation is intended.

The response is integer `rule`, the number of detector rows in that minute that meet the already published rule (`likely >= 0.5` and no `endfire`). It is an alarm count, not a count of confirmed codas. The covariates are fixed effects for `place`, calendar date from `unit`, and a binary metadata flag: `other_species` empty = 0, non-empty = 1. The latter means only that NOAA listed one or more other species during the minute; it does not assign the alarm to them. Every row is treated as equal one-minute exposure because the derived file does not provide per-row recorded duration.

Fit a Poisson log-link model with `rule` as response and additive `place + date + other_species_flag + clock_bin` predictors. Compare it with the otherwise identical model omitting `clock_bin`. Use a cluster-robust Wald omnibus F test for the three clock coefficients, clustered by `place`, small-sample correction enabled, denominator degrees of freedom `G - 1` for `G` observed places, two-sided alpha 0.05. Report adjusted rate ratios and cluster-robust 95% intervals for each non-reference bin. Report counts and minutes by place, date, species-label flag, and clock bin; report malformed/missing rows and any rank or convergence failure. If the clock terms are not estimable or the model fails, call the test unresolved and do not change the model.

## Adverse reading and limits

No clock effect at `p >= 0.05` means this sample does not show an adjusted clock association; it is not evidence that yield is constant. `p < 0.05` supports only an association in this already used detector table. Place/date adjustment cannot remove unrecorded array wiring, ship operation, changing detectability, or serial clustering within a place. Place-clustered uncertainty may remain optimistic with few place groups. The table lacks a linked per-minute noise measurement and a verified alarm source; this study will make no species, noise, biological, or causal claim. Missing/blank species labels mean no listed overlap, not confirmed absence.

## Replay

After clearance, implement and verify the frozen calculation, then run from the repository root:

```sh
python3 -I experiments/within_place_clock_yield.py --self-test
python3 -I experiments/within_place_clock_yield.py
```

The scorer must verify the input SHA above before reading scores. No scoring has been done for this plan.
