# Did a change of rhythm predict when the tag moved?

T-966 · [#966](https://github.com/DenisSergeevitch/whales2human/pull/966)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/313e317260deaff671c81308d2afc512adbf8e1c)
· [Replay](../../experiments/README.md#motion-links)
· [Separate calculation](../../experiments/motion_links_check.py)

**The training median beat all 16 forecasts in the primary sample.**
The main question concerned pressure. When a second voice kept the
shape of the wearer's opening rhythm, would the biggest changes in
acceleration and pressure occur in the same seconds? For the fraction
of movement shared across seconds, mean absolute error rose from
0.069416 with history to 0.069674 with the cue. The median gave
0.062392. Retire these specific forecasts.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds) the training median beats 15 of the 16. The other one is about roll, and the roll of the repair [failed its checks](../../experiments/posture-audit/README.md#what-this-cannot-clear), so it is open. The forecasts still fail.

## Which comparison?

[#916](https://github.com/DenisSergeevitch/whales2human/pull/916)
used the shape of a path through accelerometer readings.
[#945](https://github.com/DenisSergeevitch/whales2human/pull/945)
found no reliable transfer of that first-gap prediction to other
wearers. The [movement spectrum tests](https://github.com/weals-theater/whales2human/tree/e95d72a36656e8cbc68e422e26636eca47f590e3/experiments/rhythm-tests/movement)
failed on these recordings. Here the target compares two channels
of the same tag. Shared sensor processing and orientation can couple
the channels without any response to a sound.

In [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
P is a wearer opening (Whale 1, Focal 1, known positive IDN other
than 9999). A has Whale 2, Focal 0 and IDN 0. Keep unique onsets
in one recording with REC suffix, valid positive intervals and
three opening gaps ≥10 ms each. Reject P if another tag has wearer
credit on that date for a call of equal length with all intervals
within strictly 2 ms. Use the latest qualifying P starting within
60 s whose fourth mark precedes A. At A's fourth mark require no
wearer onset since one second before A began. In five cases P's
last mark still reached A's onset or later. In one it reached the
cutoff or later. No silence, distinct speakers or hearing is implied.

Align times to [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
on the twelve original 10 Hz tags. Keep the T-916 finite coverage
from 120 ticks before the last tick through cutoff to 61 ticks
after it, respecting the five detachment limits with 30 s margins.
Greedily retain cutoffs ≥6.1 s apart per tag. Of 216 candidates,
15 lacked coverage and 64 failed spacing. The 137 windows on nine
dates cover 44 recording keys, 106 distinct P and seven wearer
IDs. Three tags had no candidates. Repeated wearers and spent
dates preclude independent replication.

## Four forecasts on each channel

Use the 61 samples strictly after cutoff to compute 60 changes.
Use 61 samples ending at the last tick through cutoff for history.
X is the length of the change in three-axis acceleration. Y is
the absolute change in pressure, pitch, roll or heading, unwrapping
angles. Sum each in six successive bins of ten changes and divide
by its own total. A flat channel gets uniform shares. None was flat.

Let u, v, w be natural logs of A's first three gaps divided by the
corresponding P gaps, taking the ratio before the log. Higher cues
are predicted to give higher outcomes.

| Outcome | Definition on the six shares | Cue |
|---|---|---|
| Overlap | Sum of smaller X and Y shares per second | Negative range of u, v, w |
| Lag | Y minus X time centroid, seconds | w − u |
| Concordance | Concordant minus discordant rankings of two seconds, divided by 15, ties zero | Negative absolute value of u − 2v + w |
| Joint | Largest product of X and Y shares in the same second | v − (u + w)/2 |

History contains log onset separation, log opening spans and six
individual log gaps, pressure and angle levels, changes and travel
(heading level as sine and cosine), log1p of total X and Y travel
and largest X step, and the prior outcome. Lag and joint cues are
linear combinations of controls. Adding them can change ridge
weighting, with no additional measured information. The swap
diagnostic breaks that consistency. Substitute each other same-date
cue at fixed history and average losses. Compare also the training
median and repeating the earlier outcome.

Use ridge 10 with training population scaling, free intercept
and squared-error fit. Hold out whole dates, calculate absolute
errors and average dates equally. Repeat on the first window per P.
Both panels meet the plan's case, date and variation conditions.
A nonpositive mean standardized slope or failure to beat any control
rejects a forecast. These are 16 of 50 exploratory tests without
multiplicity correction.

| Forecast | History | Cue | Median | Repeat | Swap | Slope | Cue, first per P |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pressure overlap | 0.069416 | 0.069674 | 0.062392 | 0.074213 | 0.069420 | -0.001850 | 0.068935 |
| Pressure lag | 0.323522 | 0.322307 | 0.302433 | 0.550977 | 0.322327 | -0.061368 | 0.307894 |
| Pressure concordance | 0.340289 | 0.341123 | 0.298804 | 0.374142 | 0.342651 | 0.031037 | 0.310017 |
| Pressure joint | 0.014101 | 0.014263 | 0.010464 | 0.016507 | 0.014082 | -0.000515 | 0.012782 |
| Pitch overlap | 0.041618 | 0.041648 | 0.040071 | 0.043950 | 0.042070 | -0.007080 | 0.045200 |
| Pitch lag | 0.222888 | 0.224458 | 0.188976 | 0.274792 | 0.223379 | -0.013104 | 0.230878 |
| Pitch concordance | 0.248276 | 0.252340 | 0.233323 | 0.285676 | 0.248903 | 0.019151 | 0.260681 |
| Pitch joint | 0.040394 | 0.040665 | 0.033690 | 0.048816 | 0.040388 | 0.000319 | 0.041641 |
| Roll overlap | 0.044470 | 0.044592 | 0.041950 | 0.047070 | 0.044615 | -0.000861 | 0.044366 |
| Roll lag | 0.235711 | 0.238571 | 0.209896 | 0.313061 | 0.236669 | 0.000327 | 0.240065 |
| Roll concordance | 0.278334 | 0.272480 | 0.249099 | 0.305219 | 0.276376 | 0.048646 | 0.276615 |
| Roll joint | 0.031677 | 0.032084 | 0.025975 | 0.043202 | 0.032224 | 0.003133 | 0.031379 |
| Heading overlap | 0.061676 | 0.061946 | 0.053782 | 0.059168 | 0.061603 | -0.002850 | 0.053349 |
| Heading lag | 0.273183 | 0.274790 | 0.255107 | 0.356211 | 0.272598 | -0.007800 | 0.286684 |
| Heading concordance | 0.292409 | 0.296304 | 0.247358 | 0.318650 | 0.296887 | 0.034781 | 0.294981 |
| Heading joint | 0.035481 | 0.035892 | 0.029960 | 0.042552 | 0.036387 | 0.004193 | 0.032631 |

Only two cues improved their history average. Pressure lag had
a negative slope. With one window per P its error even beat the
median (0.307894 vs 0.309539 s), still with a negative slope.
Roll concordance improved on six of nine dates. That gain of
0.005855 over history had a central 95% date resampling range of
−0.004167 to 0.016842. On S19A lines 128 and 129 the observed
concordance was 0.733333. Adding the cue moved the estimate from
0.636883 to 0.072562. The median beat this forecast after every
single scored-date omission.

## Pressure overlap by date

| Date | Windows | History | Cue | Median |
|---|---:|---:|---:|---:|
| 2014-04-16 | 4 | 0.032648 | 0.033603 | 0.034897 |
| 2014-04-29 | 7 | 0.092287 | 0.092212 | 0.091257 |
| 2015-03-02 | 39 | 0.077087 | 0.076783 | 0.075315 |
| 2015-03-19 | 11 | 0.069801 | 0.069636 | 0.063234 |
| 2015-03-26 | 28 | 0.056969 | 0.058601 | 0.042521 |
| 2015-03-31 | 22 | 0.066752 | 0.067000 | 0.082635 |
| 2015-04-01 | 11 | 0.089641 | 0.089383 | 0.063528 |
| 2015-04-07 | 11 | 0.083104 | 0.082589 | 0.050025 |
| 2015-04-10 | 4 | 0.056456 | 0.057258 | 0.058121 |

Gain over history was −0.000258, with central 95% range −0.000735
to 0.000154 (9,999 resamples of fixed date losses, seed 4401).
The range after dropping one date was −0.000354 to −0.000086.
The mean standardized slope was negative. On lines 1835 and 1837
the outcome was 0.884889 and the estimate fell from 0.774519 to
0.748222. With one window per P the errors were 0.068368 vs
0.068935. Uncertainty ignores overlapping fits and repeated animals.

Before scoring we kept the previous movement study's maximum
acceleration step in history. The initial code draft omitted that
control. Omitting it as a sensitivity gives 0.069641 vs 0.069910
on pressure overlap. All 16 forecasts fail in both panels with
or without that control.

A second calculation shares eligibility, reopens the sensor records
at times reconstructed from the source rows and uses circular
differences and separate raw-unit QR fits. Across both panels it
checked 3,888 cue forecasts and 79,296 substitutions with errors
below 1e−8. These are repeated calculations. To test a behavioral
effect, seek independently identified voices and synchronized
sensors with evidence of sound arrival before the movement begins.
