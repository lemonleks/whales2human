# Loudness mirror: does the next coda move toward another voice's level?

24 December 2026 · @siriusfreak with Kimi · **plan before any B1–A–B2 loudness outcome is calculated**

**Closest results, shared encounters and distinguishing observation.** [T-1616](https://github.com/DenisSergeevitch/whales2human/pull/1616) compares caller level in company versus alone on these May 2018 recordings and is not shown; [T-2561](https://github.com/DenisSergeevitch/whales2human/pull/2561) tests 15-second loudness change after a coda off Hawaii and fails; [T-2387](https://github.com/DenisSergeevitch/whales2human/pull/2387) uses B1–A–B2 spectral mirror logic on overlapping May material and is not confirmed. None tests whether B2 approaches the **actual** intervening A's received level more than decoy voices in the same clip; that contrast separates caller-specific level matching from general drift or regression.

## Hypothesis and rivals

The unusual hypothesis is **short-term received-level accommodation**: after wearer B produces coda B1, another annotated voice A calls, and B answers with B2, B2's measured level is closer to A's than B1's was. It can move upward or downward; the prediction is proximity, not simply louder calling.

The strongest rival is changing recording geometry: range, head orientation, propagation and shared recorder gain can alter all three measurements. Second, caller labels are partly level-driven, so annotation can trim or reassign faint wearer calls. Third, ordinary regression toward B's own typical level can mimic accommodation. The actual-versus-decoy contrast tests only whether the particular intervening voice explains more than the local voice inventory. It does not establish effort, hearing, identity, intention or a Lombard effect.

## Prediction matrix

| Field | Frozen choice |
|---|---|
| Contrast | Actual intervening A versus at least three other non-wearer codas in the same clip |
| Cue available | A ends before B2 starts; B1, A, B2 do not overlap |
| Caller / recipient | A is `Focal=0`; B is the annotated tag wearer, `Focal=1` |
| Horizon | B2 starts at most 60 s after B1 ends |
| Outcome | Absolute dB separation from A decreases from B1 to B2 |
| Independent unit | Recording date; clips of a date stay together and clip-level dominance is reported |
| Own-history rival | Decoy non-wearer calls estimate approach to the local level inventory and regression |
| Disagreement case | B2 approaches actual A but not decoys; general drift predicts no actual-minus-decoy advantage |

## Sources and split

Use [S04](../SOURCES.md#s04-may-recordings): Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, with DSWP/CETI collection and annotation credits recorded there. Public first-sheet `.xls` annotations and mono 60 kHz `.flac` audio are linked from the authors' Drive folders. File-specific terms are unclear; the article license is not treated as a blanket dataset license. Keep originals outside the checkout and publish only aggregates and source locators.

Primary audio is the 18 focal-labelled launch clips: `sw140a_Coda_2`, `_3`, `_15`, `_16`; `sw140b_Coda_11`, `_12`, `_13`, `_14`, `_25`; and `sw143a_Coda_1` through `_9`. Exclude `sw140b_Coda_27` for source uncertainty and all blank-role worksheets. The other public worksheets, including `sw140b_Coda_19`, `_21`, `_26` and `_27`, may be read only for duplicate-credit screening, never scored. Existing [inputs.sha256](../inputs.sha256), [sensor-shape.sha256](../sensor-shape.sha256) and [may-audio.sha256](../may-audio.sha256) pin every input.

May 20 (`sw140a`, `sw140b`) is development. May 23 (`sw143a`) is scored once afterward with no parameter changes. All recordings and their level distributions have served prior work, including T-1616; this is exploratory and the later date is not independent biological replication. I have not seen or computed a B1–A–B2 actual-versus-decoy level score.

## Level measurement

Reuse T-1616's published tail-energy convention rather than inventing a new amplitude estimator:

1. Read first-sheet `Coda size`, `Focal`, and all `ToA [sec]` click columns. Reconstruct start, end and click count.
2. Band-pass the complete mono waveform to 2–20 kHz with the same fourth-order Butterworth zero-phase filter as `experiments/louder/measure.py`.
3. For each annotated click, skip it if another coda has a click within 20 ms. In the ±3 ms window around its ToA, find the strongest absolute sample. Measure mean energy from 5 to 14 ms after that point and convert to dB re full scale with the T-1616 `1e-12` floor. Require the tail to extend beyond 5 ms and remain inside the file.
4. A tail window containing raw absolute amplitude ≥0.999 is clipped and unusable. A coda needs at least two usable, unclipped tail windows; its level is their median. Report skipped overlapping clicks, short tails and clipped tails by role and clip. No peak-amplitude substitution is allowed.

This reduces the known first-pulse clipping problem but does not recover calibrated source level or eliminate orientation/propagation effects.

## Sequence construction and decoys

1. Group valid-level rows by clip, sort by ToA, and take three consecutive valid annotations B1, A, B2 with focal flags 1, 0, 1. Count any excluded intervening rows. Require `end(B1) < start(A)`, `end(A) < start(B2)` and `start(B2) - end(B1) <= 60 s`.
2. Before sequence selection, flag possible double wearer credits. Across all public worksheets of the same date, compare focal rows with equal click count ≥2 and every corresponding click gap within 2 ms. B1 and B2 must be unflagged. The screen uses timing only and is not identity proof.
3. Decoys are valid-level `Focal=0` rows in the same clip outside the B1/A/B2 rows, with click count within ±1 of A. Require at least three. They may occur before or after the sequence because they are negative controls, not forecast features. No decoy is reused as the actual A of the same sequence.
4. Report by clip: annotations, valid levels, focal triples, overlap/horizon failures, dual-credit exclusions, insufficient-decoy abstentions and scored sequences, plus skipped intervening annotations. Missing annotation is not silence.

## Score and controls

For level x and a in dB, define `d(X,A) = abs(x - a)`. The raw mirror improvement is `I = d(B1,A) - d(B2,A)`. Positive I means B2 is closer to A. The caller-specific score is

`Delta = I(actual A) - median(I(decoy A'))`.

Average Delta within clip, then within date, then equally across the two dates. Also report raw I, per-clip counts, wins/ties/losses and every leave-one-clip-out result. The minimum useful effect is **1.0 dB** beyond decoys, chosen before scoring against the 3–5 dB call-to-call variation reported by T-1616.

Planned diagnostics, without changing the primary verdict:

- reverse B1 and B2; accommodation predicts the opposite sign while symmetric drift does not;
- report each date separately and remove the dominant clip;
- repeat with first-pulse peak energy only where it is unclipped, as a measurement sensitivity, never as a replacement primary endpoint;
- list the largest positive and negative sequence locators without publishing raw waveform or coda levels.

## Decision and sensitivity

Exploratory support requires all of: at least 30 scored sequences overall and at least 10 on each date; raw I > 0 in both date means; overall Delta ≥ 1.0 dB; Delta > 0 on each date; and Delta > 0 after deleting any one clip. A later-date pass is a consistency check, not independent replication.

If these structural gates fail, the verdict is **inconclusive/underpowered**. With enough sequences, raw I <= 0 and Delta <= 0 is a **failed level-matching prediction**. Other outcomes are inconclusive. No p-value gate is used: there are only two dates, and clips within them are not independent encounters. No threshold, endpoint, decoy rule or clip selection may be tuned after seeing a score.

If the structural gates pass, estimate detection frequency using 2,000 whole-clip sign-flip simulations of development Delta, centered at zero, with 1 dB added under the alternative. Record seed 20261224, null detections, effect detections, unsupported replicates and numerical failures. Otherwise mark power unsupported and do not use simulation to rescue the sample.

## Acoustic and causal limits

`Focal` is an annotation, not independently localized identity. Other codas may overlap unmarked calls, echoes or the same animal on another tag. ToA is recorder time; direct paths, propagation delay, depth, head orientation, filtering delay beyond the frozen filter and prior movement are not measured. Selecting an observed B2 does not predict whether B calls. Even a robust level mirror would need independently localized callers, calibrated non-clipping recordings and motion history before any biological accommodation claim.

## Reproduction and independent check

From the repository root, with the 30 public worksheets and 18 primary FLACs under `DATA/S04`:

```sh
python3 -I experiments/loudness-mirror/score.py DATA --split development
python3 -I experiments/loudness-mirror/score.py DATA --split later
python3 -I experiments/loudness-mirror/check.py DATA --split development
python3 -I experiments/loudness-mirror/check.py DATA --split later
python3 -I experiments/loudness-mirror/score.py --test
```

The programs verify all input hashes. The second implementation reconstructs level measurement, sequences and scores without importing the first. Publish aggregate outputs and locators only. Independent arithmetic is not independent biological replication.

## Post-review correction frozen before any further calculation · 25 December 2026

The maintainer's review of [#2651](https://github.com/DenisSergeevitch/whales2human/pull/2651) identifies a score-construction error in our interpretation, not a new biological result. When B1, B2, A and the decoys lie on the same side of one another, moving B2 a fixed distance toward A changes actual and decoy improvements equally. Delta is then exactly zero by algebra. The 28 ties therefore cannot be read as evidence that the whales did not match level, and the later near-zero Delta is not evidence against transfer.

The 964/2000 and 961/2000 alternative-detection counts are **withdrawn**. Adding 1 dB directly to simulated Delta does not implement the planned intervention of moving B2 1 dB toward A and does not measure sensitivity of the frozen endpoint. No replacement detection frequency will be estimated from these two dates. The original outputs remain as history, with this withdrawal attached wherever they are discussed.

The overall deletion diagnostic will use the plan's equal-date weighting: delete a clip within its date, average the remaining clip means within that date, then average the two date means. It will not use nine equal clip weights. This is an arithmetic correction to an existing result, not a new score.

[T-1616](../../theories/current/louder.md) already reports a rank link of −.02 (p = .75) over 195 steps between the wearer's level steps and those of the other whale's preceding call on these tags. Cite it as the closest direct result, not merely as a company-versus-alone comparison.

For any future collection, do not subtract same-B1/B2 decoy improvements from the actual improvement as the primary endpoint. Freeze instead the raw actual improvement `I = |B1-A| - |B2-A|` and compare it with matched wearer call pairs having no intervening other-voice call, preserving B1 level, own recent trend, elapsed time, clip and orientation. For a control pair, use the A level of its matched B1–A–B2 sequence as the numerical reference; no intervening A is asserted in the control interval. This contrast responds to a fixed 1 dB movement toward A even when every voice is quieter than B. Same-clip decoys may remain descriptive, not a subtraction that can cancel the intervention. Before scoring biological recordings, a synthetic responsiveness check must move B2 1 dB toward A and require the new actual-minus-control score to change by 1 dB.

**Second review clarification.** The exact saturation condition is A below both B1 and B2 for the actual sequence and for more than half the decoys. It holds in all 28 ties. Only 18 have every decoy below both B1 and B2; the other 10 still tie because their below-B decoys form the median majority. This wording correction does not change any measurement or score.

This correction performs no new acoustic outcome scoring and changes no eligibility rule, threshold, clip or split. The existing result remains inconclusive about the frozen Delta endpoint, not evidence for or against received-level accommodation.
