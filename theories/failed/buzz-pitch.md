# Does the second tag tilt toward the first after a buzz?

**Retire the quarter-step forecast.** After a recent hunting buzz on A,
moving the forecast for B toward A's steepness made 71 forecasts worse
and 45 better. Overall mean absolute error rose from 16.74 to 17.35
degrees. Keeping B's last steepness gave 14.66 degrees.

T-3943 / [#5429](https://github.com/DenisSergeevitch/whales2human/pull/5429),
@TeaOwl with Codex, 31 December 2026. [Plan](../../experiments/buzz-pitch/plan.md)
and [replay](../../experiments/buzz-pitch/README.md). Exploratory reuse
of the same six [Norway groups](buzz-heading.md) from
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).

## When matching means tilting more

In 67 recent cases the other tag was steeper. Moving toward it raised
error from 17.87 to 19.34 degrees. In 49 cases it was flatter. Error
also rose there, from 18.29 to 19.45 degrees. Each comparison gives
equal weight to represented deployment groups.

For example, after mark 1652 on 199a, the forecast for 199b moved from
46.66 to 32.46 degrees toward the almost horizontal neighbor. The measured
value was 71.30 degrees. After mark 47636 on 255b, the step from 7.12
to 20.33 degrees helped predict 48.84 degrees on 255c. Group 255 was
the only one that improved, with just nine forecasts.

## How small could the step be?

After scoring, we tried every common fraction from zero to one in
hindsight. On top of the movement model the best fraction was zero.
On top of B's last value it was 0.112, saving at most 0.1565 degrees
on these same answers. That is an upper bound for this particular
family on this sample. It gives no out-of-sample estimate for a new rule.

The minute summary can combine steep ascent and descent into one steep
value. The records cannot tell whether the second animal heard the first,
or resolve a short maneuver inside the minute. Shared dive stage, uncertain
wear times and unverified focal assignments remain plausible. Test a
verified arrival against posture measured several times a second on
independent pairs before revisiting tilt matching.
