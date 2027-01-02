# Plan · Does the rhythm shape so far forecast a coda's end beyond counting, elapsed time and tempo?

Branch `shape-template-catalogue` · owner: the contributor running this branch (handle filled at submission) · agent: Claude Code (Claude Opus 5.5) · written 26 December 2026, **before any model is fitted or any end rate, hazard or template is computed on any of the data below**.

## Progress check this study could pass

Stage 2 **Pattern**, check **settled** (now 3 of 4). The README says W01 forecasts how soon a rapid sequence ends and transferred between oceans, "but counting alone explains part of that success". [T-1177](../../theories/failed/w01-count-clock.md) found that the 100 ms trigger adds nothing stable beyond a learned counting + elapsed + recent-tempo stopping model (R2). Its next test needs codas of 13+ clicks from collections outside S01–S05; none is open ([#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029): DominicaCodas stops at 10 clicks; S24G also stops at 10, S782M at 10, S28V at 12, S62R sheets at 7). So this study asks the lane's second question: **does a different forecast of how a call ends — the shape of all its gaps so far, read against earlier codas — add held-out information beyond the strongest counting rival we can build?**

- **Pass (would support Pattern · settled for "the rhythm so far forecasts the end beyond counting, elapsed time and tempo"):** in **both** primary test sets (H1 and H2 below) the held-out gain of T over R2 is > 0, is ≥ 1% of R2's loss, and its 95% date-cluster bootstrap interval lies above 0.
- **Rival explains it (a full negative result):** in both primary test sets the gain is ≤ 0 or its 95% upper bound is below 1% of R2's loss.
- Anything else: **inconclusive**.

Even a pass concerns this template forecast on annotated catalogue codas of 3–10 clicks, not W01's 100 ms rule, its matched-peer table or long rapid codas. The maintainer decides whether it moves the bar. Nothing here says what a listener does.

## Question and comparison

- **Acoustic distinction:** the shape of the coda's gaps so far. At click k the template looks up the K = 50 development codas that reached click k and whose log gaps g1…g(k−1) are nearest (Euclidean distance on the k−1 log gaps), and takes the share of them that ended at click k.
- **Prediction time:** at click k, using only gaps g1…g(k−1) of this coda and the development codas.
- **Outcome:** the annotated coda ends at click k. Unit of outcome: one opportunity (coda × click). Unit of scoring: the coda (sum of its opportunities' log loss in bits). Unit of independence: the recording date (primary), coarser groups as sensitivity.
- **Caller / recipient / behaviour:** none. Stage 2, the sound itself; no caller identity is used.
- **Expected direction:** a higher template share raises the chance this click is the last.
- **Strongest competing explanation (rival R2):** a listener that counts clicks, knows the elapsed duration before and through the current click (so the current gap, continuously), the opening pace, the previous gap and the recent tempo. This is T-1177's R2 in the form adapted to all codas of 3–10 clicks in the sibling plan [`slowdown-heldout-catalogues`](https://github.com/DenisSergeevitch/whales2human/pull/3284) (open #3284, same contributor), copied unchanged below.

## Data (both already in the shared data folder; checksums checked at run time against `experiments/inputs.sha256`)

| Role | Source | Rows | SHA-256 |
| --- | --- | --- | --- |
| Development (fit both models and the template pool) | [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` | `Date` year 2005, 2007, 2008 or 2009 | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| **H1** primary test, held-out years, same population | same file | year 2010, 2011 or 2012 | same |
| **H2** primary test, other ocean | [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` | all rows passing the rules below | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| H3 secondary test (reported, not deciding) | `DominicaCodas.csv` | year 2014, 2015 or 2016 | same |

Dates in `DominicaCodas.csv` are DD/MM/YYYY ([ending-2005-2012](../../discoveries/ending-2005-2012.md) confirmed this with S82R); only the year is used to split. Years before and after the split share social units (A, D, F, J, N, T, U, P in both development and H1). H1 is therefore **later years of the same whales**, not new animals. H3 years overlap the 2014–2015 recordings behind the S01 dialogue table where W01 was developed; that is why H3 does not decide. No S02 row is in development.

**Already examined before this plan (no outcome model):** DominicaCodas row counts by click count, year, date and unit; 8,716 of 8,719 rows have exactly nClicks−1 non-zero gaps (3 do not); 3 rows repeat an earlier row's date and all nine gap values; 600 rows carry a `NOISE` type. S02 column names, 26 years, 257 dates, 251 `grpvar`. No end rate by click, hazard or template was computed on any split. Both files have been used by many earlier pages (S02 by T-1177 and most W01 pages; DominicaCodas by #1029, [ending-2005-2012](../../discoveries/ending-2005-2012.md), W04 transfer work and many rhythm pages). This is a frozen model scored once on years and a collection **never used to fit or choose this model**, not a blind test on new recordings.

## Who qualifies

1. A DominicaCodas row qualifies if nClicks n is 3 to 10, its first n−1 gaps `ICI1`…`ICI(n−1)` are all > 0, any later `ICI` columns are 0, and `CodaType` does not contain `NOISE`. A row whose `Date` and all nine `ICI` values equal an earlier row's is dropped as a duplicate (first in file order stays). Counts per reason are printed.
2. An S02 row qualifies if `nclicks` n is 3 to 10 and `ICI1`…`ICI(n−1)` are all finite and > 0. The cap of 10 matches the development catalogue's ceiling, so training and test sample codas alike. Sensitivity (not deciding): S02 with no length cap (codas longer than 10 add non-ending opportunities at k ≤ 9).
3. **Opportunities:** clicks k = 3 … min(n, 9). Outcome 1 at k = n, else 0. Click 10 of a 10-click coda is not an opportunity (forced by the cap).

## Features at click k (c = g(k−1), the current gap; E(j) = g1+…+g(j−1))

**R2 (rival)**, copied from the sibling plan:
1. click-number indicators for k = 4…9 (k = 3 is the base);
2. log g1 (opening pace);
3. log E(k−1);
4. log E(k);
5. log g(k−2) (previous gap);
6. log mean of g(max(1,k−4)) … g(k−2) (up to three gaps before the current one).

**T = R2 + logit(pT)**, where pT = (m + 0.5) / (K + 1), m = number of the K = 50 nearest development codas (among those with n ≥ k) that end at click k. Distance: Euclidean on (log g1, …, log g(k−1)); ties broken by file order. For development opportunities pT is computed **leave-one-date-out** (neighbours only from other development dates), so the logistic weight is fitted on out-of-sample template values. For test opportunities the pool is all development codas.

Logistic regression, intercept unpenalised, ridge λ = 1 on the other coefficients (sum of squares added to the summed log loss in nats), features standardised with development means and SDs only. Each model is fitted once on all development opportunities. No refit, recalibration or intercept change on any test set.

Diagnostics (no verdict): template alone (intercept + logit pT); C = R2 + log c.

## Score and uncertainty

- Coda loss = sum of −log2 p(outcome) over its opportunities. Within a test set, average coda losses within each date, then dates with equal weight. Gain = loss(R2) − loss(T); positive favours the template.
- 95% interval: 9,999 bootstrap resamples of dates, seed 20261226, percentile.
- Sensitivities (reported, not deciding): coarser clusters (H1: social unit; H2: year); coda-weighted gain; leave-one-date-out range; dates won/lost; ridge 0.1 and 10; K = 20 and K = 100; S02 without length cap; H3.

## What would make the forecast fail

A gain ≤ 0, or an interval reaching 0, in H1 or H2. Both negative or null with upper bounds below 1% of R2's loss means counting + elapsed + tempo fully explains what the shape adds there.

## What this cannot exclude

- The outcome is the annotators' end of a coda, and the catalogue codas were typed by rhythm. A cutting or typing convention that follows rhythm (T03) could make shape forecast the end by construction; neither model separates that.
- The 10-click ceiling removes long rapid codas, W01's own domain.
- H1 shares units with development; H2 has other clans and repertoires, so a Caribbean template may mislead there; that is part of what the transfer asks.
- Ridge strength and feature form moved T-1177's sign; λ, K and forms are fixed here and sensitivities reported.

## Closest open and merged work (searched titles and bodies for template, rhythm, hazard, stopping, counting, DominicaCodas, W01, ending)

- [T-1177](../../theories/failed/w01-count-clock.md) ([#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177), merged): R2 and the 100 ms trigger on W01-eligible codas of S01 dialogues and S02. Here: R2 on all codas of 3–10 clicks, a different cue, development on DominicaCodas 2005–2009.
- [#99](https://github.com/DenisSergeevitch/whales2human/pull/99) (open, T-99, @AlexVolkov31): at click four, eleven nearest neighbours on the first three gaps beat total span for count + next gap on S01 dialogue dates and S02 years; its stronger challenge (keeping pace and the last gap) **failed**. Here: every click 3–9, log-likelihood, a rival that keeps count, elapsed, opening, previous and recent gaps, development on a different Dominica table and years, and one frozen cross-ocean score.
- [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) (open, T-3284, same contributor): a scale-free slowdown indicator against R2, fitted on S02, scored on S28V 2019–20 and S782M; inconclusive. Different cue and collections; S02 is a test set here.
- [#3261](https://github.com/DenisSergeevitch/whales2human/pull/3261) (open, same contributor): 100 ms trigger vs R2 on the S05 birth encounter. Not used here.
- [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (open, @SeiOkami): local tempo innovation added to a continuous stopping hazard on S01/S02; failed. Different feature.
- [w01-previous-template](../../theories/current/w01-previous-template.md) (#1942, merged): previous coda in the recording vs R2, inconclusive. Different cue (another coda, not this coda's shape).
- [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591) (rhythm-matched peers for W01, inconclusive) and [#1500](https://github.com/DenisSergeevitch/whales2human/pull/1500) (rising prefix): not repeated.
- [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029) (open) and [ending-2005-2012](../../discoveries/ending-2005-2012.md): DominicaCodas cannot test W01 (ceiling). This study does not test W01 there.

Encounters shared with the closest results: S02 dates (all) were scored by T-1177 and #99; DominicaCodas 2014–2016 rows may overlap the S01 dialogue recordings used by W01, T-1177 and #99 (hence H3 is secondary). DominicaCodas 2005–2012 has not been used for a stopping or ending-forecast model to our knowledge (#1029 counted W01 ceilings only).

## Commands (added with the scorer)

```sh
python3 -I experiments/shape-template/score.py <data-dir> --out experiments/shape-template/score.txt
python3 -I experiments/shape-template/check.py <data-dir> --out experiments/shape-template/check.txt
```

`check.py` will be a separately written recount (own loader, own kNN, SciPy optimiser) that recomputes every number the verdict rests on.

## Dated note, 26 December 2026 (after the score and a second review; nothing above was changed)

- **"The strongest counting rival we can build" is too strong.** R2 adds its terms with one slope each. Up to click five its inputs already fix every gap so far. A post hoc rival that uses the same neighbour step on those inputs gives back +0.344 of the +0.390 bits in H1. A pass would therefore not have shown a forecast "beyond counting, elapsed time and tempo", only beyond this additive form.
- **Added after a further review, same day.** With the template's own distance, R2's information alone gives back +0.392 bits in H1, the whole gain.
- **"Later years of the same whales" holds for 69% of H1.** The other 892 of 2,888 codas come from units K and V, which have no coda in development.
- **"DominicaCodas 2005–2012 has not been used for a stopping or ending-forecast model" is wrong.** Merged [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) forecast coda length from the gaps so far on the 2005–2010 rows.
- **The dates are not all DD/MM/YYYY.** Some 2014–2016 rows use dashes, so H3 has 14 dates, not 18.

Numbers: [posthoc_rival.txt](posthoc_rival.txt). Discussion: [result page](../../theories/current/shape-template.md#a-rival-on-the-same-information-post-hoc).
