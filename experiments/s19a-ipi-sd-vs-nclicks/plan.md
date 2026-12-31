# Plan: Within-coda IPI standard deviation vs. click count in single-view S19A codas

## Question
In single-tag-per-calendar-date `S19A` codas (14 canonical calendar dates after normalizing Hebrew months from 18 raw `Date` spellings) with `>= 3` finite positive `IPI` values, does within-coda `IPI` SD correlate with `nClicks`?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: `S19A` Dominica retagged coda analyses (see `SOURCES.md#s19a-retagged-deployment`). This test normalizes Hebrew months (`מרץ -> 03`, `מאי -> 05`) BEFORE selecting a single tag view per canonical calendar date (`14` canonical calendar dates from `18` raw `Date` spellings, `0` dual-tag links) and evaluates exact sign-flip `p` across dates.

## Dataset & Hygiene Rules
- **Source:** `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`). Reused Dominica tag coda dataset (Stage 3; zero listener or next-move claim).
- **Hygiene:** Normalize Hebrew month names (`מרץ -> 03`, `מאי -> 05`) and assert `18` raw `Date` spellings collapse to `14` canonical calendar dates BEFORE choosing one tag per canonical date (the tag with the most rows, tie-breaking alphabetically), eliminating dual-tag duplication (`0` cross-tag links). Enforce contiguous positive intervals matching `nClicks - 1` whenever ICIs are used, and contiguous positive `IPI1`–`IPI40` values. Distinguish `Focal == 1` (focal-annotated) from independently verified caller identity, and refer to blank `pair_category` as `"unpaired annotation"` (not solo calling).
- **Sampling unit & inference:** Canonical calendar date (`14` total), exact two-sided sign-flip permutation test across qualifying dates (all `2^n` sign flips for `n <= 16`, `N_BOOT = 5000` bootstrap 95% CI).

## Specifications & Frozen Decision Rule
- **`P1`:** All single-view codas on canonical dates (`>= 6` codas/date).
- **`G1`:** Dense dates (`>= 15` codas/date).
- **`G2`:** Focal-annotated rows only (`Focal == 1`, noting `Focal == 1` is an annotation label, not an independently verified caller).
- **`G3`:** Unpaired annotations only (`pair_category == ''`, i.e., unpaired annotation, not verified solo calling).
- **`G4`:** 2015–2016 calendar dates only (`year >= 2015`).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying dates, share the same sign as `P1`, and achieve exact two-sided `p < 0.01`. Otherwise `NOT_SUPPORTED`.
