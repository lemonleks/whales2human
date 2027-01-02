# T-5386 | Does a slowing opening predict a return to an earlier tilt?

**Retire the stronger return forecast.** After five clicks attributed to
another whale, the forecast using the opening rhythm missed the next
accelerometer direction by 22.69 degrees on average, against 21.74
using movement history alone. Holding the current direction did better
than either at 20.65 degrees.

@TeaOwl with Codex, 31 December 2026, [#5386](https://github.com/DenisSergeevitch/whales2human/pull/5386).
[Plan](../../experiments/tilt-return/plan.md) and [replay](../../experiments/tilt-return/).
Exploratory reuse of [#2027](paired-posture.md) with the Dominica Sperm
Whale Project, [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture).
The earlier test asked whether B would move toward A's posture. B could
instead return to its own previous tilt, even while moving away from A's.
[This swing test](paired-swing.md) asked how much B moved.

One second after the fifth mark on B, take the direction of the mean
acceleration in the preceding second. Forecast the direction five seconds
later by moving 20% along the shorter arc toward B's direction five
seconds ago. If A's second interval exceeded its first, try 40% instead.
A fixed rotation of B's sensor axes leaves every angular error unchanged.
Actual acceleration and slipping tags can still change the readings.
This measures a direction on a tag, with no estimate of heading.

| 2015 date | Cases / slow | History | With cue | Gain | Largest possible gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 / 3 | 41.41 | 44.15 | -2.75 | 3.33 |
| March 31 | 40 / 16 | 16.95 | 17.00 | -0.06 | 0.76 |
| April 1 | 13 / 1 | 6.86 | 6.91 | -0.05 | 0.08 |
| Equal dates | 57 / 20 | 21.74 | 22.69 | -0.95 | 1.39 |

Errors and gains in degrees, rounded separately. Using 40% regardless
of opening missed by 22.95 degrees. Shifting the labels forward one
case within each B tag gave 22.06. The cue beat the unconditional
return and lost to the shifted labels. Applying it 15 seconds earlier
increased error by 2.15 degrees. The smaller loss after issue still
fails the required one-degree saving.

**Four March 19 cases determine whether the target is even reachable.**
For any outcome the saving cannot exceed the distance between forecasts,
one fifth of the previous arc on slow cases and zero otherwise. With
March 19 removed this ceiling is 0.42 degrees and actual gain is -0.053.
Omitting March 31 or April 1 leaves losses of 1.399 or 1.402 degrees.
These are sensitivity checks on three reused dates. FORK recurs on
078a and 090b per [#2027](paired-posture.md). Overlapping histories
and a repeated animal limit independence.

Only 090a improved overall, by 0.035 degrees. At S19A caller line
2360 its error fell from 2.03 to 0.70 degrees. At line 2446 on the
same tag it rose from 7.35 to 8.24. All three slow cases on March 19
lost. [Every case](../../experiments/tilt-return/output.txt) is indexed
by both source lines.

Of 245 candidate links, 107 failed role checks, four had competing
wearer matches and 11 other click counts. None of the remaining 123
used a flagged row. Spacing removed 42, the clock limit on 091a removed
14 and the single-stay requirement on 090b removed ten. No additional
sensor windows were missing. Only B needs stable attachment here.
There is no continuous audio check for echoes, competing sources,
path delay or whether B heard the call. Dive stage and stroke phase
can drive movement before and after a coda. Test a new rule on fresh
synchronized dives with verified arrivals and both rhythms per listener.
