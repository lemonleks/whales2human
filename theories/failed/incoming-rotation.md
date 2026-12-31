# T-688 · Does another whale's call predict a smaller turn?

**The caller label failed to improve the listener forecast.** Across five
later dates it cut average error by 0.36% for the 198 calls. That gain came
from calls attributed to the whale wearing the tag. On the 144 calls
attributed to another whale, error **rose by 0.24%**. It rose on four of
those dates and on five of seven earlier dates.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the error rises on six of the seven earlier dates. The sixth is 31 March
2015, by next to nothing (.23238 to .23241). The forecast still fails.

@ormeilu · [#688](https://github.com/DenisSergeevitch/whales2human/pull/688)
· [plan before scoring](../../experiments/incoming/plan.md)
· [decision log](../../experiments/incoming/decisions.md)
· [replay and case lists](../../experiments/README.md#incoming-calls-and-rotation)
· exploratory reuse of Dominica recordings

## What could the tag wearer do next?

An earlier [comparison with nearby moments](https://github.com/DenisSergeevitch/whales2human/pull/429)
found less rotation shortly after an incoming coda, a short series of
clicks. A similar dip came before the call. Here both groups have an
actual marked coda. We compare an opening credited to another whale
with one credited to the wearer. This changes the question from
whether a call occurred to whether its **source** helps predict motion.
It also leaves a rival explanation. Producing a call could change how
the wearer moves.

One second after the first click, forecast the wearer's net rotation
from second two to second four. A turn and return can give a small net
angle. Both models know how the wearer moved over the past eight seconds,
both groups' recent calling activity and the first two gaps. Only one
gets the source label. We kept calls whether or not a reply followed.
This differs from testing [recent entries at wearer starts](../current/entry-motion.md),
[paired turns](https://github.com/DenisSergeevitch/whales2human/pull/454)
or [two time origins in one exchange](https://github.com/DenisSergeevitch/whales2human/pull/551).

We used [Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment)
for times and labels and [Jacobs et al.'s S06](../../SOURCES.md#s06-depth-and-posture)
for depth and orientation. Error is the mean squared difference on
ln(1 + degrees per second). Lower is better. Each date gets equal weight
regardless of how many codas it contains.

## What happened on each date?

History and +Source use every retained opening. The final two columns
score those same forecasts only where the wearer was the possible
listener. The split is by recording date with known repeat wearers
excluded from training. All seven development dates and three of the
five later dates had at least five of each source, enough by plan.

| Start date | Tag | All | Incoming | History | +Source | Incoming history | Incoming +Source |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 24 | 8 | .13199 | .13779 | .08682 | .08985 |
| 2014-04-24 | 114b | 27 | 9 | .20507 | .20931 | .12171 | .12931 |
| 2014-04-29 | 119b | 36 | 23 | .48962 | .48943 | .41165 | .41299 |
| 2015-03-02 | 061b | 506 | 365 | .21910 | .21987 | .19806 | .19876 |
| 2015-03-19 | 078a | 87 | 55 | .23371 | .23409 | .19463 | .19625 |
| 2015-03-26 | 085a | 157 | 69 | .25405 | .25671 | .29123 | .29001 |
| 2015-03-31 | 090b | 147 | 126 | .23294 | .23262 | .21581 | .21549 |
| **Development** | | **984** | **655** | **.252354** | **.254260** | **.217130** | **.218953** |
| 2015-04-07 | 097a | 21 | 17 | .09426 | .09688 | .11102 | .11365 |
| 2015-04-10 | 100b | 67 | 47 | .22494 | .22418 | .22407 | .22503 |
| 2016-04-12 | 103a | 65 | 46 | .21191 | .21222 | .21203 | .21227 |
| 2016-04-24 | 115b | 27 | 23 | .25901 | .25492 | .24420 | .24271 |
| 2016-05-13 | 134a | 18 | 11 | .28413 | .28219 | .19927 | .19931 |
| **Later** | | **198** | **144** | **.214849** | **.214079** | **.198119** | **.198593** |

The source model won 478/984 and 92/198 individual comparisons, including
321/655 and 60/144 incoming ones. Simply repeating the latest two-second
rotation scored .29542 and .34026 overall, .21248 and .30330 on incoming
calls. Even repetition beat both models on incoming development calls.

**Where did the later gain come from?** After scoring, we split the
squared error saved on each date by who called, keeping the denominator
at *all* calls that day. Wearer calls contributed +.001114 and incoming
calls −.000344, giving +.000770 overall. Each incoming-only score above
divides by that day's number of incoming calls. On 115b, the only later
date with lower incoming error, there were just four wearer calls.

For example, on [S19A](../../SOURCES.md#s19a-retagged-deployment) line
2966 (header = 1), history predicted 4.39°/s, source raised it to
4.51°/s and we observed 1.95°/s. On line 3097 the adjustment helped,
from 5.97 to 6.11°/s, but both missed a 20.38°/s turn.

## Trying to disprove the forecast

- **Direction and size.** Development needed a 1% reduction. Error rose
  0.76%. The coefficient of the standardized incoming flag was +.01238,
  opposite the prediction. Even choosing a constant downward adjustment
  in hindsight could save at most 0.41% in development and 0.95% later.
  Subtracting c on incoming rows saves 2cm − c²p, where m is the date
  average of the incoming sum of (history − observed) divided by all
  calls that day and p is the mean incoming fraction. The best c ≥ 0 is
  max(0, m/p), here .04294 and .05268. This bound applies only to a
  common cut on the fixed log forecasts.
- **Date influence.** Development savings remained negative on every
  deletion and refit (−.011352 to −.000298). Removing March 2, the
  largest date, gave the largest loss. Later savings ranged from
  −.000062 without 115b to +.001619 without 097a. The date jackknife
  standard errors were .00852 and .00112. Dates are few and some
  wearers recur, so these describe instability.
- **Timing.** Rotating labels within excerpts matched or beat the
  development saving 844/999 times. Only 29 of 87 excerpts had both
  labels. Subtracting .15 log units from every incoming target, floored
  at zero, gave a 2.04% gain and 1/999 as good. That single artificial
  case shows sensitivity to a widespread change. It gives no power
  estimate for occasional responses.
- **Before the call.** Moving the sensor and history windows six seconds
  earlier raised development error 0.50%, a smaller loss than forward.
  The gaps and label are future information in this diagnostic. After
  scoring we also compared mean log rates directly. Incoming minus own
  averaged −.269 after and −.252 before. All seven dates had a lower
  mean after incoming calls, six already did before. Later the gaps
  were −.094 after and −.230 before. Within the 11 later excerpts with
  both sources, averaging excerpts then dates, the after gap reversed
  to +.070. Three dates had just one such excerpt each.

| Challenge | Development error saved | Later error saved |
| --- | ---: | ---: |
| Omit compass heading | −0.56% | +0.08% |
| Space forecasts at least 10 s apart | −1.37% | −1.03% |
| Require both opening gaps ≥15 ms | −0.77% | +0.29% |
| End motion history at onset, added after development | −0.77% | +0.26% |
| Remove 119b and 090b, added after development | −1.18% | +0.27% |
| Remove tags with compass concerns in #429, post hoc | −0.94% | +0.34% |

These are estimates of tag orientation. Heading errors, tag movement
and acceleration can affect them. Removing 114b, 119b and 134a for
[compass concerns](../../SOURCES.md#s688r-rotation-comparison)
still raised incoming error by 0.41% and 0.43%. Only two remaining
later dates met the per-source minimum.

## How sure are we that another whale called?

The prediction assumes an analyst can supply the source label at one
second. The annotations may rely on the whole call. Summing the printed
gaps afterwards showed that 348/655 and 67/144 incoming calls continued
beyond the forecast time. Four earlier and one later call continued
past +2 s. A further onset was
marked on the same tag between issue and +4 s in 308/655 and 46/144
cases. These windows can contain several calls.

A [double credit](role-one.md) can misidentify a wearer. We removed
disputed credits offline and
[checked two tags](../../experiments/incoming/audit.py) after scoring.
Of 204 incoming cases on dates with [usable offsets](vowel-move.md),
37 matched a coda credited to the other wearer, versus zero at every
offset shifted by one through ten seconds either way. There were 3 on
119b, 3 on 078a and 31 on 090b. The last two tags share a wearer.
Equal-date error was .48522 from history and .48568 with source.
The two small groups pull in opposite directions. The time offsets were
estimated from these recordings, so they cannot validate the clocks.
These links support a common recording of a sound. [Timing cannot
establish who made it](../current/pair-range.md).

**Retire this forecast.** Shared activity, the wearer's own effort and
uncertain labels remain plausible. These records cannot establish
direct paths, hearing or a causal response. A decisive next comparison
would track both whales on fresh encounters, localize callers from
independent audio and compare the same recipient's turns before and
after verified arrivals at similar phases of its swim cycle.
