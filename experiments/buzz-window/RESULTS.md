# T-5276 · Counts, checks and limits

[Article](../../theories/failed/buzz-window.md) · [Protocol](plan.md) · [Inputs](SOURCES.md) · [Commands](README.md#reproduction) · [Aggregate results](expected.json) · [Bounds](MATH.md)

N uses whole minutes on A. R ends A's cue 30 s before B's forecast. In [expected.json](expected.json), `native` means N and `aligned` means R. The grid changes the end of A's sound window on the published clocks. The separate clock checks change a tag's recorded times. All results reuse encounters.

## Who could be scored?

Starting with the 8,774 B minutes on eight 2019 tags, apply each exclusion once in the order shown. See [forecast.py](forecast.py) and the [protocol](plans/PLAN.md). Both clocks require five complete minutes of motion. The extra partial minute for sound needs baseline coverage. Its whole-minute flag could reveal a later event.

| Disposition | N | R |
|---|---:|---:|
| B history insufficient | 1,773 | 1,773 |
| B shallower than 20 m | 2,037 | 2,037 |
| B had a marked start in the previous three minutes | 3,212 | 3,212 |
| A history insufficient | 786 | 786 |
| Extra partial minute outside baseline | 0 | 0 |
| No recent A start in the two bins preceding the cue | 573 | 568 |
| Forecast made but B outcome unavailable under the mask | 1 | 1 |
| Scored | 392 | 397 |

There were 965 candidates after the first five screens. In both policies one repeat was issued without a gradeable outcome. The **964 gradeable** targets before testing for a recent A start are identical. Giving a skipped forecast zero incremental gain, then averaging equally over encounters, gives +0.001848 nats for N and −0.000666 for R. Removing the partial coverage screen does not change either primary score.

A smaller common denominator is the **417 targets scored by either policy**, again assigning zero gain for a skipped forecast. The corresponding gains are +0.005651 and −0.002828 nats. Of the change, −0.007376 is on shared cases and −0.001102 on cases entering or leaving. Contributions use the size of the union within each encounter. Small discrepancies reflect rounding.

| Encounter | Common | Changed repeat | N only | R only | Union |
|---|---:|---:|---:|---:|---:|
| 241 | 158 | 38 | 11 | 14 | 183 |
| 245 | 66 | 14 | 5 | 6 | 77 |
| 255 | 126 | 19 | 2 | 1 | 129 |
| 259 | 22 | 6 | 2 | 4 | 28 |
| Total | 372 | 77 | 20 | 25 | 417 |

Of those 77 changes, ten were on B starts. None of the 372 B outcomes changed. Seven starts left with the 20 N-only targets, four entered with the 25 R-only targets. Score the 372 after training each rule on its own full training groups and savings are +2.123% and −0.460%. Restrict training as well and savings become +2.194% and −0.609%.

## Four test encounters

A repeat is *x* = 1. The two B columns count starts with and without that repeat. *C* and *F* are mean log losses in nats. *G* = *C* − *F*. *D* subtracts the mean gain after admissible rotations from *G*. Each encounter counts once in the main result. See [dates and group membership](SOURCES.md#group-ledger).

| Rule | Held out | Scored | Repeats | B with | B without | C | F | G | D |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| N | 241 | 169 | 99 | 14 | 15 | 0.357117 | 0.360036 | −0.002919 | −0.000783 |
| N | 245 | 71 | 41 | 7 | 6 | 0.345442 | 0.341067 | +0.004375 | +0.005696 |
| N | 255 | 128 | 109 | 11 | 1 | 0.182752 | 0.180991 | +0.001760 | +0.003429 |
| N | 259 | 24 | 13 | 6 | 0 | 0.512417 | 0.489645 | +0.022772 | +0.005369 |
| R | 241 | 172 | 98 | 14 | 13 | 0.348656 | 0.351367 | −0.002712 | −0.000656 |
| R | 245 | 72 | 43 | 8 | 2 | 0.393385 | 0.380007 | +0.013378 | +0.011960 |
| R | 255 | 127 | 113 | 10 | 2 | 0.185731 | 0.186778 | −0.001046 | −0.000074 |
| R | 259 | 26 | 12 | 4 | 4 | 0.546195 | 0.567992 | −0.021797 | +0.007114 |

N has 38 starts in 262 repeats and 22 in 130 other decisions. R has 36 in 266 and 21 in 131. In each rule 146 forecasts improve. N worsens 246 and R worsens 251. The greatest single cost is 0.254895 nats on 241b row 29690 for N and 0.324931 on 259b row 44140 for R. In each case *x* = 0 and B started. Giving each minute equal weight instead gives +0.489% and −0.161%. The absolute Brier savings are +0.001828 and +0.000614 with encounters equally weighted.

**Timing checks.** Follow [#5063](../repeat-eligibility/plan.md) and [#5164](../recheck-repeat-search-history/plan.md). Rotate repeat flags within each consecutive run, keep the original fits and rebuild the affected A histories. Reject rotations that change eligibility even outside the scored run. Average all legal offsets including identity. N has 113 runs, 52 with both labels, and rejects 46 offsets. R has 115, 48 and 49 respectively. These are conditional comparisons on the observed record.

The required gates are at least 1% saving, positive gain with 259 omitted from the test average, positive *D* on at least three encounters and positive mean *D* after each single omission. Each encounter must include starts and both repeat classes. N meets all criteria. R fails the 1% gate and wins on timing in only two encounters. The stricter check of positive *G* after every omission also fails for R.

| Omit | N, fixed predictions | R, fixed predictions | N, remove and refit | R, remove and refit |
|---|---:|---:|---:|---:|
| 241 | +2.778% | −0.841% | +2.924% | −0.418% |
| 245 | +2.054% | −2.365% | +1.856% | −3.078% |
| 255 | +1.994% | −0.864% | +1.717% | −1.307% |
| 259 | +0.363% | +1.037% | +0.325% | +1.240% |

Dropping a test score retains its influence on other fitted models. The refit columns eliminate the encounter from both training and evaluation. Omitting any single decision **without refitting** leaves *G* positive for N and negative for R. Refitting can have a different effect.

## Annotation and context checks

* The eight 2019 tags used here have 140 repaired minutes on 244a and 117 on 255b. Every finite repaired minute flag agreed with event presence. Leaving the marks unfilled gives 51 starts on 411 N targets and +1.655% with the present 2019 search model. That fit differs from [#368](../../theories/failed/buzz-direction.md). Excluding entire [repair-heavy stretches](plans/PLAN.md#source-and-opportunities) gives 49/310 and +1.938% for N, 48/313 and −1.466% for R.
* Removing regular search history gives +1.358% and −0.760%. Extending it through the forecast instant gives +1.886% and −0.371%. Removing A's motion lag as a feature gives +1.783% and −0.801%, or +2.187% and −0.646% with the same 372 rows in training and testing. No exact clock offsets are learned in these fits.
* In the original N comparison a regular search interval on B was already under way at the opening of A's cue for 33 of 38 starts with a repeat. The corresponding count at 30 s is 27 of 36, and at 80.488 s it is 32 of 37. These [chronology counts](diagnostics.py) use a strict crossing of the opening time. They describe ongoing search, with no change to the fitted predictors.
* As in [#5164](../recheck-repeat-search-history/plan.md), a regular-click mark with zero duration still supplies a start and adds no time. We count distinct starts and use the union of clipped positive-duration intervals. There were 192 such zero-duration records on the 2019 tags and 45 on the earlier tags. A marked interval is evidence of annotated activity. The complement can include missing annotation.
* During publication we found that the alternate reader also required a known whole-minute flag in an extra partial minute. The protocol uses the baseline schedule there. The distinction affects one of 2,112 earlier **directed candidates** before testing recent A activity and resolving competing A tags. That candidate had no A start anywhere in the searched range. It could never qualify. No 2019 candidate differs. [Both edge tests](test_core.py) now enforce this rule. The quick check also uses the full printed precision of [#5063](../repeat-eligibility/output.txt).

## How fine is the timing evidence?

A's motion lag in seconds, indexed by the tag supplying the cue, is 85 for 241a, 35 for 241b, 53.8 for 244a, 66.2 for 245a, 76.8 for 255b, 43.2 for 255c, 84 for 259a and 36 for 259b. With only one acoustic direction changed from N, reducing 259a's cue age by whole seconds first takes the average below zero between 61 s (+0.556%) and 60 s (−0.432%). Changing both directions of 259 alone to R gives −1.077%.

If all we knew were the counts per original minute, which replacements of the repeat flag could be consistent with them? Freeze the N forecasts and change only *x*. One placement must serve adjacent windows. [Enumeration and dynamic programming](MATH.md#coarsened-onset-times-at-fixed-forecasts) agree on all 113 runs. With exact counts the possible mean gain for R's repeat flag spans −0.036681 to +0.025750 nats, with 0 to 243 possible flag changes. Allowing only knowledge of presence widens the lower end to −0.037829. Optimizing each target separately would give an infeasible upper end of +0.033228. At the archived times the measured substitution gives −0.000831 nats. These are frozen forecasts. Changing the training rows or the fits changes the problem.

## What if the tags have different clock errors?

The following [scenarios](sensitivity.py) change complete tag clocks and refit. The right tags are 241b, 245a, 255c and 259b. [The clock study](https://github.com/DenisSergeevitch/whales2human/pull/3847) motivates testing −2.4 s on 245a and +12.3 s on 255c. [Checking the pings](clock_data.py) gave −2.358 and +12.301 s to three decimals.

| Offset | N saving | R saving |
|---|---:|---:|
| All right tags −15 s | +1.383% | −3.055% |
| All right tags −5 s | +1.690% | −0.839% |
| All right tags −1 s | +1.782% | −0.941% |
| Published | +1.859% | −0.826% |
| All right tags +1 s | +1.963% | −0.683% |
| All right tags +5 s | +1.796% | +0.572% |
| All right tags +15 s | −0.984% | −0.437% |
| 259b +5.999 s | +1.706% | +0.015% |
| 259b +6.000 s | −0.280% | +0.205% |
| 259b +6.001 s | −1.524% | +0.252% |
| Two ping offsets | +1.694% | −0.588% |

Advancing 259a alone 0 to 150 s in whole seconds gives 54 passing scenarios for N and 31 for R. The [joint sighting screen](plans/CLOCKS.md) instead considers two visual time anchors for 259a and 36 for 259b. They admit 204 **relative** integer offsets on 259b, −134 to +69 s. With the other clocks as published, the N range is −1.554% to +1.896% and the R range is −2.803% to +1.863%. Both signs also occur with the ping offsets. Sighting times can have observation delays. Counts of offsets supply neither a likelihood nor a confidence interval.

At the last native A starts for 44022 and 44140, horizontal separation from the reconstructed tracks spans 3.81–3.86 km and 4.93–4.96 km respectively across the 204 offsets. The estimates come from interpolation. They provide no direct fix, hearing threshold or acoustic path.

## Selection and transfer

The [2019 search](plans/RESOLUTION.md) spans 386 to 397 scored targets by age. Only 81 s passed among whole seconds. At the 80.458 to 80.459 s transition, changing the 44140 repeat alone with the old fits increases mean gain by 0.004309 nats, compared with 0.004481 after rebuilding the entire forecast. The other boundaries at 80.729, 80.859 and 81.179 s involve changes of membership. At the original strength, 14,151 integer milliseconds give a positive gain and 590 meet the full gates. The score peaks at +1.107% at 80.488 s. At a separately optimized strength the peak is +1.357%. Even then, the longest run reaching 1% consists of 720 grid points. No centre can sustain 1% over a full ±1 s neighbourhood in the tested range.

As a stricter diagnostic, omit each test encounter in turn with predictions fixed. The best worst-omission saving is 0.870% at fixed strength and 0.928% rounded up when allowing a separate best strength for each omission. The original gate only required a positive gain after omitting 259. [Dropping the two sensitive targets](verify_grid.py) and refitting gives the following ranges over the original 590 successes.

| Omitted 259b targets | Fixed weight | Best nonnegative weight |
|---|---:|---:|
| 44022 | +0.435 to +0.574% | +0.436 to +0.579% |
| 44140 | +0.615 to +0.757% | +0.622 to +0.792% |
| Both | −0.108 to +0.079% | +0.087 to +0.176% |

[Transfer](plans/TRANSFER.md) uses the two directions of every pair. In the 2005 trio choose among qualifying A tags by shortest motion lag, then tag name. This removes 45 alternative assignments under N, 44 under R and 41 at 80.488 s. No selected early target lacked an outcome. All directions and days of a group travel together. The columns below give B starts / decisions when all four 2019 encounters supply training. The 405 shared cases keep B, forecast time and A fixed across the three rules.

| Rule | 199 in 2005 | 182 in 2017 | 186 in 2017 | All early | 2017 only | Shared 405 |
|---|---:|---:|---:|---:|---:|---:|
| N | 28/361 | 10/49 | 6/84 | −0.116% | −0.545% | −0.726% |
| R | 30/368 | 13/53 | 7/85 | +0.474% | +0.127% | −0.304% |
| 80.488 s | 31/357 | 10/49 | 6/89 | −0.551% | −0.971% | −1.714% |

The earlier baseline mask is specific to [S148M](SOURCES.md). Testing the 2019 fit only on earlier histories and targets with explicit coverage and no recorded sonar flag retains 346/494, 358/506 and 349/495 cases respectively. The three savings are −0.379%, +0.092% and −1.107%. On the full integer grid, restricting the reverse fixed-strength test to the two 2017 encounters gives a best saving of +0.615% at 60.529 s. The [coverage screen](clock_data.py) uses follow-up information, so this is a retrospective check. Unrecorded exposure remains possible.

For a common age and strength across both transfer directions, the maximum of their smaller saving on the integer grid is 0.812% at 63.668 s. Adding the within-2019 test as a third requirement reduces that value to 0.126% at 81.459 s. The [bounds](MATH.md) describe this optimization. Removing motion lag as a feature still limits the optimized reverse grid score to 0.838%. In `expected.json`, fields named `early` or `late` in the grid audit designate the **test** cohort.

## Independent computations

[The first pass](study.py) checks the 392 target identifiers and reproduces [the original context comparison](../repeat-eligibility/output.txt) and [the search-history comparison](../recheck-repeat-search-history/README.md). [The second reader](rawcheck.py) accesses the original archived vectors, reconstructs starts without the repair list and solves augmented least squares. Another routine [checks the event extract](clock_data.py) against 15,174 event records. See `primary.json` for candidate counts, the worst errors and variants without the coverage check, `sensitivity.json` for individual directions, `diagnostics.json` for changes at edges, and `clocks.json` for the additional masks. The [aggregate file](expected.json) retains the main comparisons and [validate.py](validate.py) compares these with the replay. No independent field team or new sample is implied.

[Python checks](inspect_grid.py) cover 665 placements including all 590 successes with rotations. The [alternate fit](verify_grid.py) checks 7,481 quantities including all 1,080 settings reaching 1% after optimizing the weight. Its largest absolute discrepancy is below 10⁻¹¹. Across these 1,080 settings the reverse slope at zero ranges from −0.003065 to −0.000280. The [between-grid check](submillisecond.py) also compares 213 interior queries and five isolated boundaries, with maximum discrepancy below 2.2 × 10⁻¹². These checks address implementation and numerical sensitivity on the pinned inputs. They cannot detect a shared error in the original sound annotations.
