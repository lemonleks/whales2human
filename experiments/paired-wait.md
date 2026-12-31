# How training weights affect the comparison in #469

T02 · @ZabelinK with OpenAI Codex · exploratory sensitivity analysis · 2026-12-21

The small two-tag advantage in [@vezmenov’s #469](https://github.com/DenisSergeevitch/whales2human/pull/469) falls **within the variation from ordinary training choices**. On four reused dates, the average moves from +.000323 to −.007849 nats per wait when both views of 39 paired calls get half training weight. Restoring total training mass gives −.009518. Applying just the average weight by date gives −.005924. The sign change is not specific to double credit. With double the ridge penalty the comparison stays positive.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../experiments/s19a-rows/README.md) repaired no advantage is left to explain. The average starts at −.000237 nats per wait and goes to −.008340 with half weights, and with the joined codas cut apart too from −.001689 to −.009074.

This experiments note follows #469 and its review. Its .001 target was missed before these checks. All 337 test waits keep the same marks, outcomes and scoring weights in the main comparison. Only one date changes winner. The warning still improves both models on average.

## Four forecasts, one test set

Write O for the own-history forecast, F for the full two-tag forecast and + for applying the same warning. Gain is the first forecast’s loss minus the second's, in nats per wait. Positive O − F+ favors the warned full forecast. O+ uses information from the second device. Comparing O+ with F+ isolates the extra activity and pressure predictors given that common warning.

| Held date | Waits | Decisions | Starts | Pairs | O − F+ original | O − F+ half in training | F − F+ original | F − F+ half in training |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 98 | 1,250 | 97 | 32 | .009479 | −.000425 | .016715 | .016469 |
| 2015-03-19 | 54 | 736 | 42 | 0 | −.039922 | −.054322 | 0 | 0 |
| 2015-03-31 | 111 | 1,715 | 95 | 2 | −.005265 | −.009943 | .002558 | .003119 |
| 2015-04-01 | 74 | 1,143 | 67 | 5 | .037000 | .033293 | .009011 | .010385 |
| Totals and equal-date means | 337 | 4,844 | 301 | 39 | .000323 | −.007849 | .007071 | .007493 |

The initial comparison was known before [replaying it](paired-wait-plan.md). On each date, fit on the other three. Keep both devices from a date together. Sum binary log loss over the decisions and divide by the number of waits, then average the four dates equally.

| Training | O loss | F loss | O − O+ | F − F+ | O+ − F+ | O − F+ |
|---|---:|---:|---:|---:|---:|---:|
| Original | 2.769659 | 2.776407 | .007034 | .007071 | −.006711 | .000323 |
| Half on paired origins | 2.754070 | 2.769412 | .007405 | .007493 | −.015254 | −.007849 |

Both O and F+ improve on average, by .015589 and .007417. Only March 19 improves on both. That date has no paired waits and no warnings. F+ gets worse on the other three. Pool by wait instead and O − F+ still changes from +.002750 to −.004792, but F+ gets worse overall. Omit March 19 from the mean while keeping the fits fixed and both comparisons favor F+ (.013738 and .007642). Other single omissions give −.011903 to .002186 originally and −.021563 to −.007151 with the training change. These dates share training data. Four signs are not four independent trials.

## What is paired?

Use [#244](https://github.com/DenisSergeevitch/whales2human/pull/244) device offsets. In a role-blind graph between the two recordings, require the second clicks within 100 ms and each of the next three gaps within 1 ms. Check the second-click offset against the median of at least four unique matches more than 30 s away on both devices, allowing 100 ms. At eligible decisions require a unique match in both directions among calls with the fifth click visible. Both linked openings must have wearer credit. All 78 directed members have their match at their first eligible decision. The other 259 waits keep unit weight. The coverage and distant anchors use the archive, so this is a retrospective audit.

Only **after** assigning weights check the next starts. All 39 pairs have matching next calls and the same elapsed hit bin. All 78 affected directed waits have a scored start, so the weights also change the contribution of recorded hits. In 32 cases the matched targets are also paired origins. This is strong dependence in the recorded labels. All paired origins also agree in click count. Starts align within 49.4 ms on these clocks and the first gaps agree within .4416 ms, although the gap comparison uses only gaps two through four. This strongly suggests two recordings of one signal per pair. Caller credit remains unresolved. Under equal prior weight for which of the two views to keep, the half-weight training objective equals the average objective over those choices. Its fitted coefficients need not be the average of separate fits. No assumption of identical sensor values or predictions on the two devices.

## Is the sign change specific to double credit?

**No.** [@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/939#pullrequestreview-6446283550) reproduced the earlier checks and suggested comparing other training conventions and **unpaired** exclusions. We added the following [post hoc controls](paired-wait-base-plan.md). The reviewer had already found that changing the base alone could switch the sign. We specify a training-only scale, so some values differ slightly from the review.

Keep the test scores fixed. Each training decision starts with weight 1, or divide by decisions in its wait, decisions on its date, or waits on its date. The last choice mirrors the relative weights in the test score. In each fold scale these initial weights to sum to the original number of **training** decisions. Then halve only the paired training weights. Also show the result of restoring the total training decision mass across all training dates after halving. Two more checks change only the original ridge coefficient before applying these operations.

| Training base | Original O − F+ | Pairs halved | Halved and total mass restored |
|---|---:|---:|---:|
| Decision | +.000323 | −.007849 | −.009518 |
| Wait | −.006757 | −.017641 | −.020351 |
| Date | +.007794 | −.000324 | −.001811 |
| Mirror scoring | +.005764 | −.001857 | −.003250 |
| Decision, half ridge | −.006725 | −.016394 | −.017829 |
| Decision, double ridge | +.008035 | +.001634 | +.000002 |

The change is downward in all six rows. In three it changes the winner. The others include losses from the outset and a win that remains a win. Halving all training weights would be equivalent to doubling the ridge coefficient. Only changing the 78 waits also changes the composition of training. An independent implementation with a profiled intercept and Cholesky solve verified these comparisons.

**Leave every paired case alone.** Instead drop a uniform sample of unpaired training waits without replacement on each date, matching the total paired weight lost in waits. This means dropping 32 of just 34 unpaired waits on April 29, none on March 19, two on March 31 and five on April 1. We cannot put 64 different unpaired halves on April 29. Draw once per date per repetition and share the draw across fits. All test cases and all features stay unchanged.

In 999 draws, **964** give a negative gain and 688 give a gain no higher than the paired −.007849. The median is −.010380. Now rescale each date to its original total training decision mass in both experiments. Half-weighting pairs gives −.002909. Unpaired exclusions have median −.005542, with 839 negative and 684 at or below −.002909. This restored comparison removes the between-date change in decision mass. It does not undo changes within dates.

These are large reweightings, with different wait lengths and outcomes. They show how sensitive the ranking is to the dates and training objective. They do not measure the probability of the original effect under a randomized experiment.

## Controls on the training mix

* Change scoring only and O − F+ becomes −.000097. Change both fitting and scoring and it becomes −.008179. Scaling the penalty proportionally to retained training decision weight gives −.009518 and −.009857 for training alone and both. This scaling is equivalent to restoring total training decision mass across all dates. Drop the paired waits in both and get −.013318. Retaining one physical side per affected date in both gives −.013755 to −.003298 across eight choices. These changes do not remove marks from other histories.
* [After early reassignment checks](paired-wait-mix-plan.md), spread the lost training weight uniformly within date. O − F+ becomes −.005924. Instead keep the half weights but rescale each date to its original total training wait weight. It becomes −.002991. Matching total decision weight gives −.006019 and −.002909. A uniform reduction across the entire training set leaves +.001726 by wait or +.001671 by decision. Both the date mix and differences within dates matter.
* Averaging each affected date’s incremental change across its six possible orderings gives −.003724 for April 29, −.000817 for March 31 and −.003632 for April 1. The date with five pairs contributes almost as much as the date with 32. Among all 18 composition settings the warned full model always trails the warned own model by .005496 to .016802.

### Could arbitrary weights do this?

These earlier controls often reuse many of the actual paired waits. In 4,999 draws, reassign the same number of half weights without replacement per physical tag and date. **4,881** reverse the ranking and **1,762** reduce O − F+ by at least the observed .008172. Further matching on decision count and whether a start was scored gives **4,998** reversals and **66** reductions that large. The tighter rule can replace at most 28 of 78 at once and retains 57.93 on average. The tag-only control can replace 48 and retains 43.36 on average. Neither is a test of exchangeability. The second explicitly uses training outcomes. Reversing the ranking is common. The size of the change depends on what the control preserves.

### Dependence and uncertainty

Start another group after a gap of at least the indicated number of seconds between successive eligible origins on aligned clocks within a date. No linked pair splits. Delete one group at a time from fitting and scoring, or resample whole groups within each date with replacement, preserving group counts. Use the same draw in both arms. Every retained test wait has the same multiplicity across arms. Refit on every draw.

| Gap | Groups | Deletions reducing gain | Win to loss after deletion | Middle 95% of change, 4,999 resamples | Negative changes | Win to loss | Loss to win |
|---|---:|---:|---:|---|---:|---:|---:|
| 10 s | 48 | 48 | 14 | [−.045380, .008480] | 4,307 | 319 | 9 |
| 30 s | 32 | 32 | 9 | [−.049130, .012743] | 4,200 | 289 | 19 |
| 60 s | 24 | 24 | 8 | [−.052110, .014389] | 4,284 | 336 | 11 |

All ranges include zero. They are empirical order statistics 125 and 4,875 from sensitivity draws on these four dates. The groups need not be independent. No population confidence interval follows. At 30 s the original comparison favors F+ in 1,958 draws, the altered comparison in 1,688. F − F+ remains positive after the training change in 4,997. This is a different question from whether the two-tag model wins.

## Which clock?

**Clock interpretation updated during review of new work.** [The revised #429](https://github.com/DenisSergeevitch/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md) reports that the 091a sensor and coda clocks skip together near 6,432 s, with a different offset for foraging clicks. Every April decision here is later than that break even allowing the five-second lookback. The revised account therefore favors leaving pressure aligned to coda time. Keep the unshifted result primary. The two grids below are deliberate perturbations, with no claim that either improves alignment. See also [#892](https://github.com/DenisSergeevitch/whales2human/pull/892) and [#899](https://github.com/DenisSergeevitch/whales2human/pull/899) for related checks on different exports.

Following [@weals-theater’s #488](https://github.com/DenisSergeevitch/whales2human/pull/488), add x seconds to the April 1 pressure lookup on 091a and x−11.27 s on 091b. Keep acoustic times fixed. The original weights had already been checked on this grid. We then [planned the comparison](paired-wait-clock-plan.md) with training halves and refitted both forecasts every .01 s from x = 0 to 11.27. None of these 1,128 schedules is the original unshifted pair.

| Gain | Unit weights | Half in training |
|---|---:|---:|
| O − F+ | −.034942 to −.008531 | −.041064 to −.014385 |
| O+ − F+ | −.041893 to −.015573 | −.048404 to −.021780 |
| O − O+ | .006929 to .007055 | .007326 to .007413 |
| F − F+ | .006835 to .006976 | .007262 to .007389 |

The original equal-date ranking is already reversed at **every** perturbed alignment. April 1 itself favors F+ over O throughout. The training change lowers O − F+ further on all four held dates at each grid point, by .004822 to .006776 on the equal-date average. The difference is computed within each allocation. The extrema in different columns need not occur together. These are retrospective candidate alignments. Advancing a pressure lookup may use later samples on the nominal clock. This sensitivity cannot select a correct clock or exclude drift.

[@lazarevtill’s #429](https://github.com/DenisSergeevitch/whales2human/pull/429) reports a clock discrepancy and also discusses 11.23 s. In a [supplementary check](paired-wait-clock-extra.md) the 1,124 allocations of 11.23 s give O − F+ of −.035263 to −.008375 originally and −.041363 to −.014184 after training halves. Every held date again moves down at every allocation. Dropping April 1 from scoring alone at the original clocks gives −.011903 and −.021563. Removing it from training too leaves two training dates per fit and gives −.110228 and −.113775. This time March 19 moves **up** by .001570.

## What was predicted?

Follow [#469](https://github.com/DenisSergeevitch/whales2human/pull/469) at `1f09904e`. Treat each device as the focal recorder in turn. Use a marked wearer call as origin. Require its next marked wearer call in the same section more than .25 s and at most 60 s after its end. At .25, .50, …, 5 s after the origin ends, while still waiting, predict a marked wearer start in the next quarter second, including its right endpoint. Require the decision between the first and last retained marks on both devices. These spans can have gaps. From 497 wearer calls exclude 8 terminal, 57 across sections and 95 with no covered decision. Stop at the next start. **Eligibility uses eventual return.** The 36 waits without a hit still have a recorded return. This cannot measure the probability of a return in continuous sound.

Fit a logistic model with free intercept, elapsed tick effects and slopes, penalizing the sum of squared non-intercept coefficients by one half against summed weighted log loss. O has log previous same-section wearer onset spacing (cap at 10 s and use 10 s when missing), origin duration in seconds, click count divided by five, log one plus wearer endings in 30 s, and focal pressure level and five-second change. F adds the other device’s pressure terms and log one plus its older activity count. Use 10 Hz pressure at or before decision time on each device, dividing level by ten and change by two. On the other device, keep wearer rows whose second click has occurred by decision time. Find each row’s latest visible mark. Count how many of these marks are 2 through 30 s old. Separately, multiply the fitted odds by .781 when the newest mark across all eligible rows is at least .25 but under 2 s old. A more recent mark suppresses this warning. Only 3 of 966 warned decisions have starts. See [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) and [#466](https://github.com/DenisSergeevitch/whales2human/pull/466) for the earlier timing comparisons. Every decision of a paired training wait receives half weight, regardless of wait length.

## Scope and credit

[@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/469#pullrequestreview-6435714865) and #469 already report reversals under broader exclusions (−.006490 and a time-qualified −.003985). [#458](https://github.com/DenisSergeevitch/whales2human/pull/458) examines disputed credit. [@weals-theater’s #606](https://github.com/DenisSergeevitch/whales2human/pull/606) uses a different set of 39 shared histories. [@khakhulin’s #832](https://github.com/DenisSergeevitch/whales2human/pull/832) shares weight across partners for a different target. [@weals-theater’s #920](https://github.com/DenisSergeevitch/whales2human/pull/920) matches training weight for a type forecast. Our question is whether changing only the training contribution of linked origins alters the comparison on unchanged waits. It does. Date composition and the tiny original margin prevent attributing the reversal specifically to double credit.

## Replay

Use CPython 3.13 with assertions and the standard library. Point `D` at a separate local data directory. No manual annotation. No source records redistributed.

* [S19A](../SOURCES.md#s19a-retagged-deployment) uses Dominica Sperm Whale Project recordings retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Place the original table at revision `aab40e2` at `$D/S19A/retagged.csv`. The project license and README differ. Separate data terms unclear.
* [S06](../SOURCES.md#s06-depth-and-posture) v2 by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, CC BY 4.0. Under `$D/S06` place the two `sw14_119` files with suffixes `aprh10.mat`, `bprh10.mat`, and the six `sw15_` files for 078a, 078c, 090a, 090b, 091a and 091b followed by `prh10.mat`. We derive pressure covariates on two clock conventions. [Input hashes and paired fits](paired_wait.py) check all nine files.

```sh
set -eu
umask 077
OUT=$(mktemp -d)
python3.13 -I -B experiments/paired_wait.py --test
python3.13 -I -B experiments/paired_wait.py "$D" > "$OUT/primary.jsonl"
for m in mix delete tag bin 10 30 60
do
  python3.13 -I -B experiments/paired_wait_controls.py "$D" "$m" 4999 > "$OUT/$m.jsonl"
done
python3.13 -I -B experiments/paired_wait_clock.py "$D" check > "$OUT/check.jsonl"
python3.13 -I -B experiments/paired_wait_clock.py "$D" grid > "$OUT/grid.jsonl"
python3.13 -I -B experiments/paired_wait_clock.py "$D" alternate > "$OUT/alternate.jsonl"
python3.13 -I -B experiments/paired_wait_clock.py "$D" omit > "$OUT/omit.jsonl"
python3.13 -I -B experiments/paired_wait_base.py "$D" > "$OUT/base.jsonl"
python3.13 -I -B experiments/paired_wait_base.py "$D" 0 1000 > "$OUT/unpaired.jsonl"
python3.13 -I -B experiments/paired_wait_base.py summary "$OUT/unpaired.jsonl"
wc -l "$OUT"/*.jsonl
```

The [review extension](paired_wait_base.py) adds seven base rows including the matching checks, 1,000 unpaired rows including reference draw 0 and two summaries. Expect a synthetic pass and 79 primary records including four censuses and 15 mean rows. Check `original` and `train_half`. The [control runs](paired_wait_controls.py) take several CPU hours. Expect 91 rows for mix, four for delete, two per randomized run. In mix the five values are O loss, F loss, O − O+, F − F+ and O − F+ in that order. The [clock comparison](paired_wait_clock.py) gives six rows for check or 1,129 for grid, each including the original. Alternate gives 1,125 rows and omit gives one. The primary program expands integer copies. Controls use equivalent multiplicities. Separate calculations checked the matching, the fitting equations, the control summaries and five shifted allocations plus the original. These recordings were used repeatedly. No biological replication or listener identification follows.
