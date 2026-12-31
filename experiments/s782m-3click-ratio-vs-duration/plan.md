# Plan: Log interval ratio ln(ICI2 / ICI1) vs. total duration in 3-click Mediterranean codas (S782M)

## Question
In clean 3-click Mediterranean codas (`nclicks == 3`, `len(icis) == 2`) in `S782M`, does scale-invariant `ln(ICI2 / ICI1)` correlate with total coda duration (`ICI1 + ICI2`) across dates and basins?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: Mediterranean coda structure analyses on reused `S782M` (see `SOURCES.md#s782m-mediterranean-dialects`). This test isolates a distinct scale-invariant interval-ratio / CV pattern on clean, deduplicated `S782M` codas, testing whether it holds across both Balearic (`BAL`, `G3`) and Hellenic (`HEL`, `G4`) basins as well as basin-date grouping (`G2`).

## Dataset & Hygiene Rules
- **Source:** `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`). Reused Mediterranean coda catalogue (Stage 3; zero listener or next-move claim).
- **Hygiene:** Filter `codacontam == 'clean'`, exclude known duplicate `codanum` rows (`MED_DUPS`), read positive intervals `ICI1`–`ICI14`, and enforce `nclicks == len(icis) + 1` (excluding malformed `codanum 5649`).
- **Sampling unit & inference:** Compute within-date score (`>= 6` codas/date in `P1`, `>= 15` in `G1`) and run a two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`). Note that pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly.

## Specifications & Frozen Decision Rule
- **`P1`:** All clean deduplicated codas (`>= 6` codas/date).
- **`G1`:** Dense dates (`>= 15` codas/date).
- **`G2`:** `(basin, date)` grouped (`>= 6` codas per basin-date).
- **`G3`:** Balearic (`BAL`) basin only (`>= 6` codas/date).
- **`G4`:** Hellenic (`HEL`) basin only (`>= 6` codas/date).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying units, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
