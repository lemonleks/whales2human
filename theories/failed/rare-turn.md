# T-369 · A rare coda did not predict that the listener turns

**Knowing that another whale's coda had an unusual number of clicks did not improve the forecast of how much the tag wearer turned in the next 20 seconds.** After review, the test reads every annotated tag whose sensor file is now available. On 44 cases from four later dates, adding click-count rarity to the wearer's own recent turning and posture gave an MSE gain of **−0.00815** (0.45925 versus 0.45109 in ln(1 + degrees)). That is no improvement over shuffled cues: the real gain beat only 18% of 200 within-tag permutations (95th percentile +0.0106). Three of the four frozen criteria fail (pooled gain, dates, placebo). **Verdict: not supported.** No reading of the plan that I tried passes all four criteria ([grid](#every-reading-of-the-plan)).

Owner @Takexito · [PR #369](https://github.com/DenisSergeevitch/whales2human/pull/369) · [Frozen plan](../../experiments/rare-turn-plan.md) · [Scorer](../../experiments/rare_turn.py) · [Independent check](../../experiments/rare_turn_check.py) · Exploratory: these recordings were scored before for other cues and outcomes.

*Earlier versions.* As first published, this page scored 109 cases (37 later) from the 15 sensor files then available, with rarity counted only on dates that had a retained case. Gain −0.00806, placebo share 46%. Its lead said the prediction "fails three of its four frozen criteria" and that rarity "*raised* forecast error". Both overstated it. That version failed two criteria (pooled gain and placebo), and a gain of −0.008 sits near the placebo median (−0.006): no improvement over shuffled cues, not a measurable harm. With the plan's rarity on the same 15 files the gain was +0.00057, placebo share 69.5%, and only the placebo criterion failed. See [Review corrections](#review-corrections).

## What was tested

Many animals turn toward an unexpected sound. If a sperm whale hears a coda with an unusual click count, does it turn more than its own behaviour already predicts?

- **Cue:** rarity `r = −ln((n_k + 1)/(N + 40))` of the coda's click count among non-wearer codas in [S01](../../SOURCES.md#s01-dominica-dialogues) on the **training** dates only. These are all 1,897 non-wearer codas of the seven development dates, whether or not their tag has a sensor file. Five-click codas score 0.35. Eight-click codas score 4.10. *Earlier version: 771 codas from dates with a retained case, 0.30 and 3.56.*
- **Caller:** any local role ≥ 2 on a tag. **Recipient:** the tag wearer. The coda reached the tag. That does not prove the wearer attended to it.
- **Prediction time:** the cue's last click, on the tag clock. Every feature uses samples with index `floor(t·fs)` at or before that time. Only annotated codas that had ended by then count as features.
- **Outcome:** the total absolute heading change over the next 20 s, at 1 s steps, from the [S06](../../SOURCES.md#s06-depth-and-posture) `head` channel.
- **Baseline:** the wearer's turning over the previous 20 s and over the 40 s before that, depth, vertical speed, mean |pitch| over 5 s, and the number of annotated wearer and other codas in the last 60 s. These counts are of annotated codas only. An empty window is not silence.
- **Fit:** ridge regression on standardized features, `mean((y − Xb)²) + 0.01‖b‖²`, with an unpenalized intercept. Trained on the development dates and scored on the later dates. Every date comes from the `Date` column of `DominicaCodas.csv`, joined to the dialogue rows by `codaNUM2018` through [S19A](../../SOURCES.md#s19a-retagged-deployment).
- **Sensor files:** all 22 annotated tags. The seven that returned HTTP 403 when the plan was frozen (061b, 085a, 097a, 114a, 114b, 115b, 134a) are now present. Each is checked against a pinned SHA-256. Six are in the existing manifests. 114a is pinned in [rare-turn.sha256](../../experiments/rare-turn.sha256) from its earlier ledger record ([S2D](../../SOURCES.md#s2d-dive-eligibility)). The plan's `no_sensor` rule ("there is no local sensor file for the tag") admits them. They add three development dates to the fit (2014-04-24, 2015-03-02, 2015-03-26) and one later date with cases (2016-04-24, 115b). 097a, 114a and 134a give no retained case. 114a has no non-wearer coda.

## Every candidate counted

All 2,446 non-wearer codas in S01 are accounted for. Every check uses only marks and samples available at the prediction time.

| Reason | Cases | Earlier version (15 files) |
| --- | ---: | ---: |
| No local sensor file | 0 | 1,218 |
| No joined date (133a) | 21 | 21 |
| Sensor coverage or tag release within the window | 43 | 34 |
| Cross-view duplicate (see below) | 509 | 509 |
| Another annotated click within 2 ms of a cue click, at or before t0 ([reading](#review-corrections)) | 204 | 84 |
| \|pitch\| > 70° in the previous 20 s (unstable heading) | 429 | 214 |
| Within 20 s of the previous retained case on the tag | 954 | 257 |
| **Retained** | **286** | **109** |
| Total | 2,446 | 2,446 |

**Duplicates.** Before selection, I flagged role-1 (wearer) codas that recur on another tag of the same date (equal click count, every gap within 2 ms) on both tags. That flagged 445 rows, 275 of them role-1. A case was blocked if the cue was a flagged row or if any click of a flagged row fell in the 60 s history window. This removed 509 cases. The frozen plan blocked only flagged rows that *ended* in the window. That version leaves 288 cases. Its verdict is the same (below). Six pairs of retained cases on different tags share one cue: a third whale heard on both tags. They stay in their date group.

## Results

Cases and the median 20 s turn, by date and tag. `y = ln(1 + degrees)`.

| Date | Split | Tag: cases (median turn °) | Click counts |
| --- | --- | --- | --- |
| 2014-04-16 | dev | 106a: 1 (133.7), 106b: 8 (136.5) | 4×5, 5, 6, 9, 10 |
| 2014-04-24 | dev | 114b: 2 (77.0) | 5×2 |
| 2014-04-29 | dev | 119a: 1 (26.4), 119b: 2 (115.4) | 5×3 |
| 2015-03-02 | dev | 061b: 117 (35.0) | 3, 4×30, 5×75, 6×2, 7×2, 8×2, 11, 12, 15, 21, 29 |
| 2015-03-19 | dev | 078a: 19 (34.0), 078b: 2 (14.8), 078c: 1 (58.3) | 5×19, 6, 7, 21 |
| 2015-03-26 | dev | 085a: 51 (21.0) | 2, 5×44, 6, 19×2, 20×2, 25 |
| 2015-03-31 | dev | 090a: 21 (62.8), 090b: 17 (67.1) | 5×27, 6×3, 7×2, 9, 14×2, 15, 18, 20 |
| 2015-04-01 | later | 091a: 6 (44.6), 091b: 3 (45.6) | 5×4, 7, 8, 20, 23×2 |
| 2015-04-10 | later | 100a: 1 (99.5), 100b: 13 (45.0) | 4, 5×11, 8×2 |
| 2016-04-24 | later | 115b: 7 (88.4) | 5×5, 6×2 |
| 2016-05-12 | later | 133b: 14 (83.5) | 5×10, 6, 8×3 |

Gain = MSE(baseline) − MSE(baseline + rarity). A positive gain means rarity helped.

| Test | Cases | Gain | Earlier: first version | Earlier: plan rarity, 15 files |
| --- | ---: | ---: | ---: | ---: |
| **Later dates, pooled (primary)** | 44 | **−0.00815** | −0.00806 (37) | +0.00057 (37) |
| 2015-04-01 | 9 | −0.01357 | +0.00674 | +0.00569 |
| 2015-04-10 | 14 | +0.00956 | +0.01960 | +0.02046 |
| 2016-04-24 | 7 | +0.02567 | — | — |
| 2016-05-12 | 14 | −0.03930 | −0.04524 | −0.02261 |
| Rarity coefficient (per SD, fitted on development) | | +0.067 | +0.150 | +0.114 |
| Placebo: within-tag permutation of click counts, 200 runs | 44 | median −0.00076, 95th +0.01063; real beats 18.0% | 95th +0.01571; 46.0% | 95th +0.01585; 69.5% |

Frozen criteria on the primary:

1. Pooled gain > 0: **failed** (−0.00815).
2. Rarity coefficient > 0: passed (+0.067).
3. Gain > 0 on at least 2 of the 3 later dates: there are now four later dates with cases. I read the criterion as at least two thirds, rounded up (3 of 4). This post hoc generalization was fixed before the added tags were scored. Two of four are positive: **failed**. A literal "at least 2" would pass. That would not change the verdict.
4. Pooled gain above the placebo 95th percentile: **failed** (real gain beats 18.0%).

**Verdict: not supported.** It fails on more data, and more cleanly, than the first version.

On the development dates (leave one date out), the gains were +0.053 (2014-04-16, n = 9), +0.062 (2014-04-24, n = 2), −0.089 (2014-04-29, n = 3), −0.058 (2015-03-02, n = 117), +0.011 (2015-03-19, n = 22), +0.011 (2015-03-26, n = 51) and +0.002 (2015-03-31, n = 38). The largest date went against rarity. With the added tags, training depth reaches 326.5 m on every refit, so the depth extrapolation that inflated the first version's 2015-03-31 gain (+0.794, baseline MSE 3.16) no longer occurs.

## Every reading of the plan

The review raised three choices: the collision reading, the rarity counting and the set of sensor files. I added a fourth, 133a's date from S19A. Every combination is listed here with the same model, seed and criteria. `rare_turn.py "$D" --grid` prints it. `rare_turn_check.py "$D" --grid` reproduces every count and gain. **Bold** is the plan-faithful primary. Criteria are 1 gain > 0, 2 coefficient > 0, 3 dates positive, 4 beats placebo.

| Collision | Rarity | Sensor files | n | Later n | Gain | Later-date gains | Placebo 95th | Share | Criteria passing | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: | --- | --- |
| click | as scored | 15 original | 109 | 37 | −0.00806 | +0.0067 +0.0196 −0.0452 | +0.01571 | 46.0% | 2, 3 (2/3) | not supported |
| click | plan | 15 original | 109 | 37 | +0.00057 | +0.0057 +0.0205 −0.0226 | +0.01585 | 69.5% | 1, 2, 3 (2/3) | not supported |
| mark | as scored | 15 original | 112 | 38 | +0.01187 | +0.0081 +0.0250 +0.0019 | +0.01566 | 93.5% | 1, 2, 3 (3/3) | not supported |
| mark | plan | 15 original | 112 | 38 | +0.01469 | +0.0070 +0.0248 +0.0099 | +0.01759 | 93.0% | 1, 2, 3 (3/3) | not supported |
| click | as scored | 15 + 133a S19A date | 115 | 43 | +0.00788 | +0.0067 +0.0196 +0.0002 | +0.03155 | 83.5% | 1, 2, 3 (3/3) | not supported |
| click | plan | 15 + 133a S19A date | 115 | 43 | +0.00801 | +0.0057 +0.0205 +0.0003 | +0.03179 | 80.0% | 1, 2, 3 (3/3) | not supported |
| mark | as scored | 15 + 133a S19A date | 118 | 44 | +0.02521 | +0.0081 +0.0250 +0.0327 | +0.02586 | 94.5% | 1, 2, 3 (3/3) | not supported |
| mark | plan | 15 + 133a S19A date | 118 | 44 | +0.02021 | +0.0070 +0.0248 +0.0229 | +0.03455 | 86.5% | 1, 2, 3 (3/3) | not supported |
| click | as scored | all 22 | 286 | 44 | −0.00815 | −0.0136 +0.0096 +0.0257 −0.0393 | +0.01063 | 18.0% | 2 (2/4) | not supported |
| **click** | **plan** | **all 22** | **286** | **44** | **−0.00815** | **−0.0136 +0.0096 +0.0257 −0.0393** | **+0.01063** | **18.0%** | **2 (2/4)** | **not supported** |
| mark | as scored | all 22 | 293 | 45 | −0.00335 | −0.0157 +0.0081 +0.0352 −0.0246 | +0.01345 | 33.0% | 2 (2/4) | not supported |
| mark | plan | all 22 | 293 | 45 | −0.00335 | −0.0157 +0.0081 +0.0352 −0.0246 | +0.01345 | 33.0% | 2 (2/4) | not supported |
| click | as scored | all 22 + 133a S19A date | 292 | 50 | −0.00438 | −0.0136 +0.0096 +0.0257 −0.0205 | +0.01201 | 31.5% | 2 (2/4) | not supported |
| click | plan | all 22 + 133a S19A date | 292 | 50 | −0.00438 | −0.0136 +0.0096 +0.0257 −0.0205 | +0.01201 | 31.5% | 2 (2/4) | not supported |
| mark | as scored | all 22 + 133a S19A date | 299 | 51 | +0.00049 | −0.0157 +0.0081 +0.0352 −0.0092 | +0.01110 | 61.0% | 1, 2 (2/4) | not supported |
| mark | plan | all 22 + 133a S19A date | 299 | 51 | +0.00049 | −0.0157 +0.0081 +0.0352 −0.0092 | +0.01110 | 61.0% | 1, 2 (2/4) | not supported |

With all 22 files, both rarity versions are identical, because every development date now has a retained case. No row passes all four criteria under the frozen seed. The closest rows are the whole-mark readings on the 15 original files (93–94.5% of placebo runs). The reviewer, with a different random draw, put the mark reading at or above 95% and called it a pass. Under the plan's seed it is not. Even so, those rows rest on 38–44 later cases on three dates and exclude the newly available files. On every configuration that includes them, the pooled gain is at most +0.0005 and beats at most 61% of placebo runs.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):* with the [drifting posture put right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds) two rows of this table just pass all four criteria (95.0% and 96.0% of placebo runs), both with only 15 sensor files. The planned row still fails: rarity raises the error by .0182 instead of .0082. The two gains of +.00049 become −.01385 and −.01397, and the gain without 2016-05-12 is −.0028, not +.0064.

## Rivals and sensitivity

All on the primary configuration unless stated.

- **Length, not rarity.** Adding ln(click count) instead of rarity gave +0.00143 pooled (+0.0040, +0.0023, +0.0016, −0.0012). Rarity added on top of length made the forecast worse (−0.0152). *Earlier version: +0.0068 and −0.040.* Neither is a frozen hypothesis, and both are inside the placebo spread.
- **Dominant development date dropped from training and refitted.** Later-date gains were −0.0022 without 2014-04-16, −0.0080 without 2014-04-24, −0.0091 without 2014-04-29, +0.0136 without 2015-03-02, −0.0067 without 2015-03-19, −0.0041 without 2015-03-26 and −0.0140 without 2015-03-31. Only dropping the large 061b date (117 cases) turns the gain positive.
- **Later date dropped from the test average.** −0.0068 without 2015-04-01, −0.0164 without 2015-04-10, −0.0146 without 2016-04-24 and +0.0064 without 2016-05-12.
- **Collision rule, whole-mark reading** (`--collision mark`): 293 retained, 45 later, gain −0.00335, placebo share 33.0%. Not supported. See the grid for the other tag sets.
- **Post hoc: 133a dated from S19A** (`--s19a-dates`): the plan dates a tag only through the `DominicaCodas.csv` join, which gives 133a no date. [S19A](../../SOURCES.md#s19a-retagged-deployment)'s own `Date` column gives 133a a single date, 2016-05-12, the date of 133b. Dating it that way flags 463 duplicate rows instead of 445 and adds six later cases on 133a. 292 retained, 50 later, gain −0.00438, placebo share 31.5%. Not supported.
- **First 15 sensor files only** (`--tags original`): 109 retained, gain +0.00057, placebo share 69.5%. Not supported.
- **Frozen duplicate rule** (`--by-end`, 288 cases, 44 later): gain −0.00827, placebo share 21.5%. Not supported. *Earlier version: 111 cases, −0.00922.*
- **Post hoc: ln(1 + depth) in the baseline** (`--log-depth`): gain −0.00416, placebo 95th +0.0109, share 35.5%. Not supported. *Earlier version: −0.00208.*

## Counterexamples

On 133b (2016-05-12), rows 3770 and 3775 were 8- and 6-click codas, with rarity 4.10 and 3.54. The wearer turned only 21° and 12° in the next 20 s. The cue model raised both forecasts and missed by more than the baseline. Row 3664 on the same tag was an ordinary five-click coda at 286 m. It was followed by the largest turn among the later cases, 1,217°, which neither model foresaw.

## Limitations

- 44 later cases on four dates. Three tags dominate them (100b, 115b, 133b). A small effect cannot be excluded.
- The pooled sign depends on 133b. Without 2016-05-12 the later gain is +0.0064 (in the first version, +0.0146). One tag's 14 cases decide whether the pooled gain is above or below zero. Neither sign beats the placebo.
- Six pairs of retained cases on different tags share one cue coda (a third whale heard on two tags of the same date). They are not independent events. They stay in one date group, so they cannot cross the split, but they count twice in the scores.
- The development fit is now dominated by 061b (117 of 242 cases) and 085a (51).
- Heading tells us nothing about where the caller was. A turn *toward* the sound cannot be distinguished from any other turn.
- Missing annotation is not silence. Unannotated codas from other whales may precede some "rare" cues.

## Deviations from the plan

1. Duplicate blocking was widened after the first run from "flagged row ends in the history" to "any flagged click in the history", to follow the maintainer's cohort rule. Both are reported.
2. The log-depth run is post hoc and labelled as such.
3. Code fix after review, no change to any number: the scorer used to fit before its fewer-than-20-cases check. An empty later cohort, for example with every later sensor file missing, crashed it instead of reporting `INCONCLUSIVE`. It now skips scoring and reports `INCONCLUSIVE` when either split is empty. `rare_turn.py --selftest` covers that path on synthetic data. All published outputs were re-run and are byte-identical.
4. Code fix after review, no change to any number: as first published, `rare_turn_check.py` did not verify its inputs, although this page said both scripts do. It now checks the SHA-256 of every CSV and MAT file against the scorer's manifests before parsing, and it refuses modified copies. Its output on the pinned inputs is byte-identical.
5. The plan links S19A with a wrong anchor (`#s19a-dominica-retagged-ipis`). The correct entry is [S19A](../../SOURCES.md#s19a-retagged-deployment). The frozen plan is unchanged.
6. After review, the seven sensor files listed in the plan as unavailable are read (see [Review corrections](#review-corrections)). The plan's "2 of the 3 later dates" is generalized to two thirds of the later dates, rounded up (post hoc).
7. 133a's S19A date is a post hoc sensitivity only.

## Review corrections

Changes after the independent recount by @siriusfreak in [#369](https://github.com/DenisSergeevitch/whales2human/pull/369). Earlier numbers stay visible above. The [frozen plan](../../experiments/rare-turn-plan.md) is unchanged.

1. **Rarity now follows the plan.** The plan counts non-wearer codas "in the whole S01 dialogue file on the **training dates only**". As first published, the scorer counted only dates that had a retained training case. That dropped 2014-04-24, 2015-03-02 and 2015-03-26, whose tags had no sensor file, and left 771 of 1,897 codas. Rarity now counts every development date used for training (all seven for the primary fit, six in leave-one-out and drop-one refits). The pooled later gain moved from −0.00806 to +0.00057. The placebo criterion still fails. `--rarity as-scored --tags original` reproduces the first version exactly. This is a correction to the plan, not a new choice.
2. **Collision rule: the reading is now stated.** Plan step 5 says "another annotated mark on the same tag (any row, any role) falls within 2 ms of one of the cue's clicks. Only marks at or before t0 count." I keep the reading used from the start: a *mark* is one annotated click, so any click of another row at or before t0 vetoes the cue, even if that row ends after t0. Reasons, from the plan text alone: (a) a mark "falls within 2 ms of one of the cue's clicks", which describes a point in time, not a coda lasting a second or more; (b) "(any row, any role)" says which rows a mark may belong to, so a mark is a part of a row; (c) where the plan means whole codas it says so: line 12 makes "annotated codas whose last click is at or before t0" available *for features*, and step 4 speaks of a flagged "row" that "ends" in the window; (d) the plan's self-test is "a mark after t0 cannot veto selection", which is a statement about times of clicks. The other reading is defensible because line 12 ties availability of a coda to its last click. It is reported as a sensitivity (`--collision mark`, [grid](#every-reading-of-the-plan)). It does not change the verdict under the frozen placebo seed. On the 15 original files it beats 93.0% of the placebo runs, short of 95%. On all 22 files it beats 33.0%. The reviewer's run put it at or above 95% with a different random draw, so this criterion is close and seed-dependent there. The reading was not chosen by its result. The click reading is also the less favourable one. Both scripts give 84 collisions under the click reading. The reviewer counted 85, and I could not reproduce that.
3. **All available sensor files are now read (new primary).** The plan lists seven annotated tags as excluded only because their download returned HTTP 403. Its `no_sensor` rule is "there is no local sensor file for the tag". All seven files are now present and match pinned SHA-256s, so the plan-faithful test reads them. `--tags original` keeps the first 15. The primary moves to 286 retained, 44 later and a gain of −0.00815, with a placebo share of 18.0%. The verdict is unchanged: not supported. Three criteria fail instead of one. The reviewer reported 23% for the placebo share with a different random draw.
4. **133a's date (post hoc sensitivity).** The plan's date rule ("each tag's date is the unanimous `Date` of its joined codas. A tag without a joined date is excluded") still leaves 133a out of the primary. Its S19A date is a labelled sensitivity (above and in the grid). It does not change the verdict.

## Reproduce

See [experiments/README.md](../../experiments/README.md#rare-coda-and-turning). Both scripts check SHA-256 and print the same counts. On every grid configuration I compared, predictions agree to nine decimals (maximum difference 0.0).

[Failed theories](README.md) · [Experiment log](../../LOG.md) · [Sources](../../SOURCES.md)
