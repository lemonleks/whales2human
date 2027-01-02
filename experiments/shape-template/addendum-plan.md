# Addendum plan · A Pacific template, frozen on S02, scored once on the 2023 Galápagos codas (S03)

Dated note, 26 December 2026, **written after** the frozen primary verdict (`score.txt`: INCONCLUSIVE; H1 Dominica later years +0.390 bits, H2 Pacific −0.050 bits with an interval spanning 0) **and after** the post hoc diagnostics (`posthoc.txt`). The diagnostics suggested that a Caribbean template does not carry to the Pacific (recalibrated gain −0.001), while a template built from other Pacific years adds about +0.29 bits per coda within S02. That last number is post hoc on reused data. This addendum turns it into one frozen test on a collection neither model has seen. **The design was chosen after seeing S02 outcomes; no S03 outcome, hazard or template has been computed.** The primary verdict above stays as it is whatever this test gives.

## Progress check

Stage 2 Pattern, **settled**. If this passes, together with H1 it would show that a coda's rhythm so far, read against earlier codas of the same population, forecasts its end beyond counting + elapsed + tempo on later years in two oceans (H1 pre-registered, S03 frozen addendum). It would not show that one template transfers between oceans (H2 did not), and it says nothing about W01's 100 ms rule. The maintainer decides whether that moves the bar.

## Data

- Development: S02 `pacific_coda_data.csv` (SHA-256 `96bbf264…a84acf`), all codas of 3–10 clicks passing the primary rules (23,429 codas).
- Test: [S03](../../SOURCES.md#s03-galapagos-codas) `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` (matches `experiments/inputs.sha256`). Galápagos, 15 February to 4 May 2023, 687 rows on 23 dates (examined before this note: row counts per date, column names). S02 ends years before 2023; S03 was used by T-1177 split C (18 W01-eligible codas) and by [#201](https://github.com/DenisSergeevitch/whales2human/pull/201) (open; lengths vs S02 Galápagos), not for a stopping model on all codas.

## Rules (unchanged from the primary plan except where stated)

1. S03 row qualifies if, with n = 1 + number of finite `ICI` values, n is 3 to 10, `ICI1`…`ICI(n−1)` are all finite and > 0 and every later `ICI` is empty. Counts per reason printed. Opportunities k = 3 … min(n, 9).
2. R2 features exactly as in the primary plan; standardisation from S02.
3. Template: K = 50 nearest S02 codas with n ≥ k, Euclidean on log g1…g(k−1), ties by file order, pT = (m + 0.5)/51. For S02 training rows the template is computed leave-own-year-out (neighbours from other S02 years only); for S03 rows the pool is all S02 codas.
4. R2 and T = R2 + logit(pT) fitted once on all S02 opportunities, ridge λ = 1, intercept unpenalised; logit(pT) standardised with S02 mean/SD.
5. Score: coda bits, averaged within date, dates equally weighted. 9,999 date bootstraps, seed 20261226.

**Pass:** gain > 0, ≥ 1% of R2's loss, and the 95% date-bootstrap interval above 0. **Rival explains:** gain ≤ 0 or upper bound below 1% of R2's loss. Else inconclusive. Reported, not deciding: coda-weighted gain, leave-one-date-out range, dates won/lost, K = 20 and 100.

## What it cannot exclude

Same as the primary plan: annotators' boundaries and rhythm typing (T03); only 23 dates, likely few social units, of one area in one season; S02 contains earlier Galápagos codas of the same clans, so this is a later collection of a population in the training data, not a new population.

## Commands

```sh
python3 -I experiments/shape-template/addendum.py <data-dir> --out experiments/shape-template/addendum.txt
python3 -I experiments/shape-template/addendum_check.py <data-dir> --out experiments/shape-template/addendum_check.txt
```

## Dated note, 26 December 2026 (after the score and a second review; nothing above was changed)

A pass would not have shown a forecast "beyond counting + elapsed + tempo", only beyond the additive R2. Post hoc, the same neighbour step on R2's own inputs does as well on S03 as the template (gain over R2 +0.191 against +0.161, and +0.180 with the template's own distance). See [posthoc_rival.txt](posthoc_rival.txt).
