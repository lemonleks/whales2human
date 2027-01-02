# Does a template of the nearest codas forecast a coda's end better than a counting model?

Branch `shape-template-catalogue` · owner: @aklto · agent: Claude Code (Claude Opus 5.5; corrections after the second review by Claude Opus 5.6) · 26 December 2026 · frozen plan, scored once on reused archives.

[Plan](../../experiments/shape-template/plan.md) (committed before any fit) · [Addendum plan](../../experiments/shape-template/addendum-plan.md) (post hoc design, committed before S03 was scored) · [Replay](../../experiments/README.md#shape-template-against-the-counting-rival)

**Stage 2 Pattern, check "settled": not passed. The planned verdict is inconclusive.** At each click of a coda we asked whether its gaps so far, compared with the 50 most similar development codas, say if this click is the last. The rival, R2, is adapted from [T-1177](../failed/w01-count-clock.md). It is an additive logistic model. It counts clicks, knows the elapsed time before and through the current click, and sees the opening pace, the previous gap and the recent tempo. Both models were fitted on the 2005–2009 Dominica catalogue only.

- **Later Dominica years (2010–2012, held out, mostly 2010):** the template lowered the loss by **+0.390 bits per coda** (24% of the rival's loss). The 95% interval over dates ran from +0.228 to +0.572, and 34 of 40 dates gained.
- **Pacific (S02, other ocean):** **−0.050 bits** (−1.2%), interval −0.180 to +0.089. The combined Caribbean model shows no gain there. The template on its own still beat R2 there: 3.97 against 4.23 bits ([see after review](#after-review-post-hoc)).

The plan required a gain in both, so the result is inconclusive.

**What the Dominica gain does not show (post hoc, 26 December 2026).** It does not show that shape adds to counting, elapsed time and tempo. R2's inputs already fix every gap up to click five. From click six on they fix some gaps one by one and the rest as sums of two or three. We ran the template's own 50-neighbour step on that information alone (rival M). It gains **+0.392 bits**, as much as the template's +0.390. In H1, H2, S03 and inside S02 nothing detectable is left for the template. So it beats *this additive form* of the counting rival, and no more is shown. See [A rival on the same information](#a-rival-on-the-same-information-post-hoc). An earlier version of this page said that counting, elapsed time and tempo "do not explain the whole forecast". That claim is withdrawn.

## Method

The full rules are in the [plan](../../experiments/shape-template/plan.md). In short:

- **Unit:** one annotated coda of 3–10 clicks. Opportunities are clicks k = 3 … min(n, 9). The outcome is 1 if the coda ends at click k. Click 10 is left out because the Dominica catalogue never lists more than 10 clicks, so a coda that reaches click 10 always ends there.
- **R2 (rival):** click-number indicators, log g1, log elapsed time to click k−1 and to click k, log previous gap, log mean of up to three gaps before the current one. This is the form from the sibling plan of [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284). The terms add up, with the same slopes at every click.
- **T = R2 + template:** take the 50 development codas that reached click k and are nearest on all log gaps so far. Use the share of them that ended at k, smoothed as (m + 0.5)/51, and add its logit as a feature. For development rows the neighbours come only from other dates.
- **Fit:** logistic regression with ridge λ = 1 and the intercept unpenalised, fitted once. **Score:** bits per coda, averaged within each date, then over dates with equal weight. The interval comes from 9,999 date bootstraps.
- **Pass:** gain > 0, at least 1% of R2's loss, and a 95% lower bound above 0, in both H1 and H2.

## Results

| Test set | Codas / opportunities / ends / dates | R2 | T | Gain (bits/coda) | 95% date bootstrap | Dates won/lost | Verdict role |
| --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| **H1** [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2010–2012 | 2,888 / 9,736 / 2,844 / 40 | 1.62164 | 1.23187 | **+0.38978** (+24.0%) | +0.22817 to +0.57195 | 34/6 | primary |
| **H2** [S02](../../SOURCES.md#s02-pacific-codas) Pacific, 3–10 clicks | 23,429 / 78,530 / 22,965 / 256 | 4.22833 | 4.27811 | **−0.04978** (−1.2%) | −0.18018 to +0.08892 | 123/133 | primary |
| H3 DominicaCodas 2014–2016, as scored | 3,529 / 10,980 / 3,504 / 18 (14 real dates) | 1.16117 | 0.88069 | +0.28048 | +0.20689 to +0.35329 | 18/0 | secondary |
| Addendum: [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos 2023, Pacific-built models | 659 / 1,933 / 652 / 23 | 2.40930 | 2.24841 | +0.16088 (+6.7%) | −0.01647 to +0.31422 | 17/6 | frozen addendum |

Development: 1,700 codas on 43 dates (5,574 opportunities, 1,682 ends). The separately written [recount](../../experiments/shape-template/check.py), with its own reader, neighbour search and SciPy optimiser, reproduces H1, H2 and the verdict to five decimals. [`addendum_check.py`](../../experiments/shape-template/addendum_check.py) does the same for S03 (see the replay).

**H1 is mostly one year.** 2,384 of its 2,888 codas (83%) and 37 of its 40 dates are from 2010. 2011 is one date of unit P, and 2012 is two dates, all of unit K. The gain is +0.383 (+0.213 to +0.578) in 2010 and +0.468 on the other three dates (post hoc).

**H3 corrected (post hoc).** The 2014–2016 rows write some dates two ways (`02-03-2015` and `02/03/2015`), and the scorer counted four dates twice. With one format there are **14 dates**, not 18: gain +0.296 (+0.226 to +0.363), 14 of 14 dates. Three H3 codas hold a gap below 0.01 ms, which cannot be real; without them the gain is +0.271 (+0.194 to +0.344). The H3 row above is what the frozen program printed. Development and H1 use one format, so the verdict is not affected.

Planned sensitivities, none deciding ([score.txt](../../experiments/shape-template/score.txt)):

- **H1 stays positive** under every setting: clustering on the 10 social units (+0.293, interval +0.134 to +0.452), K = 20 or 100, and ridge 0.1 or 10.
- **H2 changes sign with the settings.** Clustered on the 26 years it gives −0.226 (interval −0.546 to +0.080). With K = 20 it gives −0.300 (interval below 0), with K = 100 +0.105, and with ridge 10 −0.103 (interval below 0). With no length cap it gives +0.043. The Pacific result is not stable in either direction.

## A rival on the same information (post hoc)

Two reviews asked how much of the gain comes from gaps that R2 does not see. We answer with a new program, [posthoc_rival.py](../../experiments/shape-template/posthoc_rival.py) ([output](../../experiments/shape-template/posthoc_rival.txt)). It was written after all results were known and **decides nothing**. A [separate recount](../../experiments/shape-template/posthoc_rival_check.py) ([output](../../experiments/shape-template/posthoc_rival_check.txt)) repeats every number in the rival table and in the unit table below.

**What R2 knows.** Its five inputs are g1, the elapsed time before and through the current click, the previous gap and the mean of up to three earlier gaps. Together they fix:

| Click | Gaps fixed one by one | Fixed only as a sum |
| --- | --- | --- |
| 3, 4, 5 | all | none |
| 6 | g1, g4, g5 | g2+g3 |
| 7 | g1, g2, g5, g6 | g3+g4 |
| 8 | g1, g6, g7 | g2+g3 and g4+g5 |
| 9 | g1, g7, g8 | g2+g3+g4 and g5+g6 |

An earlier version said that from click six on only the sum of the gaps in between is fixed. That was wrong from click seven on.

**Two rivals.** Both add to R2 the same feature as the template: the share of the 50 nearest development codas that ended here. They differ only in how they measure distance.

- **M** measures it as the template does, on log gaps. Gaps that R2 knows only as a sum are replaced by their mean. M is therefore computed from R2's inputs alone.
- **F** measures it on R2's five inputs, each scaled by its development mean and SD at that click.

| Set | R2 − T | R2 − M | M − T | R2 − F | F − T |
| --- | --- | --- | --- | --- | --- |
| H1 Dominica 2010–2012 | +0.390 (+0.228 to +0.572) | +0.392 (+0.229 to +0.575) | −0.002 (−0.005 to +0.000) | +0.344 (+0.210 to +0.503) | +0.046 (−0.019 to +0.107) |
| S03, built on S02 | +0.161 (−0.016 to +0.314) | +0.180 (+0.019 to +0.324) | −0.019 (−0.051 to +0.005) | +0.191 (+0.078 to +0.290) | −0.030 (−0.121 to +0.041) |
| H2 Pacific, built on Dominica | −0.050 (−0.180 to +0.089) | −0.051 (−0.181 to +0.088) | +0.001 (−0.001 to +0.003) | −0.113 (−0.231 to +0.014) | +0.063 (+0.013 to +0.115) |
| Inside S02, other years | +0.291 (+0.220 to +0.361) | +0.288 (+0.218 to +0.358) | +0.002 (−0.001 to +0.005) | +0.233 (+0.171 to +0.293) | +0.057 (+0.033 to +0.081) |

Bits per coda, 95% date bootstrap. A positive number favours the second model.

- **Nothing detectable is left.** With the template's own distance, R2's information gives back the whole H1 gain. M − T spans 0 in all four sets. Its upper bounds are all below 1% of R2's loss, the smallest gain the plan counted. With K = 20 and K = 100 they stay below it in H1, H2 and S03 too. In H3, on 14 dates, the template leads M by 0.001 bits (+0.000 to +0.002).
- **F shows what the distance alone does.** The template beats F in H2 and inside S02. In H2 that lead comes at clicks three to five (+0.063), where both hold the same information. Inside S02 its lead at clicks six to nine is +0.028 over F but +0.003 (−0.000 to +0.006) over M. So a lead over F does not show that the template knows more.
- **Limit.** This covers one kind of template, with this distance and these K. It does not show that the split of time among those gaps can never help.

### H1 holds two units that development does not

Of the 2,888 H1 codas, **892 (31%) come from units K and V**, which have no coda in development. An earlier version said H1 was "the same units, not new animals". That is wrong.

| H1 codas | Codas / dates | R2 − T | R2 − M | M − T |
| --- | --- | --- | --- | --- |
| Units also in development (A, D, F, J, N, P, T, U) | 1,996 / 35 | +0.428 (+0.250 to +0.630) | +0.429 (+0.252 to +0.632) | −0.002 (−0.005 to +0.001) |
| Units absent from development (K, V) | 892 / 8 | +0.046 (−0.934 to +0.811) | +0.047 (−0.930 to +0.806) | −0.002 (−0.006 to +0.004) |

The gain over R2 is clear in the units the models had seen. Unit F (599 codas, six dates) gains most, +1.304; without it the first row gives +0.308 (+0.167 to +0.454). In the two new units it is **unresolved**: K gains 0.577 on two dates, all in 2012; V loses 0.131 on six, all in 2010. Three dates hold codas of both groups. With eight dates, no interval in the second row is worth much.

## What the numbers say (post hoc, after the verdict)

These come from [posthoc.py](../../experiments/shape-template/posthoc.py) and [posthoc.txt](../../experiments/shape-template/posthoc.txt). They decide nothing.

- **Where H1's gain sits.** Most of it comes at clicks 4–6, with +0.107, +0.171 and +0.095 bits per coda. Click 7 loses (−0.027). Grouped by the final type label, which is known only after the coda ends, 4D codas give 29% of the gain. 5R1 gives 18% and 1+1+3 gives 10%. 4R2 (−1.14 per coda), 1+31 (−2.54) and 1+32 (−0.68) lose. In these the template expects a longer or shorter coda than the one marked.
- **H2 with refitted weights.** We refitted the combining weights on the Pacific, leaving one year out, and kept the Caribbean-built features. The Caribbean template then adds **−0.001 bits** (interval −0.010 to +0.008). It adds nothing detectable to R2 in the Pacific.
- **A Pacific-built template inside S02.** Neighbours came from other S02 years, and the weights were refitted leaving one year out. This template adds **+0.291 bits** (+10.9%; date interval +0.220 to +0.361; year interval +0.092 to +0.438; 20 of 26 years won). This is post hoc on reused data, and the training rows' template values can use neighbours from the held-out year.
  R2's own information gives back +0.288 of it ([see above](#a-rival-on-the-same-information-post-hoc)).
- **Reading.** Inside S02 a Pacific-built template beats the additive R2, as the Dominica-built one does in Dominica. The [addendum](../../experiments/shape-template/addendum-plan.md) froze this as a test on a collection that neither model had seen. It was designed after the S02 results. On S03 the gain was **+0.161 bits** (17 of 23 dates), but the interval reaches below zero (−0.016). **Inconclusive.** Only K = 20 puts the lower bound above 0, at +0.001, and that sensitivity does not decide.

## Checks made before scoring

- **Duplicates.** Two DominicaCodas rows repeat an earlier row's date and all nine gaps and were dropped; the three such rows found beforehand include one that other rules had already removed. Another 580 rows were dropped for a `NOISE` type, 15 for n outside 3–10 and 5 whose gaps do not match nClicks. The 2014–2016 rows may hold the same call heard on two tags (see [closing.md](../../discoveries/closing.md#what-happened)). This is one reason H3 does not decide.
- **Near-repeats (post hoc).** These are rows of one date and click count whose gaps all lie within 2 ms of an earlier row. We did not check whether they are one call on two tags or two similar calls. H3 has 377 among 3,529 rows; without them its gain is +0.295 (+0.225 to +0.362). Development has 22 and H1 has 76; without them H1 gives +0.384 (+0.219 to +0.568). S02 keeps 728 rows that repeat an earlier row exactly in date, click count and all gaps, 628 of them three-click codas. Without these H2 gives −0.045 (−0.174 to +0.094).
- **Joins and clocks.** No tables are joined, so there are no clock offsets.
- **Enough outcome.** The later sets contain 2,844 (H1), 22,965 (H2) and 652 (S03) endings.
- **Date formats.** The 2014–2016 DominicaCodas dates mix dashes and slashes, which split four dates in H3 (corrected [above](#results)). An earlier version said they use dashes. The years are read correctly.
- **Input versions.** `score.py`, `addendum.py` and `posthoc_rival.py` stop if a file's SHA-256 differs from the one in `experiments/inputs.sha256`. The recounts and `posthoc.py` do not check it.

## Closest work and how this differs

- [T-1177](../failed/w01-count-clock.md) ([#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177)) tested the 100 ms trigger against R2 on W01-eligible codas of the S01 dialogues and S02. It found no stable gain. This study adapts that rival and tests a different cue, on all codas of 3–10 clicks, with development on DominicaCodas 2005–2009. S02 serves here only as a test set (H2) or, in the addendum, as development.
- [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) (merged) already forecast coda length from the gaps so far on DominicaCodas 2005–2010. [click-horizon](../failed/click-horizon.md) asked click by click, by class profile and by the nearest call of another date, which of the types 7i, 8i and 9i a coda is. It found no stable three-way decision point. [length-and-voice](../failed/length-and-voice.md) forecast at click four whether a coda reaches seven, on 1,508 codas and 43 dates. Adding the centred gaps to mean pace made the Brier score worse (.109456 to .113814). This study asks at every click, for all types, and against a rival that also counts and keeps elapsed time.
- [w01-rhythm-template](w01-rhythm-template.md) ([#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591), merged, same contributor) compared W01's forecasts in S02 with the ten nearest other-year codas. Inconclusive. There the neighbours were the rival; here they are the cue.
- [#412](https://github.com/DenisSergeevitch/whales2human/pull/412) (open) used 25 neighbours on the first three gaps to forecast at click four whether a coda reaches seven. Keeping the gaps in order beat sorting them.
- [fifth-click-ending](../failed/fifth-click-ending.md) ([#2990](https://github.com/DenisSergeevitch/whales2human/pull/2990), merged) is the closest analogue. It forecasts from four gaps whether a coda ends at click five, with 25 nearest neighbours, on S28V, S782M and 376 S03 codas (175 end there). Tempo-normalised order lost to the sorted raw gaps, so pace mattered more than shape. Raw gaps in order, as our template uses them, beat the sorted ones overall (Brier .126 against .140) but not in Galápagos (.168 against .165). S03 is also the test set of our addendum. It scores one click only and has no rival like R2.
- [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316) (open) compares W01 on quick hunting rows with calls matched on click, time and pace. Another question.
- [#99](https://github.com/DenisSergeevitch/whales2human/pull/99) (open, T-99) used neighbours on the first three gaps at click four. They beat total span on S01 dialogue dates and S02 years, but its stronger challenge, which keeps pace and the last gap, failed. This study scores every click from 3 to 9 by log-likelihood. Its rival keeps the count, elapsed time, opening, previous and recent gaps. It also adds a frozen cross-ocean test and a frozen S03 test.
- [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) (open, same contributor) tested a scale-free slowdown indicator against R2. It was fitted on S02 and scored on S28V 2019–20 and S782M, with an inconclusive result. The cue and the test sets differ.
- [#3261](https://github.com/DenisSergeevitch/whales2human/pull/3261) (open, same contributor) tests the 100 ms trigger on the S05 birth encounter. That encounter is not used here.
- [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (open) added tempo innovation to a stopping hazard. It did not reach its planned gain; inconclusive. [w01-previous-template](w01-previous-template.md) used the previous coda against R2 and was inconclusive.
- [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029) (open) and [ending-2005-2012](../../discoveries/ending-2005-2012.md) found that DominicaCodas cannot test W01 because of its 10-click ceiling. We do not test W01 there.
- **Rows already used.** S02 (all dates) has been scored by T-1177, #99 and most W01 pages. DominicaCodas 2005–2012 has been used for W01 ceiling counts, W04 and rhythm pages, and its 2005–2010 rows for the length forecasts of #1571. An earlier version said these rows had not been used for a stopping model; that was wrong. H1's year 2010 is among them, and 2010 is most of H1. S03 was split C of T-1177, an ending model scored on 18 W01-eligible codas, and the Galápagos part of #2990, scored on 376 codas.

## Limits

- **The outcome is the annotators' ending.** The catalogue codas were typed by rhythm, and the codas may have been cut by a rule that follows rhythm (T03). If so, shape forecasts the end partly by construction. Neither model separates the two.
- **The rival was too stiff.** R2 adds its terms with one slope each. A flexible rival on the same information gives back the whole gain (post hoc).
- **H1 is mostly one year and the same units.** 83% of its codas are from 2010. 69% come from units also in development. The gain in the other two units, K and V, is unresolved.
- **No long rapid codas.** The 10-click cap removes them, and they are W01's own domain. Nothing here tests W01's 100 ms rule or its matched-peer table.
- **The addendum was designed after the S02 results.** Its S03 test is new, but S03 has only 23 dates in one season off Galápagos, and S02 holds earlier Galápagos codas of the same clans.
- **The Pacific sign depends on settings.** It moves with K and ridge, so H2 is "no stable effect", not a measured negative.
- **No listener is involved.** None is implied.

## After review (post hoc)

A blind reviewer read the branch. Every quoted number matched a committed output, but the reviewer raised the points below. We reran all five programs, and each file came out byte for byte the same as the committed one. **No number and no verdict changed then.** The points change how the result reads. Two later reviews, on the same day, led to the [rivals on the same information](#a-rival-on-the-same-information-post-hoc), the split by unit and year, and the H3 correction.

- **The template alone beats R2 in the Pacific.** In `score.txt` the template-only model scores 3.97176 bits in H2 against R2's 4.22833. On S03 it scores 2.24034 against 2.40930. R2 with Dominica weights is badly calibrated in the Pacific: refitted there it scores 2.66 (`posthoc.txt`). H2 therefore measures whether a model **fitted in Dominica** transfers. It does not show that the Pacific gaps say nothing about the end. The combined model T contains R2's features, and it loses. The post hoc recalibration (−0.001) is the cleaner test of a Caribbean template in the Pacific, and it shows no gain.
- **The plan has two failure rules that disagree.** Its "What would make the forecast fail" section says the forecast fails if the gain is ≤ 0 or the interval reaches 0 in H1 **or** H2. Its pass/rival/inconclusive rule, which the scorer implements, calls this outcome inconclusive. Read literally, the first rule was met in H2: **the pre-registered forecast failed there.** Under either reading, Stage 2 settled is not passed.
- **The 10-click cap selects on the outcome.** Codas longer than 10 clicks are dropped in every set, so the hazard at k = 9 is conditional on the final length. The rule copies the catalogue ceiling but uses information that is not available at prediction time. Without the cap, H2 changes sign to +0.043 (interval −0.098 to +0.207). It is still not a pass.
- **A coda-type rival is not tested here.** That is a rule that knows the repertoire (T03). In H1, 4D codas give 29% of the gain. A model that knows the catalogue's types would separate "shape forecasts the end" from "shape identifies a type whose length is fixed". We did not fit one. **R2's form** was copied from the #3284 plan, which had S02 in view when it was written. This is a weak circularity for H2.
- **Some quoted numbers were not recounted.** The independent recounts cover H1, H2, S03 and both verdicts. Later the K = 50 rows of the rivals F and M, +0.291 and the unit split were recounted too. Nothing else on this page has a separate recount: the unit and year clusters, K and ridge, H3, "only K = 20 clears 0", and the post hoc −0.001.
- **K = 100 fails at click nine in development (post hoc).** Only 62 development codas reach click nine. When the program looks for 100 neighbours there, it takes all 62, those of the same date and the row itself included. This touches the K = 100 sensitivities of H1 and H2, not the planned K = 50.
- **Only the addendum plan was frozen.** `addendum-plan.md` was committed before S03 was scored. `addendum.py` was first committed together with its result. The K = 20 lower bound (+0.001) is one of two K sensitivities. With K = 100 the lower bound is −0.033.
- **Ties at the 50th neighbour may break differently.** `addendum.py` and `posthoc.py` section 4 compute distances by expanding the square, while `score.py` takes differences directly. With gaps rounded to 3 decimals, float noise can break such ties in a different order than file order. The S03 recount uses lexsort on direct differences and still matched to five decimals.
- **More related work.**
  - [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850) ([merged](opening-tempo-cross-ocean.md)) scales the raw closing gap with opening tempo in S03 and S782M. It describes the size of the final gap given that the coda ended, so it is not a stop forecast, but it uses S03 timing.
  - [#2841](https://github.com/DenisSergeevitch/whales2human/pull/2841) (click-timing tolerance) and [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183) (near-collisions) also use S03. S03 was therefore not untouched. An earlier version said it was unused for an ending model; T-1177 and #2990 had scored one there.
  - [#3219](https://github.com/DenisSergeevitch/whales2human/pull/3219) (open) planned to forecast Galápagos coda length from photo-ID unit labels. Its data allowed only a coverage audit. That cue is not a sound property and was not tested here.
  - [#3088](https://github.com/DenisSergeevitch/whales2human/pull/3088) (open) reports schema violations in DominicaCodas. Our gap-pattern rule drops 5 such rows, and we did not check its other classes.

## Next test

The test must be one that the choice of distance cannot pass. Freeze R2, M, the template and a rule that knows the coda types, all built from the same population's earlier years, with K, ridge and feature forms as fixed here. Score them once on a later collection of **another** population that has at least 40 dates, for example Mediterranean or Caribbean sets not yet used for an ending model.

The template must beat **M**, by at least 1% of R2's loss and with the date interval above 0. Beating R2 or F does not count. M and the template use the same distance and the same neighbours up to click five. They differ only from click six on, in how time is split among gaps that R2 knows as a sum. So only codas of six or more clicks can decide, and the collection needs many of them. The four sets here give little hope: there the lead over M stays below that 1%. Annotations made blind to rhythm type would address the T03 rival.
