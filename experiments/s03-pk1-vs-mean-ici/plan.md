# Plan: First spectral peak (mean_pk1) vs. mean inter-click interval in Galapagos codas (S03)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk1`), does `mean_pk1` correlate with mean ICI (`sum(icis) / len(icis)`) across recording dates?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: Galapagos spectral-peak / vowel analyses on reused `S03` (see `SOURCES.md#s03-galapagos-codas`). This test isolates a distinct spectral-peak / timing relationship across all 23 recording dates with density (`G1`), low-mismatch (`G2`), and click-count/duration (`G3`/`G4`) guards.

## Dataset & Hygiene Rules
- **Source:** `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`). Reused Galapagos coda dataset (Stage 3; zero listener or next-move claim).
- **Hygiene:** Read contiguous positive intervals `ICI1`–`ICI25` stopping at the first missing/nonpositive entry; require finite spectral peak / duration values as specified. Every filter in `plan.md` matches `score.py` and `check.py` 1-for-1.
- **Sampling unit & inference:** Recording date (`date`), two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`).

## Specifications & Frozen Decision Rule
- **`P1`:** All `S03` codas (`>= 6` codas/date).
- **`G1`:** Dense dates (`>= 15` codas/date).
- **`G2`:** Low vowel-mismatch rows (`mismatchpct <= 0.25`, `>= 6` codas/date).
- **`G3`:** Vowel-assigned rows only (`autovbycoda in {'a', 'i'}`, `>= 6` codas/date).
- **`G4`:** `>= 4`-click codas (`len(icis) >= 3`, `>= 6` codas/date).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying dates, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
