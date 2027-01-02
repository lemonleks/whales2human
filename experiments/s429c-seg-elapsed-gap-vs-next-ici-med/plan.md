# Plan: Elapsed time between consecutive qualifying deep segments vs. next-segment median ICI (S429C)

## Question
Across consecutive qualifying deep segments (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`) within each tag in `S429C`, does elapsed time between qualifying deep segments (`t_next_first - t_prev_last`, not claimed as acoustic silence) correlate with the next segment's median ICI?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: `S429C` deep click-train analyses (see `SOURCES.md#s429c-click-times-of-tagged-sperm-whales`). This test applies strict per-click depth filtering (`z >= 200 m`), explicitly requires `>= 30` clicks and `>= 300 s` segment duration, and evaluates replication across dense tags (`G1`), `z >= 400 m` per-click filtering (`G2`), Azores tags (`G3`), and non-Azores tags (`G4`).

## Dataset & Hygiene Rules
- **Source:** `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`, `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`). Reused multi-site tagged-whale click-time dataset (Stage 3; zero listener or next-move claim).
- **Hygiene:** Filter every individual click strictly to `z >= 200 m` (`z >= 400 m` in `G2`) before segmenting per tag on positive time gaps `>= 300 s`. Retain only qualifying deep segments with `>= 30` clicks and duration `t_last - t_first >= 300 s`, using only positive within-segment ICIs (`0 < dt <= 10 s`). Elapsed times between consecutive qualifying deep segments are described strictly as `"elapsed time between qualifying deep segments"` (never silence gaps), and segment endpoints as `"first listed click"` / `"final listed click"`.
- **Sampling unit & inference:** Tag (`>= 6` qualifying segments/tag in `P1`, `>= 10` in `G1`), two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`).

## Specifications & Frozen Decision Rule
- **`P1`:** All tags (`z >= 200 m` per click, `>= 30` clicks, `>= 300 s`, `>= 6` segments/tag).
- **`G1`:** Dense tags (`>= 10` segments/tag).
- **`G2`:** Deeper per-click threshold (`z >= 400 m` per click, `>= 30` clicks, `>= 300 s`, `>= 6` segments/tag).
- **`G3`:** Azores tags only (`>= 6` segments/tag).
- **`G4`:** Non-Azores tags only (`>= 6` segments/tag).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying tags, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
