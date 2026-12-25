# Did an adult's clicks predict contact with a calf?

**Adding adult clicks made the forecast worse for both test calves.**
A new rubbing mark appeared in the next two minutes after 4 of 19
alerts. Raising the chance of contact by ten percentage points helped
on those four and hurt on the other 15. The forecast based on recent
movement and activity already overestimated how often marks would appear.

T-288 · @Waland2 with OpenAI Codex · [#288](https://github.com/DenisSergeevitch/whales2human/pull/288)
· [Plan and revisions](../../experiments/calf-contact-plan.md)
· [Run both calculations](../../experiments/README.md#calf-contact)
· [Parent question](../current/dive-intention.md)

## What happened on one dive

On Aurora's first long dive, the tag picked up loud adult echolocation
around second 2793. We made a forecast 15 seconds later. **No** rubbing
mark appeared in the next two minutes. At second 3000 a later segment
of adult clicks still qualified as recent. This time there was a mark,
about 86 seconds later. By the second forecast Aurora had already risen
roughly **100 m** over the preceding minute. On her fourth long dive,
six successive alerts from seconds 15360 to 15960 all missed.

These are readings from [Tønnesen et al., Fig. 1c](../../SOURCES.md#s-t18-tag-wearers).
Their field team interpreted rubbing sounds on a calf's tag as possible
physical contact with another whale. A mark doesn't identify who made
contact, who initiated it, or whether the caller was involved.

## From an adult to a calf

The three tagged calves were from different social units and presumed
under a year old from field sightings. These recordings let us ask what
adult clicks predict for calves. We cannot compare calf and adult recipients at the same
exposure or estimate how a response changes with age.

We used Jonah (J) as the sole reference, then predicted Riot (R) and
Aurora (A) separately. Each date counts as one encounter. The plots
and the paper's account of Aurora's ascents were known. The
[rule](https://github.com/Waland2/whales2human/commit/9338790) preceded
joining adult click periods with rubbing marks. After counting J,
we [locked the timing checks](https://github.com/Waland2/whales2human/commit/f3abcad)
before scoring both test records. This is exploratory transfer across
animals, with J last on the calendar.

| Calf and date | Adult / calf / coda paths | Yellow dots | Full windows | Excluded for recent rubbing | Alerts before → after exclusion | New marks on eligible windows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| J · 2016-05-12 | 2 / 2 / 14 | 107 | 115 | 25 | 2 → 0 | 16/90 |
| R · 2015-03-22 | 16 / 1 / 76 | 70 | 189 | 38 | 15 → 7 | 22/151 |
| A · 2016-04-24 | 19 / 49 / 17 | 41 | 138 | 20 | 14 → 12 | 11/118 |

A path is a line in the plot. Several can trace one bout. The chart
doesn't give individual click counts. A cluster of yellow dots may
indicate one continuing contact. Every 120 seconds from tag-on we checked
for a dot in the last 120 s. If clear, we forecast any dot in the next
120 s. Each chart ended with one incomplete window, excluded from scoring
(chart ends at 13967, 22866 and 16793 s). Unmarked time cannot establish
silence or absence of physical contact.

- The baseline uses depth, its one-minute change, whether deeper than
  50 m, earlier rubbing, the calf's own clicks and coda activity. Use the
  ten closest eligible windows in J. With k showing a new mark, the forecast
  is (k + 0.5)/11. We used the last depth point at or before each cutoff.
- Add .10 if a blue segment intersects the period from 120 to 15 seconds
  before the decision. The delay allows one field inspection window.
  No fitted sound effect. Both potential J alerts already had rubbing.
- The field team used a 2 ms threshold on pulse spacing **inside** clicks,
  supported by direction and level, to separate adults from the calf.
  The chart pools adults. Labels are retrospective and can use neighboring
  clicks. We timed arrivals at the tag. We cannot check raw audio for
  echoes, measure travel time to the calf's ears or establish hearing.
  We used codas only for context. Some on R may be calf calls.

## How much error did the rule add?

Brier loss is mean squared probability error. Lower is better. Compare
on the alerts, where the probabilities differ. Give each test calf equal
weight. Both cleared the [minimum counts](../../experiments/calf-contact-plan.md#disproof-and-verification).
We required a saving of at least .005 on each for a candidate.
A loss on either retires the rule.

| Alerted windows | New mark | History | Add adult clicks | Saving if one ten-minute block is removed |
| --- | ---: | ---: | ---: | ---: |
| R | 2/7 | .231110 | .247603 | −.046364 to −.000909 |
| A | 2/12 | .159091 | .202424 | −.058760 to −.025909 |
| Equal dates | | .195100 | .225014 | |

Over **all** eligible decisions the changes were .145134 → .145899
for R and .144103 → .148510 for A. A constant 16/90 from J did better
than both (.125498 and .091680). Even in hindsight the best common
nonnegative increment to history was zero, allowing for probability
caps. Rotating whole alert sequences over eligible positions within
each calf gave at least the observed saving in **5422/17818** shift
pairs. This disrupts dive phase and can move clicks across excluded
periods. It checks timing sensitivity only. The 19 alerts come from
five and six ten-minute blocks and just **two test encounters**.

### Why more marks need not mean better forecasts

Unalerted windows gave only 20/144 on R and 9/106 on A. But the mean
history estimates **on alerts** were .318 and .333, above the observed
.286 and .167. An extra .10 helps under squared loss only if the
observed fraction exceeds the mean estimate by more than .05 here.
The baseline had poor coverage. Every A alert was deeper than J's
deepest eligible observation (245.1 m).

- The nearest unalerted windows on the same calf gave **1/7** for R
  and **0/12** for A, using only six distinct controls each. At 3000 s
  Aurora's control was 146 m shallower.
- [After scoring](https://github.com/Waland2/whales2human/commit/21ccd31)
  we required equal history flags, depth within 100 m and change within
  30 m, without reuse. Across **all** largest matchings, R had seven
  pairs with **three fewer to one more** hit on alerts. A had seven
  pairs with **one more**. Five A alerts had no close control, including
  the hit at 3000 s.
- Adding .10 to J's constant rate instead saved .01159 on R and lost
  .01222 on A. Starting from each calf's own unalerted rate would save
  .01937 and .00635. That last comparison uses future outcomes. The
  failure concerns this forecast. An association with proximity remains
  possible, especially if the baseline overpredicts contact at depth.

## Did the clicks lead?

The four hits below are in seconds from tag-on. The last column checks
for a **later** blue segment at the mark, after the forecast was made.
Positive depth changes mean deeper. No later data went into the predictions.

| Calf | Decision | Earlier qualifying path begins | Depth change in minute to decision | First subsequent dot | Inside a later blue segment? |
| --- | ---: | ---: | ---: | ---: | --- |
| R | 6240 | 6134 | +9 m | 6343 | Yes |
| R | 8280 | 8200 | −4 m | 8376 | Yes |
| A | 3000 | 2821 | −100 m | 3086 | No |
| A | 5880 | 5803 | +14 m | 5987 | Yes |

Three hits coincided on the chart with renewed or continuing click
activity. Proximity during a dive could explain both. A plotting symbol
spans roughly three minutes horizontally. We used vector centers and
path endpoints. Their numerical precision cannot date actual touch.

| Challenge | R, marks / alerts and saving | A, marks / alerts and saving |
| --- | ---: | ---: |
| Grid 60 s later | 2/10, −.01545 | 1/14, −.06714 |
| 15 s after a new blue stretch | 1/5, −.01182 | 0/4, −.08727 |
| Calf clicks instead | 1/2, +.00818 | 0/23, −.08312 |
| Future blue instead | 3/8, +.00818 | 1/13, −.05965 |

Of 11 R and four A starts following 120 s free of blue, six R decisions
already had a recent dot. The one R success at 1232.8 s
was absent from the primary alerts. Changing the grid origin by each
integer second from 0 to 119 gave gains for 43 origins on R and
**none on A**. These are overlapping views. Moving blue 15 s either
way kept both primary scores. Moving yellow instead kept both
savings negative, adding one A alert at +15 s (saving −.04566).

### Can we use pressure in place of the graph?

The last depth point was up to 40 s old at A alerts. After scoring, we
[planned a check](https://github.com/Waland2/whales2human/commit/6958202)
against [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
We first aligned pressure to plotted points deeper than 10 m using the first
2400 seconds, before A's first alert, then checked the remaining points.
Mean absolute discrepancies had to stay below 5 m in both parts.

| File | Graph zero in file, s | First part | Rest |
| --- | ---: | ---: | ---: |
| J 133b | 2343.6 | 1.195 | .775 |
| A candidate 115a | 9.3 | 3.238 | **5.253** |
| A candidate 115b | 0 | 141.358 | Too short |

No A file passed. No R file appeared in the v2 listing. The signed
difference for the later part of 115a was +5.202 m. In a
[separate scale check](https://github.com/Waland2/whales2human/commit/edf7f0a)
we multiplied pressure by a factor estimated on the first part alone
(.993989 J, .992560 A). Later errors were .493 and 2.546 m. Using
these samples conditionally for both histories raised A alert loss from
.21694 to .28603 with the cue. Shifting both origins by ±1 s still lost
.06909–.07061. This cannot establish units or verify the rub labels.

**Next test.** Seek observations of new calves and older recipients at
comparable depths with the same identified adults. Verify contact independently,
measure distance and dive phase before click arrival, and calibrate on
other encounters before comparing age groups.

For another species there is a film table that names who touched whom.
In [spotted dolphins](rub-back.md) (T-2781) a touch did not clearly bring
a touch back.

[Related depth test #238](https://github.com/DenisSergeevitch/whales2human/pull/238)
reuses J's spent date. [#289](https://github.com/DenisSergeevitch/whales2human/pull/289)
and [#291](https://github.com/DenisSergeevitch/whales2human/pull/291)
study movement in overlapping dives. [#237](https://github.com/DenisSergeevitch/whales2human/pull/237)
studied filmed contact with a different newborn. No new discovery proposed.
