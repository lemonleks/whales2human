# Do the first gaps help forecast changes in recorded acceleration?

T-916 · [#916](https://github.com/DenisSergeevitch/whales2human/pull/916)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/83c2f38210f851f89d945e4b775bb58dcc70c2a7)
· [Replay](../../experiments/README.md#first-gaps-and-acceleration)
· [Second calculation](../../experiments/step_radius_check.py)

**Leave the timing forecast open. Retire the ratio interpretation.**
Adding the first-gap ratio lowered mean absolute error by 1.25%
over stronger history. Seven of nine dates improved, but the
95% range for the gain includes zero. Giving the model the two
first gaps separately produced identical predictions to numerical
precision without the ridge penalty.

## What could be known by the fourth click?

Let P be the earlier wearer series and A a local other-role series
on the tag. At A's fourth mark, compare their first intervals.
The outcome describes the next six seconds of three-axis tag
acceleration. Take 61 samples at 10 Hz starting one tick after
the last tick at or before the mark. Divide the largest Euclidean
distance from the first acceleration vector by the sum of the
60 successive distances. Use zero for a constant vector.
A high value means the vector moved mostly away from its initial
value. This dimensionless measure cannot tell us distance swum.

The [original screen](https://github.com/weals-theater/whales2human/tree/b13b2324403ef23234254f43b6678aa74f2eda45/experiments/response-screen/tracks)
used start separation, both opening spans through click four,
and six seconds of prior depth, posture and acceleration history.
Error fell from .134746 to .133215 on adding log(A₁/P₁).
Rotating the added cue gave .138448 and the training median
.162930. This was one of 50 exploratory questions on reused data.

## Does the ratio matter?

Add log P₁ and the log sum of A's next two intervals to both
models. Now log A₁ equals log(A₁/P₁) plus log P₁. The models
with the ratio or log A₁ therefore contain the same information.
Changing coordinates can change the ridge penalty. Without that
penalty the largest prediction difference across both time
windows was below 7 × 10⁻¹⁵.

Hold out whole dates and weight dates equally. Standardize on
training rows, use ridge penalty 10 and a free intercept.
For a timing check, score the six seconds ending at or before
the fourth mark and move all movement controls six seconds
earlier. The controls and this earlier target share one endpoint.
The acoustic inputs can overlap that target, making this a
retrospective check.

| Window | Stronger history | With ratio | With log A₁ | Ratio wins over history |
|---|---|---|---|---|
| Future | .135206 | .133516 | .133717 | 7/9 |
| Earlier | .119677 | .119862 | .119820 | 1/9 |

Positive gain favors adding the ratio. Resample the nine scored
dates together across comparisons 9,999 times at fixed fits.
Omissions also hold the forecasts fixed.

| Gain | Mean | Central 95% range | Omit one date |
|---|---|---|---|
| Future | +.001690 | −.000152 to +.003561 | +.001027 to +.002371 |
| Earlier | −.000185 | −.000491 to +.000072 | −.000270 to −.000060 |
| Future minus earlier | +.001875 | +.000016 to +.003729 | +.001231 to +.002578 |
| Future vs log A₁ | +.000201 | −.000870 to +.001207 | −.000155 to +.000558 |

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the range of "Future minus earlier" reaches below zero, −.001048 to
+.004636. The plan asks for a lower end above zero. The future gain
alone had missed that already and still does (−.001526, before
−.000152). So the forecast stays open, now with two conditions missed
instead of one.

The future gain exceeded the earlier gain on eight dates and the
mean standardized slope was +.048193 for the future. The future
gain itself missed the required positive lower bound. Omitting
2 March 2015, the largest date with 39 windows, left +.001431.
On 26 March 2015, S19A lines 1731 and 1732, the observed value
was .552951. Adding the ratio moved the prediction from .398621
to .351270, increasing absolute error by .047351.

## What remains unresolved

The [retagged table](../../SOURCES.md#s19a-retagged-deployment)
and [twelve sensor files](../../SOURCES.md#s06-depth-and-posture)
gave 216 possible anchors. Use unique starts and first three
gaps of at least 10 ms. P must have a known wearer, pass the
cross-tag check and reach click four before A starts in the
same recording, within 60 seconds of P starting. Exclude wearer
starts from one second before A through A's fourth mark.
Sensor coverage and 6.1 second spacing left 137 A openings on
nine dates with 106 distinct P rows. The two calculations share
the selected windows. Direct vector distances and a separate QR
solver reproduced all 90 date errors to ten decimals.

The wearer may already be moving. Tag motion, uncertain source
assignments and detection conditions can affect the measurements.
No adjustment for selection, confirmed hearing or evidence of
causation. A fresh test needs synchronized tags, independently
assigned sources and previously unused dates.
