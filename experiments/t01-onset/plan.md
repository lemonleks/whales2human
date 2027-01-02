# T01 · Could the paired records show a new dive after a fast opening?

1 January 2027 · @eugeneasib with OpenAI Codex. Frozen before this replay.
[Question](../../theories/current/dive-intention.md) · [New-encounter proposal](../../theories/current/paired-data.md) · [Earlier test](../../theories/current/paired-descent.md)

The closest tests are #14 and [#5120](../descent-dates/README.md).
We share the 119, 078 and 090 recordings, add the other two dates with
paired dialogue listings, and ask whether an earlier, shallower movement
threshold, 60 s for onset and 180 s of follow-up leave *both* tempos
for the same A and B. Does even a perfect search for missing calls have
enough room on B's depth record? New descents before which B was still
could distinguish a useful forecast from an ongoing common dive.

The old 30 s outcomes, the pair inventory, [F05](../listener-plan.md),
archive descriptions, fault lists and a preliminary ideal power
calculation were known. All five dates are spent. This is a new
retrospective support test and a method check. These records cannot
pass the listener check even if the proxy forecast wins.

## Input and eligibility

- Use every dialogues edge in [#3074](../../tools/coda-pairs.md) on S01.
  The dates are 2014-04-29 (119ab), 2015-03-19 (078abc), 2015-03-31
  (090ab), 2015-04-01 (091ab), 2016-05-12 (133ab). S06 v2 for those
  eleven tags. Verify [hashes](../inputs.sha256). No second vote from
  S19A. Only local elapsed seconds. On 133a subtract 7446.3355 s from
  S01 TsTo. See [faults](../../tools/known-faults.csv).
- Reject any edge with a line used by more than one edge, a part flag,
  fewer than five listed clicks on either side or any of the first four
  gaps below 15 ms. Exactly one Whale = 1 (provisional A), other role
  above 1 (provisional B). Require the four corresponding gaps to differ
  by at most 2 ms each and agree on fast (sum strictly below 0.500 s,
  decimal arithmetic). Reject if another row on either tag has a listed
  click within 2 ms inclusive of any prefix click by that tag's fifth.
  Count exclusions in this order. The links use retrospective marks and
  can include echoes. They do not prove source, hearing or clock accuracy.
- On each tag floor first and fifth arrival times onto a 10 Hz grid.
  Use the last native sample at or before each grid tick, including
  12.5 Hz on 133b. Depth is median of the last five grid samples including
  current. Speed is the change in filtered depth over 5 s divided by 5,
  positive down. Pitch is mean published pitch over the last 10 samples
  including current in degrees. No future-derived posture correction.
- Require [on/off estimates](../behaviour-labels/deployments.csv) with
  30 s removed at both ends, excluding the last boundary. Cut 078c at
  16346 s and 091a at 6432 s (exclude these times and later). Mask
  [pressure faults](../pressure-faults/faults.csv) from 1 s before
  through 1 s after each listed interval inclusive. Require continuous
  finite raw depth on both tags from 60.4 s before first through fifth,
  and on B through 180 s later. Require finite raw pitch on each in the
  last 6 s through fifth. At both first and fifth require B depth at
  most 10 m throughout from 5 s before first through fifth, speed below
  0.2 m/s and mean pitch above −5 degrees at both checks. Do not equate
  absence of marks to silence. Report missing follow-up separately.
- Retain earliest qualifying B fifth tick then require at least 1800
  ticks from previous retained decision on B regardless of A. Break
  ties by B then A line. Count disjoint fast/slow comparisons by summing
  min(fast, slow) per directed pair. No time or covariate match required
  for this optimistic count. Repeat at common grid shifts −1 and +1 s
  for both tags, and dropping the pitch veto and pitch coverage entirely
  at zero shift. These are sensitivity checks, not bounds on clock error.
  Repeat with A and B exchanged at zero shift as a role control.

## Outcome and forecast

At B fifth click predict a new sustained descent. A start is a grid
tick 1 to 600 ticks later, with ten consecutive positive 1 s depth
increments measured from that start and net gain at least 5 m in 10 s.
Require at least one depth of 30 m or more from start through 120 s
later inclusive. Score the earliest such start once. This operational
definition cannot exclude gradual preparation for a dive.

If at least three dates contain within-direction pairs and at least two
dates have starts, score only directions with both classes. Leave one
date out. As in F05 fit two ridge linear probability models, training
means and population SDs, drop constants, unpenalized intercept,
sum of squared errors plus 5 times squared slopes, clip to [0,1].
At click five use both tags' depth, speed, pitch, change of pitch over
5 s, continuous time at or above the 10 m line capped at 60 s and
number of listed starts on each tag in [first−60 s, first). Add only
fast for the second fit. Compare mean Brier loss per date then average
dates equally. Target reduction at least .0025 (ideal 20% vs 10% under
equal allocation), positive fast slope, better than at least 95% of
999 within-direction circular shifts of the tempo sequence (default_rng
seed 0, including identity), positive after deleting each date and
refitting. Count starts under the same outcome rule in the preceding
60 s using only **completed** 10 s runs and 30 m reaches before first.
Report as a time-order control. No fit or inference if support fails.
A nonpositive gain under adequate support would fail the prediction.

## How much could missing annotations change?

For every B tag scan the entire usable depth trace, even outside
known contact with A. As a *relaxation*, allow a decision every 0.1 s
with no sound required, no A, no pitch or first-click check. Require
continuous valid raw pressure from −60.4 s to +180 s, maximum filtered
depth ≤10 m over the preceding 5 s through decision and decision speed
<0.2 m/s. Count all allowed ticks and those followed by a qualifying
start. Independently maximize decisions and positive decisions at least
1800 ticks apart, earliest first on each tag. Equal lengths make greedy
optimal by exchanging the first choice. Sum floor(max decisions / 2)
per tag for a ceiling on disjoint fast/slow pairs. A second ceiling
also requires one positive outcome per informative (discordant) pair,
so sum min(floor(max decisions / 2), max positive decisions).
These are separate upper limits for this grid and these masks, not
numbers of actual calls, independent animals or matches. Remove the
largest date. Repeat with no speed restriction. Check by a second
implementation from the original files. Predict fewer than 154 possible
pairs under the primary relaxation. If at least 154, withdraw that
obstruction regardless of how few actual calls were marked.

## What could this study detect?

The planning scenario from #5120 supposes 20% starts after fast and
10% after slow openings, independent within and across pairs, versus
15% each. A preliminary likelihood-ratio calculation known in advance
gave 34.82% optimal power for 40 pairs and first reached 80% with 154
at 5% size. Recheck by enumeration with fractional rejection at the
boundary. This scenario uses outcomes and class only. It is not a
field sample requirement. Also compute a one-sided exact paired sign
test on discordances (conditional fair signs, drop ties, 5% level)
under null, 15/10 and 20/10 at 40 and 154 pairs and at the primary
ceiling. Use the same machinery on the actually retained count. A
zero-pair sample has no test, not p = 1.

Test the scoring logic on artificial shallow traces with starts and
without them. Plant a 1 m/s descent starting 30 s after decision for
a positive, keep flat for a negative. Check just inside/outside 60 s,
already descending and interrupted observation. If no comparable
directions survive, planting outcomes strictly after decision on the
accepted real windows cannot create the missing tempo comparisons.
Do not estimate a field null from hypothetical independent draws.

Additional records must pass [#147](../../theories/current/paired-data.md)
including independent attribution, both motions, clock bounds, overlap
audit and both tempos. Check #1062 and primary descriptions separately.
Any newly located recordings stay sealed pending an adequate blinded
inventory, a group split including repeat wearers and calibration of
the full forecast and controls. With no such sample the field verdict
is inconclusive. No claim of absence, causation, intent or translation.
