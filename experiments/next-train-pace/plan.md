# Can we forecast the pace of the next train with different pulses?

30 December 2026 · @levdikpavel with OpenAI Codex · exploratory

[Hours apart off Canada](../../discoveries/pace-hours-canada.md)
found a likeness of +0.23 across pairs in these very recordings,
including +0.22 at spacing differences of at least 1 ms. **Does one
current train A improve a forecast issued before we know which train
B will be heard next, beyond the station, season, time of day, pulse
spacing, recording conditions and older local pace?** If the likeness
only reflects that background or a few files paired many ways, a
single forward choice per file may gain nothing. I expect longer gaps
in A to predict longer gaps in B. A shared hunting layer can do that.

[The Gulf result](../../discoveries/pace-hours-apart.md) by @abarsegov,
[T-4020](https://github.com/DenisSergeevitch/whales2human/pull/4020)
by @cheack and [our depth comparison](../../discoveries/depth-from-clicks.md)
motivated this test. [Returning tracks](../../theories/failed/pace-weight.md)
in the Gulf of Maine did poorly with a companion's pace added to their own.
Here we cannot identify returning B. We predict a later recorded train.
See the [listener guide](../../theories/current/listener-summary.md),
[side by side](../../theories/current/side-by-side.md) and
[day pace](../../theories/failed/day-pace-canada.md).

## One table, two campaigns

[Input and SHA-256](inputs.sha256) at 26537f3b42a6ae776be4d55dd05fb5488e3223e5.
Use @cheack's **clear-trains.csv.gz** as published, all 19,788 rows.
[Selection and extraction](../pace-hours-canada/plan.md) already
applied. No second filtering on rounded peaks. Each train has at
least 25 clicks, median absolute step in log gap below .045, median
gap under 1.2 s, and an autocorrelation peak between 2.2 and 9 ms
common to both halves above 5 and 1.3 times the runner-up. The
spacing within a click is in ms. Pace is the median interval between
clicks, in seconds. These are different quantities.

[JASCO Applied Sciences for ESRF](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)
via NOAA NCEI, [audio 2025](https://doi.org/10.25921/sbnr-8505)
and [detections 2026](https://doi.org/10.25921/34f1-fh74).
No new audio. NCEI citation and no-warranty terms apply. One bottom
hydrophone at 250 kHz per deployment, 64 s sampled per 20 minutes
on selected days. The source collapsed repeated file hashes. The
[known faults](../../tools/known-faults.md) lookup for S2184E
returned none. The source notes an undated station 17 presence row,
different date formats and possible errors around naval exercises.
Use UTC file names, no daily flags as features. Never infer absence.

| Station | Fit AMAR | Test AMAR |
| --- | --- | --- |
| 4 | 373 | 511 |
| 5 | 374 | 501 |
| 6 | 370 | 508 |
| 13 | 386 | 507 |
| 15 | 377 | 506 |
| 16 | 384 | 510 |
| 17 | 383 | 505 |
| 19 | 385 | 509 |

All UTC dates from 9 August 2015 through 30 June 2016 for fitting,
1 August 2016 through 22 July 2017 for testing. Omit July 2016,
including all instrument changes. Keep every view of each date on
one side. Omit files crossing midnight (start + 64 s > next midnight)
in all roles. No links across deployments. Treat every date as
[used](../../SOURCES.md#which-recordings-overlap), including the
other views in T-4060 and T-2565. I read prior results and counted
coverage by station with .15, .5 and 1 ms differences and with the
first later train regardless of spacing. About 6,100 measurable pairs
at 1 ms across both campaigns, before the midnight file screen.
I chose the widest of those differences to challenge repeat identity.
No new model scores seen. No reserved sample or progress claim.

## One decision per file

- From the filename use integer UTC seconds u of file start, without
  offsets. Within each recorder retain the train of earliest printed
  start per file, ties by first input row. Use these representatives
  for all roles. Issue at u + 64 s if u + 11,160 s is strictly before
  next midnight. Skip later issues, keep those files as possible B
  and history. One clock per pair. Drift and path delays unresolved.
- Find the **first** later representative on that recorder starting
  1,800 ≤ file start minus u < 11,160 s with absolute pulse spacing
  difference ≥1,000 microseconds (use printed thousandths of ms).
  Use intervening files only to select B after forecasting. If none,
  keep the issue with blank outcome. The horizon is file start to file
  start. Outcome y = natural log of B's pace in seconds. The score is
  conditional on finding B. There is no forecast of its appearance.
- Spacing helps screen repeats independently of the pace being tested.
  One whale can give different peaks. Reflections, mixed chains,
  masking, species, unseen earlier activity and changing groups remain.
  There is no timing bound at a listener. Whole-day detection and
  offline extraction can use later sound. The test begins at the
  published table. Delete future rows and inject a file at issue time
  to check the forecasts do not change.

## Matched forecasts

Use one row per issue with observed y for fitting and scoring, equal
weights. Standardize each predictor using the fit rows' population
mean and SD (constant goes to zero). Fit separate linear regressions
minimizing mean squared log error plus .05 times the sum of squared
standardized slopes. Free intercept. Fixed modest shrinkage because
stations differ widely in counts. No tuning or clipping.

- H includes eight station indicators, sine and cosine of u in the
  UTC day and in a 365.25 day cycle since 1 January 2015 00:00 UTC,
  A's pulse spacing in ms and its square, level and noise as printed.
  Add history over lags from u of [11,160, 86,400) s. History is
  log(1 + file count), mean log pace (0 if empty) and a nonempty
  indicator. History may cross midnight within the split.
- P adds A's log pace to H. It is the only new feature.
- Also fit H and P each with a separate history for lags (0, 11,160) s
  added. This harder comparison asks what A adds after very recent
  trains too. Report separately, never swap the baseline.
- Break the link in P by replacing just A's log pace with that of
  **each** representative on the same deployment 24 to under 72 h
  earlier, within 90 minutes of the same UTC time on a circular clock
  and within .500 ms of A's pulse spacing (both limits inclusive).
  Average squared losses over donors per issue. Compare to actual P
  only where a donor exists. This also breaks shared conditions.

## What could this study detect?

The main quantity is S = 1 − MSE(P)/MSE(H). Require **at least 1%**
of squared log error saved, roughly the variance fraction from a
correlation of .10 against the +.14 conditional likeness in T-4020.
Also require a positive A slope, positive lower 95% endpoint, positive
S omitting each single station and each single week, and lower loss
than the matched substitution over at least 200 matched issues.
Call this a forecast lead only with ≥1,000 scored cases in ≥25 weeks.
With that support retire if S ≤0, otherwise inconclusive if any guard
fails. No missing listener response will be inferred. The question is
whether a reported pair resemblance can help a forward decision on
these used dates.

Draw whole seven-day blocks across all stations from 1 August 2016
00:00 UTC (block 0), using issue time and only blocks with scores.
Pool the rows of as many draws as blocks with replacement in sorted
block order, CPython 3.10 Random(4020).choices, 20,000 draws.
Use sorted indices 499 and 19499. Hold fits and donor sets fixed.
Repeat for recent-history S on the same draws. Weeks can share
history and animals. Show consecutive 28-day blocks too (fresh seed).

Report both campaigns' exclusions, each test station and week,
unscored coverage, distinct B files and largest help and harm.
Show S giving equal weight to measured UTC dates, keeping only the
earliest issue per B, omitting 13–20 September 2016 everywhere,
and restricting both peaks to ≥2 times the printed runner-up.
Report absolute error in ms after exponentiating the forecasts.
Use a separate calculation to rebuild matches, fits and the main
score. Run from the root with CPython 3.10 and the standard library,
`python3 -I experiments/next-train-pace/score.py --rows FILE`
with a new local path for the full audit.
