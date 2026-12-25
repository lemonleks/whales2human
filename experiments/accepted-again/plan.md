# Two accepted findings, checked again: plan

Owner @solucas1. Frozen before any score of ours. Designed by Claude Fable 5.2, carried out by Claude Opus 5.6, to be checked by a separate Fable 5.2 agent.

Closest results: [shared course](../../discoveries/shared-course.md) and [an hour, not a moment](../../discoveries/shared-hour.md), both by @abarsegov. We share **all** encounters with them: the same recordings at Blake Escarpment (part 1) and the same published table of whales (part 2). Every outcome below has been seen in its published form, so this is an audit and not a confirmation. The observation that separates the explanations: in part 1, whether tracks rebuilt from sound by separate code still move together more than whales of other days at the same hour of day; in part 2, whether the forecast gain is left when each deployment has its own mean and the clock is taken out.

[#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370) is near: it asks how an echo can pass for a second whale. [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) corrects ranges; part 1 uses no ranges.

"Fault C3" below means: a lander that tilts, unlike one that turns, moves whales on opposite sides opposite ways round.

## Part 1: Shared course at Blake Escarpment, rebuilt from sound

**Finding under audit.** README row "Hunting whales tend to share a course, at one site". Whales clicking at the same time near the BLE lander drift round it the way a common velocity predicts: the same way on one side, opposite ways on opposite sides.

**Status of the outcome: seen.** All numbers below are published from the author's tracks. This is an audit of the measurement, not a confirmation on new whales. Never seen: the score from any pipeline other than `scan.py`/`far.py`.

**Rule for the worker.** Do not open `experiments/adeon/scan.py`, `lander.py`, `far.py`, `heading.py`, `season.py` or their helpers before your own score is committed. You may read the plans (`far-plan.md`, `heading-plan.md`) and the published tables.

**Inputs.**

- Primary sample: the 345 files of BLE AMAR705 listed in `experiments/adeon/test-files.csv` (SHA-256 of the list `ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e`; each row gives path, bytes, SHA-256). 7.2 GB, 46 UTC dates from 2019-11-26 to 2020-10-24. Format checked on one header: FLAC, 4 channels, 16 kHz, 24 bit, 539 s. URL = `https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/` + the `file` column. Verify every SHA-256 before use and stop on a mismatch.
- Second sample (sensitivity, strongest published season): the 384 BLE files in `experiments/adeon/season-files.csv` (list SHA-256 `45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda`), 37 recordings of AMAR501 and 59 of AMAR508, one mono 8 kHz FLAC per hydrophone, 299 s, about 3.1 GB. Channel folders are `.1`, `.2` (**`.2tr` for AMAR501**), `.3`, `.4`.
- Published comparison tables: `experiments/adeon/far-control.csv` (SHA-256 `4f93357ed8316975b6adf844a52154f147a5ffb9cf65e5877637d1abcb4faf23`; per pair: station_day, recorder, cosine, drift_1, drift_2), `heading-recordings.csv`, `heading-days.csv`.
- Selection caveat, fixed and stated: both file lists are the recordings in which the author's detector found whales. That selects on presence, not on the sign of the score. Sensitivity S5 below removes it.

**Reproduction target.** Direction-only score at BLE AMAR705, published in `experiments/adeon/far-after.txt` line 5: **+0.33 (0.21 to 0.44)**, 2,281 pairs on 38 station-days; plain product same side +0.33, opposite sides **−0.38 (−0.67 to −0.09)** on 17 station-days. For 2017-2018 no direction-only number is published; the page gives +0.42 m²/s² and opposite sides −0.59, so only the signs are targets there. An independent tracker will not give the same pairs: the target is sign and rough size, not digits.

**Own pipeline (all constants fixed here; write them into the plan before any file is scored).**

1. Band-pass 2.0–7.5 kHz at 16 kHz (2.0–3.8 kHz at 8 kHz), zero-phase.
2. Clicks: envelope = mean over channels of the absolute analytic signal. Noise floor = running median over 10 s. A click is a local maximum at least 14 dB above the floor, at least 5 ms from a stronger one.
3. Delays: for each click and each of the six channel pairs, cross-correlate 4 ms windows centred on the click, search ±0.6 ms, interpolate the peak (parabola on a 16× upsampled correlation). Keep a click only if all four closure sums (τij + τjk − τik) are below 30 µs.
4. Geometry by self-calibration, per recorder, no outside drawing needed: with d = (τ21, τ31, τ41) from least squares over the six delays, fit a symmetric Q with dᵀQd = 1 on clicks ≥ 20 dB (linear least squares, six unknowns; require Q positive definite). With AᵀA = Q, u = A·d is the unit direction in a frame that differs from the true one by a fixed rotation or reflection. **Entry rule:** at least 90% of those clicks satisfy | |A·d| − 1 | < 0.10; otherwise the recorder gives no verdict. Fit on the first half of the deployment by date and report the same percentage on the second half (time-ordered halves; a moved lander shows here).
5. Vertical = the direction of least spread of u over all kept clicks, each recording weighted equally. Azimuth φ is measured about it. Its sign is arbitrary and cancels in every product.
6. Trains: clicks in time order; a click joins an open train if its direction is within 4° of the median direction of that train's last 15 clicks and the train's last click is less than 20 s old (nearest train wins), else it opens a train. Keep a train with ≥ 180 s span, ≥ 150 clicks, median interval 0.35–2.0 s, and at least half of its intervals within 20% of the one before. Dolphin screen as in `far-plan.md`: spectral centroid of the train's clicks below 4.6 kHz (16 kHz data only).
7. Pair: two trains of one recording with ≥ 120 s in common and azimuths ≥ 12° apart at the middle of the overlap.
8. Drift of a train in a pair: over the common time, means of unwrapped azimuth in 30 s blocks (≥ 4 blocks with ≥ 8 clicks), straight line through the block means, z = slope / its standard error, clipped to ±3.
9. Pair term = cos(Δφ)·z_a·z_b. **Score S = Σ terms / Σ |terms|.** Plain products: the same sum over pairs with cos > 0.5 (same side) and cos < −0.5 (opposite sides), without the cosine.

If two rules are possible I fixed one above. Sensitivities, reported without a vote: S1 click threshold 11 and 17 dB; S2 train gate 3° and 6°; S3 pairs ≥ 20° apart; S4 block length 20 s and 60 s; S5 all AMAR705 recordings (not only the listed ones) on the five station-days with most pairs and on five station-days drawn by a seeded choice, to measure what the presence selection does.

**Unit and interval.** Station-day (recorder × UTC date), bootstrap of station-days, 10,000 draws, 95%. BLE is at UTC−5, so one night can straddle two UTC dates: also report with runs of consecutive dates joined into one encounter. Report the share of Σ|terms| carried by each station-day, and S without the heaviest and without the two heaviest.

**Rivals and the tests that separate them.**

| Rival | Predicts | Test |
|---|---|---|
| R1 One whale read as two (echo off the escarpment or seafloor, split train) | The two trains repeat each other's click times at a steady lag | **Twin index.** For each pair, each click of a gets the lag to b's nearest click within ±1.5 s. T = share of a's clicks whose lag lies within 3 ms of the running median lag of the 20 clicks before. Control: b shifted by 37 s. Flag a pair if T ≥ 0.5 and control T < 0.2. Report the share flagged and S without them |
| R2 A course tied to the clock (diurnal tide K1, daily habit) or to the place | Whales of other days at the same clock time drift alike | **Strangers of the same hour.** Replace whale b by a train of the same recorder from another station-day 3 to 15 days away, within 20° of b's azimuth and within 1.5 h of the same UTC time of day. 2,000 draws. p = (1 + draws with S ≥ observed) / 2,001, never lower. Also report the published scheme (any other day, within 20°) to show what the hour restriction changes |
| R3 Lander turning | All trains drift the same way round | Plain product on opposite sides must be below 0 |
| R4 Lander tilting | Opposite-side trains drift opposite ways too (see fault C3) | Size bound: report the median absolute azimuth drift in degrees per minute; a tilt needs a change of about drift / tan(elevation). State the tilt change per recording that the data would require |
| R5 Few days | — | Leave-one-day-out, two heaviest out, **time-ordered halves** of the deployment (first and second half by date, never random halves) |

**Planted gate (run and committed before the real score).**

*Audio level*, 20 synthetic recordings per world: clicks (band-limited pulses, intervals 0.5–1.0 s with 5% jitter, 14–26 dB) placed through the fitted geometry into noise shaped like a real whale-free stretch. Worlds: (a) two whales with independent courses; (b) two whales with one velocity; (c) one whale plus a copy delayed 40–400 ms from an azimuth 20–90° away with mirrored motion; (d) two independent whales with the frame turning at 0.02°/s. Required: sign of drift recovered for ≥ 90% of trains; (c) flagged as twin in ≥ 90%; (a) and (d) give no "stands".

*Track level*, **2,000 worlds each**, built on the worker's own real trains (times, azimuths, measured drift errors kept; drifts replaced):

- Rival worlds, verdict "stands" allowed in **at most 5%**: W1 independent velocities; W2 one preferred direction for the site, same every day; W3 a preferred direction that depends on UTC hour of day with a 24.0 h cycle, same on all days, strength set so the plain score is about +0.3. W3 must fool the published stranger scheme (report how often) and must not pass the same-hour scheme.
- Finding world, verdict "stands" required in **at least 80%**: W4 whales of a recording share a velocity that keeps for about four hours and differs from day to day, strength set so that S is about +0.33 on the real skeleton.
- Real wrongly aligned partners: every real train paired with a real train of the same clock hour from a station-day 3 to 15 days away, 2,000 pairings, whole test run on each: "stands" in at most 5%.
- Compare simulation and data through the same number (S), and quote percentages only from the 2,000-world runs.

If a requirement fails, the pipeline or the test is repaired before any real score; if it cannot be repaired the result is "undecided".

**What the result means.** Applied to the primary sample; the second sample is reported beside it.

- **Stands**: S above 0 with its whole 95% interval; p < .05 against strangers of the same hour; opposite-side plain product below 0; S still above 0 with its whole interval after removing flagged twins; both time-ordered halves above 0.
- **Weakened**: the first two hold, but at least one of these: S below half the published value (< 0.165); the interval reaches 0 without the two heaviest days; the halves differ in sign; opposite sides not below 0; twins are ≥ 20% of pairs.
- **Falls**: gate passed and trains recovered (see next line), yet S's interval includes 0 or S does not beat strangers of the same hour; or S's interval includes 0 once twins are removed.
- **Undecided**: entry rule or gate failed; or the worker's trains cover fewer than half of the author's whales in `heading-recordings.csv` (compare counts per recording only after the score is committed).

Anything found after the score (a filter that would have helped, a subset that looks better) is reported as a lead and stays out of the headline.

**Traps.**

- In 2017-2018 each hydrophone is its own file: check equal sample counts and equal start stamps before correlating; `.2tr` is channel 2 of AMAR501.
- 0.5 m aperture gives at most ±0.33 ms of delay per pair: 5 samples at 16 kHz, under 3 at 8 kHz. Sub-sample interpolation is mandatory; expect the 8 kHz season to be noisier and say so before scoring it.
- The frame from step 4 may be mirrored. Do not report left or right, or compass bearings. To compare azimuths with the published tables an unknown rotation and reflection must be fitted — that fit borrows from the table, as happened in the earlier bearing check; keep it out of the score.
- A surface echo shares its whale's azimuth and differs in elevation: the 12° rule is on azimuth for that reason. A reflection off the escarpment need not share the azimuth: that is what R1 tests.
- Old and new landers recorded side by side on some dates around the deployment change; the shared-course plan dropped those dates after a look, `far-control.csv` kept them (it has ble20191030–1105). State which dates you keep before scoring; primary = all dates in `test-files.csv`.
- Three of the test recordings were scored in #1060.
- Guard the division: skip a pair if either drift error is 0 or not finite; skip a day whose Σ|terms| is 0.
- Checksums, exact commands, runtime and the list of files with no trains go into the PR.

**Cost.** About 7 GB + 3 GB of download and a few CPU-hours. No blocked host.

---

## Part 2: "Whales heard earlier foretell the next one a little": hour, or deployment and clock?

**Finding under audit.** README row "What hunting whales share lasts an hour or two": squared error −13% course, −18% depth, −15% pace from whales heard 12–90 minutes earlier (−8%, −3%, −6% from whales too far away to be the same one), against "what is usual at the site".

**Why it may be weaker than it reads.** In `experiments/moves-together/hour.py` lines 41–52 depth, vertical speed and pace are turned into residuals and scaled **once per site over the whole table**. The test table pools three BLE deployments (AMAR501 and AMAR508 at 8 kHz in 2017-2018, AMAR705 at 16 kHz in 2019-2020; 343, 931 and 877 rows). In `review.py` line 61 the rival's error is `y ** 2`, i.e. that pooled in-sample mean. Any offset between deployments, recorders or seasons is then "foretold" by any whale of the same hour, because it is a whale of the same deployment. The clock was tested for depth and pace only (`cause-test.txt`), not for course or vertical speed.

**Status of the outcome.** Seen: the published gains (G0 below), the likeness by clock for depth (−0.03) and pace (+0.065, −0.001 to +0.138), the K1 look for course (+0.10, p .01 in 2017-2018; −0.01 in 2019-2020), the 3–10 day rows. Not seen: the gain after per-deployment centring (G1) and after the clock term (G2).

**Inputs.** `experiments/moves-together/range-fix/test-whales.csv` (SHA-256 `defa7fa123ee013ddf34aa2dbf2b29340b7adeca9c6b5a44bae33ccd6437d9a0`, 2,554 rows) and `range-fix/development-whales.csv` (`17777a5458dadcf9440155e10e16b71ed4055f67f5c5d4f2fe4aa5d07e72e801`, 2,275 rows). Columns: recording, station, station_day, hour (hours since 2018-01-01 00:00 UTC; clock = hour mod 24), whale, whales, bearing (degrees), range (m, horizontal), course, depth, vertical_speed, pace (already residualised and scaled; blank = missing), not_with (whales of the same recording not counted as apart). Deployment = station + the recorder serial before the first dot of `recording`.

**Step 1, reproduce (from the text of `review.py`, restated so the program need not be read).** All rows. Partner j of whale i: same station; bearings ≥ 15° apart (wrapped); not in i's `not_with` when in the same recording; heard 0.2 to 1.5 h **before** i. Forecast f_i = mean of the partners' values, for course each multiplied by cos(bearing_i − bearing_j). One weight per measure, w = Σ f·y / Σ f² on the development table. Gain on the test table G0 = 1 − Σ(y − w·f)² / Σ y². "Far" variant: partner also at least 7,200 m × max(wait in hours, 1/3) away, positions from range and bearing. Targets (`range-fix/review.txt`): weights 0.60, 0.51, 0.18, 0.40; G0 = 13.4%, 17.9%, 4.5%, 15.4% on 865, 797, 797, 1,520 whales; far 8.3%, 2.7%, 1.5%, 6.1%. Stop if these do not come back.

**Step 2, add one term at a time, on the same whales.**

- G1, deployment: for depth, vertical speed and pace subtract from every value the mean of its deployment over **other** station-days (need ≥ 5 other station-days with data, else the whale drops out of all three steps). Course keeps its zero in the primary reading (sensitivity: centred too). Refit w on the development table treated the same way. G1 = 1 − Σ(y′ − w·f′)² / Σ y′².
- G2, clock: c_i = mean of y′ over whales of the same deployment at least 72 h away and within 1 h of the same clock time (≥ 10 such whales, else c_i = 0); for course each multiplied by the cosine of the bearing difference. One weight a per measure from the development table; y″ = y′ − a·c for whales and partners alike; refit w; G2 likewise.
- Report beside them, without a vote: the same with a slow term in place of the clock (mean of whales 24 to 240 h earlier), and the scale centred per deployment as well.

**Unit and interval.** Site × ISO week, 10,000 bootstrap draws (station-days of one visit are not independent; the instruments page used weeks for the same reason). Station-day bootstrap as sensitivity. Time-ordered halves of each deployment. Leave-one-station-day-out range of G2. Guard every ratio: skip a draw whose denominator is 0.

**Planted gate, 2,000 worlds each**, on the real skeleton (times, stations, bearings, ranges, `not_with`, missing pattern kept; values replaced; for course a shared 2-D velocity projected on each whale's tangent):

- Rival A, deployment offsets carrying 15% of the variance, nothing else: the published scheme should report a gain (say how often its interval excludes 0), and the verdict "stands" may appear in **at most 5%**.
- Rival B, a 24 h cycle with a fixed phase per deployment carrying 15%: "stands" in at most 5%.
- Finding, a component that keeps for 2 h (Ornstein–Uhlenbeck) carrying 35%: "stands" in **at least 80%**.
- Real wrongly aligned partners: real values, each whale given the 0.2–1.5 h-earlier whales of another station-day of its deployment (≥ 3 days away, same clock time within 1 h), 2,000 matchings: G2's interval must include 0 in at least 95%.
- Declared blind spot: a component that keeps for days cannot be told from one that keeps for hours by this test (nearer in time is always better). The published decay table is the only evidence on that.

**What the result means**, per measure (course, depth, pace vote; vertical speed is reported):

- **Stands**: G2's interval excludes 0 and G2 ≥ half of G0 on the same whales.
- **Weakened**: interval excludes 0, G2 below half of G0.
- **Falls**: interval includes 0 and its upper end is below half of G0.
- **Undecided**: otherwise.

The README sentence stands if at least two of the three stand and none falls. Run the "far" variant the same way and report it; it does not vote (23–47 station-days).

**Traps.** `not_with` applies only inside one recording. Bearings wrap at ±180. The published values are already scaled by a pooled site scale, so they cannot be un-pooled exactly from this table; the audit removes the mean offset, and the scale effect is only a sensitivity. `whales` = 1 rows have partners in other recordings and stay in. BLE gives 86–96% of the weight: say what the other sites give alone. The uncorrected tables (`test-whales.csv`, SHA-256 `76d4009b…`) are not to be used.

**Cost.** Minutes of compute, no download.
