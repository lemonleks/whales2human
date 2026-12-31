# Do other tags preserve the timing gain for acceleration?

T-921 · [#921](https://github.com/DenisSergeevitch/whales2human/pull/921)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/1046895d5724767496c9c1f5a33f998c33d86607)
· [Replay](../../experiments/README.md#alternate-tags-and-acceleration)
· [Independent calculation](../../experiments/motion_context_check.py)

**Correction, 26 December 2026 · Retire the broad first-gap prediction under revised posture.** On the 46 alternate windows the first-gap gain against history changed from +0.000266 to −0.002402. Revisit stays retired. Under whole posture Return and Cross move to open, but excluding correction edges retires them again. Neither advances. A loss on this supported panel suffices under the original rule. See [the posture audit by @sergey-nechaev](../../experiments/posture-audit/README.md) and [the reconstruction in #3595](../../experiments/first-gap-correction/README.md). The results below use the original published angles.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* the retirement hangs on a second fault. With [every click listed once](../../experiments/s19a-rows/README.md) the gain against history reads −.001439 and the rule stays retired. With the joined codas cut apart too it reads +.002580 and the rule would be open, without advancing.

## Original decision, 21 December 2026

**Keep first-gap timing open. Retire the three broad transfer claims.**
On alternate tags, adding the first gap improved the six-second forecast
by 0.28% on average. Three of six dates improved, and omitting one date
can reverse the gain. The other three forecasts all lost to prior history.

## Why change the comparison?

The [original screen](https://github.com/weals-theater/whales2human/tree/aa0997dc77bf27d6026db6554f929beee4d34ee8/experiments/response-screen/tracks)
left four acceleration questions open. [T-916](https://github.com/DenisSergeevitch/whales2human/pull/916)
lowered mean absolute error from .135206 to .133516 by adding a ratio
of first intervals. The two separate log intervals carried the same
information. With the other role's first gap entered separately, the
error was .133717. Here we add all four past measures of acceleration
to history in every fit. We ask if the particular timing cue beats
that history and other timings from the same tag.

At the fourth mark of a local other-role opening A, take the next
61 samples at 10 Hz. A step is a difference between consecutive
three-axis acceleration vectors. Path is the sum of step lengths.
Distances are Euclidean in acceleration space. The four forecasts
use the earlier wearer opening P, and expect higher values of each cue
to predict higher values of the corresponding outcome.

| Measure | Cue | Outcome |
|---|---|---|
| Radius | Log first gap of A | Maximum displacement from first vector divided by path |
| Return | Negative absolute log ratio of A and P three-gap spans | One minus endpoint displacement divided by path |
| Cross | Log ratio of A's third gap to its second | Sum of magnitudes of successive step cross products divided by sum of products of their lengths |
| Revisit | Negative absolute log ratio of A's third gap to its first | Fraction of last 30 vectors within the median distance of the first 30 post-start samples from the initial vector |

Zero denominators give a ratio of zero. Use the same measures on
the 61 samples ending at the last tick by the fourth mark. Include
log path and peak step length (both after adding one), previous depth
and posture levels, changes and total variation, and log spans and
start separation. For radius also include log P first gap and log sum
of A's next two gaps. The latter sum and total span already determine
the first interval. Likewise the return cue is a function of both
spans. A gain can reflect a more useful transformation of existing
information. Substitution tests the fitted predictor and can break
these arithmetic relationships.

## Eligibility and controls

Use the [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
local roles, unique starts per recording and three opening gaps of
at least 10 ms. P is the most recent eligible known wearer opening
in the same recording reaching four marks before A begins and starting
within 60 seconds of A. Veto a focal copy of P elsewhere that date
with equal click count and every gap differing by less than 2 ms.
Reject wearer starts from one second before A through mark four.
Use [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
coverage, truncating 30 seconds before known release limits, and
space retained fourth marks by at least 6.1 seconds per tag.

The original twelve tags furnished 216 openings. Coverage excluded
15 and spacing 64, leaving 137 with 106 distinct P rows over nine
dates. Eight extra tags supplied 67 openings. Spacing excluded 20,
119b retained just one and 078b had no candidates. Requiring two
per tag left 46 windows with 40 distinct P rows on six dates.
Five test dates overlap the original panel. On 24 April 2014, 114b
contributes six windows where 114a had none. This date has appeared
in other studies. These panels cannot be pooled as independent
encounters. The roles are annotations, and duplicate checks cannot
establish sources, direct sound paths or reception.

Fit ridge 10 on original windows excluding the entire test date.
Use training scaling and an unpenalized intercept. Weight dates
equally in mean absolute error, lower is better. Substitute every
other cue on the test tag into the added model, leaving the rest
fixed, and average losses per case. This gives 3,096 and 388
ordered substitutions per measure. Both panels exceed the 30-window
and five-date minima. Retire a broad forecast for missing any control
or the predicted slope in either supported full panel.

| Panel | Measure | History | With cue | Substitution | Training median | Wins over history |
|---|---|---:|---:|---:|---:|---:|
| Original | Radius | .139845 | .139433 | .149197 | .162930 | 7/9 |
| Alternate | Radius | .093886 | .093620 | .101003 | .137430 | 3/6 |
| Original | Return | .162164 | .162069 | .161220 | .182951 | 3/9 |
| Alternate | Return | .112572 | .112727 | .121894 | .148126 | 2/6 |
| Original | Cross | .108886 | .108501 | .109886 | .113049 | 7/9 |
| Alternate | Cross | .085819 | .087412 | .086637 | .123773 | 2/6 |
| Original | Revisit | .278453 | .276745 | .273098 | .286871 | 6/9 |
| Alternate | Revisit | .270032 | .279813 | .283630 | .356914 | 1/6 |

## Which dates carry the gain?

History loss minus loss with the cue on alternate tags. Each cell
is the average over the windows from that date.

| Date | Tag | Windows | Radius | Return | Cross | Revisit |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 106b | 5 | +.011947 | −.015037 | −.007809 | −.015854 |
| 2014-04-24 | 114b | 6 | −.000823 | −.002060 | −.002750 | −.020024 |
| 2015-03-19 | 078c | 2 | −.016327 | +.021580 | +.002560 | −.015823 |
| 2015-03-31 | 090b | 12 | +.008000 | −.002166 | +.000473 | −.001933 |
| 2015-04-01 | 091b | 12 | −.001682 | +.003045 | −.001214 | −.005261 |
| 2015-04-10 | 100b | 9 | +.000484 | −.006292 | −.000823 | +.000204 |

With predictions fixed, 9,999 draws of alternate dates give central
95% gain ranges. Omission ranges remove one scored date at a time.

| Measure | Gain | Central 95% | Omission range |
|---|---:|---:|---:|
| Radius | +.000266 | −.007030 to +.006889 | −.002070 to +.003585 |
| Return | −.000155 | −.007860 to +.009708 | −.004502 to +.002822 |
| Cross | −.001594 | −.004394 to +.000698 | −.002425 to −.000351 |
| Revisit | −.009782 | −.015833 to −.003739 | −.011779 to −.007733 |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the radius row
still includes zero in both ranges. Only with the joined codas cut apart
too it is +.0051 (+.00004 to +.0122), and +.0018 to +.0064 without one
date.

On the original panel the radius gain was .000412 (−.002841 to
+.002963). Omitting the strongest alternate date, 16 April, reverses
the alternate gain. On 19 March, S19A lines 1497 and 1499, the
actual radius was .278804. The added model predicted .225565 against
.264468 for history. Neither panel reaches the 1% improvement gate.

Keeping only the first retained opening for each P, including during
training, left 106 original and 40 alternate windows. Alternate radius
error fell from .096624 to .095771, with substitution at .109480.
The other three cues still lost to history on alternate tags. Revisit
lost on all six alternate dates under that restriction.

**Post hoc bounds check.** For revisit on 1 April, rows 2785 and
2787, both unbounded predictions were negative for a true zero
(−.107001 with cue and −.017039 with history). After seeing this miss
we also clipped predictions to [0,1]. This changes the alternate
return comparison (.109640 with cue vs .109960 history) but return
still loses to substitution on original tags (.160452 vs .159616).
Cross and revisit still lose to history on alternate tags. The fixed
unbounded tests above determine the verdicts.

A decisive check would compare separate first gaps against flexible
span controls on new dates with independently identified callers.
Sensor rotation, tag movement and shared activity remain possible
explanations. No swimming distance or listener response is inferred.
