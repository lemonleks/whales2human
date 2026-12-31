# Can we match controls without reading any candidate outcome in the matching windows?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

## Why this check

[@loglapa's #5248](https://github.com/DenisSergeevitch/whales2human/pull/5248)
showed that the selected histories of 51/219 and 48/207 controls in
[T-5218](../echo-opportunities/README.md) could intersect the reference
outcome. Even the distant subset had 24/163 and 26/172 intersections.
The earlier analysis did not count shared rows. A reference history
can also contain an earlier control's outcome, and an unselected
candidate can influence which control wins. Dropping slots afterwards
cannot rule that out.

On the same selected Gulf recordings as T-5218 and
[T-5195](../dual-echo-dive/plan.md), separate **all** candidate histories
from **all** candidate readouts within each encounter before matching.
If the equal-count difference disappears, the original result is
sensitive to this change of comparison. A surviving difference would
still be retrospective. Matching farther away and balancing directions
also change the comparison. This does not isolate a causal bias.

This is an exploratory response to a published correction. I have seen
the parent estimates, code, input schema and intersection counts. The
following rules precede the new counts and alternative scores. No
untouched data or forecast. No progress change. Timing does not
identify callers, independent paths, whales, hearing or a response.
See the [listener guide](../../theories/current/listener-summary.md).

## Reuse and denominators

Reuse the derived [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
tables by @Tenischev from BOEM, Cornell and WHOI recordings via NOAA NCEI,
with the same versions, plan and checks as T-5218. Use the repository's
pinned ledger replay. Check the current fault list separately. Retain
the original anonymous delay fits, same coverage and pre-fault S9 check,
all 73 selected encounters and only the 69 earlier ones not connected
by shared UTC dates to the first panel. Keep their original date groups.
Separate results, no pooling and no extra observations. Only code and
summaries. No source recordings or input tables.

## What was actually shared?

First reproduce the old matches and equal-count result. Unit for
overlap counts is a selected slot within its encounter. A history at
m takes fits with ends in (m−900,m]. A readout at v takes centres
in (v+360,v+1080]. A fit has end t+30 for centre t. For (m,v)
equal to (control,0) and (0,control), count intersecting windows,
slots sharing at least one *actual* row, and slots sharing a retained
steep row under T-5218. Also count rows reused with slot multiplicity
and affected encounters. Report all slots and the old distant subset.
Keep timing, reuse and possible selection effects distinct. Require
the published window counts in the first direction.

## Prospective rule for this retrospective sensitivity analysis

From the parent grid retain only −2340, −2160, +2160, +2340 s.
Compute every history from the parent pieces. For each encounter choose
one negative and one positive candidate nearest to zero's history. Keep
the T-5218 squared distance and smaller signed offset for ties.
Recompute both population variances from just the four eligible
histories per encounter in the 73-encounter panel. Apply these same
scales in the earlier panel. Freeze matches and scales for uncertainty.

A history can read fitted minutes anywhere in (m−960,m] including
the minute widths, and a readout can use (v+330,v+1110]. With the
five origins including zero, the separation between any two is
at most 180 s or at least 2160 s. Thus no history touches a readout,
even when an unselected candidate is included. Check all ordered
pairs. Check whether these intervals overlap across encounters on
the same deployment using the published clocks. If any do, flag the
affected cases and restrict any guarantee to within encounters.
Nearby controls on one side can share each other's history or
readout. We take just one per side. Later controls use information
after the reference. This is not a prospective prediction.

Use exactly the T-5218 steepness and level-swim exclusions, overlap
and >28 ms incompatibility, centre-time endpoints, and exact uniform
sampling without replacement to equalize the number of steep fits
in each selected comparison. Score the probability of at least one
incompatible pair in the retained subset. Score zero on both sides
if the smaller count is under two. Retain every encounter. Average
the two reference-minus-control differences within each encounter,
then average across encounters. Report supported comparisons and
all signed choices.

Use the [parent decision and uncertainty](../echo-opportunities/plan.md#decision-and-reporting),
20,000 fixed-match UTC group bootstrap draws with seed 43864404
restarted for each panel and all deletions of one UTC group,
deployment, instrument label and site. Require a positive estimate,
positive lower limit and positive minima in all four deletions.
Nonpositive estimate with support fails direction. Missing support,
empty deletion or unresolved positive estimates are inconclusive.
Require both panels for a consistent result. These intervals do
not account for trying other designs on the same material.

Show the two sides separately. For sensitivity only, repeat with
both absolute candidate times increased by 180, 360 or 540 seconds,
recomputing eligible scales on the 73 encounters for each. Report
both sides and the mean at every setting. Compare against using
the full original grid with only an absolute distance cutoff of
2160 s, three nearest as in T-5218, scales recomputed. This last
choice can let candidates see each other's readouts. It has no vote.

Test both time directions on synthetic endpoints and a case where
a discarded candidate can change selection. Recount actual rows
and recompute the alternative matches and exact probabilities with
the second T-5218 reader. Stop on a disagreement until resolved.
