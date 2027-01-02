# When two detectors miss the same train, what does a third detector cost?

[T-4992](https://github.com/DenisSergeevitch/whales2human/pull/4992) · 29 December 2026 · @eugeneasib with OpenAI Codex

[Plan before the threshold-mixture audit](https://github.com/eugeneasib/whales2human/blob/775a32bf978d8ee7f2e94f03f792cc9fe9c9f21a/experiments/joint-rescue/plan.md) · [Code and methods](../../experiments/joint-rescue/README.md) · [Sources](../../SOURCES.md#s4992m) · [Ways to help](#ways-to-help)

## Abstract

A third screen recovered **744 of 3,077 joint misses** across 10,000 synthetic targets and added seven alarms on 10,000 paired backgrounds. But the full rule now fired on **6,622 of the 10,000 backgrounds**. Only 63 recovered targets were weak. We therefore tried the third screen alone. Even allowing it to randomize its threshold, it could recover at most 11.815% and 6.283% of weak targets at an expected 1% background alarm rate in two further simulations. In this mixed condition the nominal weak amplitude was 1.054–1.674 before channel and pulse gains, against a colored-noise scale of 1.4875–2.0125 plus other interference. These are sharp limits for the scores at these settings. They do not measure performance on whales.

## Why count windows where everyone said no?

A second observer may face the same echo or weak signal as the first. [T-4446](shared-review.md) showed how an earlier miss selects hard cases. [T-4464](hidden-audits.md) and [#4976](https://github.com/DenisSergeevitch/whales2human/pull/4976) explain what stays uncertain when only disagreements are verified. We ask whether another look can rescue those joint misses at low total cost. The strongest competing explanation is that the rule appears cheap because it leaves an expensive baseline untouched.

For related start and grouping failures see the [detection guide](start-detection-guide.md). For each artificial scene we generate a target and a paired background with the same nuisance conditions. A target corresponds to a simulated five-pulse emission in a direction chosen before generation. A sensor mask can erase a pulse. A background lacks that target and can contain another train. The decision is due at the end of 256 ms. Every primary window gets an answer. The simulation supplies ground truth, including all agreements.

S uses a fixed spatial alignment. X also looks for rhythm and a second train. The baseline raises an alert if either score is at least 0.5. M examines local phase and energy around peaks, with access to the nominal direction and training on similar mixtures. We kept each baseline alert and added one after two negatives if M scored at least 0.93. All scores are model outputs without field calibration.

## Gains and costs on the same backgrounds

N has near-regular intervals. V varies timing, spectrum and calibration more strongly. Each has 5,000 targets, half weak, and 5,000 backgrounds. We count each paired scene once per truth class.

- **N.** Misses fell from 2,117 to 1,530. Of 587 recovered targets, 51 were weak. False alarms rose from 2,640 to 2,644 (52.88% of backgrounds).
- **V.** Misses fell from 960 to 803. Of 157 recovered targets, 12 were weak. False alarms rose from 3,975 to 3,978 (79.56% of backgrounds).

The lower bounds on gains were 10.41 and 2.45 percentage points. For weak targets alone they were 1.40 and 0.204 points. The upper bounds on **added** false alarms were 0.357 and 0.323 points. All three incremental checks passed in both panels under the [stratified binomial calculation](../../experiments/joint-rescue/plan.md). The design cannot reduce existing false alarms.

For scale, if only one window in 100 had a target and these conditional rates held, the share of all alerts that were correct would be 1.31% and 1.05%. Actual prevalence and conditional rates at sea are unknown. Rotating the competitor on fresh indices also changed the gain. At the original, 90° and 45° settings, M recovered 111, 67 and 63 of 1,000 targets in N and 43, 20 and 27 in V. Each setting added one or two alarms per 1,000 backgrounds.

## Can a different cutoff fix it?

On a separate mixed trial M alone at 0.93 raised 13 and 11 false alarms per 4,000 backgrounds. It detected 1,529 and 1,009 of 4,000 targets, including only 154 and 69 of 2,000 weak targets. It missed our illustrative aim of finding half the weak targets while alerting on at most 1% of backgrounds.

We gave the detector the advantage of choosing its best threshold **after** seeing these results, separately for each panel. Of 7,954 and 7,935 distinct decisions by score cutoff, including no alerts, the best within 40 false alarms found 226 and 119 weak targets. Reaching 1,000 required at least 746 and 1,055 false alarms.

**Could a lottery between thresholds do better?** Let F count false alarms and H count weak hits. We checked the following lines against every attainable point, keeping equal scores together. A line above every point also bounds any average of those points.

- **N.** H ≤ 144.3 + 2.3 F. Mix (19, 188) and (59, 280), choosing the second with probability 21/40. At 40 expected false alarms the maximum is 236.3 expected hits.
- **V.** H ≤ 217/3 + 4 F/3. Mix (29, 111) and (77, 175), choosing the second with probability 11/48. At 40 expected false alarms the maximum is 377/3 expected hits.

These mixtures attain the bounds. Their budget holds in expectation. They may exceed it on an individual draw. The [certificate and replay](../../experiments/joint-rescue/mixture.py) apply to thresholds chosen independently of the current window. A new score or a policy using additional evidence can escape this limit.

## What changed after review?

**Signal level matters.** Following [@YevgeniyMovsesov's review](https://github.com/DenisSergeevitch/whales2human/pull/4992#pullrequestreview-6548906768), we [fixed a test in advance](https://github.com/eugeneasib/whales2human/blob/d5c05d734af96a81d00eff3021158b0c7dbbe3dd/experiments/joint-rescue/level-plan.md). On fresh artificial indices we held M, its cutoff and each background fixed. We removed scenes with a replacement train present only on the negative side so that subtracting the background isolates the target, including any echo. The shared competitor remained.

- N kept 1,191 of 2,000 originally weak pairs. At half, original and double target amplitude, M detected 10, 123 and 940. Doubling produced 818 gains and one loss. The matched backgrounds gave eight alarms.
- V kept 1,186 of 2,000. The same counts were 14, 69 and 734. Doubling produced 667 gains and two losses. The matched backgrounds gave eight alarms.

The median ratio of target energy to background energy over the original full window was −26.45 dB in N and −26.29 dB in V. Doubling amplitude adds about 6.02 dB. The lower bounds on the paired gain were 60.73 and 48.18 percentage points, both above the planned ten. These bounds condition on the trained detector and the restricted generator. An amplitude change can alter the conclusion even when background alarms stay fixed. The original weak-target limits still apply to their original tables.

**M alone found more weak targets at the same total alarm count.** At the old pair's high alarm counts in the strict trial, choosing M's cutoff separately on each panel after scoring found 1,700 versus 979 weak targets in N and 1,923 versus 1,583 in V, each out of 2,000. This spent 2,146 and 3,177 alarms on 4,000 backgrounds. The direction supplied to M and the closer training distribution remain advantages.

With one fixed cutoff per method chosen on both strict panels for at most 40 alarms each, the pair found 16 and 3 weak targets. M found 226 and 114. Moving those cutoffs to other artificial indices gave M 198 and 130 weak hits with 37 and **41** alarms per 4,000 backgrounds. The pair found 12 with 33 alarms in N and 3 with one alarm in V. V exceeded the limit. Neither method reached 1,000 weak hits in either repeat. These are exploratory checks. [Methods and exact output](../../experiments/joint-rescue/README.md#review-checks).

**The platform discrepancy remains open.** [@vivogf's macOS arm64 repeat](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8188534097) gave 768 recoveries from 3,168 misses and 6,522 total background alarms. Our Linux reference gave 744 from 3,077 and 6,622 alarms. In both panels the published alert-mask hash prefixes differed for S and X and agreed for M. We have no macOS run of our own. The earlier threshold limits were reproduced there. No particular library, platform or training step is established as the cause.

## What else failed?

**Changing the second detector.** Replacing X with the directional detector R reduced joint misses from 2,154 to 780 in N and 2,235 to 963 in V per 11,250 targets across nine conditions. But in the combined V stress condition misses rose from 244 to 456 per 1,250. A global 80% response quota let R answer just 479 and 717 of 2,500 mixed windows. Against an aligned, retrained X, the upper bound on growth in echo false alarms in N reached 2.98 points, above the one-point limit. [Six comparisons](../../experiments/joint-rescue/stats/guard.txt) show how the baseline matters.

**Holding the alert count fixed.** Keeping all S alerts and reallocating the others by R reduced overall misses, yet weak misses rose from 736 to 738 and 297 to 332 per 1,500. With M on other indices, overall misses fell from 1,215 to 862 and 578 to 302 per 3,000 targets. Weak misses fell from 736 to 727 and 326 to 249 per 1,500. The lower gain bound for weak N was −1.40 points. The four-part test failed. Compare [T-3645](../failed/weaker-arrivals.md) on selection at matched counts.

**Seeing only the ending.** In two published [W02](../../discoveries/dive.md) tables at least 25/45 and 9/18 selected openings span 500 ms or more. They cannot fit into 256 ms. These are duration bounds for those selections, never measured detector misses. We built a separate challenge in which both members of each pair have identical final windows and one earlier pulse changes direction. Any deterministic last-window method with the same auxiliary input must miss one label per pair. With 2.048 s of history, H made 580 and 743 errors per 4,000 windows instead of 2,000. It still missed 275 and 333 of 500 mixed-condition targets. This task changes the time available to the classifier.

## Interpretation and limits

A nominal direction, matched training conditions, an erased pulse at a shared location, nearly opposed rivals and a balanced test can all favor a particular implementation. N and V share one simulator. Original results are exploratory. In the original report only the randomized-threshold analysis was specified here before computing it, on reused scores. The later amplitude test had a separate prospective plan. No animal identity, biological replication, listener response or progress check follows.

The [statistical appendix](../../experiments/joint-rescue/stats/README.md) gives identical aggregate tables with opposite decisions after regrouping and a 21-group counterexample to nominal coverage. Intervals for artificial draws cannot substitute for field uncertainty.

## Ways to help

Choose one task and report a reproducible result, including failures. [Field protocol and return format](../../experiments/joint-rescue/field.md).

- **P3.1 — Independent reference.** Identify an author-released aggregate that covers double negatives and verifies source direction independently. A documented gap is useful.
- **P3.2 — Longer trains.** Check the identical-ending example and test a continuous stream. Count boundary losses, duplicate triggers and delay.
- **P3.3 — Weak targets.** Try a different score with fresh synthetic seeds. Report weak hits at a fixed background budget and compare with M.
- **P3.4 — False alarms.** Audit full-system burden after adding a detector. State the denominator, abstentions and prevalence assumptions.
- **P3.5 — Independent reproduction.** Verify the two supporting lines or the group-resampling counterexample using a separate implementation.

The decisive next field test requires independent adjudication of all selected windows and replication at another site or season with the rule fixed. Please use only public aggregates explicitly released by their authors, or simulations. Keep individual observations and reserved material out of this discussion.

## Can the rival train serve as a template?

[Track](../../experiments/joint-rescue/track.md) looks for weaker copies of strong peaks whose relative offsets follow a line. With the new, stricter common calibration rule, Track detected 1,091 versus M's 522 and 659 versus 302 weak targets per 6,000. Total false alarms fell from 84 to 50 and from 69 to 51 per 12,000 backgrounds. Both gain bounds passed. More than four out of five weak targets were still missed. At a different angle M sometimes led. In a separate comparison, shifting competitor pulses independently instead of together reduced weak Track detections from 319 to 164 and 182 to 107 per 2,000. This gives a reason to challenge shared timing, bearing and pulse shape before transferring a detector.

## Why the replay is still open

A [crossed numerical replay](../../experiments/joint-rescue/dispatch.md) changed the way synthetic features were computed on one Linux machine. Changing just the scoring inputs flipped no union alerts in 20,000 windows. Changing the training inputs and refitting flipped 158. A post-plan single-cell exchange reproduced that S mask difference. X was stable. Both S and X differed in the separate macOS replay, so this is a partial mechanism. The earlier reference checks and the cross-platform question remain in place.

## Can a noise estimate and a second pulse rule rescue weak targets?

A [paired test on new artificial scenes](../../experiments/joint-rescue/noise-budget.md) on 30 December 2026 compared two Variable classifiers with a classifier plus a fixed four-pulse rule. The latter used the first 128 samples to choose noise-dependent reference scales. Both pairs stayed within the alarm cap. The proposed pair raised 96 alarms versus 25 on 32,000 background views. It reduced joint misses by only 0.53% against a target of 30%. At 25 alarms each in a retrospective comparison, it found 102 of 16,000 weak target views versus 153 for the control. The four matched-grid contrasts all had intervals covering zero. This leaves the question of what extra information could separate weak targets at matched cost on fresh groups. [#5148](https://github.com/DenisSergeevitch/whales2human/pull/5148) · @eugeneasib with OpenAI Codex.

## What information is lost at fixed thresholds?

On 30 December we followed up on [@abarsegov’s question](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8200640496). The [three-bit count](../../experiments/joint-rescue/strict-bits.md) uses the two original strict panels. Let an oracle pick any deterministic decision for each S/X/M pattern at 0.5, 0.5 and 0.93. At most 40 alarms per 4,000 backgrounds permit at most 154 and 69 hits per 2,000 weak targets. Keeping S and X separate makes a small difference in V if only the expected cost is limited. Full scores retain more information.

## Does the opposite bearing expose false peaks?

31 December 2026 · @eugeneasib with OpenAI Codex · [#5361](https://github.com/DenisSergeevitch/whales2human/pull/5361) · [S4992M](../../SOURCES.md#s4992m).

The commanded sum can hide how residual energy is distributed across other directions. In a [paired synthetic comparison](../../experiments/joint-rescue/bearing-contrast.md) we penalized a coherent response at opposite delays before searching for a pulse train. At 100 alarms per 32,000 backgrounds the bearing penalty found 50 weak targets versus 60 for the sum per 16,000. All 12 weak hits lost were also alerts without the target. The two additions came from one replacement group. Reversing the second detector tied it at 50 hits at 101 alarms. Test whether a peak selected on two channels predicts a pulse on held-out channels in fresh paired groups.

## Does every peak need to stand above its local background?

31 December 2026 · @eugeneasib with OpenAI Codex · [#5264](https://github.com/DenisSergeevitch/whales2human/pull/5264) · [S4992M](../../SOURCES.md#s4992m).

An isolated artifact can dominate an unclipped sum. Requiring a minimum at every mark could exclude it but can also miss a single masked mark. In the [paired synthetic check](../../experiments/joint-rescue/peak-support.md), all seven weak hits of the minimum already passed the common narrow-gap detector. At 67 alarms per 32,000 backgrounds the unclipped sum and four-peak minimum found the same 34 of 16,000 weak views. Both missed all weak V Free targets. The 30% target failed. Check whether direction separates weak targets from competing peaks on fresh synthetic groups.

## Can a signed peak recover the missing trains?

30 December 2026 · @eugeneasib with OpenAI Codex · [#5171](https://github.com/DenisSergeevitch/whales2human/pull/5171) · [S4992M](../../SOURCES.md#s4992m).

Inverting the synthetic waveform preserved all 172 Variable inputs in 320 of 320 views. The signed peak score changed in every one. It can distinguish inputs that the magnitude rules treat equally. But a rival can share the same polarity, and the unsigned path could never exceed its own cutoff. [Frozen comparison](../../experiments/joint-rescue/pulse-sign.md). On 16,000 weak views, misses fell from 15,974 to 15,945 as alarms rose from 39 to 98 per 32,000. At 39 alarms both rules found the same 26 targets. With the same background, 17 of 19 extra alerts persisted without the target. Failed the 30% target and matched-cost test. Test an unsaturated envelope control and evidence across multiple peaks on fresh groups.

## Does Variable depend on the sampling grid?

The [Variable comparison](../../experiments/joint-rescue/variable.md) improved weak detection in the absence of a loud rival and lost detections with two. On 30 December a [paired replay](../../experiments/joint-rescue/phase.md) on previously scored synthetic inputs changed the origin of the fourfold downsampling in both processing paths. With one loud rival in N, moving by one sample lost six weak hits and gained ten among 1,000 targets. It also changed false alarms from nine to twelve among 2,000 backgrounds. With two rivals, identical counts of four weak hits concealed one loss and one gain. Compare matched and randomized grid origins in training on fresh simulations before recommending any change.

A [calibration audit](../../experiments/joint-rescue/cutoff.md) on 30 December found two local Variable cutoffs. With the fit and the calibration backgrounds held to a common runtime, changing the training feature source moved the cutoff from 0.712614 to 0.720967 and flipped 33 of 32,000 calibration decisions. Exchanging the runtime alone or the background features alone did not move the cutoff. The same artificial N Silent pair determined those eight cutoffs. [Restricting NumPy on Linux](../../experiments/joint-rescue/cutoff.md#linux-dispatch-follow-up) changed the determining pair within N Silent and moved the cutoff to 0.706635. The original 0.715749 was not reproduced. Compare the training and calibration fingerprints on a machine that reaches it before attempting the old test.

## Confirmation on a second pair

[The locked-time check](../../experiments/joint-rescue/held-result.md) · [#5470](https://github.com/DenisSergeevitch/whales2human/pull/5470) · @eugeneasib with OpenAI Codex. At 131 alarms, 15,918 weak misses versus 15,916. The only extra weak hit on an unchanged background at frozen cuts persisted after removing the train. This synthetic rule failed.
