# Do sperm whale click detections off eastern Canada follow the moving sunrise?

31 December 2026 · @SeiOkami with Codex · Exploratory replay of published recordings

## Question

After three regularly spaced samples supplied no sperm whale click-train marks, does a clock aligned to the moving sunrise improve the prediction of a mark in the next sample? A recurring schedule, recorder handling or noise tied to a fixed time of day could also create a morning pattern. Compare the two clocks on identical opportunities. Their phases differ in opposite directions before and after the autumn equinox. Require improvement on both sides of that displacement.

The event is a newly detected acoustic spell at a fixed hydrophone, at the resolution of one 678-second sample. One or more sperm whales could be responsible. There is no individual assignment or known listener. The prediction is made at the beginning of the target recording, using three past samples, date and instrument. The outcome is measured over that recording. Neither arrivals of whales, continuous absence of clicks nor behavioral responses are observed.

## Input and coverage

Read the unmodified Git blob `39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/day-pace-canada/recordings.csv.gz` as binary. Require blob ID `71ac286ecca6a6d4b8157a074400910e4e6cf945`, SHA-256 `fa9b1b830b848f366daf917d7dc74b89fd314d15a28ec38677b59ed805399e1a` and 104,063 CSV rows. Credit [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO Applied Sciences, Bruce Martin and Julien Delarue, [NOAA archive](https://doi.org/10.25921/sbnr-8505) and Delarue, Kowarski, Maxner, MacDonnell and Martin's ESRF Report 215. The raw archive asks for citation and the project has found no additional license term. Credit @lemonleks [#2565](https://github.com/DenisSergeevitch/whales2human/pull/2565) for the click and shot extraction, and @codeproger [#4060](https://github.com/DenisSergeevitch/whales2human/pull/4060) for the recording-level derivative and UTC audit. Use only derived counts and do not redistribute source rows or audio.

The six retained [deployments and longitudes](../day-pace-canada/plan.md#details-for-a-second-program), degrees east, are as follows.

| Station | Deployment | Longitude |
| --- | --- | ---: |
| 14 | 376 | −53.46022 |
| 14 | 504 | −53.46050 |
| 15 | 377 | −49.19638 |
| 15 | 506 | −49.19592 |
| 19 | 385 | −49.38087 |
| 19 | 509 | −46.52543 |

Use UTC as encoded in the recording filename. [#4060](../../theories/failed/day-pace-canada.md) found UTC support at stations 14, 15 and 19. [Clock checks](../day-pace-canada/clock.txt) matched report pulses against one recording at 15 and one at 19. They are point checks, with the clock evidence at 14 indirect. Recheck the result after dropping 14 and each other station in turn. Exclude stations 13, 16 and 17 for less secure UTC interpretation in the earlier audit. Read incident rows in [known faults](https://github.com/DenisSergeevitch/whales2human/blob/9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c/tools/known-faults.csv) at the stated pin. This uses the Canada archive and parser from #4060, with no ADEON classifications.

Parse each retained filename as `AMAR<deployment>.1.YYYYMMDDTHHMMSSZ.flac`; require the deployment and station to match the table. Abort on duplicate deployment/start, malformed field, negative counts, unknown readability flag or a retained station/deployment combination absent from the table. Read `unreadable` as 0 or 1, `whale_minutes` and `shots` as nonnegative integer counts. Check these count fields for readable rows. Do not use the table's `use`, precomputed `solar_hour`, auxiliary train labels or pace.

Use UTC site-days within May–November 2015–2017 with at least 65 readable samples from the deployment. Exposure-only preflight gave 623 such site-days (60 at station 14, 247 at 15, 316 at 19). There are normally 72 slots at a 20-minute cadence. For a target beginning at or after 06:00 UTC and before 14:00 UTC, require a readable target and readable starts at exactly 20, 40 and 60 minutes earlier on the same deployment and UTC date. Do not stitch around missing or short recordings. The first three slots of a day or an uninterrupted run cannot establish onset. Exclude and count targets that lack the preceding effort separately from targets with a recent mark. The roster also requires all three past samples to have `whale_minutes = 0` and `shots < 8`. This common roster gives each outcome identical measured effort and recent sample history. Gaps of 522 seconds between 678-second recordings can contain unobserved detections.

The target outcome for the whale score is `whale_minutes >= 3`, the positive threshold inherited from #4060. Target values 1 or 2 are below the defined event threshold and remain in the denominator. Report their count. The observed comparison outcome is `shots >= 8`, the published threshold for a sample with seismic shots, following #4060. Each can be positive in the same target. The shot score uses the same exposure and recent quiet rule without excluding concurrent whale marks.

## Clock comparison

Let `u` be the UTC minute of the target's midpoint, precisely 339 seconds after the start, expressed in fractional minutes. It is a known schedule feature. Use one deliberately rounded regional latitude `phi = 47° N` at all six positions, with the published deployment longitudes. This is an approximation to compute the seasonal shift. Report a non-voting sensitivity with the same rules and 44° and 50° latitude.

For the UTC date with ordinal day of year `j` starting at 1, set `g = 2*pi*(j-1)/365`, with the same denominator in each year. The equation of time `e` in minutes and solar declination `d` in radians are

```text
e = 229.18*(0.000075 + 0.001868*cos(g) - 0.032077*sin(g)
                     - 0.014615*cos(2*g) - 0.040849*sin(2*g))
d = 0.006918 - 0.399912*cos(g) + 0.070257*sin(g)
             - 0.006758*cos(2*g) + 0.000907*sin(2*g)
             - 0.002697*cos(3*g) + 0.001480*sin(3*g)
```

Use `h = degrees(acos((sin(-0.833°) - sin(phi)*sin(d)) / (cos(phi)*cos(d))))`, evaluating the trigonometric functions in radians. Define the moving sunrise minute `s = 720 - 4*(longitude + h) - e`. The fixed anchor `f` is the same calculation with `d = 0` and `e = 0`. This anchor only sets the coordinate system, and the fixed clock learns its own timing profile. Keep a target when `s - f <= -30` minutes (earlier stratum) or `s - f >= 30` minutes (later stratum). Targets between these thresholds cannot vote. Check before scoring that both strata span at least eight UTC weeks and that each station has at least five eligible site-days in each stratum. Eligibility here uses the shared past-history roster. If any requirement fails, return coverage only. Report support without opening new groups.

Fit three equally complex logistic models for each outcome. Each has six deployment indicator columns, seven calendar-month indicator columns and four phase columns. For phase `v` in minutes, each phase column is `exp(-0.5*((v-c)/90)^2)` for `c` in [−180, −60, 60, 180]. The fixed model uses `v = u-f`, and the solar model uses `v = u-s`. A diagnostic reversed-season clock uses `v = u-(2*f-s)`, giving the rival solar shift amplitude and changing its direction. Fit by minimizing the sum of binary natural log losses plus `0.5*sum(beta^2)` over all coefficients, without an additional intercept. Train each time on the same common roster for all three models. With score at target time known from deterministic features, the fit uses distinct historical folds as described below.

Weeks start Monday UTC. Assign all stations and deployments in a week the fold `(Monday date ordinal // 7) % 5`. For a holdout fold, remove its weeks and also any calendar weeks immediately adjacent to those weeks. Require both phase displacement strata in that fold's training data. This is blocked replay across seasons, including earlier and later catalogued weeks in training. It supplies no prospective year validation. Predict each held-out target from only the other eligible weeks after that purge. Require a reported maximum absolute gradient at the fit of at most `1e-5`; if numerical fitting fails, stop without a verdict and fix the calculation.

## Score, controls and decision

For each outcome and model, average held-out log loss within date and deployment, then average those site-day losses within each station and displacement stratum, with all such site-days equally weighted. Average the six station–stratum values equally. Normalize gains as `100*(fixed loss - rival loss)/fixed loss` for each outcome, using the aggregate losses. A percentage-point gap between the normalized whale gain and the shot gain compares their improvements relative to their own fixed-clock errors. Report both gains and all six component losses; include fold counts, date and week counts, exclusions and positive target sample counts alongside the independent grouping units. A report of score support also requires 20 positive target samples in each stratum pooled across stations for each of the two outcomes. Otherwise call it inconclusive.

Resample distinct UTC weeks with replacement jointly across both outcomes and all stations, using 4,000 draws and seed 49 with Python's standard `random.Random`. Recompute the same weighted gains and the paired whale-minus-shot gain from already held predictions each time. Skip draws missing a station–stratum cell, report how many, and give the 2.5th and 97.5th percentiles with linear interpolation between ordered draws at indices `(n-1)*p`. Fewer than 3,800 complete draws is inconclusive. Recalculate the weighted results after deleting each station, and after deleting the busiest week by number of scored targets (earliest Monday breaks ties). These are sensitivities of the held predictions.

A sunrise-tracking candidate requires all of the following.

- The whale solar gain is at least 1% relative to its fixed model, with its bootstrap lower bound above zero.
- The whale solar gain is positive in each displacement stratum, averaged over its stations, and remains positive after each station removal and the busiest-week removal.
- The solar model improves the whale score more than the reversed-season model does.
- The whale gain exceeds the shot gain by at least 0.5 percentage points and the bootstrap lower bound of the paired difference is above zero.

Report evidence against a useful increment if the whale gain's upper bound falls below 1% with score support. Otherwise a failed gate leaves the proposed interpretation inconclusive. If similar alignment appears in both outcomes, name the failure of specificity. Shot operations, shipping and acoustic propagation can have their own seasonal timing. A null shot result cannot rule out species-specific masking, seasonal migration, prey or another driver tied to the time of year. Separately report whale model losses on held targets with fewer than eight shots in the target itself, using the original fits. This diagnostic uses future audio as a retrospective screen and does not vote. Optional alternate latitude readouts likewise do not vote. The design blocks month/deployment baseline changes and insists on opposite displacement signs, but more flexible season-dependent activity patterns can mimic solar motion.

Report the complete case roster privately with deployment, UTC start, lead-history eligibility, stratum, outcome flags, fitted losses and weights. Keep all vote-changing misses and exclusions. Independently rebuild the roster using sorted consecutive rows, verify the sunrise calculation independently in an alternate numeric implementation or direct arithmetic on published examples, and recount the decisive losses from independently reproduced fits. Compare coverage and losses, then record any divergence.

## Prior work and replay

[#4060](https://github.com/DenisSergeevitch/whales2human/pull/4060) used these recordings for a day/evening difference in pace. [#4020](https://github.com/DenisSergeevitch/whales2human/pull/4020) reused the same deployment region and nominal calendar at another sample rate for click-pace carryover. [#2565](https://github.com/DenisSergeevitch/whales2human/pull/2565) used the 8 kHz recordings for the response to shots. [#2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) and [#2995](https://github.com/DenisSergeevitch/whales2human/pull/2995) tested twilight-related detection prevalence in other regions. This test asks whether the phase of a new mark after matched negative sampling changes in the direction and amount expected from the solar season, alongside the same comparison for seismic shots. Previously seen evidence consists of their summaries, the census schema, readable coverage and the clock evidence. No reserved encounters, downloads, new source labels or transfer claims.

Run from the repository root after freezing the scorer.

```sh
python -I -B experiments/recheck-canada-solar-onsets/score.py
python -I -B experiments/recheck-canada-solar-onsets/verify.py
```
