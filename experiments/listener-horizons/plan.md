# How short a window supports a small average change at both arrays?

1 January 2027 · @eugeneasib with OpenAI Codex · exploratory replication

[@abarsegov's T-2038](../../discoveries/slow-click-listeners.md) and
[@sergekzhr's Gulf test](../slow-listeners-gulf/README.md)
([#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038),
[#5253](https://github.com/DenisSergeevitch/whales2human/pull/5253))
report changes of −1.0 and −0.8 percentage points over a minute.
We know the published results, including the Gulf 30 s comparison.
The [guide](../../theories/current/slow-click-summary.md) notes how a
short result can depend on the baseline. A brief change could wash out
over a minute. We expect that both samples still support a small mean at
**30 through 60 s**. A broad interval alone would leave this unresolved.
This checks precision and time scale on two different collections.
It cannot advance the listener stage.

## One comparison, two fixed panels

Use the S-AEONL derived tables at [3d26450b7](https://github.com/DenisSergeevitch/whales2human/tree/3d26450b704d5ba3fe4a91770a1763fcd64db7ec/experiments).
No fit or new holdout. The event is the first slow click of a listed
bout. A case is a listed direction of ordinary clicks labelled listener
at that beginning. Use those assignments as supplied. The detector
excludes clicks near caller directions before finding listeners. A fitted
centre can still be within 15°. Whole-recording selection sees the future.
No receiver, direct arrival, identity, exposure or cause is established.
No silence inferred from missing rows. This is a retrospective activity
contrast on fixed series, never a forecast of an individual.

* Entrance. In [slow-listeners](../slow-listeners/plan.md) use
  2022 and 2024 releases only, each recordings, bouts and listeners CSV.
  For each recording sort all starts. Require 60 ≤ begin ≤ seconds − 60
  and a gap strictly over 90 s from the preceding listed start even if
  excluded (first passes gap). Pair with each listener row in that file.
  Exclude 2023 development listeners.
* Interior. In [cases.csv](../slow-listeners-gulf/cases.csv) each
  listener row inside the same inclusive 60 s limits is already paired.
  Keep repeats at distinct beginnings. Recheck the overall contrast
  only, not the two beat and scatter screens or the random-onset test.
* Same files as both parents, 2021–25, no shared file expected. Use UTC
  recording start for date, floor Unix minutes / 10080 for week,
  binding all deployments. List counts by week. Test separation by also
  dropping interior files on any entrance bout date (including 2023);
  count both UTC dates of files crossing midnight on either side using
  the recording durations. Partial dates are errors. Whale reuse is unknown.

## Calculation before seeing the new curves

Read base 36 digits as counts. Active means ≥2 clicks in that five-second
step. Set i to begin/5 rounded to nearest, ties even on binary64 as in
[slow.py](../slow-listeners/slow.py). For each k = 12 down to 1 subtract
the active fraction in [i−k,i) from [i,i+k), averaging cases equally.
Require the same cases across k. Honour an encoded partial final bin
for the reproduction. Stop on a missing digit. At 60 s require the two
counts 1047/386, weeks 54/81, and means and interval endpoints equal
to −1.0 [−2.7,+0.5] and −0.8 [−3.4,+1.7] to one decimal point in
percentage points. Record discrepancies.

For each panel draw its number of occupied weeks with replacement,
sorted week labels, NumPy default_rng(0).integers, 4000 rows, shared
across horizons. Recompute case-weighted means. Use linear 2.5 and
97.5 percentiles. Start at 60 s. Advance one step shorter only while
both entire intervals are strictly within ±4 percentage points, with
≥300 cases and ≥12 weeks per sample. Report the last passing duration,
including none. Our 30 s extension fails to qualify at the first missed
step through 30 s. Missing support means inconclusive. Keep all shorter
durations descriptive. No claim of exact simultaneous coverage.

## Checks with no vote

* For each panel also form a simultaneous diagnostic band. Scale each
  bootstrap deviation from the observed mean by its bootstrap standard
  deviation (ddof 1, abstain at zero), take the maximum absolute value
  over 12 horizons per draw and its 95th percentile, then multiply back.
* Show every leave-one-week and leave-one-deployment point range.
  Reweight equally by recording, then separately by occupied week.
  Compare time alignment using floor and ceiling instead of nearest on
  the common subset with all three full windows inside physical coverage
  (no partial final bin). Recompute nearest on that same subset.
* For the 30 and 60 s screens repeat the bootstrap at seeds 1–9 and
  after dropping shared dates. Keep the 300/12 gate visible. Report how
  often a screen changes. For an independent check parse the tables anew,
  reconstruct all case histories by direct counting and recompute interval
  ranks with integer totals on the same week draws. Test boundary ties,
  earlier excluded starts, missing coverage and crossing midnight.
* **What could this study detect?** These tables cannot establish no
  response. Report the smallest symmetric margin that would enclose each
  observed interval. For a known perturbation change the first three
  post bins to inactive for every case and recompute at 15, 30 and 60 s
  without reassigning directions. This checks dilution of a forced
  change, not population power or a correction for listener selection.
