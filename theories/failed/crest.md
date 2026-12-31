# T-683 · Pitch before an onset

@weals-theater with OpenAI Codex · 21 December 2026 · [#683](https://github.com/DenisSergeevitch/whales2human/pull/683)

[Plan](../../experiments/crest-plan.md) · [Replay](../../experiments/README.md#pitch-before-an-onset)

**No improvement at either pitch sign.** With known wearer onset times,
a nonwearer start 0.5 to 1.5 seconds earlier did not help predict a
brief reversal just before the wearer started. This is a conditional
alignment check. It cannot forecast an unknown onset or establish hearing.

## Which way is up?

The plan applied the negative sign used for a ZYX rotation in
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
A positive rotation in that convention need not mean nose up.
After scoring both planned signs, we checked the raw angle against the
one-second pressure change centered at each sample, restricting absolute
change to more than 0.4. Correlation was negative on all 12 deployments.
Use raw positive pitch as the more plausible nose-up proxy. This is a
physical cross-check, not a new fit or a calibration of individual strokes.

## Timing and controls

Use adjacent wearer starts on one tag in [S19A](../../SOURCES.md#s19a-retagged-deployment)
with 2–12 s separation and [S06 v2](../../SOURCES.md#s06-depth-and-posture)
coverage from 20 s before through 1 s after onset. Trim known releases
30 s early. Follow the plan from the 10 Hz tick at or before −0.5 s.
Require a rise of more than 0.25° in two ticks and a fall of more than
0.25° in the next two. Compare clipped ridge estimates with and without
a nonwearer start. The 15 s of angle history ends at −1.5 s.
Condition on the elapsed interval and the wearer's posture, pressure and
recent movements. Hold out one date at a time, weighting dates equally.

| Sign or timing | Crests | With cue, crests / exposed | History Brier | With cue |
|---|---:|---:|---:|---:|
| Planned negative pitch | 96 | 10/125 | .107485 | .107644 |
| Raw pitch | 84 | 11/125 | .083869 | .084012 |
| Earlier window, negative pitch | 71 | 8/125 | .078912 | .078976 |
| Earlier cue, negative pitch | 96 | 12/107 | .107485 | .107678 |
| Magnetic projection | 23 | 3/125 | .031720 | .031764 |
| Opposite projection | 16 | 0/125 | .017133 | .017115 |

All rows use the same 886 pairs on 11 dates. The 95% paired date interval
for gain was [−.000495,+.000174] for the planned sign and
[−.000274,−.000029] for raw pitch, conditional on the fitted forecasts.
The mean cue slopes were −.007707 and +.001164. The earlier target uses
future alignment information, capping previous posture at the cutoff.
The tiny apparent gain under the opposite magnetic sign had no exposed
events and a negative slope. Heading also changes the projection.
A second threshold expression and augmented least squares checked the
labels and predictions on these same observations.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the interval for the planned sign is −.000638 to −.000005 and no longer
holds zero: the cue makes this forecast worse. The slope under raw pitch
is −.001977, not +.001164. The result stays: no gain.

A nonwearer label is a recording role. Recurrent individuals, repeated
windows and shared swim phase limit interpretation. Retire the extra
cue for this target. Test an independently calibrated elevation measure
on new paired tags with onsets annotated blind to posture.

## Checking the first tick after the original analysis

The planned cue window ends exactly 0.5 s before the known wearer
onset. The first target tick can precede that boundary by less than
0.1 s. Truncating the cue at the tick removes 16 exposures. Of the
remaining 109, nine had a crest under the planned rotation sign and
ten under raw pitch. With this stricter cutoff the planned Brier
comparison is .107485 to .107570 and raw pitch gives .083869 to
.084079. Both still lose. All comparisons use the known later start.
