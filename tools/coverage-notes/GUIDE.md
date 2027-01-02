# Local custodian guide · W2H group summaries 1.0

**Only a data custodian with permission to process these summaries should use this program.** Its input is an approved set of group counts, binned errors and optional aggregate losses prepared on your own system. It never needs a recording, click time, trajectory, individual prediction, name, animal ID, date or GPS position. Please do not send the input. All examples in this folder are invented.

## Smallest useful check

Choose just one study type. For paired behaviour, start with [flow_example.json](flow_example.json). This mode counts eligible matched comparisons without a dive outcome or model score. Run it only if the corresponding aggregate coverage checks have already been authorised. If no such summary exists, an account of which fields are missing is useful. For passive localisation, order-of-events measurements can be omitted.

### Run offline

The only program required for computation is [custodian.py](custodian.py). Tested with Python 3.12.16 on Linux. Only standard library modules are used. Work in a private local directory with no cloud synchronisation. Do not use shared or network paths.

```sh
python3 -I -B test_custodian.py
python3 -I -B make_example.py new-example.json
python3 -I -B custodian.py new-example.json new-draft.json
python3 -I -B custodian.py flow_example.json new-flow-draft.json
```

Compare the fictional outputs with [expected.json](expected.json) and [flow_expected.json](flow_expected.json). The program takes two paths, a local plain UTF-8 JSON input file and a new output file. Use different paths for each run. It refuses to overwrite a file and creates owner-only output under POSIX permissions. On other platforms verify local access controls. Exit codes 0, 2 and 3 indicate completed draft, invalid command or input, and output failure respectively. A rejected input produces no new draft. In case of a storage failure discard a partial output.

## Before preparing an input

1. Confirm local authorisation and permitted publication scope separately. Retain all local identifiers and your version crosswalk privately. Select fixed processing rules before evaluating held-out controls. Keep the methods and decision cutoffs together with the local protocol.
2. Unite linked encounters, repeated tapes, versions of the same recording and shared individuals whenever they prevent independent inference. Each independent cluster counts once in one study block. Do not split connected encounters to meet thresholds. For calibration, an independent run must have a separately justified error source. A calibration shared across runs can induce dependence.
3. Define mutually disjoint slices in advance. Use `mixed` for a single all-conditions slice. When a cluster spans conditions use one predefined assignment or one mixed block. Avoid releasing an inclusive total alongside constituent slices. The program does not reconcile overlapping releases or prove independence.
4. Save only summary counts and permitted aggregate losses after the same quality checks in both arms. Never impute unknown counts as zero. If a necessary field is unavailable, omit the corresponding block locally. Missing blocks must not be interpreted as negative findings.

### File contract

Use the field names in [example.json](example.json). Required keys are exact, and unexpected keys, duplicate keys, non-finite numbers and duplicate group codes are rejected. Numerical counts are nonnegative integers at most 10,000,000. JSON nulls, numeric strings and booleans are invalid for counts. File size limit 16,000,000 bytes. Up to 64 study blocks and 10,000 aggregate rows in total. Each row represents at least five windows in P3, five calibration trials in P4 or five candidate triples in P5. These practical support checks can exclude small studies. Log exclusions locally. If no scientifically justified grouping meets the rule, leave the block out.

- `schema` equals `w2h-groups-1.0`. Use `purpose` equal to `synthetic` for demonstrations or `authorized_aggregate` for approved summaries. No other mode is accepted.
- `attest` must contain exactly the four booleans `approved_aggregates`, `independent_groups`, `disjoint_slices` and `no_personal_data`. Set them to true only after checking. They are declarations, and the script cannot independently check the source data.
- `studies` is a list of blocks. Each has `kind`, `condition`, `versions`, `attest` and a nonempty `groups` array, plus the section-specific switch described below. Each row starts with a local integer `group` from 1 to 9,999,999 that is unique across this input. Use arbitrary codes. The program emits no such codes.
- Version values are short publication-safe aliases such as `v0001`, limited to a letter v and four digits. Do not encode identity, locations or dates in them. A block with a given kind, condition and version mapping can occur only once per clock mode. The aliases are included in output so the custodian can attach a separately reviewed description of methods, settings and calibration versions. Exact equality of implementation cannot be inferred from aliases alone.

### P3 · Paired detector errors

Use `truth` equal to `natural` for independent event reference or `insertion` for known synthetic target insertion into reference windows. In the latter case the false target refers only to the scheduled target. Keep the two designs separate. No decision of detector A or B may determine which windows receive reference review. Use the same target tolerance and a documented one-to-one assignment rule.

- Choose `condition` from `mixed clean weak overlap echo gap noise drift combined`. Define the categories and cutoffs locally. Include a separate alias for `protocol reference detector_A detector_B`.
- Confirm `independent_reference paired_windows reviewed_without_trigger`. Independent reference must include windows in which neither detector issued a trigger. The comparison pairs the two methods on each reviewed window.
- Each aggregate row has `present` and `absent`, two 3 by 3 count matrices for independently confirmed target and target-free windows. Rows describe A, columns describe B. The axis order is yes, no, defer. Both arms are kept even when only one answers. Unknown reference labels cannot be placed in either matrix. Each block needs both classes.
- The [1,1] cell with zero-based indexing counts joint misses in `present`. The [0,0] cell counts joint false targets in `absent`. Risks use windows where both methods decided. The risk of B when A was wrong further conditions on A’s error. Undefined risk is null. Coverage uses all reference windows of that class. Report the two matrices and coverage together, since abstaining on difficult windows can make conditional risk look small.

These are pooled per-window descriptions. They do not establish matched 80% coverage, superiority of an algorithm or per-hour false-alarm rates. The program cannot reconstruct errors missed by an incomplete reference.

### P4 · Independent calibration

Use `with_order` true only when an independently known temporal order is available for every included test. Otherwise set it to false and omit `order`. Clock and source references must be independent of fitted test-track choices. Log the coordinate system, orientation, propagation model, calibration date range, tolerated reference error and bins in your local protocol.

- Choose `condition` from `mixed buoy bottom planar nonplanar moving`. Version aliases are `protocol reference geometry clock localizer`. Confirm `known_source independent_test known_clock`.
- The mutually exclusive counts `single multiple empty` describe one retained spatial region with one predefined point estimate, multiple spatial alternatives, and no solution. `inside` counts trials where the union of reported regions contains the independent reference under the predefined convention. It is at most single plus multiple. Failures still contribute to the denominator for coverage.
- `position_m` counts nonnegative Euclidean position errors on the single-solution subset. Upper edges are 0.5, 2, 5, 10 and 50 metres, then an overflow bin.
- `direction_deg` on the same subset counts the angle between estimated and reference direction vectors in [0°, 180°]. Upper edges are 1, 5, 10, 20 and 45 degrees, then the remaining bin.
- Select one `clock_mode` per P4 block. The `utc` mode (also used for legacy inputs with the field omitted) measures the maximum absolute device timing error against an independent UTC reference across all required channels per trial. The `pair` mode measures the absolute residual difference |error_i − error_j| for a **predefined pair** of devices, after accounting for the independently known physical delay. Pair mode requires a trustworthy relative timing reference, even if UTC is unavailable. Two absolute-error histograms cannot be subtracted to obtain the relative one. Use separate disjoint blocks for different modes, and check `metrics.clock_mode` on output.
- `clock_ms` counts one measurement under the selected mode per trial. Upper edges are 0.001, 0.1, 1, 3, 7 and 10 milliseconds, then overflow. This histogram covers all trials, including unresolved ones.
- Bins start at zero. Each cutpoint belongs to the higher bin. Position and direction each sum to `single`. The clock histogram sums to the trial count. Retain the full denominators alongside binned errors. A specification for clock synchronisation cannot be substituted for measured residuals.
- If available, `order` contains counts in order correct, wrong, undetermined. All trials count once. Unresolved order must include at least all empty spatial results. Risk uses only decided orders.

The pair histogram loses the sign of the clock difference. Even identical absolute histograms can lead to different order errors, as shown in [the clock audit](https://github.com/DenisSergeevitch/whales2human/pull/4708). Use `with_order` only with a known independent reference and count the decisions directly. Keep separate local counts by gap and true direction if needed. The fixed schema cannot represent every such split. Do not divide a single session into artificial independent groups.

The program cannot recover continuous quantiles from fixed bins. It does not predict identity, audibility or the existence of a response.

### P5 · Matched forecasts or feasibility only

Use `condition` from `mixed primary transfer`. Primary and transfer groups must be disjoint. The unit is a matched triple of one verified quiet window and two different signal forms by the same sender in comparable circumstances, with an independently measured potential listener. Define timing of signal availability by the later of plausible arrival of the required part and predictor readiness. Anchor the quiet window comparably. Assess timing uncertainty and exclude unresolved exposures from this design.

The program counts prepared triples. It cannot find or validate them. The five-candidate minimum per group and ten-group reporting minimum can exclude small studies. A qualitative availability check is useful even then.

For an initial check set `flow_only` to true. Require only versions `protocol clock attribution` and attestations `paired_tags verified_quiet`. For scoring set it to false and include versions `M0 M1 M2` and additional attestations `frozen_predictions future_excluded identical_masks`. M0 uses prior history and environment. M1 adds signal presence and coarse features such as duration and level. M2 adds the normalised order of inter-click intervals. Use separate training and test groups. A visit with exposure outcomes already used for tuning is unsuitable as an independent test.

The following counts define a sequential filter. The first five are cumulative counts of entire triples.

1. `candidates`, predefined opportunities including a proposed quiet match.
2. `synced`, both tags adequately aligned with known timing uncertainty.
3. `assigned`, speaker and listener sufficiently identified and temporal order usable.
4. `covered`, complete independent history and follow-up. For the proposed endpoint require at least 60 seconds before and 12 seconds after decision.
5. `quiet`, fully comparable control with verified absence of the target and adequate recording conditions.
6. `early_triples` and `early_windows` count affected triples and affected windows among those triples where movement had already begun at decision. Exclude an affected triple in full. One to three early windows per affected triple are possible.
7. `surface_lost` counts additional excluded triples failing the initial surface criterion among the rest. `retained` equals quiet minus early_triples minus surface_lost.

For the proposed example, B starts at depth at most 2 m, crosses 5 m downwards during the next 10 s and remains deeper than 5 m for at least 2 s. A matched comparison conditions on being at risk at the decision time. Estimating a total effect requires a different cohort defined before exposure, including possible early responses.

For scoring only, include the following.

- `n_all` equals three times retained, `n_sound` twice retained. `dives_all` and `dives_sound` count outcomes on all windows and the signal subset, including zero events where known.
- `sse_0_all` and `sse_1_all` sum the squared probability error (p−y)² on the same n_all windows. `sse_1_sound` and `sse_2_sound` use exactly the same n_sound windows. The M1 predictions must be identical across the two uses. M1 total loss minus M1 sound loss must lie between zero and the quiet window count. Use decimal sums precise enough to preserve the subset bounds. The check allows no overshoot. Decimal JSON numbers are limited to 4,096 characters and an absolute decimal exponent of 4,096 after accounting for the decimal point. This bounds the size of exact fractions even with exponent notation. All losses must be zero when retained equals zero.
- For each contrast divide losses by their own count inside a group, subtract the extended error from the base error and average over eligible independent groups with equal weight. Positive gain means lower squared probability error. Subtract exact group losses before converting differences to binary floating point. Use accurate floating-point sums for group means and bootstrap draws. Compute gains directly from paired differences, so subtracting the two displayed eight-place means may give a slightly different result. Groups without retained triples contribute to counts only. Gains describe the retained cohort.
- Resample whole group vectors with replacement in 5,000 paired draws, after stable ordering by the numerical scores. The seed is 29122026, and the interval uses linear interpolation between adjacent order statistics at 2.5% and 97.5%. Endpoints coinciding at eight decimal places give null. Outputs are descriptive. No power target, multiplicity correction, training variability, biological conclusion or causal interpretation follows from this interval.

## Before any disclosure

A local draft omits an entire study slice when fewer than ten independent groups contribute, or when a monitored nonzero count cell has fewer than five contributing groups. A scored P5 slice also requires ten scored groups. Checks cover every P3 joint cell, every P4 bin and decision count plus key differences, and P5 sequential losses, early-window bounds, event and non-event cells for sound and quiet, groups with zero retention and selected score boundaries and changes. Structural zeros can appear. A rare cell suppresses all other cells and totals of its slice. Omitted slices have no numeric placeholder or cross-slice total. An empty study list in a draft means no reportable slices, and cannot be interpreted as zero events.

For P5 score changes and distances from zero or maximal loss, the zero-or-five rule applies twice. Count every positive distance first, then count only distances above 10⁻¹² per relevant window. Either check can suppress the whole slice. A few nearly equal floating-point values cannot supply extra support for a larger change. Before any floating-point rounding, use the exact decimal input values for literal support and the quiet M1 complement. For instance, 8.2 minus 0.2 gives 8. Within each group, a model difference at or below 10⁻¹² per window is treated as a tie to M1 in the paired means and bootstrap. These checks do not modify any flow or outcome counts.

This conservative rule is a first screen only. A custodian must still examine sparse intersections, dominance by one group, exact zero cells, previous disclosures, related papers, repeated queries, linkage through version aliases, protected locations and complementary subtraction. Rounding and these thresholds do not guarantee anonymity. Never combine overlapping drafts, including feasibility and scored drafts from the same material. If risks remain, withhold the draft. The program has no upload or publication function. Any use outside the local setting requires a separate data-owner decision.
