# T-5119 · Replay the clock reset test

[Argument and results](../../discoveries/clock-jump-order.md) · [Initial plan](plan.md) · [Required phase replacement](revision.md) · [PR #5119](https://github.com/DenisSergeevitch/whales2human/pull/5119)

From the repository root with Python 3.11 or later, standard library only, assertions enabled, no inputs, network or manual steps, run

```sh
python3 -I -B experiments/clock-jump-order/test_order.py
python3 -I -B experiments/clock-jump-order/recount.py
```

[Fractional calculation](test_order.py) uses the triangle inequality and checks the axis attains the interval. [Integer recount](recount.py) uses 7680 ticks per sample and intersects integer windows. It reports each signed amplitude and the worst gaps in units of 1/256 sample. Its final example uses ticks. Codex implemented these separately. The recount was run before consulting the fractional implementation. Neither is an external review.

Both first reproduce the initial plan's failure and test nine new phases. Expect the following totals from the four modes in each split. E counts wrong signs including a decision at a tie. P counts decisions in the protected band and can overlap E. The scripts show per-mode fractions and fixed-condition collisions.

| Split | Rule | Cases | Decisions | Withheld | E | P |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Primary | T3 | 1056 | 838 | 218 | 218 | 154 |
| Primary | T4 | 1056 | 432 | 624 | 0 | 0 |
| Sensitivity | T3 | 1320 | 1072 | 248 | 315 | 210 |
| Sensitivity | T4 | 1320 | 514 | 806 | 0 | 0 |

For shared steps only, expect 8 and 15 collisions within fixed phase and amplitude strata. The first example has earlier and later gaps −5760 and +5760 ticks, with the same reading −9570 ticks.

## Inputs and credit

[S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays) · Y.-T. Lin, WHOI, BOEM and NOAA NCEI (2023), spacing and nominal rate via [#5048](https://github.com/DenisSergeevitch/whales2human/pull/5048) at 06a53a1. **S5119R** · Ying-Tsong Lin (2021), [Three-dimensional propagation of seismic airgun signals in the Mississippi Canyon area of the Gulf of Mexico](https://doi.org/10.1121/10.0003451), JASA Express Letters 1, 026001, p. 3, 9765.625 Hz only. Article rights remain with the author, link only. Original synthetic arithmetic, no recordings or event rows.

The [source ledger](../../SOURCES.md#use-log) credits the archive. Its [metadata](https://doi.org/10.25921/5zsb-7z22) are public with citation requested and no warranty. No source material is redistributed. The two rates enter the width formula in the plan as a design choice. No receiver's realized error is inferred from them. The 1500 m/s constant, geometry and rounding convention follow the synthetic model in [#5048](https://github.com/eugeneasib/whales2human/blob/06a53a1ce037fc633b1015f46be2b1172fcf1519/experiments/two-inner-arrivals/exact.md). See the first plan for related version IDs. The clock schedules and signs are constructed here.

## Reset between acoustic arrivals

[Follow-up plan](crossing-plan.md) · [Results and signed example](../../discoveries/clock-jump-order.md#when-the-reset-falls-between-microphones)

Use the same Python environment from the repository root.

```sh
python3 -I -B experiments/clock-jump-order/crossing.py
python3 -I -B experiments/clock-jump-order/crossing_check.py
```

[Fractional intersections](crossing.py) and an [independent integer replay from absolute clock readings](crossing_check.py) use the same synthetic schedules. Look for ten matching `TOTAL` rows, five rules per grid. Each reports the acoustic count, empty intersections, true-phase exclusions, order cases, decisions, refusals, errors, protected-band calls and false later calls certified for arbitrary directions.

Rule 1 gives 24/9783 and 47/6668 order errors per decision. Rule 5 gives 0/16573 and 0/13555 with no phase loss. The integer program prints each of the 25 schedules separately, including the zero-step control. The rational program groups by signed amplitude and by the number of earlier microphones. It ends with a selected reversal and decisions [1, 0, 1, 0, 0], where 1 means later and 0 means withhold. All source credit above also applies here.

## One wrong segment label

[Plan](labels-plan.md) · [Results and proof](../../discoveries/clock-jump-order.md#one-wrong-segment-label)

Run the [rational calculation](labels.py) and [independent integer calculation](labels_check.py) in the same environment.

```sh
python3 -I -B experiments/clock-jump-order/labels.py
python3 -I -B experiments/clock-jump-order/labels_check.py
```

Compare the 120 numeric `ROW` lines by grid, rule (1–5), flip (0 clean, 1–4 receivers in order, 5 movement) and true crossing (0 or 1). The columns then give cases, decisions, refusals, errors, protected calls, phase losses, empty intervals and largest absolute wrong gap in 1/256 sample. The rational program also prints totals and error fractions, including a recount without reference flips. In the constructed pair expect decisions [−1, −1, −1, 0, 0], where −1 means earlier and 0 means withhold.

An initial rational implementation added a travel time in samples to an age in seconds. The integer replay disagreed. Those invalid T5 error counts were 1552/11839 and 1319/11664. Dividing by 9766 as specified in the plan restored 1552/11631 and 1396/12197. The corrected program checks the margin against distance divided by sound speed and tests the phase interval [−1/2, −123/320) for marks (0, −163, −489, −652) at H = 24 with zero jump. No grid, threshold or scoring rule changed. The replays check arithmetic on dependent cases. Source credits above apply throughout.

## Hidden faults

[Plan](faults-plan.md) · [Results and equal-input pair](../../discoveries/clock-jump-order.md#when-the-input-looks-valid)

```sh
python3 -I -B experiments/clock-jump-order/faults.py
python3 -I -B experiments/clock-jump-order/faults_check.py
```

The first script imports the frozen label rules in this directory. The second runs separate integer clocks from alignment. Compare the 1152 lines starting with `ROW` after sorting. The key is grid, clock arm, input, integer flip mask (bit 0 for the reference, then 25, 75, 100 m and movement), method. Input suffixes 0 to 3 index receivers in that order. The counts are presentations, decisions, missing, empty, ambiguous, errors, protected calls, phase losses on complete inputs, cases requiring refusal by missingness or protected gap, violations of that requirement and largest absolute wrong gap in 1/256 sample. An error includes a decision at a tie. Cases equal decisions plus the three refusal counts. All rows matched in the two Codex implementations.

For example, pooling all flip masks and both clock arms for a late pick at receivers 0, 25, 75 and 100 m, expect T6 errors per decision of 1396/8002, 558/8557, 1194/10441 and 1026/9839 on A. On B expect 408/5512, 478/8496, 0/5874 and 768/8654. Each receiver has 35200 presentations per grid. The first script also prints selected extreme failures. The pair with gaps ±1/4 was selected after scoring, verified in both scripts and adds no cases.

## One suspect mark

[Plan](triples-plan.md) · [Results and proof](../../discoveries/clock-jump-order.md#allowing-one-bad-pick)

```sh
python3 -I -B experiments/clock-jump-order/triples.py
python3 -I -B experiments/clock-jump-order/triples_check.py
```

Compare all 192 sorted `ROW` lines. Each key is grid, arm, input and rule. Digits after late or drop index receivers 0–3. The next eleven fields are cases, decisions, missing, empty, ambiguous, errors, protected calls, true phase losses on complete inputs, correct and wrong calls respectively withheld relative to full, and new calls after an empty four-way set. For C and D the last two fields give errors and decisions in the worst group of 88 settings, with ties broken by larger decision count. They are unused zeros on A and B. The first script also prints examples outside the one-pick limit.

The rational calculation intersects every triple. The separate integer implementation sweeps interval endpoints and counts how many receivers support each region. All rows matched. In the first rational run the zero gap used floating division for zero, giving exactly representable dyadic readings. Representing that gap as a fraction left all 192 rows unchanged. Expect T7 to make 1948 and 2059 calls with one delayed pick on C and D and zero errors. With two delays expect 89 and 188 errors. No additional inputs are needed.

## Midpoint replay

[Plan](midpoint-plan.md) · [Derivation and results](../../discoveries/clock-jump-order.md#using-a-shared-step-once)

```sh
python3 -I -B experiments/clock-jump-order/midpoint.py
```

This imports the frozen grid helpers from triples.py. Each of the 240 rows names the grid, arm, input, direction test and rule. The eleven counts are cases, decisions, missing, empty or lacking a witness, ambiguous, wrong order, protected calls, true location excluded on complete inputs, decisions gained, dropped and reversed vs T7. True location means reference phase under T7 and midpoint under T8. The lower convexity bound is rounded outward by allowing equality. Using a strict edge when the inner receiver is beyond zero did not change any exclusion count.

For example, on E with a reset and the last pick late, the certificate gains 312 decisions, going from 128 to 440 out of 2112. On F the gain is 328, from 126 to 454. There are no wrong calls in either comparison. A separately implemented local integer replay using the absolute clocks of triples_check.py matched all 240 rows. The supplied rational script is sufficient for reproduction.

## Oblique replay

[Search design](midpoint-plan.md) · [coverage bounds and exact example](../../discoveries/clock-jump-order.md#when-the-coverage-floor-is-impossible)

```sh
python3 -I -B experiments/clock-jump-order/midpoint.py --oblique
```

Each of 40 W rows gives grid, sign of q, clock arm, pick condition, N inputs, P protected, C_A and C_L opposite-order inputs for one arbitrary mark and one bounded delay respectively. Subtract P and **one** C from N to get the corresponding coverage numerator ceiling. C_L is included in C_A. Keep the two clock arms and the individual strata separate.

| Arm | N | P | C_A | C_L | Range of ceilings A | Range of ceilings L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Synchronous | 1760 | 480 | 859 | 692 | 16–26 of 88 | 17–40 of 88 |
| Drift and reset | 42240 | 11520 | 25390 | 22625 | 194–334 of 2112 | 332–486 of 2112 |

The code eliminates q by comparing every lower line with every upper line in reciprocal range. For a fixed gap sign the movement step status is constant over the search interval. Since |v| < 6.5 and trial movement origins have magnitude at most 9.5, the upper gap limit of 16 always holds. Only the most favorable feasible origin for each sign and promise is needed. The replay verifies each used witness by exact forward comparisons. A separate local Codex calculation clipped polygons in the two coordinates and merged open intervals of movement readings. All 40 rows agreed. The 240 previous axial rows are unchanged. Reused E/F settings, repeats and the sign choices form a sensitivity check on dependent artificial inputs.

## Bounded delay replay

[Design](midpoint-plan.md) · [attainability and failure](../../discoveries/clock-jump-order.md#what-a-delay-guarantee-buys)

```sh
python3 -I -B experiments/clock-jump-order/midpoint.py --late
```

The 184 L rows give grid, sign of q, clock arm, condition, N, then calls, refusals, errors, protected calls and true midpoints outside the retained union. Repeat those five counts for the reference control. An error rate per call is undefined for zero calls. A protected call can also be wrong. The control uses only the reference window to compare times, after requiring the same unexpanded four-channel witness. Its midpoint check uses the expanded reference window alone.

Even ticks are two units of 1/960 sample apart. A fit at the true midpoint has a neighbor within one tick. Expanding the windows by two ticks before testing that neighbor preserves strict feasibility. The implementation skips a block only if its relaxed limits fail, and accepts a whole block if one unexpanded geometry fits every center. Otherwise it splits the block down to single centers. A separate local Codex calculation used polygon clipping and checked the nearest ticks for each true midpoint. All rows agreed. The older 240 axial and 40 oblique rows were unchanged.

On the previously seen E–H settings this enclosure made one fewer call than the exploratory continuous projection, on synchronous E at positive q with the 25 m pick late (33 versus 34 out of 88). With the hidden early pick on G/H the enclosure gave 6032 errors in 16769 calls against the earlier 6036 in 16785. On I/J the hidden early pick produced 4513 protected calls and 19558 lost midpoints for the full fit. These are counts on dependent synthetic grids. No event frequencies or field error bars follow.

## Aggregate replay

Run from the root with Python 3.11+ and assertions enabled. These commands need no recordings, event files or network.

```sh
python3 -I -B experiments/clock-jump-order/midpoint.py --audit
python3 -I -B experiments/clock-jump-order/midpoint.py --counts 4000 299 0 1 100 0 0 3600
python3 -I -B experiments/clock-jump-order/midpoint.py --counts 4000 300 0 0 99 0 1 3600
```

The audit prints N, tables, comparisons defined, narrower ranges, positive differences possible only under separate bounds and tables with a possible hidden failure as defined in the [plan](midpoint-plan.md#independent-review-of-the-order-calls). Run `--late` to check nesting on the existing grids. See [the comparison](../../discoveries/clock-jump-order.md#reviewing-extra-order-calls).

For an independent review use one fixed split and stratum at a time. Before seeing outcomes, freeze the protocol, independent groups, reference standard, eligibility, timing bounds and direct-path checks. Retain one preselected opportunity per group, including missing equipment and failed assemblies in N. Use the same input and witness for both calls. Withhold where the timing and single-delay assurances are absent. Stop if a control decision is absent from the full decisions or has a different sign. A count table alone cannot check these conditions.

Give `--counts` eight nonnegative integers in this order.

1. Total N before filtering, positive.
2. Good, bad and unresolved counts for calls common to both rules.
3. Good, bad and unresolved counts for additional full calls.
4. Both withheld, including missing inputs.

A good call has an independent reference entirely beyond the guard in its predicted direction. A wrong or protected call counts once as bad. If the reference permits both good and bad, or is missing, count unresolved. Use the same judgment for each shared decision. Retain reasons for refusals and reference gaps separately. The last seven numbers must sum to N.

The output gives coverage and exact lower and upper fractions of bad calls. `full`, `control` and `added` use the respective calls as denominators. `per_input` uses N for the full rule. `delta` is the paired difference and `separate` the comparison ignoring shared outcomes. Undefined means no denominator. Treat unknowns as potentially bad when assessing failure. Even zero known errors with no unresolved calls gives no population guarantee.

Keep private checks with their owners. Use only author-approved, already published nonidentifying aggregates for external comparisons. Suppress small or reconstructible cells, including differences between releases. Do not submit records, event rows, timestamps or withheld outcomes.

## Same readings, opposite order

Run `python3 -I -B experiments/clock-jump-order/midpoint.py --pairs` with Python 3.11+ and assertions from the root. No input files or network. [Plan](midpoint-plan.md#can-the-marks-certify-the-sign-of-a-pick-error) · [counts and example](../../discoveries/clock-jump-order.md#when-an-early-pick-looks-like-a-delay).

CONTROL prints inputs, calls, refusals and bad calls for the direct and delayed catalogue. Each EARLY row gives the channel, inputs, matches, opposite orders, then opposite orders with a call. WITNESS prints the early channel, four normalized marks, 16 times the movement reading, L sign, then the early and allowed histories. Each history gives metres, 1024 times the cosine, 16 times the normalized direct arrival at zero and the affected channel (−1 for direct). The shifts are −4 on the early side and +4 on the delayed side. The movement gap is the reading minus that direct arrival.

An integer square root fixes the rounding bin because the remaining numerator is integral. A separate distance comparison verifies the examples. For a fixed mark vector, the smallest and largest allowed origins suffice to test for an opposite order. The discrete gaps avoid the guard. A second Codex enumeration agreed on the counts using the same frozen L scorer. A separate set lookup reproduced the matches and opposite orders without using the extreme origins. This is a software check only. Earlier commands are unchanged.

## Beacon replay

Use Python 3.11+ with assertions from the root, `python3 -I -B experiments/clock-jump-order/midpoint.py --beacons`. [Plan](midpoint-plan.md#can-an-independent-pair-of-positions-rescue-order-calls) · [results](../../discoveries/clock-jump-order.md#two-surveyed-beacons).

Each BEACON row gives list, sign of both cosines, true index (0 or 1), clock arm, pick and rule. The rule any permits an arbitrary value on one present channel. The rule bound requires an error within four samples on that channel. Next come N, order calls and errors, label calls and errors, position calls and errors, losses of the true midpoint for the correct label, excluded labels summed over inputs, maximum angular span in degrees and masked copies with any decision. Refusals equal N minus calls for each endpoint. Each row has 4N masked copies, N for each missing hydrophone. No interval from repeated synthetic trials represents field uncertainty.

Two Codex implementations agreed on the integer counts in all 432 rows. The second checked rounding by squared distances and found interval extrema by counting support at endpoints. Its first diagnostic used the wrong scale for a jump in half-sample units. Correcting it to 240 midpoint ticks per half-sample of jump and verifying against the exact midpoint changed only the loss diagnostic in that implementation. The count comparison uses the corrected replay. The maximum spans use identical candidate cosines and agree to within 10⁻¹² degrees. No method or scoring threshold was fitted.

## Beacon ambiguity replay

Run `python3 -I -B experiments/clock-jump-order/midpoint.py --twins` from the root with Python 3.11+ and assertions. [Plan](midpoint-plan.md#could-a-better-clock-fit-distinguish-the-two-beacons) · [argument and witness](../../discoveries/clock-jump-order.md#how-many-beacon-refusals-are-unavoidable).

TWIN prints list, cosine sign, true label, clock arm, pick, N, G, Z, J, total order calls under any and bound, their order calls among J, total label calls under any and bound, and N−J. G is a match on the scoring grid. Z adds no-step alternatives. J also adds common steps in the reset arm. Each original input counts once per set even when it admits several alternatives. TWIN_EXAMPLE gives sign, original label, marks, movement reading, original parameters (s, r, u, a, cut, channel, error), original gap, alternative parameters (s, a, cut, channel, error) with zero rates, alternative gap, rule index (0 any, 1 bound) and order sign.

For a zero-rate witness, in units of 1/64 sample, each direct mark m requires a clock origin in the inclusive integer interval from 64m−32−floor(64t) through 64m+31−floor(64t). Subtract 64 times any integer pick error. For a cut between receivers, intersect these intervals on each side. The two origins can differ by at most 96 ticks. For a negative cosine the suffix arrives first. The replay verifies the cut sides and reconstructs the marks at the selected origins using squared distances. Movement stays on the same side of each additional cut as zero.

A separate Codex implementation directly built sets of attainable rounded vectors for the phase and step grids, then added the single-channel errors. All 216 rows matched. The 432 earlier rows retained their order and label counts. The additional histories witness ambiguity beyond the scoring grid. A failure to find one does not certify uniqueness.

## Reset log replay

Run `python3 -I -B experiments/clock-jump-order/midpoint.py --segments` from the root with Python 3.11+ and assertions. [Plan](midpoint-plan.md#which-side-of-the-reset) · [results](../../discoveries/clock-jump-order.md#which-picks-fell-after-the-reset). Use the same synthetic inputs and credits as the beacon replay.

* LOG_EDGES checks half-open rounding, an unobserved phase, the signed step endpoints, invalid inputs and strict guard comparisons.
* JOIN prints list, cosine sign, label, pick, N, original collisions J, collisions K with matching flags, old bound order, label and position calls within K, then N−K. There are 108 rows. A zero-rate alternative with all bits equal can put the cut at ±1024. The other cuts use the previous three splits. The program reconstructs the picked marks and unrounded movement for each retained alternative.
* LOG prints test number, list, cosine sign, true label, pick, flipped channel (−1 for intact), absolute step in quarters, rule, N, order calls and errors, label calls and errors, position calls and errors, true phase losses (loss of the midpoint for base), excluded labels summed over inputs, empty fits, tested single-channel masks and maximum angle span in degrees. There are 216, 1296 and 1728 rows for tests 2, 3 and 4. Every row has 1056 inputs. BAD_LOG shows an unsafe selection with the row key, marks, true flags, reported flags and selected label.
* base ignores flags. trust assumes correct flags and is intentionally unsafe in test 3. safe allows up to one bad flag. cal also takes the signed step interval. All use the ±4 pick bound. The time guard for the phase projections is E + (34 + E/9766)/1024 with E = 1/256 sample. At equality the rule abstains. The old midpoint baseline adds 3/4 sample.

A separate Codex implementation enumerated attainable rounded vectors for the join. For the decision rules it counted interval support, clipped phase rectangles by the two step limits and evaluated the vertices. All 108 join rows and the decision, error, phase loss and exclusion counts on all 3240 LOG rows agreed. In the first combined run a boundary test incorrectly required the entire step range on every repaired flag pattern. An unobserved side guarantees this equality. With picks on both sides only a subset may remain feasible. We now check both unobserved sides separately and verify feasibility and guard ties over the union of repairs. No estimator, threshold or score changed. The previous twins replay still matches. This checks arithmetic on dependent synthetic grids.

## Residual replay

[T-5119 evidence](../../discoveries/clock-jump-order.md#why-the-last-66-beacon-refusals-depend-on-the-clock-model) · [plan and scoring](residuals-plan.md) · [#5359](https://github.com/DenisSergeevitch/whales2human/pull/5359). Same synthetic geometry and [credit](#inputs-and-credit). No data files. From the repository root use Python 3.11 or later with assertions enabled.

```sh
python3 -I -B experiments/clock-jump-order/residuals.py
```

The script imports the unchanged midpoint and triples methods. Expect 407 lines. GROUP gives inputs, order, label and position calls. K accounts for 638 inputs, the rule calls 352 labels and 66 refusals remain. RESIDUAL gives phase, receiver drift, step, cut, marks, actual flags and order count per setting. VECTORS counts distinct acoustic observations with flags. CONTINUOUS checks 66 matching histories and 24 orders, including the lower bound on the alternative's distance from rounding edges.

For the continuous exclusion, bracket each direct path by squared-distance tests at resolutions of one millionth and one billionth of a sample. Widen the suspect path by four samples on both sides. Subtract time and drift from each rounding bin. For rates tied to a single r, each lower phase bound is affine in r, as is each upper bound. Require every lower bound to lie below or at every upper bound on the same side of the jump. Across sides allow 1.5 more. Intersect these linear inequalities with the rate interval. Relaxed endpoints can rule a history out. To admit one, check its marks in the original half-open bins, its four flags and the movement reading exactly.

GRID gives test, list, cosine sign, true label, pick, rule, opportunities, order calls and errors, label calls and errors, position calls and errors, lost true phase fits, excluded site labels summed over inputs, empty fits, mask trials and maximum angular span in degrees (zero if no pair remains). Each stratum has 1056 opportunities. Subtract calls from opportunities for refusals. Divide errors by calls only when positive. A lost fit includes a step outside the assumed bound even when both phase projections separately contain the truth. The maximum span on either test is under 0.12931 degrees. Test 3 prints 324 rows and three LOST_CALLS comparisons (order, label, position), all zero losses. Test 4 prints 72 rows. All 1368576 and 304128 single-receiver masks respectively yield no calls.

A separate local implementation used forward candidate tables for K, exact distance checks, the clean-channel sum bound and an integer-scaled movement comparison. It agreed on the residual groups and all 396 rows of decision, error, lost fit, exclusion and empty counts. The 216 baseline and exact-log rows also matched the earlier replay. These checks share the same synthetic inputs. Repeated gaps, clock settings and masks do not supply independent encounters.
