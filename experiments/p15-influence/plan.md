# Does one disputed arrival decide whether a neighbour approaches?

29 December 2026 · @ivan-magda with OpenAI Codex · exploratory measurement audit for [T-1444](../../theories/current/s09-buzz-approach.md), [movement guide](../../theories/current/listener-summary.md)

Closest is @meowfield's [#1444](https://github.com/DenisSergeevitch/whales2human/pull/1444) case note on the **same** P15 / B17 encounter off Norway on 11 January 2024, where a reversal of the reported −0.205 m/s change in closing speed on deleting the shared arrival, while ordinary deletions keep it negative, would distinguish dependence on a disputed assignment from general sensitivity to which clicks we track.

I have seen the previous counts, velocities, rejection, FFT check, metadata and code. I predict **the negative sign survives removal of the shared quartet** because the fit uses median slopes. The rival is that this early measurement anchors the prior trajectory. This tests the sign of a reported change relative to continuing the earlier velocity, not the presence or absence of a response. One used encounter can resolve numerical dependence, never population sensitivity. Keep the original veto and zero eligible pairs whatever happens.

## Inputs and split

Use only @meowfield's primary derived [S09](../../SOURCES.md#s09-whalesonic) tables at `8013a25844c206df53d6f9d3d8b153fd6e30615e`, [digests](inputs.sha256). Rychen et al., ETH Zurich, [WhaleSonic 2026](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0. One file `2024-01-11--08-00-48--04-35-27.hdf5`, exported interval 5052.315–5239.033 s, primary 3–22 kHz Butterworth marks and 1 Hz navigation. Same prior use and exploratory group for every view below. No training, reservation, other dates or inference from gaps. CTRL1 in the same window is no replication. All other 14 rejected pairs lack P15's sole shared-click exclusion. S09 has no entry in the known faults list. See the [parent's overlap and detector checks](../../theories/current/s09-buzz-approach.md).

| Receiver | Fields used in this encounter | Role |
| --- | --- | --- |
| Rec-A | time, local xyz | reference for both tracks |
| Rec-B | time, local xyz | delay from A |
| Rec-C | time, local xyz | delay from A |
| Rec-D | time, local xyz | delay from A, disputed mark |

Candidate sender 155 has a three-buoy rapid run at 5100.314873 s. The other FFT detector missed it. The two tracks have distinct delays on three channels but share a Rec-D detection near 5060.302230 s. No verified identities, direct paths, propagation uncertainties, clock or filter error bounds. Adopt the table clock as is (100 kHz acquisition, zero extra offset or drift), straight paths at 1469.007 m/s. Fix the original modeled arrival at track 154, T = 5100.157682 s, throughout to isolate the fit. No claim about reception or onset order. This reconstruction uses later data for tracks and sender location and cannot issue a live forecast.

## Reconstruction and decisions

Follow the [original fit](../s09_buzz_approach.py) with these explicit conventions.

1. Take this date's exported clicks, sort per receiver, keep first then times at least 20 ms after last kept. For each Rec-A mark in a half-open interval, interpolate each track's three delay nodes by time (linear, clamp beyond ends). Match the nearest kept mark on each other receiver within 5 ms of predicted time, earlier wins ties. Require all four. Use 155 in [buzz−30,buzz+10) and 154 before [T−40,T) and after [T+20,T+60). Find shared marks within strictly 5 ms per receiver between 155 over [T−40,T+60) and the two 154 sets. Require just the published collision. Keep assignments fixed.
2. Per set and receiver difference fit the median of all pair slopes against Rec-A seconds, intercept median(delay) minus slope times median(time). Evaluate 155 at buzz (A), 154 before at earliest retained time (E) and T (M), after at median time (L). Interpolate each receiver position at query plus fitted delay (zero for Rec-A). Independently of the parent optimizers solve distance differences exactly. Subtract squared ranges from the first, solve linearly for xyz as a function of first range, then solve its quadratic. Require one physical solution with nonnegative ranges, max delay residual ≤0.5 ms, depth 10–450 m, horizontal range ≤2500 m from receiver centroid, horizontal and vertical sensitivities ≤50 and ≤60 m/ms (norm of first two rows together and last row of inverse range-difference Jacobian, respectively, times sound speed/1000). Abstain on singularity, missing or ambiguous solutions. Verify positions independently by nonlinear least squares.
3. Require ≥4 sender quartets, ≥5 per neighbour set spanning ≥15 s each, 100–3000 m A to M, largest absolute sender minus M delay difference ≥25 ms, T−time(E) ≥15 s, 20–60 s from T to time(L), speeds ≤4.5 m/s. Compute pre = (M−E)/(T−time(E)), post = (L−M)/(time(L)−T). Project both onto (A−M)/|A−M|. Primary score is post minus pre, m/s. Stop on mismatch of original 19/13/17 counts or change outside −0.205 ±0.002 m/s (rounded report and exports).
4. Drop the entire 154 quartet containing the shared mark, refit. Negative passes, zero or positive fails, invalid undecided. As controls delete each other pre or post quartet singly from the intact fit. Report every omission, failures, sign changes and full valid range by set. Compare absolute shifts with the disputed omission. No resampling of clicks as animals. The shared 155 mark precedes its fit window. Test only the fitted positions conditional on fixed nodes, never repair the tracks.
5. Challenge shared use of M in both velocities. Repeat intact and disputed deletion with post velocity estimated entirely within the post set, between its earliest and latest times (same fit and geometry, same speed cap, same projection). Report separately as later motion. Repeat the main fit and disputed deletion with median(delay − slope × time) intercept to challenge the separate medians. No alternate analysis rescues the primary prediction.

Run from root with `sha256sum -c experiments/p15-influence/inputs.sha256` and `python3 -I experiments/p15-influence/audit.py`. Independently reconstruct the decisive two fits. Next test needs independently attributed rapid runs and continuous movement without shared detections on new dates.
