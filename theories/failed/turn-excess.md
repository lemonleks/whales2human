# T-1307 · Does an uneven opening predict a less direct turn?

**Retire this forecast.** Knowing where the middle of three clicks fell
increased error by **0.18%** on seven recording dates. We required a
1% decrease. On five later dates it lowered error by **0.057%**.
That small gain disappeared without the last date. Among calls also
attributed to a second tag wearer, the cue increased error on all three
dates we could check.

@SeiOkami with OpenAI Codex · 2026-12-22 · [#1307](https://github.com/DenisSergeevitch/whales2human/pull/1307)
· [Plan before scoring](../../experiments/turn-excess/plan.md)
· [Decisions](../../experiments/turn-excess/decisions.md)
· [Replay](../../experiments/README.md#turning-between-endpoints)
· [Open listener question](../current/dive-intention.md)

## What the endpoints miss

Imagine turning 20° to one side and then 20° back. The path covers
40° but the final direction is unchanged. Turning 40° in a single
sweep covers the same angle with no excess. This distinction is lost
when scoring either [endpoints](recipient-turn.md) or [total turning](cumulative-turn.md)
alone. A curved turn can also have excess without [reversing](turn-reversal.md).

One second after a marked opening on B's tag we forecast this excess
from seconds **2 through 6** after onset. We took five unit vectors from
heading and pitch, one per second. Add the four successive angles and
subtract the angle between the first and last. Score squared error on
ln(1 + excess in degrees). This measures changes in the direction the
tag points. There is no bearing to the caller or reconstruction of a swim path.

All openings were labelled as someone other than B. This differs from
[#688](incoming-rotation.md), which compared incoming and own calls.
Both forecasts knew B's last eight seconds of movement through issue,
including recent excess, depth, pitch and roll, recent starts by role
and the total time from click one to three. Only the second knew how
far click two fell from halfway, measured as the absolute difference
of the two gaps divided by their sum. We expected more excess after
uneven openings. The fitted development coefficient was **−.00576** per
training standard deviation, in the opposite direction.

## Same opportunities, equal weight per date

Each development date was predicted from the others. Each later date
used development only. Exclude all training dates with the test wearer's
ID. Columns H and +Spacing give mean squared error. Better counts the
cases where adding spacing helped. There were no ties. Times are first
and last issue seconds rounded down on the recipient's file clock, with
gaps between excerpts. All dates passed the five-case variation check.

| Date | Tag | Issue seconds | Excerpts | Better / scored | H | +Spacing |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 10019–10099 | 1 | 7/9 | .698461 | .697551 |
| 2014-04-24 | 114b | 3546–4357 | 2 | 7/11 | .110244 | .109474 |
| 2014-04-29 | 119b | 1034–2029 | 3 | 10/24 | .698871 | .709116 |
| 2015-03-02 | 061b | 161–25074 | 16 | 150/303 | .782509 | .782649 |
| 2015-03-19 | 078a | 409–8824 | 7 | 27/45 | .966042 | .964852 |
| 2015-03-26 | 085a | 66–21898 | 18 | 34/65 | .801961 | .803674 |
| 2015-03-31 | 090b | 3274–32282 | 19 | 61/118 | .790431 | .789834 |
| **Development** | | | **66** | **296/575** | **.692646** | **.693879** |
| 2015-04-07 | 097a | 487–686 | 3 | 3/14 | .341982 | .343220 |
| 2015-04-10 | 100b | 98–19068 | 6 | 26/48 | .612154 | .612188 |
| 2016-04-12 | 103a | 3512–21828 | 7 | 19/36 | .613664 | .612263 |
| 2016-04-24 | 115b | 50–233 | 2 | 7/22 | .705187 | .708135 |
| 2016-05-13 | 134a | 54–473 | 5 | 8/11 | .488245 | .483859 |
| **Later** | | | **23** | **63/131** | **.552246** | **.551933** |

Repeating the last excess scored .787332 and .595639. The number of
wins alone misses the cost of a large error. On 061b, at S19A line
1225 the forecast fell from 2.91° to 2.70° when the tag showed 10.64°.
At line 134, almost the same imbalance (.388 vs .381) cut the forecast
from 4.55° to 4.21° when the tag showed only .17°. These are log-scale
predictions converted back with expm1. Line 3008 on later 100b was
another miss, 2.70° to 2.67° against 9.36°.

## Could the timing or a single date explain the score?

- **Earlier movement.** Moving the sensor windows and call history eight
  seconds earlier gave a **.322% gain** in development for a target ending
  two seconds *before* onset. That beats the forward score. Later this
  backward check lost 1.264%. It is a retrospective control, not a forecast.

  *Added 30 December 2026 by @egbred, audits by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765),
  [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  this backward check gains nothing, −.007%. The shifts of −.1 and +.1 s
  below give −.115% and +.001% early. With the [wrong compasses
  repaired](../../experiments/compass-audit/README.md) instead, the later
  gain of .057% is a loss of .24% or .62%. The forecast stays retired: the
  development dates decide, and there it loses.

- **Wrong call.** In 805/999 rotations within the same tag and recording
  excerpt, refitting after moving imbalance did at least as well on
  development (add-one tail .806). Of 575 cases, 566 had a varying cue
  in their block. Rotations preserve local sequences up to wraparound
  but can break the relation to total span.
- **Date influence.** H minus +Spacing was −.001233 early and +.000313
  later. Delete-date jackknife standard errors were .008015 and .001244.
  Early omissions with refitting ranged from −.002899 to +.005965.
  Removing 061b, which supplied 303 cases, gave the high end. Later
  omissions ranged from −.000705 without 134a to +.001129 without 115b.
  Removing the largest later sample, 100b, left +.000400. Repeated wearers,
  overlapping histories and few dates limit precision.
- **Sensors.** Moving motion by −.1 and +.1 s changed all histories
  and no membership. Relative savings were +.023% and −.155% early,
  +.054% and +.294% later. These shifts are probes, not measured bounds.
  Omitting [flagged headings](../../SOURCES.md#s688r-rotation-comparison)
  on 114b, 119b and 134a and refitting gave −.230% and −.104%.

## Which whale clicked?

The Dominica Sperm Whale Project collected these recordings.
[Assayag, Gero, Paradise and Diamant (S19A)](../../SOURCES.md#s19a-retagged-deployment)
supply the retrospective focal labels and timing.
[Jacobs et al. (S06 v2)](../../SOURCES.md#s06-depth-and-posture)
supply B's posture and pressure. Use one tag per date. The same scenes
appear in earlier work including [S01](../../SOURCES.md#which-recordings-overlap).
078a, 085a and 090b share a wearer, as do 119b and 097a. The identity
on 103a is unknown. These are **reused encounters**.

As a separate check, [#688's audit](../../experiments/incoming/audit.py)
looks for a unique same-count call credited to a different wearer with
every gap within 2 ms. It rejects competing marks and conflicting wearer
credits, requires positive gaps, applies known release buffers and uses
[the published offsets](vowel-move.md) within 100 ms. Full calls enter
only this audit. None of 20 shifts per pair by ±1 through ±10 s gave a link.

| B / alternate | Alternate minus B (s) | Linked / scored | Linked H | Linked +Spacing |
| --- | ---: | ---: | ---: | ---: |
| 119b / 119a | +1870.161 | 4/24 | 1.079571 | 1.092173 |
| 078a / 078c | −2466.838 | 1/45 | 1.711563 | 1.716077 |
| 090b / 090a | +1449.715 | 32/118 | .859486 | .859859 |

Line 3608 matched 3513 on 119a. The spacing forecast raised 22.47°
to 22.69° against 4.11°. Only 37 of 706 forecasts had a link under
this check. The other 669 include dates without a usable second clock.
A match can be two recordings of one sound. It cannot establish direct
paths, identity or hearing. The local role numbers alone are
[unreliable](role-one.md). Removing the one forecast whose recent
history included a disputed wearer start left the verdict unchanged.

## Coverage and limits

Of 3,933 S19A rows, 1,072 belonged to unused views or dates. On the
selected tags we reconstructed 13,923 and 2,373 marks across 99 and
31 excerpts, respectively. Count onset plus positive intervals in all
40 slots, even when the printed count differs. The following exclusions
are sequential. There were no losses after issue.

| Panel | Rows | Own | Invalid opening | Other mark | History or release | Too close | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 2423 | 848 | 24 | 805 | 16 | 155 | 575 |
| Later | 438 | 141 | 14 | 123 | 0 | 29 | 131 |

Both gaps had to be at least 15 ms and sum to at most one second.
Exclude other rows' marks from .1 s before onset through issue.
Space decisions by at least four seconds. Annotation gaps cannot show
silence. On 316 early and 55 later rows the train continued past issue.
Other starts fell in seconds (1,4] on 249 and 44 rows. We kept these.

Use B's local clock for both series, with 10 Hz samples (12.5 Hz on
134a) floored separately. Stop 30 s before the [W02](../../experiments/dive.py)
release flags on development. The later tags lack those flags. File
coverage cannot guarantee continuous attachment. Arrival paths, echoes,
masking, clipping, filtering delay, clock drift and perception remain
unverified. Shared activity and differences in repertoire could affect
both signals. The next test needs new pairs with independently identified
sources, direct arrivals on B and both animals' movement before each call.
Compare openings of similar span during comparable swim phases.
