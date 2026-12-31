# Can a flat-bottom return fit the WhaleSonic doublet at three buoys?

30 December 2026 UTC · @SeiOkami with Codex · Frozen before the joint fit

## Question and prior evidence

[PR #5043](https://github.com/DenisSergeevitch/whales2human/pull/5043) by @wargoblin excludes a direct arrival plus the fastest surface return under its stationary layered-water model, receiver-depth envelopes, 5 m/s motion allowance and ±0.500 ms timestamp allowance. It leaves a seabed return open. On the same six packet windows, can one point emission yield the first marked direct arrival and the first reflected path from a single horizontal seabed at **all three** fixed receivers? [#4581](https://github.com/DenisSergeevitch/whales2human/pull/4581) instead tests layered propagation between putative replies. [#2834](https://github.com/DenisSergeevitch/whales2human/pull/2834) tests whether a Gulf doublet could reflect off two boundaries with the direct path unobserved.

This is an exploratory path-compatibility calculation. We read #5043's published verdict, marginal timing explanations and one example row before freezing this plan. The unit is its one selected doublet, near 8.7–8.8 s relative to the recording start of 28 December 2023 at 17:08:10 UTC. B, C and D are concurrent views of that same event, and filters, widths, channels and clock choices do not add encounters. Prior selection used similar gaps. The observation concerns sound arrivals and the possible path assignment. No identified sender, listener, response, prediction time, biological target, blind split or power claim enters the study. There is no reservation and no attempt to infer source count.

## Pinned inputs and permitted use

Read the published #5043 files under [surface-depth-gap](../surface-depth-gap/README.md) at base commit `39df4cc25ff3271bc66df2bb73a8aa34e459c36d`. Pin Git blob IDs for `gaps.tsv` (`f955997a357c4ff4e78719454445aaa075ac547e`), `plan.md` (`30f51d78e57c2601bef214b6028a9b308740d024`), `README.md` (`e17416a890127de1c06a9af05f20cbb3e0a3b5fc`) and `measure.py` (`32e0462618e7af9a09b93677bf5e15addcbfd2bc`). The scorer reads the TSV, the other files document the locator and measurement bounds. It makes no call to the parent extraction code. Underlying recordings are [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) by Rychen and colleagues, ETH Zürich, CC BY 4.0. No raw samples, geographic positions or sound profiles are used. Treat all same-day S09 work as potentially overlapping. The [known-fault list](../../tools/known-faults.md) has no item indexed to S09. The published marks are energy peaks with recipe-dependent alignment, and the parent does not establish calibrated clocks, first arrivals, array geometry or an independent sender assignment.

## Timing constraints

Group rows by their exact filter, energy width, reference and pick mode. Keep both BD and CD for every group and require an identical D gap interval. The own-pick recipe does not depend on the reference, so verify those rows repeat before retaining the best-reference copy for the primary summary. The support count is 18 distinct recipes, with the 6 duplicate copies reported. Abort for missing rows or mismatches. There are no outcome-dependent row exclusions.

Use whole-recording seconds at 100 kHz and preserve decimal table values. For i at B and C, the actual unknown early-arrival lead over i, in the sense D time minus i time, is bounded below by the recipe's `lead` and above by the difference of the published early search centers plus the two maximum pick displacements. Own picks can move by 55 ticks on each buoy. Aligned picks can move by 92 ticks, from the 55-tick local-center range plus the 37-tick alignment range. Fractional interpolation stays within that alignment range because only interior peaks are interpolated. Allow half the last printed digit outward for table rounding. As a fixed witness choice set each lead to the larger of its outward-rounded lower bound and the center difference (61.800 ms for B, 104.700 ms for C). Fail input validation if the implied interval is empty. Hold those leads fixed. These are admissible values of the published intervals taken separately. The TSV gives marginal channel envelopes rather than joint early/late picks. It cannot establish that the selected leads and gaps came from a common channel set.

For B and C use their respective deep gap intervals and for D use the shared shallow interval. Round each bound outward by half the last printed digit. First test the published gap envelopes directly. Then enlarge each gap interval by at most **0.500 ms at its late mark alone**, leaving the constructed early marks fixed. The second allowance is a static witness subset of the parent's per-timestamp scenario. The recipes are repeated ways to measure one doublet, each fit separately with one common geometry across its three buoys.

## Geometry and decision

Use a stationary homogeneous water slab, smooth horizontal surface and seabed, fixed receivers at the nominal depths B 19.1 m, C 19.4 m and D 9.6 m, and sound speed 1475 m/s, inside the parent's range. No horizontal baselines are assumed. Each receiver may have its own horizontal distance and azimuth from a single source. For seabed depth H, let source depth z equal H minus d, where d is its height above the seabed. The source must be at least 0.1 m below the surface, and receivers lie above the seabed. Search integer d from 1 through 256 m, continuous H in [25, 1000] m, and continuous D direct travel time T in (0, 2] s. Require every direct time T_i = T minus the constructed lead for i (lead 0 for D) to be at least 1 microsecond. This finite grid and the fixed choice of leads, depths and speed limit the search. A valid witness is sufficient for compatibility within the stated projected intervals. Failure does not exclude a bottom return outside the search.

In seconds and metres the planar image-source equation is

```text
g_i (2 T_i + g_i) = 4 d (H - h_i) / c².
```

At fixed d the gap inequalities for H and T are affine because g is nonnegative and its interval endpoints are known. Real horizontal ranges require `|H - d - h_i| <= c T_i` for every receiver. Require nonnegative ranges and recover each from `r_i² = (c T_i)² - (z - h_i)²`. For each recipe and allowance do exact rational feasibility by eliminating H between all upper and lower bounds. Choose the smallest feasible d, then the midpoint of the feasible T interval and the midpoint of the resulting H interval. Verify every bound by reconstructing direct and bottom-image distances in a separate checker. The checker also independently intersects the affine constraint boundaries in two dimensions and reproduces feasibility for every recipe and the chosen d. For each witness report the predicted surface-minus-direct gap and whether the surface path would arrive before the fitted seabed path. A possible earlier surface return is compatible with this timing test only as an unassessed arrival: the released marginal marks have no information about its absence or amplitude.

Compare the number of recipes with a joint flat-bottom witness at zero and 0.500 ms against the published surface exclusion, whose scope remains the original stated model. Give all recipe outcomes, including failures, and report the witness for the first passing recipe in ascending numeric band, width, reference and pick mode, using the stricter allowance where that recipe passes it. One passing recipe establishes compatibility **of those projected timing envelopes**. A failed search across all recipes leaves the bottom explanation unresolved outside the prescribed subset. A witness does not verify the real bathymetry, receiver positions, direct or reflected peaks, propagation or emission identity. No across-recipe inference, independence claim or progress change follows.

## Replay

Python 3 standard library from the repository root.

```sh
python -I experiments/recheck-doublet-flat-bottom/score.py
python -I experiments/recheck-doublet-flat-bottom/check.py
```

Report the known first-surface comparison alongside the bottom-feasibility counts and the witness's required geometry. Keep the decision for every recipe and show feasible witnesses and stop at the timing result.
