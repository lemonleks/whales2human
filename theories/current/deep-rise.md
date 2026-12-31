# T-362 · Does another whale's coda make a deep listener start to rise? (19 tags)

**Evidence gap on all 19 S06 10 Hz tags with S01 rows, under the frozen rules.** 755 grid times on 10 dates were retained, 346 after another voice's coda. 12 rose 10 m within a minute, all after a cue (12/346 vs 0/409), all on one tag and one date. Only 1 date is scorable, and the plan needs 3. Six of the 19 tags were added after the first scoring, because their files were not local then ([first](#post-hoc-extension-three-tags-added-after-review) and [second](#second-post-hoc-extension-097a-114a-and-115b) extensions). The rules did not change. *Earlier versions:* 13 tags as first scored, 384 retained, 0/148 vs 0/236, 0 scorable dates; 16 tags, 693 retained, 12/306 vs 0/387, 1 scorable date. All three give an evidence gap.

**As first scored, on the 13 tags listed in the plan.** In the S01 annotations of those 13 tags, every moment when a tag wearer was at least 50 m deep, not already climbing and within two minutes of an annotated coda was a **fast descent**. That gives 384 ten-second grid times on 11 tags and 5 dates. Their 30 s vertical speed was 0.8–1.7 m/s downward. **None of the 384 rose 10 m within the next minute** (0/148 after another voice's coda, 0/236 otherwise). With no rise to forecast, no date was scorable. The frozen rule therefore returns an evidence gap, not a failure. On the 10 s grid, the deep times just after an annotated coda were descents (384) or ascents (84), never level, although the tags spent 3,987 deep grid times level (3,989 in the earlier version, which sampled off the 10 s grid). A grid time can fall up to 10 s after the coda, so a post hoc audit also read the wearer's state at each coda's own last click. Of 604 unflagged annotated codas at 50 m or deeper within coverage, 455 came during a descent, 149 during an ascent and **none while the wearer was level** (same result at the first click).

**Three more tags, added post hoc, change the scope of that zero.** Tags 061b, 085a and 114b were unavailable when the plan was first scored. They are now present and hash-checked. Under the same frozen rules they add 309 retained times ([below](#post-hoc-extension-three-tags-added-after-review)). On 061b (2015-03-02), 40 retained times were deep and **level**, and all 40 followed another voice's coda. 12 of the 229 retained times on that tag rose 10 m within a minute, all after a cue, 11 of them from level. The 12 fall in just three 40 s runs on one recording (`sw061b003`) on one date. There is no uncued level comparison. On all 16 tags the frozen rule still finds only 1 scorable date, so the verdict stays **evidence gap**. Adding 097a, 114a and 115b gives 62 more retained descents and no rise, and the 19-tag verdict is the same. The "no deep level codas" statement holds for the 13 frozen tags and the three tags of the second extension, not for 061b.

@Takexito · [#362](https://github.com/DenisSergeevitch/whales2human/pull/362) · [frozen plan](../../experiments/deep-rise-plan.md) · [scorer](../../experiments/deep_rise.py) · [independent check](../../experiments/deep_rise_check.py)

## Where the climbs ended

**26 December 2026 · @ormeilu · [#3396](https://github.com/DenisSergeevitch/whales2human/pull/3396).** The [pressure replay](../../experiments/deep-rise-return/README.md)
reproduced all twelve forecasts followed by a 10 m climb on 061b. After the first run the tag
returned to its starting depth. The first two runs led to the same shallow
crossing and the third to another. Counting recent nonwearer codas gave
1.5 points in four informative level pairs, against 2 for a tie and 0
for the previous window. The original evidence gap stands. The three
runs below describe local climbs, with two distinct returns to ≤10 m.

## The question

If codas help whales regroup, a deep wearer that hears another voice might start its climb sooner. The test compares the moment after another voice's coda (`Whale != 1` on the wearer's own tag, last click within 30 s) with the wearer's own state at the same moment. That state is its depth, 10 s and 30 s vertical speed, and whether it had just made its own coda. A leave-one-date-out penalized logistic model scores the Brier gain from adding the cue. Grid times are kept only when an annotated coda of any role ended in the preceding 2 min. A stretch without annotation is never treated as silence. A sound on the wearer's tag shows what the tag recorded. It does not show what the wearer attended to.

## What we found

| Date (from S01 `DominicaCodas.csv`, [join below](#checks)) | Retained | After another voice | Rises after cue | Rises otherwise |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 51 | 19 | 0/19 | 0/32 |
| 2014-04-29 | 0 | 0 | — | — |
| 2015-03-19 | 50 | 9 | 0/9 | 0/41 |
| 2015-03-31 | 147 | 54 | 0/54 | 0/93 |
| 2015-04-01 | 70 | 32 | 0/32 | 0/38 |
| 2015-04-10 | 66 | 34 | 0/34 | 0/32 |
| **All** | **384** | **148** | **0/148** | **0/236** |

All 47,207 grid times on 13 tags are accounted for. That is 6,444 outside sensor coverage, 15,655 shallower than 50 m, 11,587 already rising, 13,040 with no annotated coda in the previous 2 min, 97 blocked as cross-view duplicates and 384 retained. We flagged 109 role-1 rows as duplicate views across same-day tags. They blocked 97 grid times that had passed every earlier check, on 090a, 090b, 091a and 091b. The 2014-04-29 pair (119a, 119b) contributed no retained time.

**Where codas at depth fall (13 frozen tags).** Here we drop the "not rising" requirement and keep deep times with recent annotation. The wearer was rising at 84 of them, all of which continued up 10 m. It was descending (30 s speed above +0.3 m/s) at 384, none of which turned up. It was level (−0.1 to +0.3 m/s) at none. These are states at the 10 s grid times after each coda, not at the coda's arrival. A coda during level swimming followed by an ascent before the next grid time would show up only as rising here, as the automated review on #362 pointed out. Across all covered deep time, whether annotated or not, the tags spent 3,987 grid times level, and 1,318 of those were followed by a 10 m rise within a minute. The same pass gives 11,587 rising and 9,534 descending times. The rising count equals the scorer's "already rising" exclusion, as it should once both use the same grid. *Earlier version:* this descriptive loop started at sample 304 (t = 30.4 s, 40.4 s …), not on the 0, 10, 20 s grid of the main analysis, and gave 3,989 level (1,324 rises), 11,582 rising and 9,537 descending. The reviewer's fix to start at sample 400 (40 s) is a descriptive correction. It changes no case and no verdict. **Post hoc audit at the coda times themselves.** Added after review, not in the plan. For every unflagged S01 row on the 13 tags we read the wearer's depth and 30 s speed at `k(last click)` and, separately, at `k(first click)`, keeping times with 304 ≤ i < coverage end and depth ≥ 50 m. At the last click, 604 codas qualify: 455 descending (255 another voice, 200 own), 149 rising (114, 35) and 0 level. At the first click, the split is 453, 151 and 0. A further 956 codas were shallower than 50 m, 59 fell outside coverage and 109 flagged duplicates were skipped. The closest calls to the level band were a descent at +0.89 m/s and an ascent at −0.26 m/s. So the zero is not an artefact of the grid. The independent checker gives the same counts. These moments existed. Annotated codas did not fall within them. This does not show the whales were silent there. The dialogue table is a partial annotation, and sperm whales at foraging depth mostly produce echolocation clicks, which S01 does not annotate.

**Sensitivity (not frozen).** Changing the depth floor and annotation window changes the retained set slightly, but nearly every retained time is still a descent.

| Depth floor | Window | Retained | Descending | With cue | Rises |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 20 m | 120 s | 446 | 390 | 193 | 7 |
| 20 m | 300 s | 702 | 629 | 183 | 11 |
| 30 m | 120 s | 389 | 389 | 151 | 0 |
| 30 m | 300 s | 638 | 628 | 141 | 4 |
| 50 m | 120 s | 384 | 384 | 148 | 0 |
| 50 m | 300 s | 633 | 623 | 138 | 4 |

On the broadest set (20 m, 300 s), 3 of the 11 rises followed another voice's coda in the cue window, all on 2015-03-19. The same model then lost on all three dates with enough cases (equal-date gain −0.00183963). That set was not frozen and gives no verdict. We report it only because it lets the scorer and checker compare a model that does fit something.

## Checks

- **Coverage end: which reading the code uses (clarified after review by @siriusfreak).** The plan says "W02's release flags minus 30 s (106a 30655, …)". The listed numbers are the **raw** W02 suspected-release flags. [W02's dive script](../../experiments/dive.py) holds the same values and stops 30 s before each. Both scripts therefore end coverage at `10 × (flag − 30)` samples, for example 30,625 s on 106a. That is the reading scored here. The plan's sentence can also be read as saying the listed values are already the cut. As a post hoc sensitivity, both scripts also print that literal reading (margin 0 s). On the 13 tags it gives 6,426 coverage exclusions (not 6,444), 385 retained (not 384), 148 with a cue and 0/148 vs 0/237 rises. On 16 tags it gives 694 retained, 12/306 vs 0/388 and 1 scorable date. The verdict is an evidence gap under both readings. The plan file is unchanged; this note records the clarification.
- **Date join: exact files (clarified after review by @siriusfreak).** The plan's join (Tag → `codaNUM2018` → `Date`) uses `data/DominicaCodas.csv` from [Project-CETI/sw-combinatoriality at revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv), SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, the revision credited under [S01](../../SOURCES.md#s01-dominica-dialogues). The tag side is `dswp-2014-2016-retagged-maor-2025.csv` from [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Both hashes are in [`inputs.sha256`](../../experiments/inputs.sha256) and both scripts refuse other bytes. As a post hoc cross-check, the scorer also reads the S19A table's own `Date` column, the reviewer's alternative (some months there are Hebrew abbreviations, such as `02-מרץ-2015`). It gives the same single date on all 19 scored tags, so the choice of join changes nothing.
- **Independent check.** [deep_rise_check.py](../../experiments/deep_rise_check.py) reimplements the selection, depth medians, outcome and the same L2 logistic model (λ = 1, intercept unpenalized, training-fold standardization, leave one date out). It uses pure-Python loops, bisect searches and its own Newton solver. Every exclusion count matched. On the primary set, both report a held-out gain of 0 on every date. The scorer's largest absolute per-date gain is printed as 3.9e-188, because every fitted probability is effectively zero. On the 20 m / 300 s set, the six per-date gains agree to 12 decimals.
- **No look-ahead.** Depth at i is the trailing median of samples i−4..i, and indexes are `floor(10 t)`. Only rows whose last click is at or before t0 count as activity, cue or own coda. Self-tests show that a pressure sample after t0 cannot change any feature. They also show that a row ending after t0 changes neither eligibility nor the cue, and that a flagged row blocks a case whether it straddles the start or the end of the window.
- **Direction of the effect (post hoc, after review).** The plan expects more rises after another voice's coda, but its support rule uses only the Brier gain, which also rewards a cue that predicts *fewer* rises. A synthetic case with 3 dates, 10 cue and 10 non-cue times each, and 0/10 versus 10/10 rises, gives a gain of +0.24562090 and 3/3 wins. The frozen rule would then have gone on to the rotation null and could have returned "supported". Both scripts now also require the equal-date mean of (rise rate after the cue − rise rate without it) over scorable dates to be > 0, and return "refuted (opposite direction)" otherwise. Both self-tests include the synthetic case. This deviation from the frozen plan is recorded here; the plan file is unchanged. It changes no verdict in this PR, because no run reaches 3 scorable dates. For reference, the direction on the single scorable 16-tag date (2015-03-02) is +0.0828, and on the non-frozen 20 m / 300 s set it is +0.0531, where the gain is negative anyway.
- **Rival and placebo checks.** The lagged cue, conflict-free cue, v10 ≥ 0 subset, development-only and later-only runs all contain 0 rises. The rotation null was not run, because no date was scorable. The plan gives the verdict before rotation.

## What this does and does not show

The test could not run. It does not show that codas fail to prompt a climb. On the 13 frozen tags, it shows that these annotations never place a coda at the one depth state where such a prompt could be seen. That holds both at the frozen 10 s grid times and, in the post hoc audit, at the codas' own first and last clicks (0 of 604 deep codas level). *Earlier version:* this sentence rested on the grid table alone, which samples up to 10 s after each coda. Two explanations remain for those tags. Codas may truly be rare at the bottom, or the annotators may not have marked codas made during foraging. Both are *consistent with* the observation, and the S01 table cannot separate them.

The post hoc 061b tag is a counterexample to the claim that annotated deep codas never fall in level time. At the codas' own last clicks, 113 of its deep annotated codas came while the wearer was level (110 from another voice), against 0 on the 13 frozen tags. On the grid it gives 40 such times, and 12 rises follow. **The lead is one tag (061b), one date (2015-03-02) and three 40 s runs** of four consecutive grid times each (t0 = 15,760–15,790, 15,930–15,960 and 17,780–17,810 s, all in `sw061b003`), so it amounts to about three ascent onsets, not 12 independent cases. None of the other 18 tags contributes a rise. All 40 level times on 061b had a cue, so there is no uncued level comparison. It is a post hoc lead for a new test with independent encounters. It is not support.

**Strongest limitation.** Coverage. The S01 dialogue table marks codas selectively, and we have no continuous record of what was audible at depth. Six 10 Hz tags had no local S06 file at the first run: 061b, 085a and 114b (the archive refused the download), and 097a, 114a and 115b. They are now reported as two post hoc extensions. Tags 133a and 133b were excluded for the documented clock dispute, and 133b and 134a because they are 12.5 Hz.

## Post hoc extension: three tags added after review

*Post hoc. Added after an independent replay by @vezmenov on [#362](https://github.com/DenisSergeevitch/whales2human/pull/362). The frozen 13-tag result above is unchanged.*

The plan's tag rule is "all S06 10 Hz tags that have local files and S01 rows". It excluded 061b, 085a and 114b only because the archive returned HTTP 403. The files are now present and match their SHA-256 values in [`inputs.sha256`](../../experiments/inputs.sha256). The plan's rule therefore now covers 16 tags. We still keep the 13 tags as the scored primary, because that was the set listed when the plan was frozen and first scored. We report the 16-tag decision beside it. Every rule is the frozen one. Coverage ends 30 s before the raw W02 release flags (061b 26830 s, 085a 34260 s, 114b 23390 s, from [W02's dive script](../../experiments/dive.py)), the same reading as for the 13 tags ([below](#checks)). The plan lists flags only for the original 13 tags. These three come from the same W02 source.

| Tag | Date | Grid times | Retained | After another voice | Level (−0.1 to +0.3 m/s) | Level with cue | Rises | Rises after cue | Rises from level |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 061b | 2015-03-02 | 3,507 | 229 | 145 | 40 | 40 | 12 | 12 | 11 |
| 085a | 2015-03-26 | 3,792 | 55 | 8 | 0 | 0 | 0 | 0 | 0 |
| 114b | 2014-04-24 | 4,108 | 25 | 5 | 0 | 0 | 0 | 0 | 0 |
| **All three** | 3 dates | **11,407** | **309** | **158** | **40** | **40** | **12** | **12** | **11** |

All 11,407 grid times are accounted for: 2,998 outside coverage, 2,882 shallower than 50 m, 2,465 already rising, 2,753 with no annotation in the previous 2 min, 0 duplicates and 309 retained.

**The 12 rises are three runs of 4 consecutive grid times, all in `sw061b003`.** The runs are at 15760–15790 s, 15930–15960 s and 17780–17810 s. Each run follows a series of other-voice codas (S01 rows 630–638, 688–699 and 1087–1106). One example is t0 = 15950 s. The wearer was at 173.36 m with a 30 s speed of +0.03 m/s. S01 lines 689–696 (role 2) ended in the cue window, and the wearer had climbed 10 m by 15989.6 s. The retained 30 s speed range widens to −0.08 to +1.73 m/s.

**What it can and cannot show.** These are the first deep level times with an annotated other-voice coda. A climb began soon after 12 of them. But every one of the 40 level cases had a cue, so there is no uncued level comparison on that tag. All 12 rises come from one tag, one date and three 40 s runs on one recording, and consecutive grid times are not independent. In effect this is three ascents. The rival from the plan (a shared state, such as a group starting to ascend while others call) fits these runs as well as a prompt does.

**Frozen rule on all 16 tags (post hoc scope).** 693 retained times on 8 dates, 306 with a cue and 12 rises (12/306 after a cue, 0/387 otherwise). Only 2015-03-02 is scorable. Its held-out gain is 0, because the training dates contain no rise. With 1 scorable date out of the 3 required, the verdict is **evidence gap**, the same as for the 13 tags. The rotation null was not run. The independent checker reproduces every count and every per-date gain to within 1e−6.

**Next decisive test.** Run a coda detector over continuous tag audio from the bottom phase, for example the [S07](../../SOURCES.md#s07-wham-clips) clips or new tags. Find codas made by other whales while the wearer is level at depth. Then rerun this frozen scorer with those marks as the cue and the same leave-one-date-out comparison.

## Second post hoc extension: 097a, 114a and 115b

*Post hoc. Added after an independent recount by @siriusfreak on [#362](https://github.com/DenisSergeevitch/whales2human/pull/362). Recomputed here with both scripts, not copied.*

The first scoring also left out 097a, 114a and 115b because no local S06 file existed then. The scorer printed them as "no local S06 10 Hz file". They are 10 Hz tags with S01 rows, so the plan's tag rule ("all S06 10 Hz tags that have local files and S01 rows") covers them once the files are present. The files are now local. `sw15_097aprh10.mat` and `sw16_115bprh10.mat` match the SHA-256 values already pinned in [`recipient-pace.sha256`](../../experiments/recipient-pace.sha256). `sw14_114aprh10.mat` has no earlier pin; its hash `f01720a1…6d51` was first recorded here. All three are now listed in [`inputs.sha256`](../../experiments/inputs.sha256), the manifest both scripts check. (The review said the hashes were already in `inputs.sha256`; they were in `recipient-pace.sha256` only.) W02 gives no release flag for these tags, so coverage ends only at the final stretch at ≤10 m, as for 078b, 078c, 090a, 091a, 091b, 100a and 100b. 134a stays excluded because its only S06 file is 12.5 Hz (`sw16_134aprh13.mat`), the same reason as for 133b (which also has the clock dispute). The plan covers 10 Hz tags only.

| Tag | Date | Grid times | Coverage end | Retained | After another voice | Level | Rises |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 097a | 2015-04-07 | 2,658 | 25,164.8 s | 32 | 19 | 0 | 0 |
| 114a | 2014-04-24 | 4,088 | 27,779.9 s | 0 | 0 | 0 | 0 |
| 115b | 2016-04-24 | 950 | 3,304.6 s | 30 | 21 | 0 | 0 |
| **All three** | 3 dates | **7,696** | | **62** | **40** | **0** | **0** |

All 7,696 grid times are accounted for: 2,100 outside coverage, 1,598 shallower than 50 m, 1,950 already rising, 1,986 with no annotation in the previous 2 min, 0 duplicates and 62 retained. All 62 are descents (30 s speed +0.77 to +1.39 m/s). 114a has a single S01 row, one wearer coda, so it contributes nothing. 115b's file runs 9,494.8 s, but the wearer stays at ≤10 m from 3,304.6 s onward. At the codas' own last clicks, the three tags give 89 deep codas: 88 descending and 1 rising, none level.

**Frozen rule on all 19 tags.** 66,310 grid times, 755 retained on 10 dates and 16 tags, 346 with a cue and 409 without. 12 rises, all after a cue (12/346 vs 0/409), all on 061b. Only 2015-03-02 is scorable, so the verdict is **evidence gap**. The new dates 2015-04-07 and 2016-04-24 have no rise. The literal coverage reading gives 756 retained, 12/346 vs 0/410 and the same verdict. The checker reproduces every count, and its per-date gains agree with the scorer's to within 1e−6. (The review's 19-tag total of 675 retained and 0/329 without a cue does not add up: 693 + 62 = 755, and 755 − 346 = 409.)

| Tag set | Retained | With cue | Rises after cue | Rises otherwise | Scorable dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 13 tags, as first scored | 384 | 148 | 0/148 | 0/236 | 0 | evidence gap |
| 16 tags, first extension | 693 | 306 | 12/306 | 0/387 | 1 | evidence gap |
| **19 tags, every 10 Hz tag with a local file** | **755** | **346** | **12/346** | **0/409** | **1** | **evidence gap** |

Sources: [S01](../../SOURCES.md#s01-dominica-dialogues) roles, times and dates; [S06](../../SOURCES.md#s06-depth-and-posture) pressure; [S19A](../../SOURCES.md#s19a-retagged-deployment) tag-to-coda join for dates.
