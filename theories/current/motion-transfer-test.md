# Does it matter which pause came first?

T-936 · [#936](https://github.com/DenisSergeevitch/whales2human/pull/936)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan before scoring](https://github.com/weals-theater/whales2human/commit/d472d13598bed6fa09c69a11365d0e35d2caef37)
· [Replay](../../experiments/README.md#gap-position-and-acceleration)
· [Independent fit](../../experiments/motion_transfer_test_check.py)

**Correction, 26 December 2026 · Retire the broad first-gap prediction under revised posture.** On the 46 alternate windows the first-position fit lost to unordered history by 0.000394, the third gap by 0.002023 and the ensemble by 0.000663. The T-921 loss of 0.002402 comes from the two older fits. These are shared windows. A loss on this supported panel suffices under the original rule. See [the posture audit by @sergey-nechaev](../../experiments/posture-audit/README.md) and [the reconstruction in #3595](../../experiments/first-gap-correction/README.md). The results below use the original published angles.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* the retirement hangs on a second fault. With [every click listed once](../../experiments/s19a-rows/README.md) the least of the four comparisons reads −.002278 and the rule stays retired. With the joined codas cut apart too it reads +.001613 and the rule would be open, without advancing.

## Original decision, 21 December 2026

**Keep the first-gap question open.** When the three pauses were
already known in sorted order, identifying the first one lowered
mean absolute error by 0.62% on original tags and 1.59% on alternate
tags. On two dates excluded from both earlier panels, it helped on
12 May and hurt on 13 May 2016. Only 12 examples qualified.

## What the earlier comparison could tell us

[#916](https://github.com/DenisSergeevitch/whales2human/pull/916)
reported a 1.25% acceleration forecast gain from a first-gap ratio.
[#921](https://github.com/DenisSergeevitch/whales2human/pull/921)
strengthened movement history and tried eight other tags. Its timing
control contains log total span and log sum of the last two gaps.
Subtracting those sums in seconds gives the first gap exactly.
An apparent improvement could therefore come just from making this
nonlinear transformation available to a linear predictor.

We recover that gap and reproduce both T-921 fits. To test order
directly, drop the last-two sum. Retain the log total, add its square
and the three sorted log gaps, then identify either the first, second
or third gap in a separate model. The ensemble averages predictions
from the three models. Expect a positive slope and lower error with
the first position. This tests one representation of order. Ties,
correlations and different penalties on related predictors can affect
the comparison.

## Windows and clocks

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture).
At the fourth mark of the other local role A, forecast six seconds of
wearer acceleration. P is the most recent eligible known wearer call
in the recording reaching four marks before A and starting within 60 s.
Require unique starts, three opening gaps ≥10 ms and no wearer start
from one second before A through mark four. Exclude P if another tag
that day credits its wearer with the same click count and every gap
within 2 ms. Space retained cutoffs by at least 6.1 s per tag.
Respect prior sensor coverage limits and a 30 s release margin where
specified. Test only tags with at least two retained windows.

Twelve original tags gave 216 candidate windows, with 15 lost to
coverage and 64 to spacing. Eight alternate tags gave 67 with 20 lost
to spacing and one singleton removed. Five of the six scored alternate
dates overlap original dates. The remaining three S19A tags cover
12 and 13 May 2016, [previously studied dates](../failed/recipient-pace.md#may-12-clock-check).
They are omitted dates for this comparison only.

- On 133a all five candidates survived. Four share the same P. On
  133b none of 157 rows yielded an eligible pair. On 134a seven
  of nine survived spacing. Wearer ID 5987 on 133a was absent from
  training. ID 5981 on 134a supplied four training windows.
- Match [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
  to S19A using recording, count and every gap within 1 ms, ignoring
  starts and roles. All 52 unique 133a matches give S01 minus S19A
  of 7,446.3355 s. All 42 on 134a give zero. Use S19A unchanged.
  The last 133a forecast ends at 20,349.6 s and the last 134a forecast
  at 367.84 s, before the final depth over 20 m on both tags.
  Shared annotation clocks do not establish subsecond sensor accuracy.
- Use 61 samples at 0.1 s intervals starting on the next tick, and
  another 61 ending on the last tick at or before the cutoff. On 134a
  the native rate is 12.5 Hz. Take the nearest sample, later on ties.
  The rest use 10 Hz.
- For an additional source, the [May 2018 archive](../../SOURCES.md#s04-may-recordings)
  led to audio and annotations. The [WhaleLM appendix B.3](https://openreview.net/attachment?id=dTVvUfy2fp&name=pdf#page=14)
  describes joint measurements. We could not locate additional public
  synchronized acceleration files with matched role and click labels
  from those leads. No external replication is claimed.

## Scores

The outcome is the largest Euclidean displacement from the starting
three-axis acceleration vector divided by the sum of step lengths.
Keep the previous value and T-921 history of path, peak step,
endpoint return, consecutive cross products, revisits, depth,
orientation, timing and P's log first gap. Fit ridge 10 with training
standardization and a free intercept on original tags excluding the
entire test date. Weight dates equally. Lower absolute error is better.

| Panel | n | T-921 history | T-921 + first | Unordered | + first | + second | + third | Ensemble |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 137 | .139845 | .139433 | .141765 | .140880 | .142070 | .142082 | .141607 |
| Alternate | 46 | .093886 | .093620 | .092319 | .090852 | .092413 | .093762 | .092255 |
| May | 12 | .164898 | .161223 | .161745 | .160189 | .162766 | .162221 | .161725 |
| Original, one per P | 106 | .157659 | .156745 | .161097 | .159545 | .160884 | .161309 | .160499 |
| Alternate, one per P | 40 | .096624 | .095771 | .097323 | .093399 | .096558 | .096400 | .094686 |
| May, one per P | 8 | .163322 | .161554 | .160884 | .159576 | .162056 | .160971 | .160868 |

Standardized first-gap slopes were +.058526, +.065785 and +.066361
on the full panels. Gains versus unordered history follow. The central
95% range resamples fixed date scores 9,999 times, seed 42916. Omission
removes one scored date in turn without refitting.

| Panel | Dates won | Gain | Central 95% | Omission range |
|---|---:|---:|---:|---:|
| Original | 6/9 | +.000885 | −.001826 to +.003065 | +.000253 to +.002011 |
| Alternate | 3/6 | +.001467 | −.002753 to +.006608 | −.000697 to +.003070 |
| May | 1/2 | +.001556 | −.001221 to +.004332 | −.001221 to +.004332 |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the omissions on
the original panel give −.0002 to +.0015, so one of them turns the gain
(with the joined codas cut apart too as well). On the alternate panel
they give +.0015 to +.0042, a gain without any one date (with the joined
codas cut apart too +.0030 to +.0064, with a central range of +.0001 to
+.0106).

The first gap beat the second on only two of six alternate dates.
The mean advantage over the second was .001560 with a 95% range of
−.001762 to +.006263. The two May dates fall short of 30 windows
and five dates. Their resampling range only spans two values.

| Date | Tag | n | Unordered | + first | + second | + third | Ensemble |
|---|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 4 | .168953 | .177075 | .171283 | .175989 | .174782 |
| 2014-04-29 | 119a | 7 | .148462 | .148807 | .148873 | .149462 | .149047 |
| 2015-03-02 | 061b | 39 | .145759 | .142990 | .145693 | .144974 | .144552 |
| 2015-03-19 | 078a | 11 | .166335 | .165094 | .165997 | .166196 | .165762 |
| 2015-03-26 | 085a | 28 | .187133 | .181189 | .186181 | .184763 | .184044 |
| 2015-03-31 | 090a | 22 | .159957 | .161341 | .161967 | .157251 | .160027 |
| 2015-04-01 | 091a | 11 | .120440 | .116764 | .120379 | .119179 | .118774 |
| 2015-04-07 | 097a | 11 | .074162 | .071823 | .073867 | .077194 | .073826 |
| 2015-04-10 | 100a | 4 | .104688 | .102839 | .104388 | .103726 | .103651 |
| 2014-04-16 | 106b | 5 | .060835 | .048553 | .060703 | .053870 | .054375 |
| 2014-04-24 | 114b | 6 | .031536 | .032309 | .032014 | .033620 | .032126 |
| 2015-03-19 | 078c | 2 | .094407 | .100957 | .097058 | .102696 | .100237 |
| 2015-03-31 | 090b | 12 | .131621 | .126947 | .129534 | .136781 | .131088 |
| 2015-04-01 | 091b | 12 | .119956 | .121056 | .119889 | .120039 | .120328 |
| 2015-04-10 | 100b | 9 | .115559 | .115293 | .115278 | .115566 | .115379 |
| 2016-05-12 | 133a | 5 | .110742 | .106410 | .113898 | .110112 | .110140 |
| 2016-05-13 | 134a | 7 | .212747 | .213968 | .211634 | .214331 | .213311 |

On 13 May S19A lines 3894 and 3895 gave .129070 against .311589
with gap one and .304411 from history. On 1 April 2015 the alternate
tag's lines 2785 and 2787 gave .554108 against .666011 and .641649.
Linear interpolation on 134a still lost on 13 May (.223640 versus
.222641). Retaining only one opening per P in training and testing
preserved the split between dates. A separate implementation of
features and QR fitting agreed on all 38 date rows within 10⁻⁹ using
the same selected windows.

**Post hoc wearer check.** Removing all four 5981 examples from
training still hurt the 13 May forecast (.211990 versus .210884).
The 12 May training set was already free of the recorded wearer ID.

Both supported panels favor gap one on average. The original gain
misses 1%, both lower bounds cross zero and an alternate-date omission
reverses the ranking. Tag rotation, shared activity and uncertain
sources remain alternatives. These data establish neither hearing nor
a swimming trajectory. A decisive test needs additional synchronized
dates, independently identified roles and the same order controls.
