# [T-2042] Do annotated calls coincide with short angular jumps?

**Plan frozen before scoring.** This exploratory audit tests short-bin instrument signatures in reused Dominica S06 profiles. It does not test a whale response or establish a biological replication. The closest work is [#1613](../discoveries/compass-repair.md): it found three axis-sign errors with gravity and magnetic-field geometry, but did not test short-bin angular discontinuities against pressure jumps or recording edges. [#1353](../theories/failed/turn-allocation.md) and [#1307](../theories/failed/turn-excess.md) measured angular outcomes after calls, not an instrument signature. The observation that would distinguish this test is an excess of angular outlier bins at actual S19A call starts over matched same-tag non-call moments, specifically when paired with a pressure outlier or close to a record edge. All dates are previously studied.

## Data, clock and analysis group

Use the 22 Jacobs et al. S06 v2 profiles listed with SHA-256 below and the pinned Assayag et al. S19A retagged table (`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`). The primary comparison uses the 21 10 Hz profiles, excluding `sw16_133aprh10.mat` for its known clock issue; the sole 12.5 Hz profile, `sw16_134aprh13.mat`, is descriptive-only because it has no same-rate peer. For S19A rows on a matched tag, use finite `TsTo` and `nClicks >= 2`; collapse exact duplicates by `(Tag, REC, TsTo)` to one start. Retain both Focal values and unknown Focal values. `TsTo` is seconds from sample zero of the corresponding S06 MAT record: map it to zero-based sample `i=floor(fs*TsTo)`. Do not estimate or fit a clock shift from sensor outcomes. Exclude a profile if this documented file-time convention cannot be used or is known disputed, and list its count. An event requires finite `p`, `head`, `pitch`, and `roll` across two seconds before onset through one second after it. Group all records and tags from the same calendar date together; average events within tag, tags within date, and give each date equal weight. The date is the independent grouping unit, not the number of moments or sensors.

## Frozen measure and controls

Angles are radians in the MAT arrays. For every adjacent native sample pair, form quaternions from ZYX (heading, negative pitch, roll). Compute the shortest geodesic rotation in degrees as `2*acos(clamp(abs(q[j]·q[j+1]),0,1))`. This is seam-safe and sign-insensitive. The event target is the ten adjacent-sample intervals starting at `i`, with required samples `i` through `i+10`; its outcome is the binary indicator that it contains at least one joint event. A joint event is an angular step and an absolute one-sample pressure difference both exceeding their profile thresholds in the same or immediately adjacent bin. Each threshold is `median + 6*1.4826*MAD`, computed from finite steps more than 60 seconds from either record end. If MAD is zero, threshold equals the median and a strictly greater value is required.

For each call start, candidate controls are exactly the same tag's 19 earlier starts at lags 12, 18, ..., 120 seconds. Drop any candidate at or within 4 seconds of any annotated S19A start on that tag, any candidate without all finite samples in the required windows, and any within 60 seconds of an S06 file edge. Rank remaining candidates by the sum of absolute differences, rounded to 8 decimal places, in onset depth divided by 10 m, circular pitch difference divided by 15 degrees, preceding 2-second angular path divided by 5 degrees, and preceding 2-second pressure slope divided by 1 m/s. Select the four smallest; ties prefer shorter lag, then earlier sample. An event with fewer than four controls is an abstention. Controls use the same one-second target and pressure/angular thresholds as their event. The primary statistic is the date-balanced mean of each event's joint-event indicator minus the mean of its four controls. Report numerator and denominator at event, tag and date levels, all exclusions/abstentions, date scores, and leave-one-date scores. No bin or event is treated as an independent replication.

Report angular-only and pressure-only target rates separately. Report per-profile angular and joint rates by sample-edge distance 0–5 s, >5–60 s and >60 s; edge windows are excluded from event/control target windows. Recompute the primary score using the same event-control pairs after shifting event and control origins together by −0.5, −0.1, +0.1 and +0.5 s; do not rematch. Also repeat after excluding `sw14_106bprh10.mat`, `sw14_114bprh10.mat`, and `sw14_119bprh10.mat`, whose first-axis signs are known wrong, and report the 12.5 Hz profile only descriptively. These choices disclose known errors without interpreting their heading as physical direction.

## Verdict and limits

Call the within-sample screen positive only if at least five date groups contribute, the date-balanced primary contrast is positive, every leave-one-date contrast is positive, at least two-thirds of dates have a positive contrast, and all four fixed timing perturbations remain positive. A nonpositive contrast is a failure of this proposed association in this sample; fewer than five dates or a mixed sensitivity verdict is inconclusive. Do not use a significance claim or a biological-causality claim. Even a positive result is only a suspicious measurement signature: actual rapid motion can change orientation and pressure together, and no independent calibrated orientation/pressure reference or raw instrument diagnostics exist here. Thus it cannot establish calibration drift, absolute accuracy, changed precision, or a fault. S06 v2 is CC BY 4.0; SOURCES.md records unclear separate terms for S19A. Publish links and only permitted aggregate summaries, never raw rows or traces.

## Inputs and exact replay commands

S06 v2 (Jacobs et al., Mendeley version 2, DOI `10.17632/msvscjgtfp.2`; each file SHA-256):

```text
22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c  sw14_106aprh10.mat
88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae  sw14_106bprh10.mat
f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51  sw14_114aprh10.mat
f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6  sw14_114bprh10.mat
1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48  sw14_119aprh10.mat
782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e  sw14_119bprh10.mat
3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861  sw15_061bprh10.mat
d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c  sw15_078aprh10.mat
d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef  sw15_078bprh10.mat
88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704  sw15_078cprh10.mat
4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc  sw15_085aprh10.mat
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  sw15_090bprh10.mat
f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e  sw15_091aprh10.mat
b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853  sw15_091bprh10.mat
10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5  sw15_097aprh10.mat
7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792  sw15_100aprh10.mat
4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b  sw15_100bprh10.mat
5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d  sw16_103aprh10.mat
e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274  sw16_115bprh10.mat
06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261  sw16_133aprh10.mat
c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6  sw16_134aprh13.mat
```

The S19A input is Assayag et al.'s retagged table at the pinned source and revision in [SOURCES.md](../SOURCES.md#s19a-retagged-deployment), with SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Keep inputs outside the checkout in `DATA/S06/` and `DATA/S19A/retagged.csv`. From the repository root, after implementation, run exactly:

```sh
python3 -I experiments/angular_jump_pressure.py DATA
python3 -I experiments/angular_jump_pressure_check.py DATA
```

The primary program must verify every listed hash and print per-profile/per-date counts and every matched event/control score; the checker must independently reconstruct the source joins, quaternion steps, robust cutoffs and date contrasts. No outcomes have been inspected for this plan.

## Pre-score amendment · 2026-12-23 · date normalization

The S19A `Date` field contains both numeric and Hebrew spellings for some of the same calendar dates. Before scoring, parse `DD-MM-YYYY` numeric dates and map Hebrew `מרץ` to March and `מאי` to May, then canonicalize to ISO `YYYY-MM-DD`. Verify the `(Tag, Date)` groups after normalization and keep the numeric and Hebrew spellings of each date in one group. No date is split by `REC`, view, or tag. This is a metadata normalization rule; it does not change event eligibility or scores. The “within 4 seconds” candidate-control screen is inclusive at exactly 4.0 seconds.
