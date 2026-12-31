# T-4008 · Pitch after another whale's first click

**The forecast failed.** Its error rose from 1.29397 to 1.29517
across 1,048 starts. The comparison made seven seconds earlier
looked a little better. Even deliberately adding the proposed
change to 292 disjoint windows could not yield the required 2%
gain on that set.

[Result](../../theories/failed/phase-attraction.md) · [Plan](plan.md)
· [Earlier movement](earlier.md) · [Two identical traces](model.md)
· [Sensitivity and omissions](sensitivity.md)

## Replay

From the repository root, Python 3.11 or later, NumPy and SciPy.
Tested on Python 3.12.14, NumPy 2.3.5, SciPy 1.16.2. For the
matrix calculations one BLAS thread suffices.

~~~sh
python3 -I experiments/phase-attraction/score.py --ideal
python3 -I experiments/phase-attraction/score.py DATA
python3 -I experiments/phase-attraction/angles.py DATA
~~~

The first command needs only NumPy. Expect a maximum discrepancy
below 1e−10 degrees. The second rebuilds cases from the source
tables and movement files, checks regression predictions through
a second, real least-squares solve with extra penalty rows and
prints the field scores and planted changes. The third bounds
the best possible gain for a continuous range of changes. Expect
an upper bound of about .01889 with no omission. See the [plan
after the four directions](angles.md) and the [later omissions](influence.md).
Both changes concern sensitivity only.

Use DATA as a local directory with these two subdirectories.

- **S06/** contains the twelve [listed tags](plan.md#material-and-forecast-clock)
  with names such as `sw14_106aprh10.mat` from Jacobs et al.,
  [S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0.
  Use 10 Hz pitch and pressure after the [reader](../../tools/s06.md)
  repairs faults, release, compass and posture. The reader uses
  other sensor axes in these repairs.
- **S19A/** contains `dswp-2014-2016-retagged-maor-2025.csv`
  from Assayag, Gero, Paradise and Diamant,
  [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2.
  Link only. Use tag, start and focal role. The grouping was
  fixed from earlier work with the names on all views.

Both releases use Dominica Sperm Whale Project fieldwork. Check
the [T-1079 digests](../same-call/inputs.sha256) before fitting.
[score.py](score.py) also checks LF digests of the manifest,
the reader, @yesetsissenov's [wear estimates](../../SOURCES.md#s1821w-wear-estimates)
and @sergey-nechaev's [posture table](../nose-axis/stays.csv)
from [T-2647](../../discoveries/drifting-posture.md). Estimates
and corrections use the same recordings. Keep source files local.
There is no manual scoring step. A second Codex agent working
from the plan independently recovered the twelve actual and
thirty-second case counts and the two primary losses within 1e−9.

## Cases and errors

Of 3,933 annotation rows, 2,955 belong to the twelve views.
1,900 have Focal 0 and 1,393 met the unique-start and
preceding-second rule. Coverage left 1,359 at onset, 1,361
seven seconds earlier and 1,360 thirty seconds earlier. The
prior movement screen left 1,048, 1,047 and 1,032 respectively.
All dates met the five-case rule. The recorder can lose annotations
[near the surface](../../theories/current/deaf-surface.md).
[Echoes and repeated clicks](../../theories/current/second-voice.md)
can affect apparent roles. A marked start is the clock here.
We have no confirmed travel time, hearing, sender or reply.

H uses the prior wave, pitch, depth and activity. M adds the
second harmonic of initial phase, J the third instead. Predict
both components of the movement one to seven seconds later.
The score is mean squared distance in units scaled by 1+A,
where A is earlier amplitude in degrees. Each held-out group
has the same weight, then each date in it, then each row within
date. Gain in percent is 100 times one minus the ratio of losses
to H. Positive values favour the added term.

| Issue | Cases | H | M | J | M gain % | J gain % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| At mark | 1,048 | 1.29397 | 1.29517 | 1.30029 | −0.093 | −0.488 |
| 7 s earlier | 1,047 | 1.18784 | 1.18218 | 1.19277 | 0.476 | −0.416 |
| 30 s earlier | 1,032 | 1.12705 | 1.12315 | 1.13478 | 0.347 | −0.685 |
| Same marks, at mark | 743 | .95924 | .95765 | .96580 | 0.166 | −0.684 |
| Same marks, 7 s earlier | 743 | 1.23386 | 1.22183 | 1.24181 | 0.975 | −0.645 |
| Same marks, 30 s earlier | 743 | 1.25866 | 1.25605 | 1.26249 | 0.207 | −0.305 |
| Wider band at mark | 1,227 | 6.77120 | 6.77145 | 6.77911 | −0.004 | −0.117 |
| Wider band, 30 s earlier | 1,186 | 4.97413 | 4.98952 | 4.98691 | −0.309 | −0.257 |
| Drop 106, 061 and 090 | 436 | 1.63394 | 1.64006 | 1.64649 | −0.374 | −0.768 |

The seven-second control ends with the sample before the mark.
Neither earlier gain reached 2%. Both exceeded the observed gain,
also for the common rows. Those rows use later information for
inclusion. No timing advantage is evident. Widening the prior
band to .08–.35 Hz makes the shortest scored segment span as
little as .48 cycles. Separating the wave from a trend becomes
difficult. Mean absolute distance at the actual marks was .83532,
.83803 and .83726 for H, M and J in the main band. The largest
individual squared loss increase for M was on S19A line 1893
including the header, 18.64341 to 19.08259 on 085a.

## Dates and groups

Counts per date are at the mark / 7 s earlier / 30 s earlier.
All errors below use the actual mark in the main band.

| Date by tag | Counts | H | M | J | M gain % |
| --- | --- | ---: | ---: | ---: | ---: |
| 106 | 12 / 12 / 12 | 1.18011 | 1.17163 | 1.19341 | 0.719 |
| 114 | 15 / 15 / 11 | .39428 | .41091 | .41324 | −4.216 |
| 119 | 23 / 21 / 25 | .57169 | .56872 | .57459 | 0.520 |
| 061 | 423 / 428 / 449 | 1.07694 | 1.08321 | 1.07788 | −0.582 |
| 078 | 67 / 66 / 60 | 5.87495 | 5.86190 | 5.89357 | 0.222 |
| 085 | 110 / 109 / 100 | 1.00708 | 1.00776 | 1.01666 | −0.067 |
| 090 | 177 / 176 / 168 | .99197 | .98647 | .99623 | 0.554 |
| 091 | 50 / 52 / 45 | 1.79473 | 1.81295 | 1.79891 | −1.015 |
| 097 | 20 / 20 / 17 | .71344 | .69615 | .69886 | 2.423 |
| 100 | 77 / 78 / 71 | 1.24908 | 1.25626 | 1.24076 | −0.575 |
| 103 | 62 / 60 / 62 | 1.00933 | 1.01985 | 1.01540 | −1.043 |
| 133 | 12 / 10 / 12 | .89510 | .88786 | .91225 | 0.809 |

Each group was withheld intact. The final column repeats the
entire cross-validation on the remaining five groups after
dropping the indicated one.

| Linked dates | Cases | M gain here % | M gain without this group % |
| --- | ---: | ---: | ---: |
| 106 | 12 | 0.719 | −0.297 |
| 114/100/133 | 104 | −0.653 | 0.016 |
| 119/091/097 | 93 | 0.066 | −0.118 |
| 061 | 423 | −0.582 | −0.121 |
| 078/085/090 | 354 | 0.227 | −0.437 |
| 103 | 62 | −1.043 | 0.050 |

The omissions describe sensitivity to this small collection.
Within-date windows can overlap. Recurring printed names motivate
grouping and need not identify individuals. Other views and
annotations on these dates remain spent. The number of independent
encounters is unknown.
