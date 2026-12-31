# Can pitch alone pass the paired tag-motion forecast?

2026-12-29 · @SeiOkami with Codex · T-3996 · Synthetic measurement diagnostic

A positive [#3996](https://github.com/DenisSergeevitch/whales2human/pull/3996) forecast would show predictive information between two tag signals. Can it distinguish coupled horizontal acceleration from a shared stimulus that changes pitch at different times on two stationary animals? [#2396](https://github.com/DenisSergeevitch/whales2human/pull/2396) tested magnetic corroboration of brief coda-adjacent transients. Here the competing mechanisms must match the paired forecast inputs and outcomes over 20-second windows. The positive control measures the effect of an independently known attitude.

Reuse only the method at revision `17a427defdd6b1d084c02b253203027dbef7eb91` ([plan](../recheck-s06-paired-invariant-motion/plan.md)). That study measured S06 v2 (CC BY 4.0) on 119a/b, 078a/c, 090a/b and 091a/b, and reported 0.157% against 5% required. No scores from a new animal, source rows or recordings enter this diagnostic. It uses exact clocks, constant 500 m depth and continuous coverage, so the source's clock gaps, pressure faults, compass reflections and wear cuts are outside its scope. There is no acoustic cue or listener assignment.

## Panels

Use NumPy PCG64 seed 3996 to draw one uniform array on [1°,5°) of shape (4, 196, 2), in group, 20 s bin, tag order. Issue at seconds 60k for k from 2 through 65. For the planted panel jointly copy each tag's amplitude from bin 3k−1 into the opposite tag's bin 3k. A shared driver can schedule the same amplitude sequence without communication. The null retains all draws.

At 10 Hz use local bin sample times u = 0 through 19.9 s and pitch θ = amplitude × sin²(πu), converted to radians. The stationary tag records (sin θ, 0, cos θ) in g units. The fixed-attitude translating tag records (s sin θ, s(cos θ−1), 1), with s = (+1, −1, −1, +1) by whole second modulo four. Gravity is 1 g = 9.80665 m/s². Each sign switch has a zero pitch endpoint on the sample grid, preserving within-bin chord lengths. Starting at rest, each four-second block has zero net velocity and displacement by the signs' zeroth and first moments. Speed is bounded by 2 × the peak horizontal acceleration × 1 s, and excursion by that speed × 4 s.

## Forecast and decision

RMS the 199 adjacent vector differences times 10 in each bin, floor at 10⁻¹² g/s, then take natural logs L. For an issue at bin j, B's target is L_B[j]−L_B[j−1]. Baseline uses B's three preceding bins and A's bins j−3 and j−2. Constant pressure features have zero weight. Add L_A[j−1]−L_A[j−2] for recent or L_A[j−4]−L_A[j−5] for delayed. Fit both directions together, holding out one group at a time. Standardize by training population mean and SD (divisor one for constants). Minimize mean squared error plus 0.01 times squared slopes with an unpenalized intercept. Groups and directions have equal support. Report all group MSEs, omissions and aggregate gains.

Require the planted raw logs to agree within 10⁻¹⁰ and both mechanisms to save at least 5% over history and beat delayed overall and after every single-group omission. The null must fail this gate. A zero history MSE abstains. Undo pitch with exact attitude and subtract gravity in earth coordinates. Require the rotation-only RMS below 10⁻¹² g/s and the translating panel to retain its raw gate. Also test reference error as an earth-frame x rotation of 0.5° × sin(2πt/32 s) at absolute time t. Report whether the highest rotation-only bin RMS stays below the lowest translating bin RMS under that bounded drift. The stress result limits the diagnostic's calibration tolerance.

Run `python -I experiments/paired-jerk-mechanisms/score.py` and `python -I experiments/paired-jerk-mechanisms/check.py` with NumPy. Independently derive scalar chord lengths and re-fit through augmented least squares. Stop on any failed control or mismatch. The construction cannot estimate how much either mechanism contributed to the reported observations.
