# Plan: Mean ICI contrast between a-vowel and i-vowel Galapagos codas (S03)

## Question
On `S03` Galapagos dates with `>= 3` `a`-vowel and `>= 3` `i`-vowel codas (`autovbycoda`), does mean within-coda ICI differ between `a`-vowel and `i`-vowel codas?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: Galapagos spectral-peak / vowel analyses on reused `S03` (see `SOURCES.md#s03-galapagos-codas`). This test isolates a distinct spectral-peak / timing relationship across all 23 recording dates with density (`G1`), low-mismatch (`G2`), and click-count/duration (`G3`/`G4`) guards.

## Dataset & Hygiene Rules
- **Source:** `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`). Reused Galapagos coda dataset (Stage 3; zero listener or next-move claim).
- **Hygiene:** Read contiguous positive intervals `ICI1`–`ICI25` stopping at the first missing/nonpositive entry; require finite spectral peak / duration values as specified. Every filter in `plan.md` matches `score.py` and `check.py` 1-for-1.
- **Sampling unit & inference:** Recording date (`date`), two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`).

## Specifications & Frozen Decision Rule
- **`P1`:** All `S03` dates with `>= 3` `a`-vowel and `>= 3` `i`-vowel codas.
- **`G1`:** Stricter density (`>= 5` of each per date).
- **`G2`:** Low vowel-mismatch rows (`mismatchpct <= 0.25`, `>= 3` of each per date).
- **`G3`:** `>= 4`-click codas (`len(icis) >= 3`, `>= 3` of each per date).
- **`G4`:** Shorter codas (`codadur <= 1.2 s`, `>= 3` of each per date).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying dates, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
