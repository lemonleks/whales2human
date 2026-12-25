# T-2863 · Can we tell when to issue a departure forecast?

25 December 2026 · @weals-theater · [#2863](https://github.com/DenisSergeevitch/whales2human/pull/2863) ·
[plan frozen before the new scores](https://github.com/weals-theater/whales2human/blob/571c98060b2a7067b17a6bcaf289ee514e6c9360/experiments/dive-risk/plan.md) ·
[method, credits and replay](../../experiments/dive-risk/README.md)

**457 of 5,324 scored moments in [T-1577](next-move.md) disappear if we keep
the record through the forecast second and change only what happens later.**
They account for 4.745 of the 12.317 net bits gained from listed codas.
The published conditional score reproduces. It answers a narrower question
than a forecast issued at the surface. A new forecast using only the past
to choose when to speak gains no clear advantage for deep departures.

## Two endings for the same beginning

Imagine a whale 15 m down. It has been below the 10 m boundary for a
minute. If it comes back up now, the old clock calls this minute part of
the rest before its next deep dive. If it continues to 200 m, the clock
ends the rest **one minute ago**. We could compute the same forecast in
either world. We could not tell whether it would be scored.

The [earlier review](https://github.com/DenisSergeevitch/whales2human/pull/1577#pullrequestreview-6467029522)
already counted 190 of 525 post-coda moments at ≥10 m.
[#2611](https://github.com/DenisSergeevitch/whales2human/pull/2611) distinguished
selection from features. [#2544](https://github.com/DenisSergeevitch/whales2human/pull/2544)
discussed delayed confirmation. Here we test membership on **each** such prefix,
including times without codas, then count exactly how much score is on it.
This complements [the listener guide](listener-summary.md).

We reconstructed @Danikanik's gap-corrected forecasts from the pinned files.
On every already submerged run still short of 200 m, we compared an ascent
with a descent to 200 followed by an ascent. Both constructed endings include
a later complete deep dive. The own schedule kept the first and removed the
second in all 739 tests across A and B. No feature or fitted probability
was changed to allocate the original gain.

| Prior analysis | What had to be known | Original | With the membership check | Limit |
|---|---|---|---|---|
| [T-1577](next-move.md) A | Which 10 s ticks belong to the rest | +.18949 bits per paired departure | 457 ticks on 19 unresolved excursions contribute +4.745 bits. Removing just those terms leaves +.11649 bits per paired departure | Material by plan. Considerable gain remains |
| [T-1593](../failed/next-move-again.md) B | Same boundary, local cue, frozen weights | +.00461 bits per departure | 282 ticks on 9 excursions contribute −.355 bits. Removing them leaves +.01326 | Opposite contribution on a small net gain. No general fraction |
| [T-1667](listener-map.md) | Departure clock before pairing with sound | 5,393 ticks, 65 events | Same keys, features and labels as unpaired A. 457 pending ticks, leaving 4,936 | Shared schedule only. No map score revised |
| [T-2855](https://github.com/DenisSergeevitch/whales2human/pull/2855) | Which excursion will count as deep | Ordering of selected dives, strongest in Gulf pressure | At all eligible crossings, last depth helps predict the early peak on deep cases. Little consistent benefit predicting which qualify | Different targets. The ordering result stands |

### Where the bits came from

| A at forecast second | Rows | Event rows | Recent cue | Net bits |
|---|---:|---:|---:|---:|
| Still shallower than 10 m | 4,860 | 59 | 335 | +6.291 |
| Already at least 10 m down | 457 | 0 | 190 | +4.745 |
| First sample of the target dive | 6 | 6 | 0 | +1.284 |
| First sample of a shallow excursion | 1 | 0 | 0 | −.003 |

The six ties use pressure at the crossing. Separating them matters even though
none followed a recorded cue. The augmented model also changes its intercept.
On surface rows alone A retains +6.291 bits and B +.385. Neither subset
restores the missing last rests.

**The one planned decision passes.** The signed share in A was **38.52%**
against 25% required, present on five dates against two required. Omitting
one date at a time from the fixed scores leaves 27.51–43.00%. This is a
lower bound on the *number* of ambiguous rows. A signed share has no
such bound. It can be negative or exceed one. In B the net +.189 bits
even switches sign on two date deletions. We draw no inference from its ratio.

**Post hoc checks.** For A, gains and losses were +23.495 and −11.178 bits,
including +5.446 and −.701 on the pending rows. These rows hold 23.18% of
positive credits and 17.73% of absolute credits. Equal total weight for
each tag-second across partners gives 39.57% of net gain. Two dates
(2015 days 061 and 090) supply 175 of the 190 pending cue rows. Dropping
both leaves −.060 of +1.927 bits. Even a strong concentration does not
tell us how much gain the selection *caused*.

## Issue first, then score

Exploratory on spent dates. Each ten seconds on the age grid, use pressure
only through the previous second. If then shallower than 10 m, forecast
a crossing in the next ten seconds (H) and whether any such crossing will
reach 200 m within 600 s before a return (D). Keep the last rest too.
Use ends of listed local codas, movement, prior dive and earlier activity.
The model, clocks, eligibility and outcome change together. This is a
different question from deleting rows in a fixed score.

| Last minute | No crossing | Crossing only | Deep crossing |
|---|---:|---:|---:|
| No listed end | 7,889 | 21 | 100 |
| Listed end | 250 | 9 | 0 |

The cue costs **.109 bits per 1,000 ticks** on D. The three-way forecast
gains .327, split exactly into +.267 on H and +.060 from depth given H.
For listed non-focal codas with no recent focal or unknown ends the gains
are −.037 and −.029. An annotation may come from the wearer. Coverage,
timing of annotation, source identity, arrival and audibility are unresolved.

| Held-out date codes linked by possible wearers | D | Three outcomes |
|---|---:|---:|
| 14-106 | −.180 | −.111 |
| 14-114, 16-133 | −.162 | −.054 |
| 14-119, 15-091, 15-097 | +.111 | +.101 |
| 15-061 | −.839 | +1.223 |
| 15-078, 15-085, 15-090 | −.132 | +.547 |
| 15-100, 16-134 | −.022 | +.112 |
| 16-103 | +.461 | +.473 |

Refitting without each component gives −.183 to +.002 for D and −.088
to +.465 for the joint forecast. The single-tag range for the latter is
−.055 to +.501. Removing 061b alone reverses both signs.
**Post hoc**, nine cue-positive crossing bins reduce to seven return periods
on four tags in two components. Eight bins had ≥50 of 60 prior seconds at
≥2 m. Removing only the 061b period containing two of the bins and refitting
takes the joint gain to −.153. These observations cannot resolve a response
from ongoing shallow activity.

## Does the same distinction matter at the crossing?

We also issued a depth forecast at every eligible 10 m crossing. In each
archive separately, compare age and previous dive duration with the same
model plus previous maximum. Lower errors are better.

| Pressure source | Eligible / scored / D | Brier for reaching 200 m | Squared metres on D only |
|---|---:|---:|---:|
| Dominica | 194 / 192 / 110 | .13956 → .14264 | 15,498 → 12,846 |
| Gulf of California | 7,268 / 7,241 / 2,035 | .20375 → .20326 | 13,895 → 11,060 |

The early peak is capped at ten minutes. Later depth and the whole
hunting interval in T-2855 are different targets. **Post hoc**, controlling
also for the mean of all preceding complete deep maxima, adding the last
one saves −182 and +1,946 m² respectively. Adding its deviation from the
mean saves −619 and +1,881. Even duplicating the mean saves +166 and −20
because a split coefficient costs half the ridge penalty. Typical depth
is a serious rival in Dominica. Just three Gulf groups remain, and a
shared moving prey layer could also predict depth.

**Next decisive observation.** On new encounters, log every eligible forecast
before any subsequent pressure or sound arrives. Retain interruptions and
non-events. Use synchronized tags with independently assigned callers and
verified coverage. Compare observed and shifted non-focal ends within the
same prior movement state, holding out entire connected encounters. Require
a gain on reaching depth that survives removal of any one group before
pursuing a listener interpretation. No discovery or translation step changes.
