# A field check of the one-minute hunting forecast

1 January 2027 · T-5551 · [#5551](https://github.com/DenisSergeevitch/whales2human/pull/5551)
· @eugeneasib with OpenAI Codex · [Simulation plan](plan.md)

## Target

At the end of B's current minute, does adding A's buzz start flag
improve prediction of a start by B in the next minute, given B's last
two flags? A buzz is a labelled attempt. Tag wearers need not hear
each other or even be close. Common prey, dive phase, exposure and
annotation gaps are alternatives.

These dates have been used before. This exploratory specification
records the design **after** a pilot count and initial scores with and
without a 100 m depth indicator. Availability and summaries of the prey
sources are known too. Fix the following sensitivity checks before the
full replay. Earlier work tested [partner histories](../../theories/failed/paired-foraging-four.md)
and [matched depths](../../theories/current/prey-profiles.md).

## Paired observations

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) for minute
coverage and [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
for acoustic starts. The seven Norwegian deployment blocks are 2005
199abc, 2017 182ab and 186ab, 2019 241ab, 244a with 245a, 254a with
255bc, and 259ab. Use all ordered pairs within block. Exclude duplicate
instruments 248 and 250 and 255d with pressure failure.

Use rounded UTC milliseconds and left-closed, right-open 60 s bins
on B's grid. Require consecutive finite minute flags on B at t−1,t,t+1
and complete coverage on A at t by finite native bins. Require the
source Baseline session or baseline fit mask on every contributing
minute. These are retrospective eligibility masks. Use starts from
the event archive for both tags including the two known repairs.
Check against the original minute flags. Zero means no listed start
in supported time. Never fill gaps. Do not select by later hunting,
modelled activity state or future-informed acoustic context.

## Scoring and challenges

Hold out one entire block at a time. Pool other training rows, use B's two
binary flags and compare with splitting each cell on A's current flag.
Use (successes + 1)/(trials + 2). Fall back to the unsplit value if
either A subgroup has fewer than five training rows. Calculate unsplit
minus split squared probability loss, averaged over minutes within
direction, directions within block, then blocks equally. Show the sign
by block and refit after deleting each block. Also report row weighting.
The change from fixed simulated record lengths and split is necessary
for the actual coverage. A positive overall gain that reverses on
deletion is unstable. Do not transfer a synthetic threshold to this sample.

Repeat with an extra indicator in both fits for starting depths within
100 m. Use A's latest native start at or before t, with no interpolation.
This tests depth context only. Check 50 and 200 m, shift A's window
earlier by five minutes with the same eligible rows in both comparisons,
drop known affected dive intervals, omit 254a, and compare all finite
coverage. Also hold out entire years. Record further analyses as exploratory.

## Prey measurements

Require a prey measurement available by the prediction time, matched
in time, horizontal position and depth to both whales with observation
effort. Check Norwegian Egga Nord 2019 tow times against eligible
windows, including time offsets of two hours either way. Abstain on
the measured-patch test if the intersection is empty. Do not label
depth or A's effort as prey abundance.

Report the Azores [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)
data separately. In the released daytime attempt table describe the
distribution of echo counts, ranges and mean depths per attempt, and
how often successive attempts have mean echo depths within 100 m.
Compare within-dive adjacency with all within-dive pairs using complete
measurements and equal dive weights. Report contributing dives, the
effect of removing any one, and gaps in coverage. Attempt-selected
windows can overlap and include later echoes. They cannot provide
a prospective prey predictor, background effort or a second animal.
