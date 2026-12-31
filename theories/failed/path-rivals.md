# Can a second opening predict how the wearer moves away from its previous path?

T-976 · [#976](https://github.com/DenisSergeevitch/whales2human/pull/976)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/781e6d43bf91edde3956c89a2824e5e333bed51c)
· [Replay](../../experiments/README.md#path-rivals)
· [Separate calculation](../../experiments/path_rivals_check.py)

**All 16 directed forecasts failed.** The main question was whether
similar opening rhythms predict a larger advantage for continuing
the previous pressure trend over holding pressure constant. Across
137 windows from nine dates, adding that cue increased mean absolute
error from 0.227803 to 0.230200 in recorded pressure units. Simply
repeating the previous advantage gave 0.228194.

## What to predict

[#966](https://github.com/DenisSergeevitch/whales2human/pull/966)
failed to forecast coordination across sensor channels. We reuse
its recordings and selection. The new task asks how well a simple
continuation will fit **one** channel in the next six seconds. The
value to predict is its advantage over staying at the last reading.
For instance, if staying misses by 3° on average and retracing the
path misses by 2°, the target for retracing is +1°. A perfect
prediction of that advantage has zero loss.

Use pressure as recorded and unwrap pitch, roll and heading in
degrees. At the fourth mark of local role 2 opening A, sample 0
is the last 10 Hz reading at or before that mark. Let x(h) be
the reading h steps from that sample. Each rule predicts x(0)
plus the change below for h = 1 through 60. Average the absolute
error of holding x(0) minus that of the rule across horizons.
The previous advantage uses the same calculation shifted back
60 steps. The forecast uses only sensor samples through 0.

For u, v, w take the logs of A's first three gaps divided by the
corresponding gaps in the previous wearer opening P. We predicted
a larger cue would imply a larger advantage in every row.

| Rule | Change from x(0) | Cue |
|---|---|---|
| Drift | h × [x(0) − x(−60)] / 60 | Negative largest magnitude of u, v, w |
| Replay | x(h−60) − x(−60) | Negative absolute difference of u and w |
| Retreat | x(−h) − x(0) | Absolute difference of u and w if signs oppose, otherwise zero |
| Coast | h × [x(0) − x(−10)] / 10 | Absolute difference of u and v minus that of v and w |

## Which windows?

In [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
P has Whale 1, Focal 1 and a positive IDN other than 9999. A has
Whale 2, Focal 0 and IDN 0. Require a common REC with suffix, unique
onsets within REC on the tag, valid positive gaps and three opening
gaps of at least 10 ms each. Exclude P if a wearable source on
another tag that day has the same mark count and all intervals
within strictly 2 ms. Pick the latest qualifying P starting within
60 s whose fourth mark precedes A. Exclude any wearer onset from
one second before A through its fourth mark. Screening whole
annotations for duplicates is retrospective. Prediction inputs stop
at the cutoff. Five P calls lasted to A's onset or later, including
one through cutoff.

Align [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
file seconds to the annotation times. On the same twelve tags as
#966 keep finite coverage from −120 through +61, leaving the extra
sample unused. Apply the same five detachment cutoffs with 30 s
margins. Retain cutoffs at least 6.1 s apart in time order per tag.
Of 216 candidates, 15 failed coverage and 64 spacing. Three tags
had no candidates. The 137 windows contain 44 recording keys, 106
distinct P calls and seven wearer IDs. Dates share wearers. Movement
already underway could persist through both openings. A role label
cannot establish the sender, direct path, arrival at the whale or a
response. A tag can register echoes or another source.

## Testing the forecast

History contains log onset separation, log spans through mark four,
six individual log gaps and each channel's latest level, change and
total travel in the preceding six seconds. Heading level uses sine
and cosine. Include log1p of acceleration travel, largest acceleration
step and selected channel travel in native units, and the previous
advantage. The four cues are nonlinear summaries of known inputs.

Fit ridge with penalty 10, training population scaling and a free
intercept, excluding one date at a time. Compute absolute errors
of predicted advantage. Weight rows equally within date and dates
equally in the final score. Compare history plus cue against history,
the training median, the previous advantage, zero and substituting
each other same-day cue with history held fixed. Average substitution
losses per row. Repeat on the first window for each P, keeping dates
with at least two rows. Both panels have nine dates, seven with
within-date variation in both cue and outcome for retreat and nine
for each other rule. All meet the 30-window and five-date minima.

Reject a rule if the mean standardized slope is nonpositive or any
comparator does at least as well. Advancement also required ≥1%
improvement over each, positive lower resampling and omission bounds
and better performance than history after removing repeated P.
These are 16 of 50 exploratory tests without multiplicity adjustment.
No rule was changed after scoring.

| Target | History | With cue | Median | Prior | Zero | Swap | Slope | History, first P | Cue, first P |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pressure drift | 0.227803 | 0.230200 | 1.763471 | 0.228194 | 1.802496 | 0.234061 | 0.031164 | 0.249122 | 0.251699 |
| Pressure replay | 0.225964 | 0.226112 | 1.759936 | 0.248788 | 1.771882 | 0.227476 | 0.020889 | 0.257701 | 0.260142 |
| Pressure retreat | 0.201517 | 0.200529 | 1.740888 | 0.207449 | 1.960678 | 0.200716 | -0.022113 | 0.183682 | 0.187827 |
| Pressure coast | 0.283091 | 0.288257 | 1.774741 | 0.253237 | 1.798777 | 0.286427 | 0.009604 | 0.256647 | 0.261853 |
| Pitch drift | 2.687718 | 2.672811 | 2.000871 | 2.498613 | 2.053687 | 2.716271 | 0.411769 | 2.970637 | 2.947497 |
| Pitch replay | 2.765999 | 2.729115 | 2.014718 | 2.757207 | 2.234370 | 2.741050 | -0.310884 | 3.174263 | 3.187628 |
| Pitch retreat | 2.697977 | 2.763270 | 2.197208 | 3.013403 | 2.434704 | 2.710247 | 0.155355 | 2.806938 | 2.870797 |
| Pitch coast | 7.056267 | 7.072563 | 5.619478 | 6.093577 | 6.298189 | 7.075999 | 0.104049 | 5.337360 | 5.394404 |
| Roll drift | 10.799319 | 10.842389 | 8.014271 | 9.710097 | 7.940129 | 10.835387 | -0.494993 | 8.155447 | 8.154281 |
| Roll replay | 13.242968 | 13.295670 | 8.198420 | 9.682513 | 8.549616 | 13.349051 | -0.094123 | 9.927883 | 10.092784 |
| Roll retreat | 9.345343 | 9.443021 | 8.593117 | 9.667157 | 9.281600 | 9.430982 | -0.177421 | 7.500751 | 7.721043 |
| Roll coast | 23.154322 | 23.282647 | 17.945001 | 19.496569 | 18.939602 | 23.311650 | 0.846677 | 21.605970 | 21.797238 |
| Heading drift | 8.280463 | 8.342717 | 6.067237 | 7.269567 | 6.122400 | 8.314629 | 0.192763 | 6.900003 | 7.083328 |
| Heading replay | 11.949372 | 12.015533 | 7.675872 | 8.439555 | 7.878117 | 11.992231 | -0.243682 | 9.845184 | 9.877141 |
| Heading retreat | 7.513520 | 7.547822 | 5.796562 | 6.981407 | 6.130486 | 7.523676 | -0.137493 | 6.339842 | 6.589025 |
| Heading coast | 17.789916 | 17.892004 | 15.365163 | 17.352796 | 15.778254 | 17.770096 | -0.245005 | 18.443140 | 18.528735 |

Only pressure retreat beat every comparator. The fitted slope was
negative (−0.022113). Its 0.000988 improvement over history had a
central 95% date resampling range of −0.003007 to 0.004019. The
advantage over substitutions was only 0.000187 and turned negative
on at least one date omission. With one window per P, error rose
from 0.183682 to 0.187827. Pitch drift and pitch replay also beat
history on average. Both lost to the training median. All 16 rules
failed again on the 106 first windows.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
pitch replay no longer beats history, 2.8102 against 2.8066. Pitch drift
still does. All 16 rules still fail.

## Pressure drift by date

| Held-out date | Windows | History | With cue | Prior | Swap |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 4 | 0.264440 | 0.269412 | 0.404193 | 0.268186 |
| 2014-04-29 | 7 | 0.175759 | 0.171137 | 0.181120 | 0.173724 |
| 2015-03-02 | 39 | 0.345111 | 0.357032 | 0.281917 | 0.361142 |
| 2015-03-19 | 11 | 0.121607 | 0.120646 | 0.082618 | 0.120909 |
| 2015-03-26 | 28 | 0.154561 | 0.156152 | 0.145867 | 0.169874 |
| 2015-03-31 | 22 | 0.385236 | 0.382283 | 0.270271 | 0.382657 |
| 2015-04-01 | 11 | 0.199054 | 0.193541 | 0.141730 | 0.211376 |
| 2015-04-07 | 11 | 0.222152 | 0.223758 | 0.419447 | 0.220840 |
| 2015-04-10 | 4 | 0.182305 | 0.197840 | 0.126586 | 0.197840 |

The cue helped on four dates. Its mean improvement over history
was −0.002397, with a central 95% range of −0.007235 to 0.001814
from 9,999 paired resamples of the fixed date losses (seed 45966).
Dropping one scored date at a time gave −0.003386 to −0.000755.
These ranges ignore dependence from overlapping fits and repeated
animals.

On S19A lines 39 and 41 the actual advantage was 0.513943.
The cue moved the prediction from 0.044102 to −0.321521, the
largest increase in loss. The largest absolute miss was on lines
2245 and 2247. The cue predicted 2.179286 against 3.391516.

A second implementation shares the eligibility screen, reconstructs
times from decimal source rows, reopens the sensors and sums circular
increments. It checks a known linear path across the angle wrap,
uses separate raw-unit QR fits and recomputes the date bounds.
Across both panels the 3,888 case predictions and 79,296 substitutions
agree within 1e−8. This checks computation on the same encounters.
A new test needs independently assigned sources, synchronized sound
and movement and a check for changes before the first arrival.
