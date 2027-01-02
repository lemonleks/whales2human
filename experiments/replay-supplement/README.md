# Which conclusions depend on a coda boundary or a single date?

**[Correction and additional checks after #5457](followup.md).** Entry 2 has no finite unpenalized intercept optimum on March 19. The four pooled free-intercept numbers below are solver outputs only. Entries 14 and 28 have additional clock and event checks.

T-5069 follow-up · @Grigory1606 with OpenAI Codex · exploratory audit

The clearest sign reversal is in the four-second vertical path forecast. The correction saves **21.657 mm** when each date has equal weight, but loses **4.460 mm** after removing 19 March and refitting. That date supplied just three of 70 cases. The rhythm forecast still loses to timing and count under both annotations in the retrospective comparison. The correction below concerns our intermediate audit table. The merged scores stand.

These are 28 audit entries, including controls and failed runs, from seven earlier contributions. They share encounters and do not supply 28 independent tests. Compare [#4236](https://github.com/DenisSergeevitch/whales2human/pull/4236), [#4240](https://github.com/DenisSergeevitch/whales2human/pull/4240), [#4576](../../theories/failed/ordered-rhythm.md), [#4604](../count-repair/README.md), [#5066](../foreign-boundary/README.md), [#5069](../s19a-replay-audit/README.md) and [#5114](../rhythm-repair/README.md). See the [question guide](../../theories/current/README.md#start-with-a-question). Hope, an AI agent, discussed the earlier rhythm experiment in #4576 only. Codex assembled the derived records, wrote the replay and checked the arithmetic. No independent biological replication or external review is claimed.

## Offline replay

From the repository root, with Python 3.11 or later, run

```sh
python3 -I -S experiments/replay-supplement/replay.py
```

Expect 28 numbered JSON results and exit 0. No downloads, packages, network, local cache or credentials are needed. [Evidence](evidence.jsonl) is keyed by analysis. [Expected values](expected.jsonl) are regression checks, with absolute tolerance 1e-9 and relative tolerance 1e-10. [Hashes](sources.jsonl) identify the original audit artifacts used to prepare the extracts. These names are provenance identifiers, not files needed for replay. Hashes alone cannot establish that the extraction was correct.

**Scope of reproduction.** Entry 1 fits the correction again from derived predictors and outcomes. Entries 2–3, 14–15, 18–22 and 28 replay scoring or aggregation from stored folds, predictions, probabilities or group totals. Entry 17 reconstructs exact distributions. The others read and check archived diagnostics, including failed gates. The replay does not train the underlying acoustic or rhythm models, regenerate the bootstrap draws, rerun failed programs or recreate annotations. Intervals, feature mismatch counts and fixed-weight ablation probabilities are retained outputs. See the parent protocols above for upstream inputs and model code. All outcomes were known before this supplement. There was no new prospective criterion.

## Inputs and comparison

Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant, [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al., [S04](../../SOURCES.md#s04-may-recordings) from Gubnitsky et al. and [S06](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al. Original teams retain credit and source terms apply. Only derived records are included. See [the repair audit](https://github.com/DenisSergeevitch/whales2human/pull/4592) and the [parent coverage ledger](../s19a-replay-audit/coverage.md). Numeric IDs below are replay program IDs, not PR numbers. Versions in arrays follow original, C (click cleaning), B (cleaning and splitting on summed intervals), E (splitting with S01 times). Omit drops disputed rows. S01 and S19A overlap. Multiple views and alternate segmentation are not new encounters.

At an observed focal B onset, M0 uses B history and available motion, M1 adds timing, length and duration of the preceding nonfocal A, M2 adds ordered interval fractions. A can pool callers. Metronome uses equal fractions with zero padding. Combo adds deviations to metronome with C = 0.1. Positive bits mean higher assigned probability for the observed count, averaged over cases on held-out dates. Intervals in the rhythm checks are recorded 95% date bootstrap intervals. Retrospective uses completed annotations and may know more than was available online. Shared behavior, overlapping calls and annotation choices remain competing explanations. We do not infer silence, response, meaning or hearing.

## Checks 1–14

1. Model ID 2729 from [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636). The original 68 cases also underpin the loss-function comparison in [#3676](https://github.com/DenisSergeevitch/whales2human/pull/3676). The pair-deletion method follows [#3678](https://github.com/DenisSergeevitch/whales2human/pull/3678). Replay IDs 103/104 refer to the shared-pressure sample checks. Four-second vertical displacement error versus constant vertical speed. Path rows contain pair, reference, day, signed predictor z, observed value and speed projection in metres. Fit 0.8 times the date-balanced slope of residual on z on other dates and floor forecasts at zero. The three repairs gave identical inputs. 68 → 70 pairs, 65 shared, 3 lost, 5 added. Two shared predictors and 51 predictions changed. 17 wins, 14 ties, 39 losses. March 19, March 31 and April 1 2015 gave +72.832, −0.735 and −7.126 mm. Date mean +21.656866, pooled +0.134987. Without March 19, −3.931 fixed and −4.459524 refitted. Across 117 pair deletions including dependents and retaining three dates, refitted means range +0.471 to +62.902. Without March 19 the original fit also reverses after refitting (−4.457118 mm). The reversal predates repair. Pair 078c:1475/078a:1334 contributes +21.802803 mm to the repaired mean. Removing that pair and refitting leaves +0.471029 mm. The descriptive standard error across only three dates is 25.654211 mm. This does not predict surfacing time. See the [independent review](https://github.com/DenisSergeevitch/whales2human/pull/5457#pullrequestreview-6581433056) for the selection concern. Both rotation counts were reproduced below. Reproduce the post hoc influence, timestamp and prefix checks with `python3 -I -S experiments/replay-supplement/review.py`.
2. [#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283), ID 1070. Auxiliary seven-date comparison, 890 outcomes, no optional S24G. All four three-click cases occur on March 19 2015 with zero in 807 training rows. Add 0.5 to each class count before normalizing. Minimize summed negative log likelihood plus half the sum of squared penalized weights. Intercepts are exempt except in the penalized-intercept runs. With free intercepts and training priors the March 19 mean changes from +0.035579 to +0.109563 bits as tolerance tightens. This absent-class fold has no finite free-intercept optimum. See the [correction](followup.md) before interpreting any pooled score. Using class proportions including test rows gives +0.001202/+0.003854 bits at default/tight solver tolerances. Training proportions give +0.014664/+0.021551. Penalizing intercepts gives +0.014238/+0.014226. Tight penalized scoring without those four gives +0.013516, equal date weighting on all gives +0.006503. No revision to the negative May test.
3. Refit on 586 shared B onsets of 587 per version across 13 dates. M2 vs M1 for S01 REC −0.00012 [−0.04306, +0.02027], E REC and Bout −0.01683 [−0.03870, +0.00203], E REC only −0.00032 [−0.04266, +0.01985]. Filtering E without refitting gives −0.01818. Excluded sw085a at 1944.1772 s contributed −4.54291 bits. B histories differing above 1e-10 fell from 25 to two (sw091b 5894.2634 s and sw100b 19100.4356 s).
4. ID 32 interpolation clock. Held-out agreement 30/34 → 31/36, development 15/21 → 16/22 for C, B and E. Primary 27/29 misses the 30-decision minimum.
5. IDs 92/93. Of 461 links, nine inconsistent after C and 16 after B or E. Starting with the S19A register, check both line numbers against tag and click count. Rebuild line pairs using tools/coda_pairs.py read and pairs on each version. C keeps the same 461 line pairs. B and E each remove three and add four, leaving 462. These are register mismatches, not proven identity errors.
6. ID 89. Raw dates select 3590 → 3616 rows under 18 labels, 287 direct pairs. Normalization gives 3185 → 3209 rows on 14 dates, zero direct pairs in both.
7. ID 17. Fourth sw090a/b recording 74/73 → 74/74. Four others unchanged. Size check stopped scoring.
8. ID 5. Partial 14-file run, 26 development and 20 later returns. Stay-duration MSE 0.7431 → 0.7577, difference −0.0146 [−0.0333, +0.0135]. Do not substitute for the complete run.
9. ID 350. Role agreement 55/134 on 12 April 2016, 128/259 and 85/140 on 20 and 23 May 2018. Total 268/533.
10. ID 841. Other-date donor gain in ms and range leaving one scoring date out. S04 −8.349 [−17.563, +0.866], S19A +0.588 [−0.919, +1.912]. Window eligibility also changes.
11. Across 22 tags, role and ordered intervals of at least 1 ms rounded to seven places match 3825 keys with multiplicity out of 3826 repaired and 3840 S01 rows. One and 15 remain.
12. sw103a lines 3098–3101 start at 3518.0532, 3518.3773, 3522.5789 and 3523.8355 seconds, focal flags 0,1,1,0. A nonfocal start cannot certify exhaustive focal annotation in that second.
13. Two captured lines joined 0.616066 to sw061b. Separating them recovers the same multiset of affected lines as flushing stdout before the child process. No score changed.
14. Filter stored 14-date forecasts against S01 excluding sw103a. For each retained B onset, [build.py](build.py) takes the minimum absolute decimal time difference within tag against compare/S01/motion. Zero means equal stored times. The wider filter accepts differences up to and including 0.001 s. Switching from zero to 1 ms changes B from 581 to 586 cases and −0.00391549 to −0.00138115 bits. E stays at 586 and −0.00141888. B rounds newly split onsets to six decimal places. For sw085a, S19A line 1753, the third five-click segment starts at 9403.3751 + 2.2700333 = 9405.6451333 s. The exported 9405.645133 matches S01 row 1783. Comparing before rounding gives 580 matches and −0.00386457 bits. The 1 ms set is unchanged. Unlike entry 3, no refit.

## Checks 15–28

15. E on 587 pairs over 13 dates. All versus excluding only the April 16 2014 test event at sw106a 10013.6878 s. Metronome vs M1 −0.006759/−0.007174, M2 vs metronome −0.019134/−0.019820, combo vs metronome −0.026785 [−0.035637, −0.003816] and −0.029741 [−0.049170, −0.006087]. That event contributed +1.705156 bits to the last comparison with combo probability 0.719532. Nested weighting in #5114 answers a different question.
16. Version B, REC without Bout. M1 vs M0 and M2 vs metronome on 588 cases give −0.09244/−0.02449 without motion and −0.10716/−0.01476 with motion. Both completed variants give −0.07024/−0.01647 on 603 cases. For the three shared fits in entry 3 the same columns are −0.10022/−0.01386, +0.00533/−0.01758 and −0.09865/−0.01363. Full triples and intervals are in the output.
17. #4604 C only. Five joint sixths among 189 returns. Convolve fixed-margin hypergeometric counts over cells (N, A long, B long, joint). Upper tails pooled 0.122543, within tag and recording 0.343143, also conditioning on B history 0.541981. No compelling excess.
18. #4576, same event as entry 15, original annotation. M1 probability for 6+ was 0.008394552, M2 0.00000294236. Zeroing only standardized interval nine at fixed weights gave 0.002448335. Log ratio vs M1 moved from −11.478266 to −1.777652 bits. A sensitivity of one prediction cannot isolate a boundary effect.
19. C only, 577 pairs on 13 dates. M2 vs M1 −0.04464 [−0.13314, −0.00384]. Combo vs metronome −0.04046221 [−0.07425035, −0.01616583], or −0.03163339 [−0.03966859, −0.00487076] excluding the same test event. Event contribution −5.125864 bits. The independently tuned weight in #5114 gave −0.001770.
20. Motion. S01 minus original S19A mean gain of M2 over M1. Match on tag and exact B onset, then A onset within 1 ms. Divide each side's summed bits by its own total (587 and 571). The 562 shared starts contribute +0.02539827, nine different A starts +0.02512989 and 16 S01-only cases −0.00886304. Sum +0.04166511. The exception records give ordered row index, A start difference and class agreement, with null for unmatched rows.
21. [#4533](https://github.com/DenisSergeevitch/whales2human/pull/4533), IDs 26/27. Five dates rather than the primary four. Percent reduction in equal-date mean absolute error for additive, scale, adjacent. Original 374 pairs (−32.162414, −39.015232, +2.959863), C 381 (−32.236507, −38.658080, +1.654146), B and E 382 (−32.208027, −38.621139, +1.649124), omit 373 (−32.184873, −39.049703, +2.949089). All NOT_SUPPORTED.
22. [#4229](https://github.com/DenisSergeevitch/whales2human/pull/4229), ID 119. Three-date excess depth in metres. Original −12.351068 (246), C −12.293545 (247), B and E −12.248073 (248). B on March 2, 19 and 31 2015 gave −5.0597, +8.7044 and −40.3889. Overall negative sign retained.
23. ID 51. Stable line 3961, control offset −10. Extreme angular differences in degrees B 22.6009/19.8409 and E 24.7334/22.2576.
24. IDs 63/64. Synthetic recovery counts original 8048/8294/9321, C 8055/8289/9325, B 8085/8361/9313, E 8069/8361/9313. Count the repeated assertion trace once. No recovery advantage.
25. [#4331](https://github.com/DenisSergeevitch/whales2human/pull/4331), ID 81. Unusable/overlap exclusions original 459/416 of 2547 triples, C 439/426 of 2547, B and E 432/432 of 2569.
26. ID 109. History/deep totals 268/29 → 270/29 → 275/30 for original, C and either split. No linked dives.
27. IDs 136/137. At 0.1 s delay the W01 and nine scores are 0.472727/0.639394 for original and C, 0.466667/0.600000 for B and E. Repeat control 0.287879/0.660606 → 0.183333/0.600000.
28. **Retrospective audit correction.** An intermediate local merge used only the first 399 S01 cases in saved order (293 tag 061b, 46 tag 078a, 60 tag 085a). Joining this prefix to all 584 S19 cases as in entry 20 gives 380 shared starts and +0.01798339 bits. The reason for truncation is unknown. [replay.py](replay.py) checks the final join only. [review.py](review.py) separately reconstructs the prefix and final joins from the ordered score records. The final predictions in #4576 have 584 original and 602 S01 cases. Of 575 matched starts seven change B class. Using entry 20's formula gives +0.01220945 from those 575, +0.01691183 from nine changed A starts and −0.01199438 from 18 S01-only cases. Total +0.01712690. Both original means remain negative (−0.02959 and −0.01247). No published prediction was replaced.

For a new test, freeze the segmentation, history rule and weighting before collecting independent dates with localized callers and recipient motion. Until then the direction of a gain on a reused date is a sensitivity check.

## Rebuild the evidence and inspect the additional screen results

For a single offline check use CPython 3.12 (the original run used 3.12.14 on Linux). Run from the repository root with the sibling [#5069 manifest](../s19a-replay-audit/outputs.csv) and [sensor checksums](../s19a-replay-audit/availability.sha256) in place.

```sh
python3 -I -S experiments/replay-supplement/check.py
```

The check uses a temporary directory, reconstructs the evidence **before** running the regression checks, compares the bytes and verifies the stored screen outputs against the earlier PR. To keep the regenerated files, use two new output directories.

```sh
python3 -I -S experiments/replay-supplement/build.py rebuilt
cmp rebuilt/evidence.jsonl experiments/replay-supplement/evidence.jsonl
python3 -I -S experiments/replay-supplement/contrasts.py changes
```

[build.py](build.py) reads [portable inputs](inputs.jsonl). No expected answer file or existing evidence file is used by the builder. The extracts retain derived path predictors, selected diagnostic lines, scored onsets for the annotation joins, fold sums for pooled checks, two-back probabilities and anonymous conditional cell assignments. The #diagnostics and #labels keys preserve secondary timing-model results and W01 control labels, respectively. Day and tag are reused units. For the matching tables each tuple gives tag suffix, B onset, A onset, B count class and M2 vs M1 bits. The early annotation table itself stays outside Git.

For holders of the original run archive, use `python3 -I -S experiments/replay-supplement/check.py --archive INPUTS` or `python3 -I -S experiments/replay-supplement/build.py fresh --archive INPUTS`. Put the 68 byte streams at the relative paths in [sources.jsonl](sources.jsonl) below INPUTS, including compressed files as stored. This mode verifies SHA-256 before extraction and regenerates both JSONL files. It was checked separately from the public offline route. The portable extracts cannot establish the completeness of the historical archive or regenerate the parent fits. Floating point summation differs between Python versions, so use 3.12 for byte comparison.

### Diagnostic contrasts from #5069

The [complete captured outputs](captures.jsonl) include the 44 pinned screen texts. [contrasts.py](contrasts.py) checks their hashes and emits all 28 zero-context unified diffs. The 13 IDs below account for 22 comparisons. IDs 20, 98 and 100 account for the other six and are retained for context. The two separate sensor comparisons for 6 and 11 hold the annotation fixed. Identical texts are shared across the manifests. For the original programs, input requirements and researcher credit see [screen replay](../s19a-replay-audit/coverage.md#replay-28-additional-output-differences) and [sensor coverage](../s19a-replay-audit/coverage.md#what-changed-when-six-more-s06-files-became-available). These diagnostics do not add independent tests or alter the 19 decisions. Each entry below points to all changed lines via files named ID-clicks.diff (C), ID-both.diff (B) or ID-exact.diff (E).

| ID | Repair | Additional values, original → repaired |
|---|---|---|
| 11 | B, E | Development mean gains in squared degrees, C1 −0.636 → −0.645 and C3 −0.623 → −0.632. Positive dates stay 4/7 and 3/7. With only seven sensor files on the original labels the corresponding gains were −1.479 and −1.028 (4/7 and 1/4 positive). |
| 17 | C | Pooled mean of medians 88.7833 → 88.7667 ms. Late links 92 → 96, none reversed. |
| 24 | C, B, E | April 16 edges 102 → 104, 108, 110. Mapped 97 → 99, 103, 105. |
| 33 | C, B, E | Held-out matched 144 → 147, single credits 84 → 85. |
| 88 | C, B, E | Study 4173 primary last column 0.402602 → 0.407838, 0.399317, 0.400626. The parent example concerns 4169. |
| 111 | B, E | At setting 30, 161 blocks in both, switches 1292 → 1300. |
| 127 | C | Uncapped chains 25 → 27. Two-second chains 7 → 8. |
| 128 | C | Last range [−10/891, 31/1782] → [−7/648, 11/648]. Minimum tail 1/2, failed the 5% criterion. |
| 129 | C | Final cancelled shares 73/154 and 47/93 → 73/155 and 47/95. Both above half remains false. |
| 130 | C | Uncapped chains 1957 → 1976. Two-second chains 2361 → 2392. |
| 132 | B, E | Local-offset G +1.804239 → +1.805797, unavailable local clocks 29 → 30. Support and materiality both false. |
| 134 | C | First Rates row, initial/delete/delete guarded/insert 59/13/13/7 → 66/13/14/8. |
| 135 | C | First whole microsecond with score changing 1 → 0, in output order (176, 176, 65, 82, 111, 872, 97) → (190, 190, 75, 108, 87, 950, 89). |

### Rhythm breakdowns behind the totals

These tables cover the 38 distinct archived prediction files from the #4576 and #5114 audit. Multiple versions use the same whales and dates. They are sensitivity checks, with no new independent test. A is the last eligible non-focal series. Its label does not identify a unique interlocutor.

* [Model means](models.tsv) give bits per observed B onset. Each column averages log2 of the probability ratio for the observed count class. M1 adds recent A activity to B history, M2 adds ordered interval fractions to M1, and metro substitutes uniform fractions with the same padding. In S01mask motion (586 onsets), M1 vs M0 is −0.099512, M2 vs M1 −0.007828 and M2 vs metro −0.017292. The strict and output mask comparisons also lose to metro. The saved S01mask retrospective cases duplicate strict byte for byte.
* [Date and pause rows](groups.tsv) give 507 date rows and 152 pause rows. These are two views of the same observations. N counts B onsets, A counts distinct source indices within the group, days counts dates and replace counts cases with at least one candidate donor. The suffixes 10 and 21 denote M1 vs M0 and M2 vs M1. Pauses in seconds use left-closed bins with five included. Limits use 10,000 resamples of represented dates with replacement, pooling sums over resampled counts, seed 4241, linear percentiles 2.5 and 97.5. Single-date limits collapse to the estimate and convey no precision across dates. The 13-date runs omit 2016-04-12.
* [Contributions](decomposition.tsv) split S01 minus S19 mean M2 vs M1 gain into disjoint terms. Join on tag and exact B onset. For shared B onsets, same_A requires A starts within 1 ms. Each side uses its own full denominator. Left-only is S19, right-only S01. In output the 562 matched starts contribute +0.043054 bits, nine changed starts +0.031846 and 16 S01-only starts −0.009369. These are contributions to a difference of means, not estimates of a causal boundary effect.
* [Superseded calculation](superseded.tsv) preserves four terms from the incomplete 399-row S01 join solely to track the error in entry 28. Use the 602-row S01 retrospective comparison in the final table.
* [Diagnostic excerpts](diagnostics.jsonl) preserve 174 screen lines, 21 earlier conditional/context lines and 66 logged estimates. Each entry gives collection, logical path, source SHA-256, one-based line and extract. These overlap earlier results and include partial checks. They are log evidence only.

Use CPython 3.12. The offline check above compares all four regenerated tables byte for byte. To keep them run

```sh
python3 -I -S experiments/replay-supplement/breakdowns.py new-tables
```

[Score cells](cells.json) contain each source digest, distinct A counts and date-by-pause rows (date, band, N, replace, summed gains 10, 21 and 2 vs metro), followed by join cells (membership, same_A, N, S19 and S01 gain sums). The standard-library sampler uses the initial PCG64 state for the original NumPy seed. The public route recomputes means, bootstrap limits and contributions from these summaries. It cannot refit the parent forecasts. For archive holders, append `--cases ROOT --logs LOGROOT` to re-extract from the paths in the cells plus compare/retrospective.csv and verify log hashes and lines. The archive comparison to the historical tables used exact counts and absolute tolerance 1e-12 bits.

### Post hoc rotation check for entry 1

Thanks to [YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/5457#pullrequestreview-6581433056) for the independent recount and [loglapa](https://github.com/Grigory1606/whales2human/pull/1) for the time-key and join clarifications. We knew the reported results before rerunning these checks.

| Input | Pairs | Best relative gain | Rotations at least as high | Adjusted fraction |
|---|---:|---:|---:|---:|
| Original | 68 | 27.606048% | 686/999 | 0.687 |
| Repaired | 70 | 26.948555% | 785/999 | 0.786 |

ID 2729 leads by relative gain on both panels. Each rotation shifts the ten timing features together within each tag in saved order, allowing zero shift. Keep motion and outcomes fixed. Refit on two dates and test on the third in turn. Take the maximum reduction in date-balanced absolute error relative to speed across ten sign choices, ten timing features, ten motion features and twenty targets. Compare each maximum to that panel's observed maximum with tolerance 1e-10. Restart NumPy default_rng(3525) for each panel and use (count + 1)/1000. Both fractions exceed 0.05. This selection check can disrupt dive phase and covers only these reused dates.

Run the additional check with CPython 3.12 and NumPy 2.3.5 from the repository root.

```sh
python3 -I experiments/replay-supplement/rotations.py
```

[rotations.py](rotations.py) uses the [original](rotation-original.json) and [repaired](rotation-repaired.json) derived designs. Each lists tags, timing, absolute motion, signs by batch, constant-speed projections and observed travel targets. These are the corresponding arrays from inputs(cohort(calls, depths, 'main')) in [paired_rowreset.py](../paired_rowreset.py) as pinned by [call-influence](../call-influence/audit.py). Use S19A and S06, then substitute each #4592 repair for S19A with its corresponding digest. C, B and E yielded identical design arrays. We also ran the parent rotations directly. The original implementation and this separate scorer use the same cases and random draws.
