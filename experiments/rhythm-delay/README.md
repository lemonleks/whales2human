# T-5118 · Competing clicks and false complete readings

[Question and decision rule](plan.md) · [Plan as committed](https://github.com/eugeneasib/whales2human/blob/b7f63c3f182665f9aee0727fe05909b981b74a10/experiments/rhythm-delay/plan.md) · [Discussion](https://github.com/DenisSergeevitch/whales2human/pull/5118)

@eugeneasib with OpenAI Codex, 30 December 2026. A synthetic extension of [S4955M](../../SOURCES.md#s4955m) and [T-4955](../../theories/current/rhythm-read.md) by the same author under the [project MIT license](../../LICENSE). No external datasets or manual labels. The generator and fixed calibration are shared with prior work. D2 adds free span estimation and conditional uniqueness.

## Reproduce

Use Python 3.12.14 with NumPy 2.3.5 and SciPy 1.16.3. The tested platform was Windows x64. Keep assertions enabled. Use a clean working copy for regenerated outputs. From the repository root run

```sh
cd experiments/rhythm-delay
python -B study.py dev
python -B score.py dev
python -B recount.py dev.npz > dev-independent.txt
python -B verify.py dev
python -B study.py test
python -B score.py test
python -B recount.py test.npz > test-independent.txt
python -B verify.py test
```

Use UTF-8 for output redirection. The reader sets single-threaded numerical kernels and uses up to five joined worker processes. Local NPZ files hold synthetic decisions and reference times. Keep them out of the repository. Development writes a digest list of the signal code and plan, checked before and after the main run. No parameters are fitted. The same six streams serve every cell of a background. Test keys are disjoint from development and the earlier exploratory pilot.

## Checks and outputs

- [Study](study.py) compares extrema against exhaustive enumeration on six artificial endpoint arrays, including ties and the limits of the search. It compares all 257 projection graphs. On development, each removal is reconstructed and one shuffled batch of 30 per background is also read one window at a time.
- [Scenes](scenes.py) checks that the translated competitor changes only its timing. [Reader](estimate.py) enumerates distinct assignments. [Second implementation](cross_reader.py) uses a sparse graph, a different endpoint maximum and peak counts on disjoint windows. Both process the same shuffled signals. Expect zero differences across 12,960 development and 540,000 test windows. A mismatch stops the run.
- [Scoring](score.py) reports the lag contrast, paired percentile interval, influence of single backgrounds and full pilot diagnostics. [Scalar recount](recount.py) reconstructs the deletion table. [Verification](verify.py) independently regenerates the target clocks, checks 360 rows of 21 fields each, and recomputes the primary four decisions per background and interval using integer resampling weights. There is no independent biological sample.
- `test-omissions.txt` uses one row per duration, lag, family and missing position. A delay of −1 means the competitor is absent. Zero means simultaneous onsets. Plus and minus count forward and reverse false labels, both counts backgrounds with both false. Added and lost compare individual opportunities with the competitor absent. Near and accurate concern the reported missing time and nominal span in the plan. The last ten fields repeat the complete-pair and control counts for that cell.
- `test-pairs.txt` reports both correct, only forward correct, only reverse correct, any wrong reading, and both refused. Gains and losses compare both-correct pairs with the competitor absent. Background and endpoints are shared controls across the two families. Swaps pool both directions. Issued, correct and accurate count individual complete windows. Unilateral counts backgrounds with exactly one label. Skew subtracts reverse issuances from forward. Order errors include equality mismatches. The six e columns give the gap comparisons. The joint table uses R for refusal, C for correct, W for wrong, forward first. The last column lists every missed diagnostic.
- `test-changes.txt` compares false reports on identical windows across source conditions. Added and lost count trajectories between refusal and issuance. Both and neither complete the table. Switched is a subset of both where the label changed. The 8 to 4 contrast is included directly.

Keep all refusals in the denominator of coverage. Each family and lag has 500 paired backgrounds and 1,000 opportunities per deletion position. Windows sharing a background remain dependent across all conditions.

## Follow-up · remove one competitor pulse

[Separate plan fixed before scoring](https://github.com/eugeneasib/whales2human/blob/8900b2bb990e9177c03bb6bc1711c01cb9a2eccb/experiments/rhythm-delay/nearest-plan.md) · same method and environment. Run in this directory.

```sh
python -B near.py dev
python -B near_check.py near-dev.npz > near-dev-independent.txt
python -B near_score.py dev
python -B near_verify.py near-dev.npz
python -B near.py test
python -B near_check.py near-test.npz > near-test-independent.txt
python -B near_score.py test
python -B near_verify.py near-test.npz
```

[Generation](near.py) keeps the original waveform, D2 code and cuts. For each vacancy it removes one competing pulse from the mixture before inserting the target, and checks every edited background against the sum of the four retained pulses and the original noise. All remaining samples outside the selected support are identical. Inside it, the edited examples equal the same targets on the noise-only background. Each matched pair uses two complete targets with exactly the same competitor pulse removed. The reader sees no centers, lag or deletion indicators. All combinations of lag and pulse removal use the same noise within one background. The solo references are read once and reused for the two lags.

The local archive uses axes background, duration, lag, condition, window. Condition 0 means no competitor, 1 means intact, and 2–6 remove one pulse in order. A value of −2 marks an unused combination of a deletion and a competitor pulse that was not its nearest. Every omission has precisely one edited reading and the two references. A refusal has code −1. Output files use the conventions below.

- `near-test-counts.txt` has 120 rows by duration, lag, family, missing target slot and target direction. Pulse columns count how many of 500 backgrounds chose each competitor pulse. Solo, before and after count false readings. Cleared, added, kept and neither partition 500 matched opportunities. Pair counts to the right use both **complete** orders for the indicated removal, with gross losses and gains relative to the intact and solo conditions. Keep these denominators separate from the counts of incomplete windows. The two directions can choose different nearest pulses. If they choose the same pulse the pair columns repeat.
- `near-test-pairs.txt` has 84 rows for the five physical removals and two references. Removed = −1 denotes no competitor, 0 the intact competitor and 1–5 the removed pulse. Each row partitions 500 pairs. Lost and gained are relative to the intact competitor. The next comparison uses the solo reference. Issued, accurate (span) and right (label plus all signs) count individual complete windows. The last nine counts give the joint outcome in forward/reverse order. The failures column checks the parent complete-pair and negative-control limits. The deletion and gross-loss budgets are evaluated separately in the follow-up.
- [Scoring](near_score.py) compares every field against a [scalar recount](near_check.py). [Independent verification](near_verify.py) regenerates all schedules, checks primary pulse indices and prints estimates, interval limits and leave-one-background ranges in percentage points. R4 and R8 are decreases in false reporting at each lag. R4−R8 is the prespecified interaction. The last row compares the residual false rates, 4 minus 8 ms. The two implementations compute the same resampling distribution by different arithmetic.

## Pulse 3 as a comparison

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/c79544ac65977c2533e626e45fe82642f7531782/experiments/rhythm-delay/third-plan.md) · same method and environment. From this directory use UTF-8 output redirection.

```sh
python -B third.py dev
python -B third_check.py third-dev.npz > third-dev-independent.txt
python -B third_verify.py third-dev.npz > third-dev-verify.txt
python -B third_score.py dev
python -B third.py test
python -B third_check.py third-test.npz > third-test-independent.txt
python -B third_verify.py third-test.npz > third-test-verify.txt
python -B third_score.py test
```

[Generation](third.py) uses the frozen signal implementations, 12 new development and 500 new evaluation backgrounds. It verifies all four remaining competitor pulses against direct synthesis and retains the original target outside the deletion. For these schedules the nearest competing pulse to target slot 4 or 5 always has the corresponding index. This is checked per schedule, including the swaps. Read the solo waveform only once per duration. Read each complete target, control or swap once per physical edit. Reusing an outcome in more than one contrast does not increase the number of independent backgrounds.

[Scoring](third_score.py) compares a [scalar recount](third_check.py) and a [separate reconstruction](third_verify.py) of the clocks, direct transitions and interval endpoints. Expect 5,256 development and 219,000 test waveforms. The saved NPZ has axes background, duration, lag, condition and window. Conditions are solo, intact, remove 3, remove 4 and remove 5. Windows are background, endpoints, four complete forms, then slots 4 and 5 missing in each form, then four swaps. The code −2 is reserved for combinations outside the design. Code −1 means refusal. Do not upload intermediate arrays.

- `third-test-counts.txt` contains 96 rows. Within each family and missing position, plus and minus count false reports on the two orders. Both counts backgrounds with two false reports. Cleared, added, kept and neither compare 1,000 incomplete target windows with the intact mixture. Swap columns count the two orders and their paired changes in the same way. The right columns partition 500 complete pairs, with gross losses and gains relative to the intact and solo conditions. Solo, full and third reuse the same complete pairs and swaps across positions.
- `third-test-direct.txt` contains 24 direct comparisons. From **third to near**, count cleared and added false reports separately for omissions and swaps and lost and gained correct complete pairs. These transitions need matched windows and cannot be recovered by subtracting total counts alone.
- `third-test-pairs.txt` counts the complete targets and controls by physical intervention. Removed = −1 denotes no competitor, 0 an intact competitor, and 3, 4 or 5 the removed pulse. Interpret metrics as in the previous follow-up. Sign errors and the joint outcome matrix keep refusals explicit. The failures column uses the complete-pair and control limits. The special cost check for the four primary conditions is printed by the scorer.

The first three lines of the independent verification give D4, D8 and D4−D8, then their 95% limits and leave-one-background ranges in percentage points on each line. D is the rate of false reports on omissions after removing pulse 3 minus that after nearest removal. Only the difference of these contrasts decides the planned prediction.

## Onset and duration controls

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/9829861af186c4a575bd7a0f2c642755367ea289/experiments/rhythm-delay/anchor-plan.md) · D2, P5 at 202 ms, new development scenes only. The reader always estimates timing from the signal. Restoring those estimates after editing a copy needs access to both mixtures. It cannot be used as a single-window correction.

Use Python 3.12.7 with NumPy 2.3.5 and SciPy 1.16.3 on Windows x64, assertions on. From this directory use UTF-8 output redirection.

```sh
python -B anchor.py check
python -B anchor_check.py anchor-check.npz anchor-check-limits.txt > anchor-check-independent.txt
python -B anchor_score.py check
python -B anchor.py dev
python -B anchor_check.py anchor-dev.npz anchor-dev-limits.txt > anchor-dev-independent.txt
python -B anchor_score.py dev
```

[Generation](anchor.py) checks 12 backgrounds then runs 500. The unchanged D2 reference checks the free readings. [Direct enumeration](anchor_read.py) and [independent signal processing](anchor_cross.py) must agree on every timing intervention. There are 73 distinct windows per background. Each lag uses 10 intact, 10 with pulse 3 removed and 8 each with pulse 4 and pulse 5 removed. Pure noise is shared once. The last two edits get three extra timing conditions, for 169 readings per background. Expect 84,500 matched readings in development. Keep the decision arrays local.

- [Counts](anchor-dev-counts.txt) show each lag, target omission and condition. Full and third controls share their complete and swapped pairs across the two omissions. Free, start, span and both remove competing pulse k, where k equals the indicated target omission. These four read the **same edited signal**. Only the omission controls lack a target click. Changes are relative to free, even in the full and third rows. Abstain counts complete windows. The last six counts are order errors on issued complete windows.
- [Details](anchor-dev-details.txt) show complete-window issuance, signed forward minus reverse count, spans within eight samples among reports, and the complete pair matrix R (refusal), C (correct), W (wrong). The next six fields concern swaps. They count timing and beam changes versus full, issued swaps retaining both times, screens passed, and windows reaching the assignment check excluding ties. The four following fields count invalid end times, ambiguous donors, zero assignments and multiple assignments over the eight window types. Failures use the proposed diagnostic limits.
- [Rates](anchor-dev-rates.txt) give empirical paired background intervals in percent. All 145 rows share the same resampling indices as the primary estimate. Zero-width empirical intervals with no observed events do not exclude rare errors.
- [Scoring](anchor_score.py) checks a [separate scalar tally](anchor_check.py) and a second interval calculation. The limits file contains estimates and 95% limits in points for 4 ms, 8 ms and their difference. Expect 4.8, 0.3 and 4.5 respectively. The breakdown of changed timing among cleared swap errors, refusal reasons and first example was added after the main table was seen. It does not enter the decision.
