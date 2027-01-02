# The opposite bearing did not rescue weak trains

31 December 2026 · [T-4992](../../theories/current/joint-rescue.md) · [#5361](https://github.com/DenisSergeevitch/whales2human/pull/5361) · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT, synthetic only.

**Reject the penalty.** At 100 alarms on 32,000 background views, the new rule found 50 weak targets and the control found 60 out of 16,000. The 12 weak hits that the new rule lost all persisted in the control when we removed the target. Its 13 extra strong hits also persisted without the target. Counting a hit in a target window does not tell us which train triggered it.

## Question and comparison

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/7a9f6be485d5d4cd042a1e932447d3b28a3e9270/experiments/joint-rescue/bearing-plan.md) · [Calibration](bearing-cal.txt) · [Development](bearing-dev.txt) · [Check](bearing-check.txt) · [Scores at or above any cut](bearing-tails.txt)

After [four peaks](peak-support.md) added no weak hits at matched cost, we changed the evidence at each sample. For a fixed projection and residual length, the orientation of the residual can still vary. That can change the response to another direction. A strong rival may focus at both sets of delays. We subtract half the coherent amplitude at the opposite delays before local normalization, peak selection and the four-mark sum. Clock drift or a sidelobe could also suppress a target.

All three rules share a narrow-gap sum E. Each accepts E **or** a second, wide-gap sum. B uses the original sum U, H the penalized sum K, R the reversed penalty J. R swaps the two orientations only for that second vote. The antipode is a comparison direction, not the actual rival bearing. The model gets four channels and commanded delays only. A decision uses the complete 256 ms window. No changes to the design after development.

## Check

| Rule | Weak hits / 16,000 | Joint weak misses | Strong hits / 16,000 | Alarms / 32,000 | Weak-index alarms / 16,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| B frozen | 60 | 15,940 | 60 | 100 | 58 |
| H frozen | 50 | 15,950 | 73 | 101 | 46 |
| R frozen | 62 | 15,938 | 90 | 138 | 60 |
| H at B cost | 50 | 15,950 | 73 | 100 | 45 |
| R at frozen H cost | 50 | 15,950 | 66 | 101 | 47 |

- **Frozen.** U added 20 weak hits and 25 alarms beyond E. H gained two weak hits and lost 12 against B. It gained 13 strong hits and lost none. It added 14 alarms and removed 13.
- **Matched.** Raising only K from 19.686615134496982 to 19.71323844338405 removed one alarm. Now 13 alarms changed each way. The two new weak hits were in V Free at offsets 0 and 3. H lost one per offset in N Free and two per offset in N Double. H found at least one weak target in every cell. At both costs the relative miss reduction was **−0.0627%** (paired 95% interval −0.2009% to +0.0251%). A 30% reduction would require 4,782 net recoveries. Raising only J to 20.48884099220978 at 101 alarms left H and R tied on weak hits, with ten changes each way.
- **Coverage.** No refusals or exclusions from the primary 64,000 views, including both labels of 4,000 panel-index groups. B and H passed the 1% pooled, per-cell, weak-background and Silent caps. Silent had zero alarms at each offset among 293 N and 296 V backgrounds after excluding 207 and 204 replacements. These reuse groups. Matching on evaluation backgrounds is descriptive. No time-in-stream or field sensitivity estimate follows.

## Which hits needed the target?

Among 9,576 weak views with unchanged background, H added **zero** to B at the original cuts. The planned disappearance fraction has no denominator, so it cannot pass. Both additions among the 6,424 views with replacement came from one V Free group. One was absent on its paired background at the original cut and both were absent at matched cost. Those pairs also change another train, so they cannot isolate target removal.

As a follow-up after seeing the counts, we also inspected losses and strong hits using the [paired reader](bearing_pairs.py). At either comparison all 12 B-only weak hits came from two unchanged groups and all 13 H-only strong hits from three unchanged groups. All persisted for their respective rule without the target. Across all unchanged weak hits, only 2 of 48 B and 3 of 36 H hits disappeared. For strong hits it was 18 of 48 B and 18 of 61 H. These are paired diagnostics, not a revised endpoint. A new study could select times on two channels and test for an aligned pulse on the other two on fresh groups.

## Development and uncertainty

At frozen cuts on development H found 22 weak targets against 17 for B per 8,000, with 51 versus 42 alarms per 16,000. Both found 29 strong targets per 8,000. One added weak hit disappeared on unchanged background. The other four additions persisted on replacement backgrounds. At 42 alarms H found 20 weak and 22 strong. All three remaining weak additions came from one replacement group and persisted. The matched weak miss reduction was 0.0376% (0% to 0.1129%). R found 29 weak versus H's 22 at 51 alarms. H and B missed every weak N Free view. No refusals in 32,000 views. The small development advantage did not transfer.

Intervals use 2,000 paired percentile draws as [planned](bearing-plan.md#what-could-this-study-detect), conditional on calibration and realized thresholds. Keep both arms, four offsets and both labels together. Repeated views are not independent trials. This simulator has no caller, recipient or behavioral outcome. The earlier [Variable cutoff discrepancy](cutoff.md) is a separate problem.

## Reproduce

For a standard-library recount put [bearing_pairs.py](bearing_pairs.py) next to [bearing-tails.txt](bearing-tails.txt) and run `python -IB bearing_pairs.py .` from their directory. The reader enumerates attainable alarm counts without splitting ties. It prints weak and strong hits, groups and absences by replacement status. The table contains all primary views meeting or equaling any component threshold. Unlisted views are below every threshold. See the plan for the complete index ranges. Check the matched B and H totals and the 12 and 13 persistent hits above.

For the full run place [bearing_contrast.py](bearing_contrast.py) beside the [pinned MIT files](https://github.com/DenisSergeevitch/whales2human/tree/58711a1e931d504ec7ee38b1eda421639a45f418/experiments/joint-rescue) `peak_support.py`, `support_report.py`, `support_audit.py`, `freefield.py`, `instrument.py` and `steer.py`. Use a new writable DIR. Run the [five commands](bearing-plan.md#what-could-this-study-detect) in order. We used Windows x64, CPython 3.12.14, NumPy 2.3.5 and SciPy 1.17.0, six workers and one numerical thread each. The local launcher verified source hashes. The identity tests passed 320 direct path comparisons with zero discrepancies in the orientation and sign checks. Calibration gave 78 B, 81 H and 105 R alarms per 32,000, with one strict boundary tie per component.

The audit step can also use the two published reports and the tails in DIR. It checks agreement of totals, paired changes, equal-cost thresholds and weak miss intervals with a separate set calculation. The reports list E, second, overlap and union for each of weak, strong, all backgrounds and weak backgrounds, then weak misses. HB and BH compare H and B at equal cost. HR and RH do the same for H and R. We also checked all 112 rule-by-cell rows per split against the tails. These checks reuse the scores. They do not independently regenerate the windows or test Silent. A separate machine replay remains open.
