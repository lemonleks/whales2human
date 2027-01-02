# Reproduce the joint-miss study

[T-4992](../../theories/current/joint-rescue.md) · [Initial plan](plan.md) · [Public invitation and field test](field.md) · [Statistical checks](stats/README.md)

**What costs seven extra alarms?** In two artificial mixtures a third detector added 744 correct alerts and seven false ones. It also kept 6,615 earlier false ones. The full rule would have raised 6,622 false alarms on 10,000 backgrounds. The distinction between additional and total errors is the central finding.

## Quick arithmetic check

Run commands in this directory. The first uses only the Python standard library. No data downloads or credentials. The numbers are transcribed aggregates. Anyone can check them without trusting the simulator.

```sh
python3 -IB recount.py
```

Expect 587 and 157 regained, 51 and 12 of them weak. The last three lines give two W02 duration bounds and a separate timing example from T-4710. The calculation does not impute any outcome.

## Regenerate the scores

The reference run used Linux, CPython 3.12.16 and the versions in [requirements.txt](requirements.txt). Install the three dependencies in a clean virtual environment. The analyses run offline on CPU. Keep the generated arrays outside the repository. Use a fresh directory, as a second run overwrites files of the same name. The shell commands below use the same directory throughout.

```sh
python3 -m pip install -r requirements.txt
work=$(mktemp -d)
python3 -IB run.py all --work "$work" --jobs 4
python3 -IB mixture.py --work "$work"
```

The first analysis runs the stages `train`, `trial`, `evaluate` and `check`, also callable separately. [Expected results](expected.json) match the reference `results.json` in the work directory. [checks.py](checks.py) checks hits, false alarms, equal-budget comparisons, binomial tails, order statistics and 12 reference hashes. A difference in floating point libraries, hardware or batch ordering can change bytes. Report any difference, including unchanged decisions with changed hashes. Do not silently relax the checks.

[mixture.py](mixture.py) prints [two certificates](mixture.txt) for the M-alone trial. It first sums whole blocks of equal scores to construct a concave envelope. A second calculation counts cases by binary search in two sorted lists and verifies a supporting line everywhere. Exact integer fractions give both the upper bound and the weights that attain it. Strong targets affect neither axis. Testing every distinct score including theirs in [analysis.py](analysis.py) gives the same deterministic limit.

## Additional experiments

- [Variable cutoff across platforms](cutoff.md) · [Plan](cutoff-plan.md) · [Crossed replay](cutoff_cross.py) · [Recount](cutoff_recount.py). The cutoff followed the training feature source in eight local combinations. Neither local endpoint reproduced the original Linux value. A [Linux dispatch check](cutoff.md#linux-dispatch-follow-up) changed 37 of 32,000 decisions.
- [Sampling grid](phase.md) · [Code](phase_probe.py) · [Counts](phase.txt). From this directory run `python3 -IB phase_probe.py --jobs 4`. The diagnostic reuses the [Variable](variable.md) panels, holding the fit fixed over four grid offsets.
- [Three alert bits](strict-bits.md) · [Code](strict_bits.py) · [Counts](strict_bits.txt). After the main run, `python3 -IB strict_bits.py "$work"` checks the two strict digests and reports the eight pattern counts requested in [#4995](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8200640496).

The other panel and group checks use these commands.

```sh
python3 -IB run.py panels --work "$work" --jobs 4
python3 -IB extras.py all --work "$work" --jobs 4 > "$work/extras.json"
python3 -IB check_extras.py "$work/extras.json"
python3 -IB stats/guard.py --work "$work"
python3 -IB stats/check.py
python3 -IB stats/power.py
```

The first two lines following the panel build generate and check the nine-condition comparison, alert reallocation and history test. Each can also run separately with `extras.py nv`, `extras.py rescue` or `extras.py history` and the same options. The last three commands cover a different 80% response rule, a statistical counterexample and optional sample-size sensitivity. See [the appendix](stats/README.md) for precise distinctions. The last two run without training.

## Construction and order of analysis

The public record starts after the original local analysis. We report its sequence to make adaptation visible. Directions here are geometric, with no identity labels. Each generated pair starts at sample zero on all four channels. Our target is a **generated emission**, including when an arrival is erased. There are no dropped pairs or inferred negatives.

1. **Baseline.** [legacy.py](legacy.py) makes 1,500 pairs per condition on a simulated linear array (T). S uses a delay of one sample per successive sensor plus two features of the first 512 samples. X adds rhythm and a search for a second train. U is the intermediate rhythm model. These fixed models encounter a deliberate distribution shift. The initial 512 samples in later panels can already contain signal. Failure of the legacy alignment and training distribution is a strong alternative explanation for apparent gains.
2. **Geometry.** [instrument.py](instrument.py) uses a regular tetrahedron with 0.385 m edges, 1,500 m/s assumed propagation and a nominal look direction drawn before the waveform. It generates 1,250 pairs in each of nine conditions per panel, from clean to a mixture of noise impulses, a competitor, motion, drift, possible reflection and an erased pulse. The shifted bearing of the competitor is normally near the opposite direction. A background can contain another train at the target times from the wrong direction. N uses intervals of 502–522 samples, V uses 391–788. The weak amplitude draw is 1.7–2.7 against 3.4–5.0 for strong, multiplied by 0.62 in the weak and mixed conditions. Loss blanks 61 samples on both members. The mask location, shared noise, matched times, narrow bandwidth and specified direction are conveniences that may not hold in real recordings. No field prevalence is assumed.
3. **Directional replacement.** R examines coherent peaks and suppresses the opposite direction in [beam.py](beam.py). D2 supplies a separate training bank of 11,250 pairs. XRg retrains X with the same D2 examples and geometric alignment. [model.py](model.py) fixes histogram gradient boosting, seed 20261229, 75 iterations, at most nine leaves and minimum leaf size 65. M uses 105 iterations, 12 leaves and minimum size 55. All use learning rate 0.08 and L2 penalty 1. No test-based early stopping.
4. **From R to M.** On indices 5000–7999 in the mixed condition we kept S alerts and replaced X-only alerts by an equal count of highest R scores among S negatives. Reversing the supplied direction increased misses to 1,317 in N and 608 in V versus 1,199 and 557 at baseline. The pooled reallocation saved 295 misses but **lost 35 weak targets net**. These mixed pairs and indices 0–1249 of both N and V were subsequently used to train M, 8,500 pairs total. These earlier trials cannot test M. M combines R features with energy, phase and residuals within 125 samples of five local peak candidates. The panel and strength labels are excluded.
5. **New indices for M.** [plan.md](plan.md) specifies each stage. Equal-budget M on 12000–14999 keeps S positives and reallocates the number of X-only alerts. At ties use the smaller uniform key from PCG64(625713) drawn in S-negative window order. For 5,000 draws resample pairs within strength with replacement and recompute the budget. The four lower 1.25th percentiles must all exceed zero. N failed on weak targets. We then changed the question to adding alerts at 0.93, tested changed angles, tried M alone and searched its empirical frontier. No outcome from an earlier stage is relabelled as confirmation.
6. **Memory.** [context.py](context.py) generates four conditions with 600 training pairs each (E) and 500 test pairs each (Q, W). Duration is drawn from 0.41–0.64 or 0.80–1.60 seconds. One earlier pulse and any reflection switch bearing. The last 4,096 samples are identical. H uses 32,768 samples including that ending and the same model settings as R. Shifting the grid across all 4,096 phases checks containment of pulse centres only. We measure neither event-level duplicates nor continuous-stream latency.

## Comparisons and uncertainty

In [extras.py](extras.py) each joint table is flattened by rows. S supplies rows and X or R columns in order negative, positive, abstain. For confirmed targets cell zero is a joint miss. For backgrounds cell four is a joint false alarm. The operational baseline fires on **either** positive, so its false alarms include the one-sided positives too. Never interchange these counts.

For the nine-condition checks we drew 5,000 paired resamples within condition and strength, reranking by distance from 0.5 for each 80% quota. Smaller uniform keys from PCG64(291229) break ties. One-sided tail 0.05/8 covers four checks on each panel. Replacing X by R reduced overall double misses by 12.21 and 11.31 points (lower bounds 11.40 and 10.45) and reduced double false alarms by 21.95 and 21.10 points. R also lowered error among answered windows relative to X by 25.28 and 25.79 points under a global quota and 12.80 and 9.65 under the separate mixed quota. Neither comparison protects weak targets in the mixture.

R reallocation used 5,000 whole-pair draws within strength, lower tail 0.025 per panel. The separate H trial used 5,000 whole-pair draws within condition. Its lower gain bounds against the forced 50% error were 34.65 and 30.50 points. All simulations are conditional on fixed fitted models. No across-study multiplicity or independent field replication is claimed.

## Review checks

[Study](../../theories/current/joint-rescue.md#what-changed-after-review) · [Plan for the amplitude test](level-plan.md) · [Output](review.txt) · [Earlier simulator](https://github.com/eugeneasib/whales2human/tree/06e769174eec6b95ed0f8f6319bad7ce3cb5d119/experiments/joint-rescue)

After `run.py all` above, in the same directory and shell, run

```sh
python3 -IB review.py --work "$work" --jobs 3 > "$work/review.txt"
diff -u review.txt "$work/review.txt"
```

If the original run failed its count check after writing the scores, keep the failure. Run `python3 -IB review.py --work "$work" --masks-only` for the six mask fingerprints without requiring the reference digests. The full check requires exact hashes for T, fit_local, both add arrays and both strict arrays. It recomputes all three scores on the first 40 strict pairs per panel. No models or score files are included.

1. **Can M replace the pair?** On the strict arrays we compare M with max(S,X). At each budget keep the lowest observed cutoff feasible on the specified panel or panels, with equality included. Count all tied scores together. Check the decisions again by excluding the (budget + 1)-th highest background score and its ties, taking the stricter boundary across panels. The separate comparison against max(S,X) at 0.5 matches the total alarm count exactly in each panel. Those M cutoffs spend 1,221 and 1,788 alarms on backgrounds of weak pairs versus 989 and 1,561 for the pair.
2. **Two denominators.** Limiting overall alerts on backgrounds to 40/4,000 in each panel allowed M 23/2,000 on weak-pair backgrounds in N. Constraining only the latter to 20/2,000 in each panel instead gave M 221 and 112 weak hits, the pair 19 and 17. Now the pair spent 53/4,000 overall in N. For a second diagnostic start at M ≥ 0.93. Randomly alert after a negative with probability (pair alarms − M alarms)/(backgrounds − M alarms), separately in each panel. In V the expected gain over the pair on weak targets changes from +18.60 when matching all background alarms to −7.49 when matching weak-pair background alarms. This is a different, deliberately noisy rule. It illustrates how the comparator changes. Only the expectation is matched.
3. **Fixed cutoffs.** Carry the common overall cutoffs from strict, max(S,X) ≥ 0.9950054070386335 and M ≥ 0.8762359465326037, to mix indices 80000–83999 inclusive. Both are forced decisions on 4,000 target-background pairs per panel, 2,000 of them weak. Check at most 40 background alarms and at least 1,000 weak hits in each. S never fires there. The S/X joint counts in [review.txt](review.txt) give neither, X only, S only and both. All cutoff comparisons use known outcomes or previously inspected repeats.
4. **Level.** On new indices follow the [separate plan](level-plan.md). Count each scene once for the difference between double and original amplitude. Each panel's lower bound subtracts sqrt(2 log(40)/n) from the mean paired difference. The two one-sided bounds cover both gains together with at least 95% confidence under independent synthetic draws conditional on the fitted model and eligibility. A second calculation using separate batches for each amplitude agreed on all counts and the median ratios.
5. **Portability.** Following [the independent check](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8188534097), take the first 16 hex digits of SHA-256 on each add alert vector in row order as unsigned bytes at cutoffs 0.5, 0.5 and 0.93. Matching prefixes do not establish equal scores. As a sensitivity check, change one selected training value of T to the next larger representable value. For S use zero-based row 4576, column 3 in float32. For X use row 25020, column 8 in float64. With the original fit, both edits left training alerts unchanged. Refitting on the altered input and scoring the original T changed 93 and 75 of 27,000 decisions at 0.5. We selected these examples after searching. They show a possible mechanism, without estimating its frequency. To isolate the actual mismatch compare T, the fitted splits and test features across systems separately.

## Opposite bearing

[Plan](bearing-plan.md) · [Results and commands](bearing-contrast.md) · [Driver](bearing_contrast.py) · [#5361](https://github.com/DenisSergeevitch/whales2human/pull/5361). At 100 alarms per 32,000 backgrounds the bearing penalty found 50 weak targets versus 60 for the sum per 16,000. All 12 weak hits lost were also alerts without the target.

## Four peaks at matched cost

[Plan](peak-support-plan.md) · [Results and commands](peak-support.md) · [Arithmetic check](support_audit.py) · [#5264](https://github.com/DenisSergeevitch/whales2human/pull/5264). At 67 alarms per 32,000 backgrounds the unclipped sum and four-peak minimum found the same 34 of 16,000 weak views. Both missed all weak V Free targets.

## Peak polarity under interference

[Plan](pulse-sign-plan.md) · [Results and replay](pulse-sign.md) · [#5171](https://github.com/DenisSergeevitch/whales2human/pull/5171). On 16,000 weak views, misses fell from 15,974 to 15,945 as alarms rose from 39 to 98 per 32,000. At 39 alarms both rules found the same 26 targets. With the same background, 17 of 19 extra alerts persisted without the target. The unsigned path saturated. See the [control](pulse-check-control.txt) and [paired counts](pulse-check.txt) before interpreting the sign.

## Sources and credit

[S4992M](../../SOURCES.md#s4992m) · @eugeneasib with OpenAI Codex (2026). Original simulator, scores and method checks under the project MIT license. Code and package pins here specify the version. Codex constructed the scenes, fit models, audited counts via alternate calculations and wrote the report. Independent calculations use the same input and do not constitute an independent laboratory replication.

- [W02 original](https://github.com/DenisSergeevitch/whales2human/blob/29763cac7527c829ad408046c3174a19b0642cea/discoveries/dive.md#L5-L10) and [later](https://github.com/DenisSergeevitch/whales2human/blob/29763cac7527c829ad408046c3174a19b0642cea/discoveries/dive.md#L37-L44) tables. Gero and the Dominica Sperm Whale Project collected and annotated the calls, Sharma et al. (2024) curated [S01](../../SOURCES.md#s01-dominica-dialogues). Article CC BY 4.0, separate table terms unspecified. Jacobs et al. (2024), [S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0. We sum the two cells in the longer-duration row, 2 + 23 and 4 + 5. Shorter openings can straddle a boundary too. We do not change W02's behavioural interpretation.
- [T-4710](https://github.com/raphaelorlev/whales2human/blob/d1c2e9ead61bdd3ad6c70cd4efcf63c72f80fdd7/theories/failed/buoy-votes.md) and [split totals](https://github.com/raphaelorlev/whales2human/blob/d1c2e9ead61bdd3ad6c70cd4efcf63c72f80fdd7/experiments/buoy-votes/split.txt#L1-L7) by @raphaelorlev with Codex, using Rychen et al. (2026), ETH Zurich [S09](../../SOURCES.md#s09-whalesonic), CC BY 4.0. Two timing rules had 309 and 284 hits at ±4 ms with 34 gains and nine losses. Both hit 275, both missed 134 of 452. Removing the seven early and 65 missing cases charged to both leaves 62 shared misses in 380 histories (373 distinct detections). Marginal miss rates multiply to 4.72%, versus 16.32% observed. Shared input and case selection can explain dependence. This auxiliary count changes neither the author's date-weighted failure nor any signal-detection score.

Both sources enter only the aggregate recount. No raw files, individual observations, model weights, reserved outcomes or third-party code are distributed.

## Weak detections and replay diagnostics

[Track and timing stress](track.md) give the tests, limits and commands for a competing-train detector. Run `python3 -IB track_bounds.py` here to check the published synthetic count bounds without the simulation libraries.

[Crossed numerical replay](dispatch.md) separates training and scoring changes in S and X. With just the original synthetic T.npy in a work directory, `python3 -IB probe.py --work "$work"` prints nine diagnostic lines. Compare the [Linux reference](probe.txt). Please keep the original assertions intact and all arrays local.

[Noise scaling and paired alarms](noise-budget.md) compares four pairs and the individual detectors at all four sampling offsets. The noise-scaled pair lost 58 weak hits and gained seven at the same realized cost of 25 alarms. [Plan](noise-budget-plan.md) · [#5148](https://github.com/DenisSergeevitch/whales2human/pull/5148).

## Confirmation on a second pair

[The locked-time check](held-result.md) · [#5470](https://github.com/DenisSergeevitch/whales2human/pull/5470) · @eugeneasib with OpenAI Codex. At 131 alarms, 15,918 weak misses versus 15,916. The only extra weak hit on an unchanged background at frozen cuts persisted after removing the train. This synthetic rule failed.

[Transferring the development cutoff](held-transfer.md) instead of
matching costs again on check saved 29 alarms and lost 20 weak hits.
The confirmation vote added nothing beyond E in 64,000 check views.
