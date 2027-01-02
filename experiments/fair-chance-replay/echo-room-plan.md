# The last unknown in the T-1488 table: delay and click pace

2026-12-23 · @aumkara with OpenAI GPT-6.3 Astra · exploratory.

**Publication note, 2027-01-01.** This is an extract of the local
plan written on 2026-12-23 (Git blob `b8fa0bbfb0e8788f7ca00fda481543ea48bf87c8`).
The original plan preceded the local calculation. The results were
known when this public branch was made. This version replaces two
local references, spells out the tally and gives a standalone command.
The prediction, thresholds and fitting rules are unchanged.

**Question as planned.** After three earlier replays one cell
is still open. Could a replacement cue with
exactly the measured echo delays have reached the audit target in
[T-624](../../theories/failed/echo-pace.md)? We know its paper,
code, plan, counts, dive scores, slope, rotations and two extremes,
and checked file hashes and schemas. We have not assigned delays.

**Prediction.** With the [T-1488 refit](reach.md), sorting the
actual delays within dives can gain at least .000901584 in mean
squared log error, even with a positive slope. With the original
fitted coefficients fixed, no such permutation on the test dives
can reach that size. Either exception fails this joint prediction.
The rival is that the observed range alone suffices even with the
small observed slope. The target is .09 times .0100176 in the first
[T-1467 coding](../fair-chance/first.csv), distinct from the 1%
improvement in the [original plan](../echo-pace-plan.md).

## Reconstruct the T-624 prey comparison first

Use the [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)
Dryad v1 files, 2020-08-12, [CC0](https://zenodo.org/records/3981161).
Verify [both SHA-256 values](../echo-clock.sha256). One tagged
animal, `sw17_196a`, for all 27 dives, including the same clicks as
T-444 and T-503. Reproduce the original early/late split solely to
check the calculation. Dives are scoring units of one recording,
never independent encounters. No reserved data. No listener or
second whale. Potential prey echoes are the authors' annotations.
No new path assignment, echo verification or timing correction.
The end of a marked track is known retrospectively. Ongoing movement
or a fading echo could change spacing without any response.

Follow [echo_pace.py](../echo_pace.py). Index both MATLAB arrays
from one by dive number. Require 25 Hz, depth length within 1.00001
samples of 25 times duration in seconds (excludes 27). From the
last listed point of each nonempty `prey` track take finite click
time and finite positive delay in seconds. Match one and only one
finite `CLclean` time within 1 ms inclusive, sorting those times and
rejecting repeats. For several matches to the same click i keep the
shortest delay (first in file on ties) and retain the count.

Require another click j = i+1 at or after the listed point time
plus that delay. At j require the four preceding intervals through
j in [.20, 2] s. Linearly interpolate finite depths at j and 5 s
earlier, first sample at `dive_start`, no extrapolation. Keep only
observed next gaps in (0, 2] s. Predict natural log seconds from j
to j+1. Use as features the natural logs of the four gaps oldest
first, depth, depth minus its value 5 s earlier and natural log
track count. Add natural log delay as the single cue.

Train on 1–13 only, test on 14–26. In each split give each represented
dive equal weight and each case within a dive equal weight, total
weight one. Standardize on the training weighted population mean
and SD, dropping constants. Fit an unpenalized intercept and slopes
minimizing weighted squared loss plus .01 times the sum of squared
standardized slopes. No clipping. Require 6,381 tracks, 3,840 training
and 1,251 test cases, ten test dives, 605 improved and 646 worse,
equal-dive errors .01001757 → .01002922 and slope +.005343, within
half the last displayed unit. Stop on mismatch.

## What can be reached?

Keep all events, features other than log delay, weights, split and
targets. Use signed miss = target minus the baseline prediction,
in-sample for training and held out for testing. All new assignments
are allowed to know the answer. They do not model real sonar.

1. **Any**: replace log delay by target or by miss. Subtract the
   overall maximum of each vector and add log(.1). A common shift
   has no effect after standardization. Refit for each and take the
   larger equal-dive gain.
2. **Same values**: within each dive put the sorted log delays in
   stable ascending order of miss, then separately of negative miss.
   Do this on both sides of the split without moving values across
   it. With each complete vector recompute the training scale and
   refit everything. Keep the larger gain. Also report both slopes
   and which vector, if any, reaches the target with a positive slope.
   These examples are lower bounds. A shortfall leaves the cell open.
3. **Fixed training**, a separate question: use the original fitted
   model. For each test case compute target minus the prediction at
   training mean log delay. Align sorted standardized delays within
   each dive with these residuals in ascending order for positive
   slope, descending for negative. This minimizes squared error:
   only the sum of products changes under permutation and the sorted
   pairing maximizes it for a positive slope. No refit or new scale.
4. As a timing check count assigned delays exceeding the preceding
   gap minus .001 s. At or below it the echo fits by the decision
   even at the adverse emission offset. The mathematical audit keeps
   eligibility fixed. Disclose violations and never infer real tracks.

Show actual and replacement scores by dive, ranges omitting one test
dive from scoring with predictions fixed, revised T-1488 tallies and
T-1467 shares using the original wording, nonpilot pages, stratum
sizes and weighted Wilson intervals of the [sheet](../fair-chance/sheet.md).
Check independently.

## Standalone replay (2027-01-01)

Leave the three other tests to [#2701](https://github.com/DenisSergeevitch/whales2human/pull/2701).
Use its verdicts for both readings: gap-shrink keeps its chance;
buzz-clustering and gulf-ascent have no room. Keep the 13 other
rows of [the original table](reach.csv). Use Python with NumPy and
SciPy. Set `D` to the directory containing `S-AZORES-ECHO`.

```sh
python3 -I -B experiments/fair-chance-replay/echo_room.py "$D" --details
```

Add `S-AZORES-ECHO/sw17_196a_echo.mat` and `S-AZORES-ECHO/sw17_196a_dive.mat`
under `$D`. The original T-624 comparison can be checked separately:

```sh
python3 -I -B experiments/echo_pace.py "$D/S-AZORES-ECHO" --cases
```
