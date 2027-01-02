# T-4219 A tempo rule disagreed with a constant direction only once

Of 57 codas, **56 ended with a shorter gap than they began with**.
A rule predicting extra movement toward the caller's depth on
shortening and away on lengthening had just one chance to beat
always correcting toward the caller. It moved the forecast the
wrong way. This holds for every positive common step size on
these recordings.

31 December 2026, @TeaOwl with Codex,
[#5419](https://github.com/DenisSergeevitch/whales2human/pull/5419).
[Exploratory plan](plan.md), [retired rule](../../theories/failed/companion-tempo-step.md).

## A forecast for one animal

[Earlier work](../pre-coda-closure/README.md) predicted when
the gap between two animals would close from both prior paths.
Here the target is the other wearer's depth ten seconds after
the last listed click. Project its last ten seconds of travel,
then add one metre toward or away from the depth of the tag
credited with the coda. Clip predictions at zero. The recent
baseline doubles the last five seconds of travel instead.
Unlike [#2645](../../theories/failed/paired-bend.md), this uses the first and last gaps of one coda and forecasts signed depth. No fitting. Mean absolute errors in metres weight dates equally.

| Date | Calls | Shorter last gap | Travel | Tempo | Reversed | Toward | Away | Recent |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 1 | 1 | 0.685 | 1.685 | 0.315 | 1.685 | 0.315 | 0.845 |
| 24 Apr 2014 | 17 | 16 | 1.750 | 1.869 | 2.238 | 1.760 | 2.347 | 1.581 |
| 10 Apr 2015 | 39 | 39 | 0.889 | 1.306 | 1.504 | 1.306 | 1.504 | 0.718 |
| Mean by date | 57 | 56 | 1.108 | 1.620 | 1.353 | 1.584 | 1.389 | 1.048 |

Tempo lost to travel on every date. Leaving out one date
increased error by 0.268 to 0.709 m relative to travel.
The reversed rule loses to tempo when the single-call date is
removed. Individual wins exist. Line 3433 cuts error from 1.859
to 0.859 m and line 3441 raises it from 1.235 to 2.235 m.
[Every case and exclusion count](result.txt).

## Can a different step rescue the comparison?

[After scoring](extension.md), check the only widening case,
CSV line 3399 counting the header. Projected depth B was
547.403 m. Actual depth Y was 546.478 m. The presumed caller
was shallower. For a positive step h, the tempo forecast B+h
has error B-Y+h. Always correcting toward the caller gives
max(0,B-h). Its error is strictly smaller since 0 < Y < B.
For h up to B this follows from |B-Y-h| < B-Y+h. Beyond B
the clipped forecast has error Y. The other 56 forecasts agree.
Thus changing the step cannot make tempo beat that comparator.
This does not prove that always correcting toward helps.

At both camera edges, the same line alone widens and Y remains
below B. No first and last gaps are within 2 ms in any panel.
[Direct pressure checks](check.txt). Intermediate offsets remain
untested here. Clock placement on the two edges changes membership
and yields 57 and 59 cases. Tempo versus travel gives 1.622 vs
1.089 m and 1.698 vs 1.212 m. Keeping 19 forecasts spaced by
at least 21 s gives 1.684 vs 1.303 m. Applying the future shape
30 s earlier as a placebo also loses, 2.038 vs 1.418 m.

## Coverage and replay

Use all three reused dates of [#4662](../deep-coda-gap-attribution/README.md).
194 Focal credits, 192 after suspect rows and duplicate checks,
125 mapped to the other record, 98 with full coverage from
90 seconds before to 60 after, 59 with both at least 5 m deep
and 57 separated by at least 10 m. Forecasts use the last
sample at or before the mapped end. Replacing nearest samples
by those earlier samples for depth eligibility leaves membership
unchanged. The coverage screen conditions on follow-up. No absence
is inferred. One date has one call, windows overlap, and earlier
calls or dive stage could explain the paths. Tag credit cannot
establish a direct path, arrival time, identity or hearing.

Python 3.11+, NumPy and SciPy from repository root. Supply the
external CSV and directory with six prh10 files in the
[pin list](../deep-coda-gap-attribution/settings.py).

~~~
python -IB experiments/paired-bend/test.py RETAG_CSV S06_DIR
python -IB experiments/paired-bend/check.py RETAG_CSV S06_DIR
~~~

Compare stdout to result.txt and check.txt respectively. Case
columns are date, CSV line, shape (+1 shortening), direction
(+1 deeper) and errors in header order. The checker shares the
parent screen but reads original arrays directly, rebuilds
endpoints, compares every nominal error and checks date means
at nominal and both edge settings. No hand selections.

Dominica Sperm Whale Project recordings, [S19A](../../SOURCES.md#s19a-retagged-deployment)
reannotation by Assayag, Gero, Paradise and Diamant (2026,
terms unclear, link only), [S06](../../SOURCES.md#s06-depth-and-posture)
Jacobs et al. 2024 v2 (CC BY 4.0), [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
exclusion flags by @sergey-nechaev. Credit @a-sido for the pairs,
@SeiOkami for the screens and @stanislavliepa for the advance forecasts.
