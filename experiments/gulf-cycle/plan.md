# Do bursts of detections recur one dive cycle later?

31 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

[Watwood and colleagues](../../SOURCES.md#s814w-published-dive-cycles)
reported a mean 45 minutes diving plus nine at the surface (2006, summary).
If successive dives leave a common clock at a fixed recorder, the start
of one burst should forecast another near 54 minutes later. A busy hour
or changing audibility could make all nearby times good guesses.
[T-2851](../../theories/failed/ladc-sunrise.md) shares both Gulf series
and compared dawn with its flanks. Here a **local peak in new starts**
above both flanks, lost on moving the forecast to another day, would
distinguish a cycle from broad activity or a daily schedule.

This is an audit of a possible shared timing cue for future listener
baselines. We can test how precisely one could forecast detections without
knowing who called. No caller, recipient, hearing, depth, direct path or
individual behavior is assigned. Several animals, echoes, ships and
detector errors can all contribute. No translation check is at stake.
See the [comparison guide](../../theories/current/chance-summary.md),
[shorter clustering test](../../theories/failed/slow-click-activity-clustering.md)
and [tag evidence on pauses](../../theories/current/after-last-click.md).

## Two separate tests without fitting

Use Kun Li and Natalia Sidorovskaia's LADC-GEMM
[S2706L](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico)
minute counts, [GRIIDC](https://doi.org/10.7266/N7TM78RW), credited
under the terms there. Require the exact files below. Only hashes,
row totals, timestamps, earlier studies and aggregate results inspected.
Public data outside the blinded batches and launch register.

| File suffix | Complete UTC dates used inclusive | Seven-day blocks | SHA-256 |
| --- | --- | ---: | --- |
| 2015_W | 2015-07-02 through 2015-10-21 | 16 | `4deb4d883791d056f9ee037a94c9baeee4a8dd3dee2bec560956ab8b97dbcb19` |
| 2016_S | 2016-09-12 through 2017-01-29 | 20 | `78f251fd12adb971aa357458b36bdd11fd4f451d89b9d89017a6c6216df6672a` |

Read Daily_activity_SUFFIX.csv in order (count, UTC YYYYMMDDhhmm),
no offset. Require uninterrupted minutes starting 2015-06-26 and
2016-09-11 respectively through 00:00 on 2015-10-26 and 2017-01-31
inclusive. Drop the margins to avoid the 2015 survey through July 1,
partial days and incomplete weeks. Keep dates and simultaneous views
together. No use of other buoys, tags or aliases as tests.
[S2851L](../../SOURCES.md#s2851l-clicks-of-the-ladc-recorders-in-the-gulf)
and [S2798L](../../SOURCES.md#s2798l-gulf-clicks-per-minute-for-t-2706)
cover the same release. See also [#2706](../../theories/failed/ship-passes.md)
and [#2798](../../theories/failed/nobody-came.md). W's mooring identity
is disputed. Use the table label only. No additional fault listed in
[known faults](../../tools/known-faults.csv). The deployments are independent
of each other by site and year, previously studied by others, with possible
repeat animals and common detector biases. Mark both series used here.

## One forecast per start

* Within each day number minutes 0 through 1439. As in T-2851, active
  means at least three detections. A start at t requires five consecutive
  inactive minutes immediately before t and active t through t+2. Issue
  after t+2. Search t=5 through 1437. Retain all starts, including overlaps
  in their follow-up. Count and abstain on anchors with t+81 > 1439.
* Count a hit separately in each window if **any** start falls at inclusive
  offsets 29–39, 49–59 or 69–79 from t. Intervening starts do not censor.
  The central window allows five minutes either way. Flanks are equally
  long and spaced symmetrically, well outside that tolerance. No start
  means a miss in this table only. An unmarked outage could mimic one.
* For a clock control, keep every anchor and look for starts at those
  same times on day (d+3) modulo 7 within its block (d=0 through 6).
  This breaks the encounter while preserving time of day and local season.
  Separately, repeat the real comparison excluding anchors whose full
  [t−5,t+81] intersects a run of more than 720 consecutive zero counts
  across the whole file (T-2851 outage proxy). Retrospective sensitivity
  only, since outage length uses future counts.

## Decision

For each deployment pool hits over eligible anchors. Gain is central hit
rate minus the mean of the flank rates. Require 3 percentage points,
one extra hit per roughly 33 forecasts, to justify adding this clock
to a baseline. Resample complete seven-day blocks with replacement
10,000 times, same number as observed, Python Random(5419) reset per
deployment, randrange per draw. Report sorted gains at zero-based ranks
249 and 9749. Require at least 200 anchors and 12 contributing weeks
per deployment and no empty resample, else inconclusive there.

Support requires both deployments to reach 3 points, lower bounds above
zero, center above each flank, gain above clock control, positive gain
after every single week deletion and after outage screening. Retire the
two-deployment prediction if either adequately sampled upper bound is
below 3 points. Otherwise unresolved. No search over periods or thresholds.
Show day counts, all misses by locator, week influence and a separate
recount from the source. Run `python3 -I experiments/gulf-cycle/score.py DIR`
on the two files. If the test fails, try synchronized tags and bottom
recorders with independently measured dive starts to separate variable
cycle length from missed detections.

The [mirror audit](https://github.com/DenisSergeevitch/whales2human/pull/4747)
and [ship density recheck](https://github.com/DenisSergeevitch/whales2human/pull/5307)
also reuse the Gulf release. Treat even partial date overlaps as reuse.
No audio excerpts enter this calculation.

Before scoring, test synthetic days with two bursts spaced 54 minutes
apart versus 90 minutes apart, shifting their clock by 100 minutes per
day of the week. Repeated across 16 weeks, the first should pass and
the second tie all three forecasts and fail the three-point margin.
