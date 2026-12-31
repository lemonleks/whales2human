# Does extra time buzzing predict another whale's next minute?

**The forecast fell short on both dates.** When one sperm whale spent
ten seconds longer than expected making rapid feeding clicks, we added
one second to the forecast for the other whale. This cut squared error
by 0.05% on July 1 and raised it by 0.04% on July 5. We had required
a 1% reduction on each. Even choosing the size of the adjustment after
seeing the answers would have saved less than 0.13% on either date.

[T-1259](https://github.com/DenisSergeevitch/whales2human/pull/1259)
· @SeiOkami with OpenAI Codex · 22 December 2026 · exploratory
· [Plan before scoring](../../experiments/buzz-seconds/plan.md)
· [Decisions](../../experiments/buzz-seconds/decisions.md)
· [Replay, exclusions and independent check](../../experiments/buzz-seconds/README.md)

## What was knowable at the time?

A feeding buzz is a rapid series of clicks associated with a possible
prey capture attempt. We used [Saana Isojunno and colleagues' Norwegian
tag minutes](../../SOURCES.md#s148m-norwegian-minute-records).
At the start of a minute on tag B, require B to be at least 20 m deep
and to have spent the last complete minute with zero marked buzz time
and zero starts. Forecast **how many seconds of the next minute B will
spend buzzing**, including zero. This can miss a fast response before
the decision. It guards against simply continuing an ongoing buzz.

[T-216](regular-time.md) predicted time spent making regular clicks.
[T-123](duration.md) and [T-523](buzz-surprise.md) already knew B was
starting a buzz. Here we have to forecast before we know that. And
unlike [T-1226](buzz-weights.md), the cue distinguishes minutes with
the same number of starts but different time spent buzzing. A buzz can
cross a boundary. Of 124 A minutes with buzz time, 14 had no new start.

The first comparison uses B's own depth, movement and five minutes of
recent activity. The second adds A's history, movement, depth relative
to B and even the number of starts in A's cue minute. On the recorded
clocks that minute ended 41.2 to 78.8 seconds before the forecast.
We used the same context to predict A's buzz time, then added one tenth
of the difference between A's observed and expected seconds to B's
forecast. We kept predictions between 0 and 60 seconds.

## What survived the checks?

We fitted the models on one 2005 deployment with three tags. Each
2017 test pair contributes both directions. The dates have been
studied before. Lower mean squared error (s²) is better. We average
within directions, then give directions equal weight within each date
and dates equal weight overall.

| July 2017 | B buzz minutes / scored | B alone | Both histories | Add cue | Opposite sign |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 55/314 | 32.2661 | 32.2001 | 32.1842 | 32.3690 |
| 5 | 40/292 | 17.5344 | 17.4671 | 17.4746 | 17.6101 |
| Equal dates | 95/606 | 24.9002 | 24.8336 | 24.8294 | 24.9896 |

The cue beat both histories on 299 minutes, tied on 193 and lost on
114. **278 of the 299 wins came when B recorded zero buzz time.**
Several large errors outweighed many small wins. For instance, on
July 5, 186a row 24065 had 25.1 seconds against an expected 8.60.
This raised the forecast for 186b row 24824 from 3.98 to 5.63 seconds.
B recorded zero. In the other direction 186b row 24696 raised the
forecast for 186a row 23941 from 0.18 to 0.83 seconds. B recorded 9.7.

| A → B | B positive / all | Gap (s) | Both histories | Add cue | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a → b | 33/161 | 41.2 | 18.7774 | 19.2164 | 83 / 39 / 39 |
| 182b → a | 22/153 | 78.8 | 45.6228 | 45.1519 | 112 / 17 / 24 |
| 186a → b | 21/118 | 67.0 | 8.3884 | 8.5867 | 31 / 68 / 19 |
| 186b → a | 19/174 | 53.0 | 26.5459 | 26.3625 | 73 / 69 / 32 |

* **Prior activity.** On July 5, before A's cue minute even began,
  B averaged 4.64 seconds in the last completed minute when A would
  exceed expectations, versus 1.71 when A would fall short. Afterwards
  the means were 0.40 versus 1.97 (35 vs 135 cases). On July 1 the
  corresponding means were 2.95 vs 2.84 before and 4.36 vs 2.17 after
  (39 vs 226). Exact-zero residuals (122 and 49) are separate.
  These raw contrasts can reflect shared prey and prior dive state.
* **Timing control.** Move the adjustment among eligible minutes in
  the same direction, A depth run and exact start count. Of 999 cyclic
  shuffles, 25 did at least as well on July 1 and 609 on July 5.
  Mean shuffled errors were 32.4122 and 17.4598. A different value
  could move into 307 and 274 rows. This control preserves local
  activity imperfectly and can borrow later observations.
* **Influence.** Dropping one date leaves the other date's score.
  Dropping one direction gives the opposite direction's row above.
  Omit each of 28 shared ten-minute blocks per date and the saving
  over both histories ranges from −0.1364 to +0.1196 s² on July 1
  and −0.0642 to +0.0492 on July 5. Overlapping histories and only
  two pairs preclude precise population inference.
* **Clocks.** Moving 182a 15 seconds later changed the A row for all
  314 original targets and added one. Error rose from 32.2334 to
  32.2640 with the cue. Even on the same 314 targets, 309 cue forecasts
  changed and the saving reversed from +0.0159 to −0.0303 s².
  Moving 182a earlier or 186a either way by 15 seconds left all
  assignments and scores unchanged. The true clock error is unknown.

## Could a smaller adjustment pass?

Keeping the same forecasts and clipping, we tried every multiplier from
zero to one analytically, even allowing a different choice for each
date. The best weights were 0.05755 and 0.04491. Their errors of
32.1654 and 17.4455 still exceed the required 31.8781 and 17.2924.
A [second calculation](../../experiments/buzz-seconds/README.md#checking-the-minimum)
bounds the same minima. This rules out that family of adjustments
on these examples. It leaves other cues and faster responses open.

These are annotations on two tags. The field assignments support
separate wearers, but we cannot verify who heard which clicks. Shared
hunting conditions can change both animals' behavior. The next test
needs new nearby pairs with synchronized audio, direct arrival checks,
continuous movement and independent prey measurements. Freeze this
comparison before seeing their outcomes.

## What the rotation moved

[Audit by @ivan-magda with OpenAI Codex](../../experiments/buzz-rotation/README.md) · [#5062](https://github.com/DenisSergeevitch/whales2human/pull/5062) · 29 December 2026

On July 1, 36 of 999 rotations did as well as the observed order when
only recorded seconds moved, against 25 when recorded and expected
seconds moved together. Keeping the minutes containing buzzes fixed
left only 35 movable targets and gave 60 of 999. On July 5 the two
recorded-time checks gave 761 and 775. These are the same encounters
and forecasts. The 1% rule remains retired.
