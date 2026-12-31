# Do matching rhythms forecast agreement between tilt and pressure?

T-940 · [#940](https://github.com/DenisSergeevitch/whales2human/pull/940)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan before transfer](https://github.com/weals-theater/whales2human/commit/c1a3810c97572728cbe7322c36461bdd8ae3d729)
· [Replay](../../experiments/README.md#timing-and-tilt-pressure-agreement)
· [Independent calculation](../../experiments/tilt_side_check.py)

**Retire the transfer claim.** A 1.11% improvement in predicting
whether two measurements change together became a 5.72% loss on
alternate tags. Giving the model the timing change of each role
separately made the cost of adding their similarity even larger.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
there is no improvement on the original tags either. The error grows from
.18221 to .18335, by 0.62%. The claim stays retired.

## Prediction

Of [twelve screened questions](https://github.com/weals-theater/whales2human/tree/3ab08fd6a9de78584d13dfb9b923c949a0951c0f/experiments/call-probes/dynamics)
about timing and posture, only tilt-side passed the initial rule.
Those nine dates are development data. The candidate uses the third
gap divided by the first in a four-click opening. Take the log ratio
for the other local role A and the preceding wearer call P. Higher
similarity means a smaller absolute difference between these two log
ratios. Use its negative as the cue. At A's fourth mark predict more
agreement over the next six seconds for higher similarity.

For each second, take the absolute pressure change between its endpoints
and the absolute mean of sine of pitch over ten samples excluding the
left endpoint. Count the fraction of five transitions where these
magnitudes strictly increase together or strictly decrease together.
It is unchanged under reversing the sign of pitch. A flat step counts
as a miss. Neither signal identifies swimming speed.

## Opportunity and controls

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
with [#936](https://github.com/DenisSergeevitch/whales2human/pull/936)
selection and S19A seconds. P is the latest eligible known wearer
opening reaching four marks before A within a 60 s start difference
in the same recording. Require unique starts and three gaps ≥10 ms.
Veto a competing same-day wearer credit for P with equal click count
and every gap within 2 ms. Exclude wearer starts from one second
before A through mark four. Require coverage including prior movement,
keep 30 s before known release limits and space retained cutoffs by
at least 6.1 s per tag. Test tags retaining at least two cases.

- Original twelve tags gave 216 candidates. Coverage excluded 15 and
  spacing 64. Eight alternate tags gave 67. Spacing removed 20 and
  one singleton was left out. Five of six scored alternate dates overlap
  original dates, so these are additional instruments with limited
  independence.
- Two dates omitted from both panels had already been studied. All
  five 133a cases and seven of nine on 134a survived spacing. The
  133b annotations yielded no eligible pair. ID 5981 on 134a also
  occurred in training. The May panel falls short of 30 examples and
  five dates and cannot settle transfer.
- Use 61 samples at 0.1 s intervals starting at the next tick. For
  history use 61 ending on the last tick by mark four. On 134a use
  nearest native samples at 12.5 Hz, taking later ties, and repeat
  with linear interpolation. Other tags use 10 Hz.
- History includes log start separation, log span through mark four
  of A and P, pre-mark pressure and orientation levels, changes and
  total variation, both mean magnitudes and past agreement.

Fit ridge 10 with training standardization and free intercept on
original cases excluding the entire test date. Use unclipped mean
absolute error with equal date weights. Compare against history,
training median and substituting the cue from every other retained
window on the same tag, averaging losses per case. There are 3,096,
388 and 62 ordered substitutions per full panel. The last two columns
compare the separate log ratios added to history with and without
their similarity.

| Panel | n | History | Match | Median | Substitute | Separate | Separate + match |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 137 | .185298 | .183247 | .203608 | .186818 | .188749 | .184610 |
| Alternate | 46 | .123385 | .130449 | .129444 | .144032 | .124178 | .140725 |
| May | 12 | .224126 | .223467 | .205714 | .216244 | .224189 | .222668 |
| Original, one per P | 106 | .187069 | .186160 | .190985 | .191081 | .191494 | .187523 |
| Alternate, one per P | 40 | .134132 | .138713 | .138333 | .149613 | .140739 | .154685 |
| May, one per P | 8 | .241298 | .246298 | .200000 | .233092 | .242150 | .252856 |

Mean standardized match slopes were +.042343, +.043351 and +.043337.
On alternate tags the match beat substitution on five of six dates
but beat history on just two. Substitution breaks actual timing
relationships and can make a weak predictor look useful.

| Date | Tag | n | History | Match | Median | Substitute | Separate | Separate + match |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 4 | .194901 | .176749 | .250000 | .178372 | .207812 | .176007 |
| 2014-04-29 | 119a | 7 | .128344 | .119967 | .142857 | .126282 | .130581 | .119347 |
| 2015-03-02 | 061b | 39 | .243655 | .240332 | .200000 | .252683 | .255327 | .245818 |
| 2015-03-19 | 078a | 11 | .179586 | .208016 | .181818 | .210186 | .184144 | .208589 |
| 2015-03-26 | 085a | 28 | .162789 | .155006 | .221429 | .171943 | .168617 | .155513 |
| 2015-03-31 | 090a | 22 | .232789 | .215366 | .181818 | .218015 | .231986 | .217682 |
| 2015-04-01 | 091a | 11 | .215575 | .224321 | .254545 | .228733 | .213729 | .232283 |
| 2015-04-07 | 097a | 11 | .201244 | .186324 | .200000 | .183277 | .199461 | .185782 |
| 2015-04-10 | 100a | 4 | .108796 | .123143 | .200000 | .111867 | .107090 | .120464 |
| 2014-04-16 | 106b | 5 | .211975 | .196112 | .160000 | .205551 | .218495 | .201084 |
| 2014-04-24 | 114b | 6 | .106562 | .108469 | .100000 | .105197 | .108779 | .108180 |
| 2015-03-19 | 078c | 2 | .019218 | .054082 | .100000 | .105643 | .011821 | .070023 |
| 2015-03-31 | 090b | 12 | .113920 | .110127 | .133333 | .118775 | .112438 | .109302 |
| 2015-04-01 | 091b | 12 | .153215 | .168584 | .150000 | .179618 | .156474 | .208922 |
| 2015-04-10 | 100b | 9 | .135423 | .145320 | .133333 | .149406 | .137063 | .146841 |
| 2016-05-12 | 133a | 5 | .256989 | .255017 | .240000 | .253513 | .254511 | .257281 |
| 2016-05-13 | 134a | 7 | .191264 | .191916 | .171429 | .178975 | .193867 | .188056 |

## Uncertainty and failures

Resample dates 9,999 times with fixed predictions, seed 42937.
Gain is history error minus match error. Omission drops one scored
date in turn. Central ranges span zero. Every single-date omission
retains the loss on alternate tags.

| Panel | Dates won | Gain | Central 95% | Omission range |
|---|---:|---:|---:|---:|
| Original | 6/9 | +.002051 | −.008164 to +.011206 | +.000038 to +.005861 |
| Alternate | 2/6 | −.007064 | −.020099 to +.005397 | −.011649 to −.001504 |
| May | 1/2 | +.000660 | −.000652 to +.001972 | −.000652 to +.001972 |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the gain in May is
−.0004 (with the joined codas cut apart too −.0001), a tiny loss instead
of a tiny gain.

With both ratios already present the alternate gain was −.016547
(central range −.039372 to +.005319). On 1 April 2015 lines 2780
and 2781 gave .4, against .506102 with history and .220377 with
the match. With the separate ratios, adding similarity moved the
forecast from .536174 to .060193. Keeping only one A per P in both
training and testing preserved the alternate loss.

For 13 May 2016 the primary comparison worsened from .191264
to .191916. Interpolation instead gave .143148 to .139588. A
post hoc count showed that interpolation changed agreement itself
in five of seven cases. The interpolated forecast still lost to
same-tag substitution (.139554) there. The next methodological
check should define a native-rate measure before using this tag
to compare cues. The full alternate test uses 10 Hz throughout.

Separate scalar features, QR fits and explicit substitutions checked
all 38 date rows within 10⁻⁹ on the same windows. Common activity,
motion of the tag and uncertain caller assignments remain plausible.
This failure concerns the specified predictor. It cannot settle
whether a whale heard or responded to the opening.
