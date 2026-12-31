# T-417 · Does another whale's coda bring a quiet tag wearer into calling?

Owner @Takexito · [#417](https://github.com/DenisSergeevitch/whales2human/pull/417) · [Frozen plan](../../experiments/quiet-recruit-plan.md) · [Post-hoc amendment](../../experiments/quiet-recruit-posthoc.md) · [Scorer](../../experiments/quiet_recruit.py) · [Post-hoc checks](../../experiments/quiet_recruit_posthoc.py) · [Coverage checks](../../experiments/quiet_recruit_coverage.py) · [Independent check](../../experiments/quiet_recruit_check.py) · [Commands](../../experiments/README.md#t-417-quiet-wearer-recruitment)

**Status: evidence gap, exploratory.** The annotated tag sample hardly ever shows a tagged whale that has been quiet for 30 s while other whales are being marked. Only **two** of seven development dates met the frozen minimum, which required three. The [section correction](#correction-sw061b00-split-into-its-s01-sections-post-hoc) after review did not change the verdict. Most of the usable time (5,666 of 6,343 retained grid points; 8,977 of 9,654 in the earlier version) comes from one tag's recording sections. One of those sections spans almost two hours, with long gaps between marks. On that one wearer-date, quiet-wearer starts clustered after other whales' codas. They did so about as much after an **older** coda (10–18 s before) as after a fresh one (0–8 s). That pattern is **consistent with** general group activity rather than a reply locked to a particular coda. Post-hoc coverage checks after review agree. Requiring a recent annotated start removes most of the raw excess, and 1,471 control points come from below 500 m, where no fresh cue occurs. It neither supports nor retires recruitment.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired a third date meets the minimum: 26 March 2015 now has 89 points and 5 starts. By the frozen rule the word is then "inconclusive" instead of "evidence gap". The mean gain is +0.027, positive on 2 of 4 dates, with p = 0.12 over the rotations. There is still no support.

## The question

A tag records the whale carrying it (the *wearer*) and other whales nearby. Every earlier reply test on this table that we know of admits only a wearer that called within the last 30 s, so it studies a continuing exchange. This test admits only the complement. The wearer has **no annotated coda in the last 30 s**, which means quiet by annotation, not proven silent. We asked whether the quiet wearer is more likely to start a coda in the next 5 s when another whale's coda has just ended (within 3 s, the *fresh cue*).

- **Prediction time t:** every second on a grid inside each annotated stream (one tag and one `REC` label). Only codas that have **finished** by t enter features. A wearer coda that has started but not finished means the wearer is already calling, so the point is excluded.
- **Outcome:** an annotated wearer coda starting in (t, t + 5 s]. A "no" requires that annotation continued past the horizon in the same stream. Otherwise the outcome is unknown and bounded both ways. "No annotated start" is never read as silence.
- **Expected direction:** more wearer starts after a fresh cue. The opposite direction counts as failure.
- **Strongest rival: ambient activity.** The baseline counts other whales' codas that ended 3–30 s and 30–60 s before t. A placebo cue of the same width but older (ended 10–13 s before t) is scored the same way. A coda-locked start should favour the fresh cue over the placebo.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026, Dominica Sperm Whale Project recordings) provides coda start times, click gaps, pulse intervals and the wearer flag. [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024) `DominicaCodas.csv` provides only each tag's date (the most common S01 `Date` among its rows). For example, sw061b is 2015-03-02, 115b is 2016-04-24, 133a and 133b are 2016-05-12 and 134a is 2016-05-13. The frozen test uses no movement sensors. Only the post-hoc depth check reads [S06](../../SOURCES.md#s06-depth-and-posture) pressure for sw061b. The post-hoc label check reads S01 `sperm-whale-dialogues.csv` `REC` and `TsTo`.

## Correction: `sw061b00` split into its S01 sections (post hoc)

An automated review of #417 pointed out that S19A's `sw061b00` is a truncated `REC` label. The [local-turn record correction](../failed/local-turn.md) on `main`, and `experiments/local_turn.py`, already split its 838 rows into the S01 sections `sw061b002`, `sw061b003` and `sw061b004`, with breaks over 600 s between them. The frozen plan defines a stream as one tag and one `REC`, and it says nothing may cross a `REC` boundary. The first scored run used the raw S19A label, so the grid ran through both breaks. **3,312** retained points lay between sections. Of these, 3,302 were scored "no start" only because a mark came in a later section, and 10 were scored "start" from the first wearer coda of the next section.

The scorer and the checker now give each `sw061b00` row the single [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) `REC` with the same tag and the same `TsTo` as an exact decimal, before any grid is built. All 838 rows map: 74, 724 and 40. Any missing or ambiguous match would stop the run. The checker implements this step separately from the rule text (`Decimal`, not the scorer's code). This is a **post hoc correction of a known data defect**, made after every outcome below had been seen. It is now the primary. The raw-label run, as first scored, stays available as `--as-released` and is shown below as the **earlier version**. The correction changes no threshold, feature, model or gate. It only removes the bridged grid time. `sw061b003` still spans 6,761 s, with up to 2,502 s between marks, and its annotation coverage is unknown.

## Counts

Every candidate grid point is retained or excluded once, under the first reason that applies.

| Date | Candidates | Retained | No focal label | Coda end unknown | Wearer calling or recent | Duplicate in history | Duplicate in target | Outcome unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 289 | 0 | 0 | 58 | 224 | 0 | 0 | 7 |
| 2014-04-24 | 35 | 0 | 0 | 0 | 35 | 0 | 0 | 0 |
| 2014-04-29 | 312 | 0 | 0 | 69 | 162 | 81 | 0 | 0 |
| 2015-03-02 | 7,798 | 5,696 | 0 | 291 | 1,806 | 0 | 0 | 5 |
| 2015-03-19 | 368 | 28 | 0 | 0 | 340 | 0 | 0 | 0 |
| 2015-03-26 | 654 | 80 | 0 | 159 | 413 | 0 | 0 | 2 |
| 2015-03-31 | 1,012 | 224 | 0 | 0 | 522 | 245 | 0 | 21 |
| Later dates (spent, 7) | 1,059 | 315 | 157 | 17 | 524 | 21 | 0 | 25 |
| **Total** | **11,527** | **6,343** | **157** | **594** | **4,026** | **347** | **0** | **60** |

6,343 retained + 5,184 excluded = 11,527 candidates. *Earlier version (raw label): 2015-03-02 had 11,222 candidates and 9,007 retained (304 end unknown, 1,906 wearer recent, 5 outcome unknown). The total was 9,654 retained + 5,297 excluded = 14,951.* The table has 457 rows flagged as cross-view duplicates. A flagged row is a wearer coda with the same click count and every gap within 2 ms on another tag of the same day, and both copies are flagged. That rule removed **347** grid points through history and **0** through the target window. "Coda end unknown" covers rows with more than 41 clicks, whose stored gaps are incomplete. Those gaps are never filled with zero. One operational rule is not written in the plan text. It was fixed in the scorer before any outcome was computed, and the checker received it too. An unknown-end row that started more than 90 s before t is treated as finished. If it is the latest wearer coda, the point abstains, because its quiet duration is undefined.

Retained development points by tag view (one wearer on one date):

| Date | Tag | Points | Fresh points | Start within 5 s, fresh | Start within 5 s, not fresh | Distinct cue codas |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | sw061b | 5,696 | 667 | 28/667 | 37/5,029 | 295 |
| 2015-03-19 | sw078a | 28 | 12 | 3/12 | 7/16 | 5 |
| 2015-03-26 | sw085a | 80 | 73 | 0/73 | 0/7 | 43 |
| 2015-03-31 | sw090a | 102 | 56 | 0/56 | 0/46 | 24 |
| 2015-03-31 | sw090b | 122 | 67 | 0/67 | 0/55 | 29 |

*Earlier version: sw061b had 9,007 points, with fresh 29/673 against 45/8,334. The other rows are unchanged.*

Grid points overlap in time (one wearer start makes up to five positive points), so these are not independent trials. Only 2015-03-02 and 2015-03-19 had a wearer start among retained points.

## Frozen score (leave one development date out)

| Test date | n | Brier, baseline | Brier, + fresh | Gain | Fresh coefficient | Placebo gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | 5,696 | 0.806538 | 0.758958 | +0.047580 | **−0.315** | −0.016737 |
| 2015-03-19 | 28 | 0.336000 | 0.337111 | −0.001111 | +0.244 | +0.000694 |
| 2015-03-26 | 80 | 0.003783 | 0.003753 | +0.000030 | +0.154 | +0.000136 |
| 2015-03-31 | 224 | 0.003108 | 0.003286 | −0.000179 | +0.169 | −0.000102 |

- **Gain:** mean gain G = **+0.011580**, positive on 2 of 4 dates. The placebo gain was −0.004002.
- **Raw contrast:** the tag-stratified Mantel–Haenszel risk difference was **+0.0290**. Its date-cluster bootstrap 95% interval ran from −0.0971 to +0.0343.
- **Rotation null:** p = **0.139** over 1,000 rotations.
- **Dropping 2015-03-02:** removing it from training and testing gave G = +0.000550, with fresh coefficients of 0.000, −0.357 and −0.301. All are flat or **opposite** to the prediction. This is unchanged because those dates have no truncated label.
- **Unknown outcomes:** setting them all to 1 gave G = +0.000831, and setting them all to 0 gave +0.005450.

*Earlier version (raw label, as first scored):*

| Test date | n | Brier, baseline | Brier, + fresh | Gain | Fresh coefficient | Placebo gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | 9,007 | 0.854930 | 0.812383 | +0.042547 | −0.315 | −0.016705 |
| 2015-03-19 | 28 | 0.341719 | 0.342432 | −0.000712 | +0.304 | +0.001054 |
| 2015-03-26 | 80 | 0.005772 | 0.005159 | +0.000613 | +0.199 | +0.000609 |
| 2015-03-31 | 224 | 0.002603 | 0.003078 | −0.000474 | +0.228 | −0.000290 |

*The earlier version gave G +0.010493, placebo −0.003833, MH +0.0321 (95% −0.0971 to +0.0373), rotation p 0.154 and unknown-outcome bounds +0.001054 and +0.004383. Its verdict was also an evidence gap.*

**Verdict: evidence gap (unchanged by the correction).** The minimum-data rule failed first. The rule needed 3 development dates, each with ≥ 20 points, ≥ 5 cue codas and ≥ 1 start, and only 2015-03-02 and 2015-03-19 qualified. The positive mean gain is **not** support. It comes entirely from the 2015-03-02 fold, where the fresh coefficient is negative. That fold's baseline extrapolated badly (Brier 0.85), because the training dates had starts on only one short tag view. A negative cue weight there merely reduced over-prediction. The frozen gates require a positive coefficient in every fold, so they would have rejected this score even with enough dates.

Secondary, spent dates were scored once with the model trained on all development dates. Only 2016-04-12 (9 positive points) and 2016-05-12 (5) had any start. Their gains were +0.001637 and +0.013562. The other four had none and gains between −0.000256 and +0.000048. *(The earlier version gave +0.002289 and +0.018261, with the other four between −0.000382 and −0.000087. Spent-date points are unchanged. Only the development-trained model moved.)* This cannot rescue a development result.

## Why the sample is thin: one recording section carries the test

S19A `REC` labels are short annotated segments, for example `sw061b001_124` for a segment that starts near 124 s. Every label but one spans under 10 minutes. The exception is `sw061b00` on sw061b. It carries 838 rows from 14,572 s to 25,087 s, with up to 2,735 s between successive marks. After the correction its rows form three S01 sections. Of the 235 streams, only `sw061b003` still spans more than 600 s: 6,761 s, with gaps up to 2,502 s. That section alone supplies **5,572 of the 6,343** retained points on all dates, and the three sections together supply 5,666. *(Earlier version: the single raw stream supplied 8,977 of 9,654.)* Whether its long gaps were annotated is unknown, so many of its "no start" points may lie in unreviewed audio. Inside properly segmented labels, a wearer is seldom quiet for 30 s while others are being marked. The annotated segments are mostly bouts in which the wearer is already calling. That design choice by the annotators, rather than the whales, may explain most of the gap.

## Post-hoc checks on 2015-03-02 (exploratory, after seeing the frozen output)

The [amendment](../../experiments/quiet-recruit-posthoc.md) was committed before these were run. They describe one wearer on one day and cannot change the verdict.

1. **Fresh cue against the placebo, at the actual start times.** On that date, 15 wearer starts followed at least 30 s without an annotated wearer coda. **11 of 15** had another whale's coda ending in the 8 s before, against **4.35** expected from the share of quiet grid time with such a coda. **9 of 15** had one ending 10–18 s before, against **3.57** expected. The two excesses are similar (about 2.5× each). That is consistent with starts clustering in busy stretches, and does not single out the most recent coda. *(Earlier version: 11/17 against 3.49 and 9/17 against 2.62, about 3.2× and 3.4×. The correction removed two events. Each was the first coda of a section and had followed a break, 629 s and 2,735 s after the previous mark.)*
2. **Inside-date cross-validation by `REC`.** The fresh gain was −0.000791, positive in 2 of 4 files, with rotation p = 0.517. The placebo gain was −0.004308. The REC-stratified risk difference was +0.0308 for the fresh cue and +0.0254 for the placebo. This split is still close to degenerate, because leaving out `sw061b003` trains on 124 points. *(Earlier version, 3 files: fresh −0.001268, 1 of 3 positive, p 0.593, placebo −0.004458, risk differences +0.0349 and +0.0279.)*
3. **Could the "cue" be the wearer's own first coda, mislabelled?** In 5 of the 11 events, the median pulse interval (IPI) of the cue coda was within 0.10 ms of the wearer's starting coda. The band edges were compared as exact decimals. The other 6 were 0.125–0.617 ms away. This is unchanged by the correction. IPI matches do not prove one whale, because within-caller scatter is large. But for those 5 events, a mislabelled wearer coda remains a live explanation.

## Coverage checks after review (post hoc, descriptive)

@vezmenov proposed these checks in a review comment on #417. We re-derived each number from the pinned inputs with [`quiet_recruit_coverage.py`](../../experiments/quiet_recruit_coverage.py) ([section D of the amendment](../../experiments/quiet-recruit-posthoc.md#d-coverage-checks-added-after-review-post-hoc-descriptive)). All windows and thresholds are post hoc. They cover only sw061b. Since the section correction they run on the corrected grid, and the earlier raw-grid values are kept in italics. They do not change the frozen score or the verdict. They **support** the evidence gap.

1. **The long stream joins three S01 labels.** This check found the defect that the [correction above](#correction-sw061b00-split-into-its-s01-sections-post-hoc) now fixes in the primary. All 838 S19A rows of `sw061b00` map without ambiguity, by tag and exact decimal `TsTo`, to the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) labels `sw061b002` (S19A lines 434–507), `sw061b003` (508–1231) and `sw061b004` (1232–1271). We restarted the grid at first + 30 s inside each label and kept the rows, roles and exclusion order. That retains 94, 5,572 and 0 points. With the 30 points from other sw061b labels, the tag has **5,696** points instead of 9,007, and fresh 28/667 against 37/5,029 (+3.46 percentage points, against +3.77). So 3,311 grid points came from time bridged between labels: 3,312 raw points lie between sections, against 1 new point at a section start. The corrected primary now reproduces exactly these 5,696 points.
2. **Most quiet control time is far from any annotation.** On the corrected grid, 4,204 of 5,696 points lie more than 30 s from both adjacent annotated starts. We kept only points with an annotated start, from any voice, on the same `REC` in [t − w, t]. This drops no fresh point (28/667), and the raw contrast shrinks or reverses:

   | Window w | Controls kept | Control start rate | Fresh − control | *Earlier version (raw grid)* |
   | --- | ---: | ---: | ---: | --- |
   | none (corrected grid) | 37/5,029 | 0.74% | +3.46 points | *45/8,334, +3.77* |
   | 30 s | 20/610 | 3.28% | +0.92 points | *18/611, +1.36* |
   | 10 s | 15/370 | 4.05% | +0.14 points | *13/365, +0.75* |
   | 5 s | 13/196 | 6.63% | **−2.43 points** | *11/194, −1.36* |

   *Earlier version: 7,449/9,007 points were far from both starts, with fresh 29/673.*

   Most of the quiet baseline lies far from any annotation. Once controls must have recent annotation, a fresh cue no longer stands out. At 5 s the sign is opposite to the prediction.
3. **Many controls are deep.** Using [S06](../../SOURCES.md#s06-depth-and-posture) `sw15_061bprh10.mat` pressure p[floor(10 t)] (zero based, on the nominal tag clock with no offset check), **1,471** of 5,696 corrected-grid points are deeper than 500 m. None of them has a fresh cue or a wearer start. Above 500 m, the contrast is 28/667 against 37/3,558 (+3.16 points). *(Earlier version: 3,743 of 9,007 deep, and 29/673 against 45/4,591 above, +3.33.)*

Before any quiet baseline is interpreted, it should be matched on recent annotation activity and on depth before the cue.

## What would change this

Tags annotated continuously, for every audible voice, over periods when the wearer is quiet, with documented coverage, on at least three independent dates. Then rerun the frozen scorer unchanged. Keep the older-coda placebo: a coda-locked recruitment needs the fresh cue to beat it at the actual start times. Match the quiet baseline on recent annotation activity and pre-cue depth. Short annotated segments that start at a bout cannot answer this question.

## Independent check

[`quiet_recruit_check.py`](../../experiments/quiet_recruit_check.py) was written by a separate agent from the plan and a list of operational rules, without reading the scorer. It uses only the standard library, with its own CSV parsing, interval logic and Newton solver, and the same model, penalty scaling, loss and features. It also applies the post hoc section correction, written separately from the rule text. On the corrected grid it reproduced all 11,527 grid dispositions and every retained feature value exactly. With `--as-released` it reproduced all 14,951 dispositions of the earlier version. Every per-date Brier score (baseline, fresh and placebo) agreed to 10 decimals, a difference below 1e-10. It skips the rotation null and the bootstrap. The scorer's self-test covers the selection path and direction checks:
- a coda ending after t cannot enter features or eligibility;
- a running wearer coda counts as calling;
- unknown ends abstain;
- duplicate rows block history and target;
- duplicate flagging works on the table;
- a synthetic set in which fresh cues raise starts is classified as supported, and a reversed set is not;
- (post hoc) restoring a truncated label removes bridged "no start" points between sections, and an unmatched or ambiguous row stops the run. The checker has its own `--self-test` for its restoration step.

## Prior work

The closest tests are [#104](https://github.com/DenisSergeevitch/whales2human/pull/104), [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) and [#138](https://github.com/DenisSergeevitch/whales2human/pull/138). They compare start rates just after another voice's coda with chance, over all states of the starting whale. Here the recipient must have been quiet, the baseline models ambient activity and an older-coda placebo is scored. [#258](https://github.com/DenisSergeevitch/whales2human/pull/258) asks about the *caller's* first coda after a silence. The reply tests [#380](https://github.com/DenisSergeevitch/whales2human/pull/380), [#386](https://github.com/DenisSergeevitch/whales2human/pull/386), [#388](https://github.com/DenisSergeevitch/whales2human/pull/388) and [#403](https://github.com/DenisSergeevitch/whales2human/pull/403) require a wearer coda in the last 30 s, so none of their cases can enter this test.
