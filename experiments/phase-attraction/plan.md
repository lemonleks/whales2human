# Does an incoming coda pull the receiver's movement toward a common phase?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question before scoring

An event could advance some cycles of up-and-down movement and delay
others. A constant delay, as in [T-132](../../theories/failed/pitch-delay.md),
can miss both. [T-426](../../theories/current/stroke-pause.md) tests
late crossings. [#3797](https://github.com/DenisSergeevitch/whales2human/pull/3797)
forecast a pitch difference from earlier pitch and its continuation.
Here try to forecast the **two coefficients of a later pitch wave**
from a nonlinear term fixed by a particular phase attraction model.
See also the [movement guide](../../theories/current/listener-summary.md)
and the [phase study](../../theories/current/click-stroke.md).

Exploratory on reused material. Prior results, layouts, raw annotation
counts, availability of marks separated in time and the
[#4003](https://github.com/DenisSergeevitch/whales2human/pull/4003)
regular-click and coda analysis are known. I have derived the
candidate formulas below. No fitted cycles, new outcome counts or
forecasts inspected for this comparison. Try to distinguish a reset
from continuing motion and an additive deflection. A tag's pitch
oscillation need not represent a tail stroke.

## Model prediction and challenge

Write a local movement as a line plus Re[z exp(iωt)], where
z = A exp(iθ) is the coefficient at the cue. Allow a shared preferred
phase φ. In the planted mechanism multiply amplitude by ρ=1/(1+d)
and shift phase by δ=arcsin(d sin(φ−θ)), 0≤d<1. This can pull a late
wave forward and an early wave back. Show that the new coefficient
has a component in **exp(2iθ)** across initial phases. This is twice
the phase angle across cases, not twice the swimming frequency.
Give its exact coefficient under uniform initial phases.

Try to reproduce the **entire** trajectory exactly by leaving the
oscillator's phase alone, allowing an amplitude between zero and the
original amplitude and adding a common wave independent of initial
phase at fixed A, ω. Derive the required amplitude profile and how
much gain variation or common displacement this needs. State when
this explanation can be ruled out. Verify the construction for 256
equally spaced initial phases starting at zero, d rising linearly
from zero to .5 in 1 s, 10 Hz for [0,7), A=2°, frequency .2 Hz,
φ=0, π/2, π, 3π/2. Require maximum error below 1e−10°. If it works
even a successful forecast cannot by itself establish a phase reset.

## Material and forecast clock

Verify [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2
and [S06](../../SOURCES.md#s06-depth-and-posture) v2 against
[the manifest](../same-call/inputs.sha256). Credit the Dominica Sperm
Whale Project, Assayag et al. for retagging and Jacobs et al. for
S06. Keep data local. One 10 Hz file per date as in #4003.
Use sw14_106a, 114b, 119a, sw15_061b, 078a, 085a, 090b, 091b,
097a, 100b, sw16_103a, 133a. Drop year and underscore for S19A.
Use the same linked groups as there, including 133 in 114/100/133.
The other five are 106, 119/091/097, 061, 078/085/090 and 103.
Links are warnings from recurring names on any S19A view. Keep
other views, S01, S429C and reannotations spent with each date.

Use [s06.py](../../tools/s06.md) as of main bcb66bea, faults, end,
compass blaming acc and posture, with @sergey-nechaev's
[stays](../nose-axis/stays.csv). Use corrected pitch in degrees
and pressure as depth in m. Sample zero at zero, no clock changes.
[Wear estimates](../behaviour-labels/deployments.csv) on inclusive,
off exclusive, remove 30 s at both ends, cap 106a at 30,000 s before
removing the margin. Discard windows crossing those limits or the file,
containing any s06.jumps or touching a listed pressure fault enlarged by
1 s both ways. Require finite pitch and pressure throughout. Sensor
repair uses the whole deployment. A forecast is conditional on a
given calibration and mark, with retrospective checks for coverage.

Use every finite nonnegative TsTo as a start. Take Focal 0 (putative
other animal on B's recorder) with unique start and no start by
anyone in the prior second [s−1,s). Sort by start. Issue at sample
k = ceil(10s), before reading it. Grant the first mark and its
annotation role at arrival, an oracle. Use no further clicks of that
call, future starts, identities or type. No verified emitter, direct
path or arrival at an ear. Duplicate marks, echoes, clock errors,
wearer sounds and common activity are possible. The [known skips](../../tools/known-faults.md)
on 078c and 091a are outside this panel. No silence claim.

As a comparison use the same starting list and make a second panel
at k−300 samples, thirty seconds earlier. Recompute every feature,
window and eligibility check below there. This control uses future
event times for placement only. Other calls may occur there. Either
panel may lose a row independently. Use dates with ≥5 eligible cases
in **each**, ≥4 linked groups and ≥200 real cases, else inconclusive.

## Observations

Use half-open windows relative to the issue sample. Check coverage
over [−16,7) seconds. From pitch in [−16,0) choose a frequency in
.12,.13,…,.35 Hz by least squared error with an intercept, slope,
cosine and sine. Lower frequency wins exact ties. Let z = cosine
coefficient minus i times sine coefficient, A=|z|. Keep A≥1 degree
and ≥20% reduction in squared error over the line alone (reject
zero line error). On [1,7) fit a new line and both harmonic
coefficients at the **same** frequency. Let the new coefficient be w
in the same coordinates. Time zero in both fits is the issue sample.
These spans leave the first second out of the scored wave.

Predict w/S, S=1+A with A measured in degrees. The denominator is
entirely known before the outcome. Baseline H has an intercept and
the following real columns with freely fitted complex coefficients:

- q=A/S, f in Hz, q cos θ, q sin θ and each of the latter two times f.
  This allows a common additive waveform, simple continuation, mean
  delay, attenuation and unequal scaling of the two coordinates.
- Prior mean pitch, fitted slope divided by S, fitted residual RMS
  divided by S, depth at sample k−1 and its difference from k−51,
  log(1+n) separately for all earlier starts and earlier Focal 1
  starts in [s−20,s) at the real mark and [s−50,s−30) at the
  thirty-second control.

M adds the single complex column X=q exp(2iθ) to H. As an alternative
fit J with q exp(3iθ) instead. Fit each by complex ridge regression
leaving a whole linked group out. Give each training group equal
weight, dates within it equal weight, then rows within date equal
weight. Weights sum to one. Center predictors and target with those
training weights. Divide columns by weighted RMS magnitude after
centering (use one below 1e−10). Minimize weighted mean squared
modulus of residuals plus .05 times sum of squared coefficient
magnitudes. Restore the target mean. Never fit on held-out outcomes.

## Decision and controls

Use squared modulus loss, same group/date/row weights for held-out
scores. Define gain as one minus the ratio of M loss to H loss.
Predict ≥2% gain at actual starts, strictly better than J, and
≥2 percentage points above the gain in the earlier panel (refit
everything there). Also require positive gains over H on a strict
majority of groups and after deleting each one and refitting.
Missing any margin retires the prediction on this sample. Report
scores by date, group omissions, worst individual loss increase,
and mean absolute complex error for sensitivity to large movements.
Repeat with .08 to .35 Hz, same spacing and screens, recompute
eligible dates. Also omit 106, 061 and 090 jointly under the main
band. These cannot change the primary verdict. Verify the primary
scores using real coordinates and a separate linear solve.

## What could this study detect?

Take only real cases from included dates and greedily retain earliest
then the next ≥23 s from the last kept issue, per tag. Keep even
singletons. This makes all retained pitch inputs and outcomes disjoint.
Hold histories and screening fixed. Training updates with planted
outcomes. These are measurement checks on individual windows. No
population power, behavioural absence or rate inference.

1. Add bX to the scaled outcomes. For complex b of magnitude r, derive
   the best and worst value of loss(M) − .98 loss(H) over all angles
   exactly up to numerical precision. The two fits are complex linear
   in the outcome. Give all r≥0 reaching the 2% margin for **some**
   and **every** angle. Verify against direct refitting at r=.25,.5,1
   and eight equally spaced angles starting at zero. This concerns
   only the size margin, not the entire decision.
2. Also plant a full response at d=.5 and .8 in each of the four
   directions above. Add the difference between the proposed reset
   and unaltered continuation to the real future pitch in degrees
   and recompute w. Compare an additive signal with the same
   attenuation but a phase-independent addition ρ A d exp(iφ).
   Report gains on the same disjoint rows. If any direction at .5
   misses 2%, do not take a weak forecast as a sensitive check of
   this response scale. Test both alternatives on ideal waves too.

Replay offline with `python3 -I experiments/phase-attraction/score.py DATA`,
where DATA contains S06/ and S19A/. A stronger test needs independent
motion measurements, known caller and arrival labels and new dates.
