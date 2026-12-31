# T-4515 · Strictly causal 6-channel S08 multi-microphone test of W01

**Verdict: `UNDERPOWERED / INCONCLUSIVE` (Gate 0 failed on `Stratum A`, `Stratum B`, and `A+B`). Stage 1 (`Hear 3/4`) and Stage 2 (`Pattern 3/4`) are unchanged.**

We ran a pre-registered, strictly causal 6-channel bearing-locked click extractor and two independent readers (`r1_raw`, gap-probed `r1_prb`, and 3-channel beamformed matched-filter follower `r2`) across **556 untouched 1-minute Hawaiian towed-array FLACs (`9.27 hours`, `66,546` metadata clicks, `43,661` causally detected 6-ch clicks, `18` `field_encounters`)** from [S08](../../SOURCES.md#s08-hawaiian-array) (`doi:10.25921/e12p-gj65`). Both primary `Stratum A` (`246` files, `13` encounters, zero date AND zero `field_encounter` overlap with [T-1564](blind-audio-w01.md)) and secondary `Stratum B` (`310` files, `5` encounters, zero date AND zero file overlap with `T-1564`) passed `DEV` calibration cleanly, yet yielded only **5 W01-eligible rapid-opening trains total** (`5` in `Stratum A`, `0` in `Stratum B`), with **0 matched peers** under both standard W01 and [T-3477](ending-guide.md) `±10 ms` previous-gap-matched controls.

An independent cross-check against the T-1539 Hawaii catalogue (`experiments/hawaii-codas.csv`) strictly inside the same 556 minutes confirms the shortage is real, not a detector failure: `T-1539` records `323` codas (`36` with `>= 9` clicks) and **only `1` W01 rapid opening** (`1` in `Stratum A`, `0` in `Stratum B`), which our causal detector matched exactly (`2017-07-22-78`, `11` clicks, `delay_ms = 10.7708` vs `10.772`).

2026-12-28 · strictly causal multi-mic test · @kirill-developer (with Antigravity) · [#4515](https://github.com/DenisSergeevitch/whales2human/pull/4515) (branch `research/s08-causal-6ch-w01`) · Plan frozen in commit `db6d563a80` ([plan.md](../../experiments/s08-causal-6ch-w01/plan.md)) · [Calibration](../../experiments/s08-causal-6ch-w01/dev_calibration.json) · [Results](../../experiments/s08-causal-6ch-w01/results.txt) · [Encounters summary](../../experiments/s08-causal-6ch-w01/encounters_summary.csv) · [Independent verifier](../../experiments/s08-causal-6ch-w01/recount.py)

## Question and what distinguishes this test

[W01](../../discoveries/closing.md) predicts that after a rapid opening (`median(g[:6]) ∈ [30, 60] ms`), the first gap `>= 100 ms` from click 9 onward leaves at most two more clicks (`h10` within `1.00 s`). Prior studies left four gaps open:
- **[W01](../../discoveries/closing.md)** (`154/162` Caribbean, `268/285` Pacific) used segmented coda tables.
- **[T-3250](../../discoveries/own-clicks.md)** tested single-channel raw Gulf audio (`767/918` live R1, `733/1,226` live R2), leaving single-mic caller ambiguity and in-gap missed clicks (`113/145` misses) open.
- **[T-1564](blind-audio-w01.md)** tested `S08` 6-ch audio with only 5 held-out trains on one date (`2017-07-31`), using a **non-causal** whole-file `max(abs(delay_ms))` end-fire screen.
- **[T-3477](ending-guide.md)** showed published W01 peers were not matched on the gap immediately preceding the trigger, and **[T-184](../../discoveries/closing-ceiling.md)** noted `<= 11`-click calls cannot miss under a click-9 trigger.

This experiment froze in `db6d563a80` (before downloading any test audio): (1) strictly causal end-fire veto from pre-surveyed physical `delay_full_ms`; (2) sample-continuous stitching across contiguous 60 s FLACs (`sosfilt` state carried, `MAX_GAP_S = 62.0 s`); (3) causal in-gap missed-click probe (`r1_prb`, audio `<= t_curr + 0.025 s`); (4) independent strictly causal 3-ch beamformed matched-filter follower (`r2`); (5) boundary-free `1.00 s` same-bearing `h10` counts for both forecasts and peers, plus `end60` (`0.60 s` silence cut); (6) `k >= 9` and `k >= 12` splits; (7) `±10 ms` previous-gap-matched peers; and (8) Stage 1 bearing attribution audit (`same` `<= 0.2 ms`, `ambig` `0.2–0.5 ms`, `rival` `> 0.5 ms`).

## Data splits and overlap disclosure

| Split | Files (core `>=20` clk) | Contiguous blocks | `field_encounters` | Dates | Meta clicks | Detected 6-ch clicks | Overlap with `T-1564` & `DEV` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `DEV` (calibration only) | 91 (89) | 3 | 1 (`1706-58`) | 1 (`20170719`) | 14,811 | — (`8,438` in `b001`) | Calibration only, never scored. `20170718` also excluded from Test. |
| **`Stratum A` (primary)** | **246 (207)** | **28** | **13** | **12** | **12,452** | **6,831** (`54.9%`) | **Zero date, zero file, and zero `field_encounter` overlap** with `T-1564` (`1706-83` excluded) and `DEV`. |
| **`Stratum B` (secondary)** | **310 (276)** | **16** | **5** | **5** | **54,094** | **36,830** (`68.1%`) | **Zero date and zero file overlap** with `T-1564` and `DEV`. **Disclosure:** `field_encounter` IDs overlap `T-1564`'s 3-minute snippets; `1706-121` (`2017-08-01 00:00:10–03:50:10 UTC`) carries `48,049 / 54,094` (`88.8%`) of `Stratum B` meta clicks. |

All `556` test FLACs had valid MD5 checksums, were MD5-verified on download, and were deleted immediately after decoding. Zero raw audio is retained or committed.

## Gate 1: `DEV` calibration (PASSED before any test audio)

Run on the 4 densest consecutive minutes of `DEV` `2017-07-19_b001` (`00:45:46–00:48:46`, `2,173` meta clicks, `40` isolated real click templates; full output in [dev_calibration.json](../../experiments/s08-causal-6ch-w01/dev_calibration.json)):

- **Causal truncation self-test (`t <= t_trig + 0.025 s` vs full 4-min block):** `r1_raw` **`6/6`**, `r1_prb` **`6/6`**, `mismatches = []`.
- **Planted 3-ch rapid calls (`300` calls in real dense `DEV` noise):**
  - True endings (`n = 100`, `84` detected): `r1_raw` **`79/80` (`98.75%`)**, `r1_prb` **`76/80` (`95.00%`)**, `r2` **`74/83` (`89.16%`)** right of issued.
  - Continuing controls (`n = 100`, `86` detected, 3–8 clicks past trigger): `r1_raw` **`78/86` (`90.70%`)**, `r1_prb` **`78/86` (`90.70%`)**, `r2` **`85/85` (`100.00%`)** wrong of issued.
  - Post-gap click recovery: **`r1_prb = 91.6%`**, **`r2 = 98.14%`** (both exceed the `>= 80%` gate).
  - Shuffled-gap null excess (conservative check, upper bound gate `< +0.05`): `r1_prb` **`-0.0685` `[-0.1735, +0.0479]`** (`n = 73` matched; original `v1` before click-9 probe fix: `-0.1905 [-0.2881, -0.0810]`, `n = 70`), `r2` **`-0.1643` `[-0.2676, -0.0563]`** (`n = 71`).
- **Note on Reader 2 calibration:** Initial uncalibrated `r2_like = 0.55` hallucinated noise peaks past true endings (`68/96` right, null `+0.1232 [+0.0459, +0.2126]`). Tightened solely on `DEV` to `r2_like = 0.75, r2_fainter_db = -10.0, r2_floor = 30.0`.
- **Full `DEV` `b001` yield:** `45` min, `8,438` 6-ch clicks, `21` strictly causal W01 openings.

## Pre-registered test results

All metrics below are computed by [score.py](../../experiments/s08-causal-6ch-w01/score.py) (saved in [results.txt](../../experiments/s08-causal-6ch-w01/results.txt)) and independently checked by the zero-shared-code stdlib verifier [recount.py](../../experiments/s08-causal-6ch-w01/recount.py). Because `Stratum B` yielded `0` W01-eligible trains, `POOLED_A_PLUS_B` equals `STRATUM_A` identically.

| Split / Reader | Eligible (`1s` cov.) | Issued `k>=9` (enc) | Issued `k>=12` | Raw `h10` (`k>=9`) [95% CI] | `LOEO_min` | Rogan-Gladen `h10` | Raw `end60` (`k>=9`) | Std W01 peers (`h10`) | Prev-gap `±10 ms` peers (`h10`) | Suffix-perm `h10` (`k>=9`) |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | --- | --- |
| **`Stratum A` · `r1_raw`** | 5 | 4 (3) | 0 | `2/4 = 0.5000` `[0.0000, 1.0000]` | `0.3333` | `0.4550` | `1/4 = 0.2500` | `0` matched | `0` matched | `0.5000` vs `0.3264` (`p = 0.2979`) |
| **`Stratum A` · `r1_prb`** | 5 | 4 (3) | 0 | `2/4 = 0.5000` `[0.0000, 1.0000]` | `0.3333` | `0.4749` | `1/4 = 0.2500` | `0` matched | `0` matched | `0.5000` vs `0.3264` (`p = 0.2979`) |
| **`Stratum A` · `r2`** | 5 | 5 (4) | 2 | `2/5 = 0.4000` `[0.0000, 0.7500]` | `0.2500` | `0.4486` | `2/5 = 0.4000` | `0` matched | `0` matched | `0.4000` vs `0.4000` (`p = 1`) |
| **`Stratum B` · all readers** | 0 | 0 (0) | 0 | — | — | — | — | `0` matched | `0` matched | — |
| **`A+B` · `r1_raw` / `r1_prb`** | 5 | 4 (3) | 0 | `2/4 = 0.5000` `[0.0000, 1.0000]` | `0.3333` | `0.4550 / 0.4749` | `1/4 = 0.2500` | `0` matched | `0` matched | `0.5000` vs `0.3264` (`p = 0.2979`) |
| **`A+B` · `r2`** | 5 | 5 (4) | 2 | `2/5 = 0.4000` `[0.0000, 0.7500]` | `0.2500` | `0.4486` | `2/5 = 0.4000` | `0` matched | `0` matched | `0.4000` vs `0.4000` (`p = 1`) |

Notes:
- **Zero probed clicks fired** in `Stratum A` (`0/5` trains had `r1_n_probed_filled > 0`), so `r1_raw` and `r1_prb` are identical.
- **`r2` `k >= 12`:** `0/2 = 0.0000` (`2` encounters, suffix-perm `0.0000` vs `0.0068`, `p = 1`; `k >= 9`: `0.4000` vs `0.4028`, `p = 1`).
- **Rogan-Gladen de-biasing:** `(obs + sp - 1) / (se + sp - 1)` using `DEV` planted sensitivity `se` (`r1_raw=0.9875`, `r1_prb=0.9500`, `r2=0.8916`) and specificity `sp` (`0.9070`, `0.9070`, `1.0000`).
- **Per-train detail (`Stratum A`, all 5 eligible trains, `v2` per-reader windows):**
  - `2017-07-22-78_b001_t001` (`1706-77`, `n=11`, `pace=42.74 ms`, `delay=10.7708 ms`): `r1_raw=r1_prb=right (k=9, h10=2, e60=2, cov=1, ambig=0, rival=1)`, `r2=right (k=9, h10=2, e60=2, cov=1, same=2, ambig=0, rival=1)`. Exact match to `T-1539`'s sole W01 opening inside `Stratum A` (`61763.2841 s`, `11` clicks, `delay=10.772 ms`).
  - `2017-08-21-176_b001_t001` (`1706-176`, `n=16`, `pace=43.12 ms`, `delay=-4.3273 ms`): `r1_raw=r1_prb=no forecast (cov=1, ambig=0, rival=0)`, `r2=wrong (k=18, h10=12, e60=12, cov=1, same=0, ambig=0, rival=0)`.
  - `2017-11-26-392_b002_t001` (`1705-392`, `n=93`, `pace=59.22 ms`, `delay=2.2414 ms`): `r1_raw=r1_prb=right (k=10, h10=2, e60=83, cov=1, ambig=0, rival=0)`, `r2=wrong (k=63, h10=15, e60=15, cov=1, same=9, ambig=0, rival=0)`. (Note: R1's slow `~0.45 s` continuation puts only `2` clicks in `1.00 s` while keeping gaps `<= 0.60 s` for `83` clicks.)
  - `2017-12-01-420_b001_t001` (`1705-420`, `n=19`, `pace=41.53 ms`, `delay=18.3582 ms`): `r1_raw=r1_prb=wrong (k=9, h10=10, e60=10, cov=1, ambig=0, rival=0)`, `r2=right (k=9, h10=1, e60=1, cov=1, same=10, ambig=0, rival=0)`.
  - `2017-12-01-420_b001_t002` (`1705-420`, `n=21`, `pace=40.41 ms`, `delay=18.3818 ms`): `r1_raw=r1_prb=wrong (k=9, h10=5, e60=12, cov=1, ambig=0, rival=1)`, `r2=wrong (k=9, h10=21, e60=21, cov=1, same=5, ambig=0, rival=1)`.

### Gate 4: Stage 1 bearing attribution audit (each reader's own `1.00 s` post-trigger window)

- **`r1_raw` / `r1_prb` (`n = 4`):** `same_clicks_mean = 4.75`, `ambig (0.2–0.5 ms)` in **`0/4`** (`0` flips `<= 2 -> > 2`), `rival (> 0.5 ms)` in **`2/4`** (`1` flip `<= 2 -> > 2`).
- **`r2` (`n = 5`):** `same_clicks_mean = 5.20` (original `v1` using R1's trigger: `3.80`), `ambig (0.2–0.5 ms)` in **`0/5`** (`0` flips `<= 2 -> > 2`), `rival (> 0.5 ms)` in **`2/5`** (`1` flip `<= 2 -> > 2`).

### Post-review correction (`v1` `4c876b7c6a` -> `v2`)

Two bugs flagged in maintainer review were fixed in `extract_causal_6ch.py` (and matching loops in `calibrate_dev.py`, `score.py`, and `recount.py`), and `DEV` calibration plus the `4` `Stratum A` blocks holding all `5` eligible trains (`61` files: `2017-07-22-78_b001`, `2017-08-21-176_b001`, `2017-11-26-392_b002`, `2017-12-01-420_b001`) were re-run (both fixes execute inside `flush_train` strictly after `W.opening(g_raw)` passes, so zero other blocks in `Stratum A` or `Stratum B` can change eligibility):

1. **Reader 2 own-trigger coverage, bearing audit, and uncapped post-trigger `1.00 s` scan:** `v1` reused Reader 1's `trig_t` for `edge_covered_1s` and `same/ambig/rival` counts (making `2017-11-26-392`'s R1 and R2 windows disjoint) and stopped Reader 2 at `600 ms` gaps / `120` clicks. `v2` computes `r1_raw_*`, R1-probed, and `r2_*` coverage and attribution strictly from each reader's own trigger (checking both `block_end_s` and stitched buffer end `st_end_s` for R2) and removes the `600 ms` / `120`-click cap once R2 triggers until `t_trig_r2 + 1.00 s`. Result: all `5/5` R2 triggers are `1.00 s`-covered; `r2` `same_clicks_mean` moved `3.80 -> 5.20`; `r2` `h10` stayed `2/5 = 0.4000`; `r2` suffix-perm moved `0.4000 -> 0.4028` (`k>=9`) and `0.0000 -> 0.0068` (`k>=12`, both `p = 1`).
2. **Click-9 probe off-by-one:** `v1` checked `len(g_so_far) >= 8` before appending the candidate gap, skipping the click-9 (`idx = 8`) trigger gap (including `131.82 ms` in `2017-07-22-78`). `v2` checks `W.opening(np.append(g_prev, gap))` with `gap >= 0.100`, so `k = 9` is probed causally. Result: `DEV` `r1_prb` null changed from `-0.1905 [-0.2881, -0.0810]` (`n = 70`) to `-0.0685 [-0.1735, +0.0479]` (`n = 73`, still PASS Gate 1: upper bound `< +0.05` and CI includes `0`); on `Stratum A`, `0` probed clicks fired (`r1_prb == r1_raw == 2/4`).

Verdict (`UNDERPOWERED / INCONCLUSIVE`) and progress bar (`Hear 3/4`, `Pattern 3/4`) are unchanged.

## Gate summary

| Gate | Requirement | Observed | Status |
| --- | --- | --- | :---: |
| Gate 0 (Support) | `>= 30` triggers, `>= 5` encounters, `>= 20` matched peers (`k>=9`) | `4–5` triggers (`3–4` enc), `0` matched peers (`A`, `B`, `A+B`) | **FAIL (`UNDERPOWERED`)** |
| Gate 1 (`DEV` calibration) | Recovery `>= 80%`, null CI upper `< +0.05` | `91.6% / 98.14%`; upper `+0.0479 / -0.0563` (`v1`: `-0.0810 / -0.0563`) | **PASS** |
| Gate 2 (Standard W01 peers) | CI lower `> 0`, LOEO `> 0`, raw `h10 >= 0.75` both readers | `0` matched peers; raw `0.5000 / 0.4000` | Not evaluated (Gate 0 failed) |
| Gate 3 (`T-3477` prev-gap `±10 ms`) | CI lower `> 0` for `r1_prb` | `0` matched peers | Not evaluated (Gate 0 failed) |
| Gate 4 (Attribution audit) | Report `same`, `ambig`, `rival`, and flip counts | `ambig 0/4, 0/5`; `rival 2/4, 2/5` (`1` flip each) | Reported |

## Independent verification and exact cross-check with `T-1539`

- `recount.py` (stdlib only, zero shared imports) checked manifest disjointness (dates, files, `field_encounters`, MD5 length), recounted every row, outcome, peer match, and LOEO minimum across `STRATUM_A`, `STRATUM_B`, and `A+B`, and returned **`ALL CHECKS PASS`** with exact parity to `score.py`.
- **Why `Stratum B` had `0` W01 openings despite `36,830` detected 6-ch clicks:** Unlike pre-midnight `2017-07-31` (`< 86400 s`, used in `T-1564`, which had `97` codas and `4` W01 rapid openings in `T-1539`), the post-midnight `2017-08-01` segment (`>= 86400 s`, our `Stratum B` `1706-121` blocks) had **`212` codas (`29` with `>= 9` clicks) in `T-1539` — every single one a slow coda (`median(g[:6]) = 111.7–375.2 ms`, `0` rapid W01 openings)**. Across all 5 `Stratum B` encounters (`310` min), `T-1539` records `260` codas (`31` with `>= 9` clicks) and **`0` W01 openings**.

## Follow-up on Reader 2 comparison windows

[W01 audit #4635](../../experiments/w01-r2-coverage/README.md) showed that Reader 2 can look past a 600 ms pause after its own slowdown trigger while stopping before the same pause has ended after an ordinary click. The same three planted arrivals were counted as 3 vs 0, against 3 vs 3 under equal one-second windows. No matched peers were available in these S08 strata and the underpowered verdict stands. A new matched analysis needs the same one-second follow-up from each control and forecast anchor.

### Reader 2 channel-support diagnostic

In a [paired synthetic replay](../../experiments/s08-reader2-channel-support/README.md), Reader 2 returned exactly the same three continuation times and loudness scores for pulses confirmed at all three phones and pulses present on only one phone. Its template vote uses the aligned channel average. The follower's output cannot certify simultaneous support across phones after the first nine seeded clicks. Field prevalence remains unknown.

## Strongest limitation and next decisive test

**Strongest limitation.** Rapid-opening (`30–60 ms`), `>= 9`-click codas are far too rare in public `S08` Hawaiian towed-array recordings outside `2017-07-19` (`DEV`) to power a strictly causal W01 test (`5` eligible trains across `556` minutes / `18` encounters; `0` matched peers). Note also that `2/4` (`r1`) and `2/5` (`r2`) triggers still saw at least one rival-bearing click within `1.00 s`, confirming why single-channel tests cannot trust endings without multi-hydrophone bearing separation.

**Next decisive test.** Do **not** spend more compute searching `S08` for W01 rapid openings (`T-1539` shows only `20` across the entire 2,802-coda catalogue, concentrated in `2017-07-19`, `2017-07-31` pre-midnight, `2017-09-18`, and `2017-10-28`). Either (a) apply this exact frozen strictly causal 3-ch beamformed pipeline to **fresh multi-channel rapid-coda array recordings outside Hawaii** (e.g., Caribbean/Dominica or Gulf arrays with `>= 30` rapid openings across `>= 5` encounters), or (b) pivot to a better-powered sub-second test that uses the abundant slow/general codas already present in `S08` and `Samoa`.
