# T02 | Does rising recorded energy predict more movement in the frame?

@TeaOwl with Codex, 1 January 2027. Exploratory. Know
[#2548](../../theories/failed/sparring-view.md) on tempo and horizontal
position, [#2717](../../theories/current/mauritius-optical-coverage.md)
on click-dependent coverage, earlier sparring results and file schemas.
No scores for this rule seen. Beam orientation, camera movement,
previous activity and selection of visible clicks could explain a gain.

## Sample and issue

Use [S130](../../SOURCES.md#s130-mauritius-sparring), [three files](../sparring-view.sha256)
and the [#2548 plan](../sparring-view-plan.md) unchanged for ordered
Ali/Daren tracks, H0 clocks, position joins, historical endpoints,
pace eligibility and target. Additionally require manual y in
[-34.5,34.5] degrees at each position. Use Euclidean distances on the
two display axes. A and B are retrospective assignments. Issue at
t+100 ms for a B click at t with no later marks as predictors.
Take B's latest visible position 250 to 750 ms earlier. End A history
at its latest visible mark 100 to 600 ms before t, using the same
250 to 750 ms lookback for its previous position. Require six successive
gaps each 50 to 600 ms on each track as in #2548.

On each track require finite energy_dB at the endpoint and three
immediately preceding marks, joined like positions but without the
optical_subset or coordinate requirement. Take mean of last two dB
values minus mean of previous two. Clip this change divided by 10 dB
to [-1,1] to bound leverage. No fitting. Both files and all scenes
are one reused encounter on 4 May 2023. Keep scenes 3 and 8 primary,
4 and 9 diagnostic, exclude unresolved 085315.

## What could this study detect?

Predict magnitude of B's displayed displacement to t+500 ms, measured
at its nearest eligible position within 150 ms (earlier on ties).
Report missing targets by positive vs other A change. For each track
let d be prior speed times 0.5 s. Base C = (3 dBtrack + dAtrack)/8,
a half-speed forecast favouring B's own persistence. Predict
C times (1 + 0.5 times scaled A change). A 10 dB rise increases the
forecast by half. Compare to zero, full and half B persistence, C,
reversed A change, B change instead, and replacing A change with four
times #2548 clipped pace change on A or B. Also compare mean absolute
error over all nonidentity cyclic shifts of the A change across scored
issues within each ordered scene. Singleton shifts unavailable.
A rise should improve absolute error against every alternative.

Pool directions within scene then weight primary scenes equally.
Below ten complete cases per primary scene or unavailable shift call
inconclusive. Otherwise retire unless error falls strictly against
all controls in each primary scene and remains below C after removing
all uses of any one A endpoint or B target, one role at a time, on
the equal-scene average. Report individual misses and gains, and
repeat on chronological issues starting after the last retained
target per direction. Probe whether A change already tracks B's
prior speed by comparing prior d for rising versus other issues.
No inference about absent responses, hearing or motion between marks.
Next measure continuous frames and verified arrivals on new dates.
