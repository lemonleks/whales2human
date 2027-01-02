# T-3818 | Does a short opening predict greater movement on another tag?

**Retire this forecast.** On neither date did the predicted negative
coefficient accompany lower error than both history models.
This extends [#3818](https://github.com/DenisSergeevitch/whales2human/pull/3818)
to movement. The same-train result in [#4857](https://github.com/DenisSergeevitch/whales2human/pull/4857)
motivated the direction. These are reused [S299R](../../SOURCES.md#s299r-regular-search-trains)
observations from two deployment pairs.

At B's regular train end, does a shorter first interval relative to A's
median predict higher acceleration during B's next listed regular train?
Score only immediate regular successors starting within ten minutes.
Lower absolute error in log activity is better. Slopes come from the
opposite date used to fit each model.

| Held July 2017 | Issues / distinct A trains | Own B | Both histories | Add A opening | Copy B | Slope |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 114 / 86 | .19594 | .20129 | .20098 | .28208 | +.01898 |
| 5 | 177 / 122 | .54535 | .50508 | .50595 | .25767 | -.00075 |

The cue helped 54 of 114 and 58 of 177 cases against both histories.
On July 1 it helped tag a on average and hurt b. For b at anchor 135
with a train 169, a first interval about half the median lowered the
forecast from .203 to .175 when B reached .252. At b anchor 55 a similar
opening lowered an overestimate from .394 to .352 against .053.
On July 5 both tags lost accuracy. Copying B beat all fitted models there.

## Attempts to disprove the rule

* Giving each A train equal weight kept the gain signs. Dropping any one
  A train from scoring gave gain ranges [-.000057, .000565] and
  [-.000912, -.000768]. Only two date blocks support comparison.
  Dropping either leaves no cross-date training test. Repeated anchors
  and shared dives preclude treating rows as independent trials.
* The strongest favorable comparison used the 86 and 140 issues with an
  older opening available. Recent beat older on both (.19138 vs .19328
  and .32968 vs .34650), but both fitted slopes were positive.
* On 106 and 158 matched issues forward gains were .00158 and -.00780.
  For B activity already completed before A started they were .01052
  and -.08113. July 1 failed the forward advantage. The backward fit uses
  later information and only diagnoses shared structure.
* Tightening click quality, requiring 60 seconds of age or shifting A by
  ten seconds either way each removed the July 1 saving and left July 5
  negative. All planned comparisons had at least 64 distinct A trains per date.

A and B identify tags. Focal is a field role. Summaries cannot separate
direct clicks from echoes or a shared source, verify travel time or
establish reception. B could already be responding during its anchor.
Shared dive phase and selection on continuing regular activity could
explain associations. We cannot infer silence, absence of response or
a causal effect. Next use synchronized audio and continuous acceleration
on new pairs to check direct arrivals and pre-existing movement before
scoring a fixed window regardless of the next acoustic mark.

[Plan](../../experiments/opening-motion/plan.md) and
[replay, exclusions and controls](../../experiments/opening-motion/README.md).
