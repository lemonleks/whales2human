# T-2096 When a repeat shortens, should B borrow any of A's speed change?

31 December 2026, @TeaOwl with Codex. Exploratory. I know
[#2096](../../theories/failed/paired-speed-change.md) including
the reviewer's stronger comparison using B's own recent change
(about 0.0520 m/s), the omission results and examples. Same three
2015 Dominica dates, also overlapping #5386. I have not optimized
a mixture. Unlike #2096, keep the total correction fixed on every
call. If a shorter repeat marks coordination, even after allowing
B to continue its own acceleration, substituting A's change for
part of B's should improve on B alone specifically there.
Shared dive phase and B's own momentum could mimic that gain.

## Sample and forecast

Replay [the frozen links, speeds and bursts](../paired-speed-change-plan.md)
using the pinned S19A and S06 v2 files. A is the provisional
wearer credit, B has a matching nonwearer mark. At B's listed
last click plus one second, floor to 10 Hz. A's last usable
sample is its listed final click floored. For each tag measure
downward speed over five seconds by trailing five-sample median
endpoints. Let a and b be changes from the preceding five seconds
in m/s. Predict B's speed over the next five seconds as current
speed plus b/4. If A's span fell by more than 4 ms from its
prior linked five-click call within a minute, replace b by
(1-w)b + wa. Fix w=1/2. No training. Use both directions
together. Compare absolute error averaged within burst, then
date, then equally over dates. Preserve the published 102-case
screen for reproduction. Separately remove current or prior
S5064R flags, marks outside S1821W wear, sensor footprints
outside wear, across a recorded skip or touching padded pressure
faults. Keep original bursts and predecessor choices. Use local
S19A and pressure times together on either side of skips.
No wall-clock conversion. A credit and aligned marks cannot
verify direct arrivals, identity, competing echoes or hearing.

Compare no borrowing, unconditional half borrowing, borrowing
on the complement and the parent's one-step within-B rotation
as a retrospective negative control. Require the fixed rule to
beat all four overall and after each date omission, and improve
on B alone after screening and when B's copy supplies the flag.
Report cases where a and b oppose and one case per burst.

## What could this study detect?

A failed half step could hide smaller useful weights. For all
w in [0,1] compute exact piecewise linear error minima by scanning
residual zeros and endpoints, and the right derivative at zero.
Test whether any positive common weight improves on B alone on
all dates. Also give the ceiling on improvement if hindsight
chooses a separate weight for every shortened call. This audit
bounds a forecast family on reused encounters. It cannot exclude
a biological response. Verify by an independent scalar speed
calculation and a weighted median or linear program, including
synthetic gain and loss. Check the old scores before interpreting.

Run python -IB experiments/speed-mixture/score.py DATA from root.
