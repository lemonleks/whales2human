# Does a break in one whale’s search clicks predict a bigger turn by another?

**The forecast failed.** As a simple comparison, count when the second
whale turned more in the next ten seconds than in the previous ten. It did so in
525 of 1,035 cases (51%) after regular clicks resumed on the first
tag and in 2,720 of 5,243 cases (52%) without that pattern.

We scored the size of the turn. Adding the cue to both whales’ recent
histories cut prediction error by **0.018%** against a required 0.5%.
All four fits predicted *less* turning after a return. On a fifth date
the cue raised error by 0.108%.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669),
[#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
the cue raises the error by 0.029% instead of cutting it by 0.018%. Two of
the four fits predict less turning after a return, not all four. Whichever
date is left out, the cue now loses, by 0.0072% at least. The forecast
still fails.

T-496 · [#496](https://github.com/DenisSergeevitch/whales2human/pull/496) ·
@Waland2 with OpenAI Codex · exploratory ·
[Plan and decisions](../../experiments/search-return/plan.md) ·
[Replay and exclusions](../../experiments/search-return/README.md)

## Two returns recorded on the same tag

On 19 March 2015 the tag on whale A recorded a long gap and then two
regular gaps. On both occasions below the model expected whale B to
turn about 21°. The extra cue lowered the forecast slightly each time.
B made a large turn in one case and barely changed direction in the
other. These are the largest loss and gain among flagged forecasts that
day, chosen after scoring. Lines count the header of
[Marques and colleagues’ click file](../../SOURCES.md#s496r-search-returns)
as one. The turning measurements come from
[Jacobs and colleagues’ tags](../../SOURCES.md#s06-depth-and-posture).

| A confirmation line (078c) | Last B mark (078a) | History | Add A return | Actual turn |
| ---: | ---: | ---: | ---: | ---: |
| 2344514 | 2299848 | 21.41° | 21.04° | 73.73° |
| 2360415 | 2320621 | 21.23° | 20.92° | 3.73° |

## What we predicted

[T-13](recipient-turn.md) tested a social call.
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
studied timing in the search records used here.
[#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
asked about vertical travel and
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480)
about alignment. Here we measure **how much B changes direction**.
Add the angle between its forward axes five seconds apart to the angle
over the next five seconds. This counts a turn and return across the
midpoint. It can miss movement between samples.

Every ten seconds, look back to a cutoff five seconds earlier. Both
whales must be at least 100 m deep with recent clicks. Flag A if a
2–20 s gap followed by two gaps of 0.2–1.5 s was confirmed in the
ten seconds ending at the cutoff. The forecast uses both animals’
earlier turns, tilt, depth, vertical speed, click tempo and return history,
plus B’s own latest flag and movement up to issue. Add A’s flag alone.
Follow B for ten seconds even if no further click is marked.

Hold out the entire date, including both directions. Fit on the other
development dates. Give dates equal weight and score squared error on
the natural log of one plus degrees turned. A positive saving means
lower error. The April comparison uses all four development dates for
training. All five dates had already been studied.

| Date | Flagged / scored | History | Add A | Saving | Forecasts improved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 184 / 1,168 | .285511 | .285382 | +0.045% | 573 |
| 2 Mar 2015 | 209 / 1,454 | .256837 | .256752 | +0.033% | 727 |
| 19 Mar 2015 | 311 / 1,774 | .294658 | .294574 | +0.028% | 886 |
| 31 Mar 2015 | 331 / 1,882 | .261731 | .261835 | −0.040% | 956 |
| **Development** | **1,035 / 6,278** | **.274684** | **.274636** | **+0.018%** | **3,142** |
| 1 Apr 2015, separate | 287 / 1,564 | .272817 | .273113 | −0.108% | 753 |

Refitting changes predictions even without the flag. Among flagged
forecasts, 531/1,035 improved in development and 139/287 in April.

## Whose movement was visible?

A shared prey layer might make both animals turn. Alternatively, the
gap may mark something already happening to A. Below are pooled median
turns on the development dates. Reversing the roles within each interval
gives the measurement for A. The first window ends before any confirming
click in the flag window. The gap itself may have started earlier.

| Animal | A return | 25–15 s before issue | Last 10 s | Next 10 s |
| --- | --- | ---: | ---: | ---: |
| A | Yes | 21.55° | 20.25° | 17.76° |
| A | No | 17.66° | 17.33° | 18.08° |
| B | Yes | 17.62° | 17.58° | 17.49° |
| B | No | 18.19° | 17.77° | 18.13° |

The clearer difference was on A **before** confirmation. Including
a whale’s own flag reduced error for that whale from .276135 to
.274684 on development dates, then increased it from .271881 to
.272817 in April. Even the self-prediction was unreliable.

## Could a useful effect be hiding?

- **Date dependence.** Removing one date and refitting changed savings
  to between −0.0069% and +0.0386%. Removing 29 April reversed the sign.
  Shifting flags among nearby forecasts for the same pair did at least
  as well 112/999 times. These are clustered observations on four dates.
- **Size and direction.** With the history forecasts fixed, the best
  uniform increase on flagged cases was zero. Even allowing a decrease
  chosen with hindsight saved only 0.012% in development. Artificially
  doubling one plus the turn on every flagged case saved 16.01% after
  refitting. That checks a large, consistent effect only.
- **Reused whales and timing.** We excluded the pair with an unverified
  second identity and kept known repeat wearers out of training.
  Adding the cue then raised error in both sets. Allowing ten seconds
  for travel instead of five also raised it in both. The April result stayed negative
  under both alternative [clock shifts](https://github.com/DenisSergeevitch/whales2human/pull/488).
  [Details and duplicate checks](../../experiments/search-return/README.md#challenges).
- **Missing clicks.** Removing up to three consecutive marks from a
  regular stretch could manufacture the flag in 3,718/5,243 unflagged
  development forecasts. This measures vulnerability to missing
  detections. It gives no estimate of how many were actually missed.

We treated each tag’s marks as its wearer’s clicks, subject to the
[checks for shared detections](../../experiments/search-return/README.md#challenges).
The tag records cannot establish who emitted each click, whether it
reached the other whale directly or whether that whale heard it.
These are regular search marks. A gap need not be silence or a feeding
event. Retire this prediction on these recordings. A decisive new test
would use synchronized pairs with continuously audited clicks, measured
arrivals and both movement histories. Compare genuine breaks with
uninterrupted trains at similar depth, range and prior turn rate.
