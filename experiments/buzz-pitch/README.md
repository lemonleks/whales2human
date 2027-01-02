# Replaying a forecast of the next minute's steepness

[Verdict](../../theories/failed/buzz-pitch.md) / [Plan](plan.md) /
[Full counts, examples and refits](result.txt). T-3943, @TeaOwl with Codex.
Exploratory reuse of the six main groups in [#3943](../buzz-heading/README.md).
The parent tested heading and reported a pitch restriction. The present
forecast predicts absolute minute pitch, using the same records.

## Replay

From the repository root use Python 3.11+ with NumPy 2.5.5 and PyMuPDF
2.3 (imported by the shared reader). Download only the v1 archive to a
new external directory. No plots, R execution or manual decisions.

~~~
DATA=$(mktemp -d)
curl -fL 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$DATA/experiment_clean.RData"
python -I experiments/buzz-pitch/score.py "$DATA/experiment_clean.RData"
~~~

Expect [result.txt](result.txt). Use @dshvedov's [reader](../buzz-heading/read_tags.py)
and [screen](../buzz-heading/forecast.py) at de1a71a56ed0e4825dae81f8c20b58878a56bf90.
The reader checks SHA-256
22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9
before extracting primitive vectors. A second Codex instance independently
solved the fits with augmented least squares on the shared screen and
reproduced the primary scores and omission range. The script reflects
held-out answers and checks that both held-out forecasts stay fixed.

## What enters the forecast

Take the absolute value of the [axial mean pitch](../../theories/current/norway-heading.md)
in degrees. The original summary doubles angles before circular averaging
and halves the result. It measures steepness of the resulting body axis.
This loses the sign and can obscure changes within a minute.

Use archive clocks, two directions per pair and the fixed 199 cycle.
At B minute end t use A's last minute ending 15 to under 75 seconds
earlier. Require five consecutive audited finite histories on both tags,
latest depth at least 100 m and absolute pitch at most 60 degrees.
Keep Baseline histories with no flagged sonar in the preceding hour.
Require focal A BUZZ ends in exactly one of the last or fourth-last
minutes relative to A's cutoff. Reject near-duplicate marks on B with
both endpoints within one second. No mark does not establish silence.
Focal labels supply roles. We cannot separate direct paths and echoes
or establish travel to B. The buffer only gives time for propagation.

Of 12,227 possible decisions, 205 qualified. One older case crossed
a session boundary. All 204 remaining targets had pitch, including values
above 60 degrees. These 13 directions used 215 distinct event rows
with possible reuse. The chart-only 241b lacks comparable tabular coverage.
See the screen lines for mutually exclusive first failures by direction.

Hold all views of one deployment group together across midnight.
Predict change from B's latest steepness using ridge penalty 10, unpenalized
intercept and training-only standardization. Own includes B's turns, signed
pitch, depth and depth changes, recent and earlier buzz counts and current
and previous steepness. Context adds A's movement and steepness, relative
heading, depth difference, A counts and lag as in the parent. Clip forecasts
to 0 through 90 degrees before and after adding a quarter of A minus B
steepness. Estimate MAE within each group and average groups equally.

| Forecast on 204 minutes | MAE in degrees |
|---|---:|
| Last B | 14.6552 |
| Own | 16.4491 |
| Context | 16.7432 |
| Context plus recent step | 17.3476 |
| Step only on older ends | 17.4090 |
| Step on either | 18.0135 |
| Step toward zero on recent ends | 17.8557 |

Only 116 recent decisions change. On them error rose from 18.1596
to 19.2261. The step lost in five groups. Dropping each group in turn
and refitting left a cost of 0.2448 to 0.8260 degrees. The cost was
0.8310 and 0.4061 after rebuilding at A clock offsets of -15 and +15 s.
Refitting without a B end in its prior minute cost 0.6585 (91 grades).
Excluding overlapping marks after fitting cost 0.9175 (161 grades).

## Could this movement have started earlier?

For each recent decision, find B's last complete minute ending by
the first selected onset. From the preceding minute predict that minute
using persistence and the quarter step with the same A lag. Require
audited values. Across all 116 matched cases the step saved 0.1989
degrees before onset and cost 0.0891 at issue. This retrospective
comparison selects on later activity. It cannot establish a response.
As a post-plan sensitivity check, evaluate every breakpoint of absolute
loss for a common step fraction in [0,1] on recent rows. Breakpoints
are the endpoints, target crossings and clipping limits. The minimum
on the observed data occurs at one of these points.

## Credit and limitations

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1,
Alec Burslem, Patrick Miller and Saana Isojunno, OSF (2025),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Teloni and the 2005 field and click team and the 2017 and 2019 3S field
and acoustic teams collected the observations. The depositors supplied
the tables. Reuse the [parent audit](../buzz-heading/audit.md) of
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S164F](../../SOURCES.md#s164f-double-deployments). The 199c audio
span and 259b release are uncertain. Omitting 199 or 259 still cost
0.2448 or 0.3390 degrees. Identity on 255 remains uncertain.
No independent biological replication. Only aggregate results and
two derived examples are added.
