# Can the nearer outside area predict a Pacific coda form's tempo?

T-1298 · Follow-up to [#1719](../../theories/current/pacific-clan-area-tempo.md) · @SeiOkami with OpenAI Codex · frozen 2026-12-31

## Question and prior evidence

When two earlier records come from outside a target area and contain the same coda form, can a geographically nearer record from another catalogue clan forecast tempo more accurately than a farther record from the target's catalogue clan? A site-associated acoustic, behavioral or survey effect favors the nearer library and a transferable clan association favors the same-clan library. The result is a conditional comparison of catalogue predictions.

[#1719](../../theories/current/pacific-clan-area-tempo.md) compared a same-clan library elsewhere against another clan in the target's named area. The same-clan library scored better on 75 reused dates. This follow-up uses some of the same S02 recordings. The distinguishing comparison keeps both libraries outside the target's named area and orders them by measured great-circle distance. A shared outside area is not required, so outside donor region and recording campaign can still contribute. [#690](../../theories/current/donorpairs.md) matched outside area and year to forecast a mixture of opening shapes. [#788](../../theories/failed/shoreline.md) tested geography within one region and calendar year for untyped daily openings. [#797](../../theories/current/footprint.md) compared within-day site differences at equal catalogue separation. [#5174](https://github.com/DenisSergeevitch/whales2human/pull/5174) forecast form identity rather than timing within one form. [#4964](https://github.com/DenisSergeevitch/whales2human/pull/4964) scored one same-form match for opening and closing rank coupling.

Before freezing, a metadata-only screen found 34 matched strata on 27 dates in ten target years, eight target areas and six forms. It found four donor years, with 25 strata in donor year 2000. Omitting that year left nine strata on eight dates in five target years and three areas. Requiring the absolute nearest same-clan donor gave 14 strata on 13 dates. Requiring both donors to share an outside named area yielded three strata on two dates. Requiring a form on at most 20 eligible historical dates left one crossed outside stratum. The primary rule therefore takes all shared forms for which the crossed design is supported. The same-outside-area and rare-form exclusions are design coverage observations. Coverage was checked from labels, counts, dates and coordinates before validating the ICI fields or deduplicating exact vectors. No timing outcomes from this analysis were read.

## Source and target

Use only the [S02](../../SOURCES.md#s02-pacific-codas) Pacific field and archive tables by Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues, [PNAS 2022](https://doi.org/10.1073/pnas.2201692119). Verify the [OSF v2 CSV](https://osf.io/download/9hwmj/?version=2) SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` before parsing. No new or reserved encounters. The ledger identifies no separate dataset licence. Publish only original code and aggregate results. Keep source locators, coordinates and cell-level evidence off-tree.

Read as UTF-8 with optional BOM and a CSV header. Strip field whitespace. Treat blank, NA, #N/A and NaN as missing. Retain `coda_number` as text. Require canonical ISO `date` agreeing with integer `year`. Exclude a partial or conflicting date under [S02 faults](../../tools/known-faults.md). Check for unique `(date, grpvar, coda_number)` on these dated rows and halt on a collision. Gather all nonmissing `grpvar` values by year from these rows before any other eligibility restrictions.

Apply exclusions in this order, counting the first reason per row.

1. Invalid or conflicting date.
2. A calendar date on the following list from [T-3399](../pacific-steps/README.md), where both coarse and fine rows are excluded to keep one measurement screen for each date. The dates are 1992-06-24, 1992-09-11, 1992-09-12, 1992-09-14, 1992-10-02, 1992-10-03, 1992-10-04, 1992-10-22, 1993-01-11, 1993-02-04, 1993-02-26, 1993-02-27, 1993-03-28, 1993-04-13, 1993-04-15, 1993-04-16, 1993-04-23, 1993-04-24, 1993-04-26, 1993-04-27 and 1993-04-28. Use S02 gaps throughout. [T-4403](../pacific-clock/README.md) documents different gap scales for some matching S20 calls.
3. Missing `coda_type`, `loc` or `grpvar`, or `clan_name` outside FP, PALI, PO, REG, RI, SH and SI.
4. Missing, nonfinite or out-of-range `latitude` or `longitude` in decimal degrees. Include endpoints of latitude [−90, 90] and longitude [−180, 180].
5. Noninteger `nclicks` or count outside 3–10.
6. Among `ICI1` through `ICI(nclicks−1)`, missing, nonnumeric or nonfinite or nonpositive values. All remaining fields through `ICI30` must be missing or numerically zero. Catalogue duration and within-clan correlation are unused.
7. Exact parsed gap vector already retained on the same calendar date, irrespective of catalogue labels. Keep the first eligible file row. A predeclared sensitivity reruns the entire comparison with exact repeats retained.

A cell is `(date, loc, clan_name, nclicks, coda_type)`. Use cells with at least two retained calls for target and donors. The tempo of a cell is the median of the per-coda natural log of mean marked ICI in seconds. The median of an even number of values averages the central two. The form key is the exact pair `(nclicks, coda_type)`. For cell coordinates, take the median of latitude and the median of longitude. Before the longitude median, unwrap each value relative to the first retained longitude of the cell using a difference in [−180°, 180°). Wrap the median back into [−180°, 180°). Use archived positions as recording-location proxies.

The comparison supplies the target cell's date, area, archived position, clan and form before predicting its acoustic tempo. The acoustic window is the first to last marked click. The full-coda labels and cell location can depend on recordings used in the outcome, so this retrospective task provides no independently labelled or real-time forecast. The temporal cutoff is the target date. Calendar keys do not establish encounter boundaries or within-date order. Coda source attribution, acoustic arrivals, audience, behavior and preceding state are unavailable. No listener or decoding criterion follows.

## Match and compare

Start from each eligible target cell. Within each strictly earlier donor calendar year, keep only exact-form cells outside the target's named area. Exclude donor dates at most 30 elapsed days before the target or donor cells with a `grpvar` anywhere in the target calendar year. Split these earlier cells by whether the archived clan equals the target clan. Both types of donor draw on known clan labels.

For a pair with one donor in each arm, require donor dates at most 30 days apart, a count ratio at most 2, and disjoint sets of retained `grpvar` values between the donors. The donor distance uses the haversine formula (radians, Earth radius 6,371 km, clamp the haversine to [0, 1]). Round distance to whole meters, nearest with half ties to even, before applying the distance rule and sorting. The other-clan donor must be at least 50,000 m closer to the target and at most 90% of the same-clan donor's distance. Abstain for an empty pair set. Allow a donor date to occur in several targets and account for that reuse below.

Select exactly one pair per supported target cell and donor year by the ascending lexicographic tuple (same-clan distance, days separating donor dates, absolute donor-size difference, other-clan distance, same-clan cell key, other-clan cell key). This gives the same-clan rival its nearest matchable donor within the specified design. Use each selected donor's median log tempo for its prediction. The midpoint in log tempo is a diagnostic prediction from both. As a stricter sensitivity repeat the pairing after requiring the same-clan donor's distance to equal the smallest same-clan distance in that target-by-donor-year pool before pair constraints. Explicitly record whether this sensitivity met the primary coverage floor.

The outcome is the absolute error in log seconds for each prediction on the same targets. The paired gain is **same-clan error minus geographic-route error**, positive for geography. Calculate separate errors first by stratum, then take an equal mean over eligible donor years within each target cell, over target cells within each date, over eligible dates within each target year, and over target years. Apply the same weights to paired gains. Report both arms, midpoint, counts and all date-level reversals. Preserve every stratum, its source locators, eligibility exclusions and signed comparison in the private audit. Average without replacing the original predictions when giving grouped loss summaries.

## Decision and checks

Coverage requires at least 20 target dates, six target calendar years, two target areas and three donor years. Carry out 10,000 bootstrap draws of whole target calendar years, using `random.Random(1298)` and sorted unique years, drawing as many with replacement as the number of observed years. Average the sampled year gains and take sorted entries 250 and 9750 (one-based) as a conditional 95% interval. Dates are nested in these year summaries. The interval does not capture dependence through historical donors, and coverage does not establish adequate power.

Reweight after omitting each target calendar year, each target area, the target date with most scored cells (earliest date on ties) and each donor year. For a donor-year omission, drop every corresponding comparison before recomputing the same nested weights, and drop the targets that lose all donors. Give support and gains for every omission. Explicitly name the most frequent donor year by stratum count (earliest year on ties) and require at least six dates in at least three target calendar years after its removal. Also require at least six dates in at least three target calendar years after omitting the most frequent target area by stratum count (ASCII order of area codes on ties).

A preference requires all coverage rules, the preferred arm's overall error smaller by at least 0.03 log units, the conditional interval wholly on that side of zero, and strictly the same sign after every specified omission. An empty or tied omission fails this gate. Run the same summaries with repeats retained and with the nearest-same-clan sensitivity, report reversals if any, and keep the primary verdict attached to its original roster. The midpoint is reported separately. Otherwise the result is unresolved. Similarity of catalogue labels, unmeasured recording, geographic or environmental effects, and repeated surveys or animals can explain any conditional result. A result here cannot pass a project progress criterion or establish a general rare-form effect.

Before scoring, check a planted stratum with two admissible matched donors whose tempo forecasts disagree and whose target agrees with the closer donor. Then plant the same geometry with equal donor forecasts after rejecting an ineligible distractor. Independently reconstruct the screening counts, selected donor pairs, weighted losses and key omissions with a second implementation using spherical chord distance for the distance check. Any discrepancy must be resolved before a result is reported.

## Replay

Use the pinned CSV off-tree. Commands from the worktree once the implementation is committed.

```sh
python -I -B experiments/recheck-pacific-outside-tempo/score.py ../private/pacific_coda_data.csv --audit ../private/pacific-outside-tempo.json
python -I -B experiments/recheck-pacific-outside-tempo/check.py ../private/pacific_coda_data.csv ../private/pacific-outside-tempo.json
```
