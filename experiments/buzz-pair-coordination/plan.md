# Do two separated neighbours coordinate their bearing shifts after a rapid run of clicks?

31 December 2026 - @antonakulov with Gemini Neon - Exploratory reanalysis of T-4258 (`SADEON` Blake Escarpment).
[Movement guide](../../theories/current/listener-summary.md) - [Prior single-neighbour turn test](../../theories/failed/turn-to-hunter.md) - [Prior single-neighbour reversal test](../../theories/failed/blake-reversals.md)

## Scientific question and relation to prior work

Earlier T-4258 tests on Blake Escarpment examined one neighbour `B` at a time after a rapid click run (`buzz`) by whale `A`:

- [T-4258](../../theories/failed/turn-to-hunter.md) found no large, prompt net turn of single neighbours toward `A` across 808 cases (`-4%` after minus before, `-14%` beyond calm persistence).
- [#5024](../../theories/failed/blake-reversals.md) found no excess bearing-direction reversals of single neighbours against matched ordinary clicking (`35.28%` vs `34.77%`, `4/16` date stretches above `+10` percentage points).

Neither test asked whether **two simultaneously audible, angularly separated neighbours (`B` and `C`)** shift their bearings in the **same direction relative to `A`** after a rapid click run. For example, if neighbours coordinate with each other on a buzz (both turning toward `A` on some events or both turning away on others, or reversing together), an individual-level average could cancel across events while **within-event pairwise agreement** between `B` and `C` rises above both calm moments and random cross-event pairings from the same days.

**Strongest competing explanation:** shared environmental or behavioural drift on a recording day (currents, prey-layer movement, group travel, or recorder-relative geometry) can make two tracks on the same day shift bearing in the same direction even without reacting to `A`'s specific rapid run. To separate **buzz-locked pairwise coordination** from **shared-day drift**, this plan requires both (1) an excess over `calm` minutes on the same date stretches and (2) an excess over **event-locked cross-event pairings** formed by pairing neighbour `B` from one `buzz` event with neighbour `C'` from a different `buzz` event on the same recorder and date stretch.

**Scope and prior knowledge:** This is an **exploratory** reanalysis of reused public tables from T-4258. Before freezing this plan, I read the prior reports, code, column headers, and fault ledger, and counted rows, events, pairs, and date stretches from metadata and neighbour bearings `b` only. I did **not** inspect, aggregate, or score `before`, `after`, `after - before`, sign agreement, or reversals before committing this plan. No new recordings, no raw audio replay, and no reserved test split exist here; biological confirmation would require independent multi-whale encounters.

## Inputs and SHA-256 verification

Verify exact SHA-256 checksums on all three repository files before scoring; stop immediately if any digest differs.

| File (relative to repo root) | Required SHA-256 | Role |
| --- | --- | --- |
| [experiments/turn-to-hunter/minutes.csv](../turn-to-hunter/minutes.csv) | `4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3` | Published T-4258 bearing-slope windows (`6,457` rows) |
| [experiments/whale-minutes/days.csv](../whale-minutes/days.csv) | `9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308` | Recorder-day species screen (`1,364` rows) |
| [tools/known-faults.csv](../../tools/known-faults.csv) | `ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049` | Fault ledger checked for `SADEON` |

Source credit: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (ADEON, University of New Hampshire, JASCO Applied Sciences, NOAA NCEI), tracking by `@abarsegov`, derived windows and day labels by `@lemonleks` (`#2986`, `#4066`, `#4258`).

## Known-faults audit (`SADEON`)

Checked against [known-faults.md](../../tools/known-faults.md) and [known-faults.csv](../../tools/known-faults.csv):

- **Site restriction (`lander-upside-down`, `lander-leaning`, `lander-hat-381-leans`, `lander-mirrored`, `lander-hat-378`, `lander-dead-stretches`, `lander-night-double-click`, `lander-lifted`):** Keep only the two Blake Escarpment deployments (`BLE2018-384`, `BLE2019-705`), which carry `#2986` orientation corrections and have no Virginia double-clicks or lifted-lander hours. This drops `467` rows from other sites.
- **Species screen (`lander-other-animals`):** Keep only rows where `(recorder, recording[:8])` has `kind == "sperm"` in `days.csv`. This drops `2` `calm` rows at Blake Escarpment, leaving `5,988` rows (`762` `buzz`, `4,432` `calm`, `794` `silent`).
- **Two nearby recorders (`lander-blake-two`, `lander-zero-is-not-north`):** `BLE2018-384` and `BLE2019-705` stood ~281 m apart with overlapping 2019 dates and independent compass zeros. Never compare bearings across recorders; compute `B`-`C` angular separation strictly within one recorder and event, and combine both recorders into the same UTC date and consecutive-date stretch.
- **Track splits and local track IDs (`lander-local-track`, `lander-range-twice`):** Do not use `metres` or join track IDs across runs. To guard against one whale being split into two adjacent bearing tracks, the primary analysis requires circular angular separation `>= 20` degrees between `B` and `C` (with `>= 30` degrees and unfiltered `>= 0` degrees as sensitivity checks).
- **Hourly hum on `BLE2018-384` (`lander-hum`):** Include a `no-hum` sensitivity check excluding all `BLE2018-384` rows whose recording starts in minute 46 (`recording[11:13] == "46"`).
- **Bearing error autocorrelation (`lander-speed-error`):** Do not treat pairs, events, or adjacent days as independent; evaluate uncertainty strictly at the date-stretch level.
- **Unresolved coverage limits (`lander-slow-faint`, `lander-lost-slow-clicks`):** Both `B` and `C` must remain continuously detected in `[-95, -5]` s and `[5, 95]` s around `A`'s anchor. Click loudness and lost tracks are absent from `minutes.csv`, so selective dropout and future-click dependence remain explicit limitations; this is a retrospective comparison, not a real-time forecast.

## Exact data rules and unit definitions

All arithmetic for filtering, slopes, indicators, and hierarchical means uses exact rational arithmetic (`fractions.Fraction` parsed directly from CSV decimal strings) to eliminate floating-point boundary ambiguity.

1. **Row indexing and validation:** Index data rows of `minutes.csv` from `1` to `6457` in file order. For every row retained after the site and species screens, verify exact finite decimal parsing of `second`, `a`, `b`, `before`, and `after`; abort on malformed input.
2. **Date-stretch construction (before exclusions, copying [blake-reversals/plan.md](../blake-reversals/plan.md)):**
   - Extract UTC date `day = recording[:8]` (`YYYYMMDD`) from every row with `recorder in {"BLE2018-384", "BLE2019-705"}` before applying the `days.csv` species screen.
   - Sort all `37` unique Blake UTC dates chronologically.
   - Group consecutive dates separated by at most `gap = 1` calendar day into maximal stretches (`date_stretch`, `24` stretches total), labelled by each stretch's earliest `YYYYMMDD` date.
   - For the week-block sensitivity test, group the same `37` sorted dates using `gap = 7` calendar days (`14` stretches total).
3. **Event grouping:** Group retained Blake rows by the exact tuple of raw CSV strings:
   `event_key = (what, recorder, recording, second, a)`
   (For `buzz`, this maps 1-to-1 to the published `buzz` ID across all `354` Blake `buzz` events, with `both_say_buzz`, `a_stops`, and `first_heard` constant within each event.)
   Order rows inside each event by ascending 1-based CSV row index `row_id`.
4. **Qualifying neighbour pairs `(B, C)`:**
   For each event with rows `r_1, ..., r_m` (`row_id_1 < ... < row_id_m`), inspect all `m * (m - 1) / 2` ordered index pairs `(p, q)` with `1 <= p < q <= m`. Let `B = r_p` and `C = r_q`.
   Compute exact circular angular separation between neighbours:
   `raw_sep = abs(Fraction(B.b) - Fraction(C.b)) % 360`
   `sep_deg = min(raw_sep, 360 - raw_sep)`
   - **Primary threshold:** retain pair `(B, C)` iff `sep_deg >= 20`.
   - Metadata-only support counts under `sep_deg >= 20`:
     - `buzz`: `171` events, `367` pairs, `23` dates, `16` stretches (`both_say_buzz == "yes"`: `106` events, `236` pairs, `16` stretches).
     - `calm`: `493` events, `1,104` pairs, `20` dates, `14` stretches.
     - `silent`: `155` events, `478` pairs, `21` dates, `14` stretches.
     - Shared stretches present in both arms (`gap = 1`): `13` for `buzz` vs `calm`, `13` for `both_say_buzz == "yes"` vs `calm`, `13` for `silent` vs `calm`, and `13` for `buzz` vs `silent`.
5. **Per-neighbour and per-pair outcomes (strictly following [turn-to-hunter/check.py](../turn-to-hunter/check.py) and [blake-reversals/plan.md](../blake-reversals/plan.md)):**
   Positive bearing slopes point toward focal whale `A`. For each neighbour `i`:
   - `before_i = Fraction(row["before"])` (deg/min)
   - `after_i = Fraction(row["after"])` (deg/min)
   - `delta_i = after_i - before_i` (deg/min; positive = shifted toward `A`, negative = shifted away from `A`)
   - `rev_i = 1` if `before_i * after_i < 0` else `0` (zero `before` or zero `after` is `0`)
   For each qualifying pair `(B, C)`:
   - **Primary indicator `same_sign_delta(B, C)`:** `1` if `delta_B * delta_C > 0` (both shifted strictly toward `A` or both shifted strictly away from `A`), else `0`. Pairs where `delta_B == 0` or `delta_C == 0` are retained in the denominator and scored as `0` (their count is reported, and a zero-delta-excluded sensitivity check is also run).
   - **Secondary (a) `both_toward(B, C)`:** `1` if `delta_B > 0 and delta_C > 0`, else `0`. (Also report `both_away(B, C) = 1` if `delta_B < 0 and delta_C < 0` else `0`, noting `both_toward + both_away == same_sign_delta`.)
   - **Secondary (b) `both_rev(B, C)`:** `1` if `rev_B == 1 and rev_C == 1`, else `0`.
   - **Secondary (c) symmetric pairwise correlation `r_sym(delta_B, delta_C)`:** Because `(B, C)` is an unordered pair, compute the order-invariant double-entry Pearson correlation over a set of pairs `P`:
     `mu = sum_{p in P} (delta_B + delta_C) / (2 * |P|)`
     `var = sum_{p in P} ((delta_B - mu)^2 + (delta_C - mu)^2) / (2 * |P|)`
     `cov = sum_{p in P} (delta_B - mu) * (delta_C - mu) / |P|`
     `r_sym = cov / var` (0 if `var == 0`).
     Report `r_sym` for `buzz` vs `calm` both raw and with each `delta_i` clipped to `[-5, +5]` deg/min (guarding against extreme bearing-slope outliers noted in `turn-to-hunter.md`), evaluated over all pairs in the `n_shared` shared stretches (and also report all-stretch values for completeness).

## Hierarchical aggregation, primary contrasts, and controls

### 1. Hierarchical equal-stretch aggregation

For any pair-level metric `f(B, C)` and arm `arm`, aggregate in four exact unweighted steps:

1. **Event mean:** `E(e) = mean(f(B, C) for (B, C) in qualifying_pairs(e))`.
2. **UTC date mean:** `D(d) = mean(E(e) for qualifying events e on UTC date d)` (combining both Blake recorders on date `d`).
3. **Date-stretch mean:** `S(s) = mean(D(d) for qualifying dates d in date_stretch s)`.
4. **Paired stretch contrast (`arm1` vs `arm2`):** Restrict to the sorted list `U` of date stretches that have at least one qualifying pair in **both** `arm1` and `arm2`. Compute `diff(s) = S_arm1(s) - S_arm2(s)` for each `s in U`, and report the equal-stretch mean `Delta = mean(diff(s) for s in U)`.

### 2. Primary contrast A: `buzz` vs `calm` on `same_sign_delta`

Compute `Delta_bc = mean(S_buzz(s) - S_calm(s))` over the `n_shared = 13` shared date stretches (`sep_deg >= 20`, `gap = 1`).

### 3. Primary contrast B: Event-locked cross-event control (`buzz` vs cross-event pairs)

To separate synchronous reaction to a specific `buzz` event from shared-day drift:

- Partition all qualifying `buzz` events (`sep_deg >= 20`) into strata `(recorder, date_stretch)`.
- For each qualifying `buzz` event `e` in stratum `g`, let `V(e)` be all retained Blake `buzz` rows belonging to event `e`, and let `O(e)` be all rows in `V(e')` across all **other** qualifying `buzz` events `e' != e` in the **same** stratum `g`, sorted by ascending 1-based `row_id`.
- For each qualifying pair `(B, C)` in event `e` (`row_id_B < row_id_C`), define:
  - `cands_B = [o for o in O(e) if sep_deg(B, o) >= 20]`
  - `cands_C = [o for o in O(e) if sep_deg(C, o) >= 20]`
- Keep every **event-locked eligible** pair where both `cands_B` and `cands_C` are non-empty (metadata support: `364` of `367` pairs, `169` of `171` events, `14` of `16` stretches; only the two single-event stretches `20181125` and `20200414` drop out).
- **Exact symmetric cross-event expectation** for each eligible pair `(B, C)`:
  `null_exact(B, C) = (mean(same_sign_delta(B, o) for o in cands_B) + mean(same_sign_delta(C, o) for o in cands_C)) / 2`
  Aggregate `same_sign_delta(B, C)` and `null_exact(B, C)` hierarchically `pairs -> events -> dates -> stretches` over the `14` eligible stretches to obtain `S_buzz_el(s)`, `S_null_el(s)`, and `diff_el(s) = S_buzz_el(s) - S_null_el(s)`. The primary event-locked excess is `Delta_el = mean(diff_el(s))` across the `14` stretches.
- **Fixed-seed event-locked Monte Carlo shuffle (`M_shuf = 2,000`, `random.Random(2026123101)`):**
  Iterate over the `364` eligible pairs in canonical ascending order of `(event_key, row_id_B, row_id_C)`. In each replicate `m = 1..2000`, draw `c_star = rng.choice(cands_B)` and `b_star = rng.choice(cands_C)`, score `0.5 * (same_sign_delta(B, c_star) + same_sign_delta(C, b_star))`, aggregate hierarchically `pairs -> events -> dates -> stretches` over the `14` stretches, and record the equal-stretch mean `shuf_mean[m]`. Report the shuffle mean, 2.5% to 97.5% interval, and one-sided empirical p-value:
  `p_shuf = (1 + count(shuf_mean[m] >= obs_el_mean)) / (M_shuf + 1)`.

### 4. Uncertainty, calibration, and exact PRNG specification

- **Exact paired sign-flip test:** For any paired stretch contrast on `n <= 20` stretches `[d_0, ..., d_{n-1}]`, enumerate all `2^n` sign assignments `sigma_k in {-1, +1}` in exact `Fraction` arithmetic:
  - One-sided upper p-value: `p_flip_1s = count(sum(sigma_k * d_k) >= sum(d_k)) / 2^n`
  - Two-sided p-value: `p_flip_2s = count(abs(sum(sigma_k * d_k)) >= abs(sum(d_k))) / 2^n`
- **Paired stretch block bootstrap (`M = 10,000` replicates):**
  Given the sorted stretch list `U` of length `n` and exact stretch differences `d_0, ..., d_{n-1}`, initialize `rng = random.Random(seed)`. For each replicate `b = 1..10000`, draw `n` indices via `[rng.randrange(n) for _ in range(n)]` and compute the sample mean of `d`. Sort the `10,000` replicate means `xs[0..M-1]` and compute quantile `q in {0.025, 0.975}` by linear interpolation:
  `pos = q * (M - 1)`, `lo = floor(pos)`, `hi = ceil(pos)`, `val = xs[lo] + (pos - lo) * (xs[hi] - xs[lo])`.
- **Stretch-block bootstrap for `r_sym(buzz) - r_sym(calm)` (`M = 10,000`):**
  Resample the `13` shared stretches with replacement (`[rng.randrange(13) for _ in range(13)]`), pool all qualifying pairs from the drawn stretches separately in `buzz` and `calm`, and compute `r_sym(buzz_draw) - r_sym(calm_draw)`. (Skip any degenerate draw with zero variance in either arm and report valid draw count.)
- **Leave-one-stretch-out (LOSO):** For each stretch `s in U`, recompute the equal-stretch mean omitting `s`; report `[min(LOSO), max(LOSO)]`.
- **Fixed seeds (Python 3.11+ `random.Random` Mersenne Twister):**
  - `20261231`: primary `buzz - calm` (`same_sign_delta`)
  - `20261232`: primary event-locked `buzz - cross_event` (`same_sign_delta`)
  - `20261233`: secondary `both_toward` (`buzz - calm`)
  - `20261234`: secondary `both_away` (`buzz - calm`)
  - `20261235`: secondary `both_rev` (`buzz - calm`)
  - `20261236`: secondary `both_say_buzz == "yes"` vs `calm` (`same_sign_delta`)
  - `20261237`: control `silent - calm` (`same_sign_delta`)
  - `20261238`: secondary `buzz - silent` (`same_sign_delta`)
  - `20261239`: sensitivity `sep_deg >= 30` (`buzz - calm`)
  - `20261240`: sensitivity `sep_deg >= 0` (`buzz - calm`)
  - `20261241`: sensitivity `gap <= 7` days (`buzz - calm`)
  - `20261242`: sensitivity `no-hum` (`buzz - calm`)
  - `20261243`: sensitivity zero-delta excluded (`buzz - calm`)
  - `20261244`: secondary raw `r_sym(buzz) - r_sym(calm)` (shared stretches)
  - `20261245`: secondary clipped `[-5, +5]` `r_sym(buzz) - r_sym(calm)` (shared stretches)
  - `2026123101`: event-locked Monte Carlo shuffle (`M_shuf = 2,000`)

### 5. Secondary and sensitivity analyses (no vote in the verdict except `both_say_buzz` and `silent` where stated below)

Report full paired-stretch estimates, 95% bootstrap CIs, exact sign-flip p-values, and LOSO ranges for:

- **(a)** `both_toward` and `both_away` (`buzz` vs `calm`).
- **(b)** `both_rev` (`buzz` vs `calm`).
- **(c)** `r_sym(delta_B, delta_C)` (`buzz` vs `calm`, raw and clipped to `[-5, +5]` deg/min).
- **(d)** Firm buzzes (`both_say_buzz == "yes"`) vs `calm` on `same_sign_delta`.
- **(e)** Pause controls: `silent` vs `calm` and `buzz` vs `silent` on `same_sign_delta`.
- **(f)** Sensitivity analyses on `same_sign_delta` (`buzz` vs `calm`): `sep_deg >= 30`, `sep_deg >= 0`, 7-day stretch grouping (`gap <= 7`), `no-hum` exclusion (`BLE2018-384` files starting at minute `46` dropped from both arms), zero-delta exclusion (drop pairs with `delta_B == 0` or `delta_C == 0`), and unpaired all-stretches mean difference (`16` `buzz` stretches vs `14` `calm` stretches).
- **(g)** Full per-stretch table for `buzz`, `calm`, `silent`, and `cross_event` null, plus LOSO ranges.

## Frozen verdict rule (`PASS` / `FAIL` / `UNRESOLVED`)

Evaluate strictly on the primary threshold (`sep_deg >= 20`, `gap = 1`, `same_sign_delta`):

1. **Support gate:** Require `n_shared >= 10` (`buzz` vs `calm`), `n_el >= 10` (event-locked `buzz` stretches), and `n_firm_shared >= 10` (`both_say_buzz == "yes"` vs `calm`). If any falls below `10`, verdict is **`UNRESOLVED`**.
2. **`PASS`** (buzz-locked pairwise coordination observed in this dataset; still exploratory and requiring independent encounters for biological confirmation) iff **all five** gates pass:
   - **G1 (`buzz` vs `calm`):** `Delta_bc >= +0.05` (`+5.0` pp), bootstrap 95% CI lower bound `> 0`, and exact one-sided sign-flip `p_flip_1s <= 0.05`.
   - **G2 (event-locked specificity):** `Delta_el >= +0.05` (`+5.0` pp), bootstrap 95% CI lower bound `> 0`, and Monte Carlo event-shuffle one-sided `p_shuf <= 0.05`.
   - **G3 (confirmed buzzes):** `Delta_firm > 0` for `both_say_buzz == "yes"` vs `calm`.
   - **G4 (LOSO stability):** `min(LOSO(Delta_bc)) > 0` and `min(LOSO(Delta_el)) > 0`.
   - **G5 (exceeds silent pauses):** `Delta_bc > Delta_sc` (where `Delta_sc` is the paired stretch mean of `silent - calm`).
3. **`FAIL`** (predicted buzz-locked pairwise coordination rejected on these tracks) iff the support gate holds, `PASS` fails, **and** at least one primary 95% bootstrap upper bound lies below `+0.20` (`+20.0` pp), i.e., `CI95_hi(Delta_bc) < +0.20` or `CI95_hi(Delta_el) < +0.20`.
4. **`UNRESOLVED`** otherwise (neither passing nor ruling out a `+20.0` pp coordinated shift in either primary contrast).

## Planned replay and independent verification

After freezing this plan in commit 1, implement two completely independent Python 3.11+ standard-library scripts:

- `python3 -I experiments/buzz-pair-coordination/analyze.py` (verifies SHA-256 checksums, computes every table, and writes `summary.txt`)
- `python3 -I experiments/buzz-pair-coordination/recount.py` (independent clean-room implementation written solely from this `plan.md`, without importing `analyze.py`, verifying exact agreement on all counts, rates, intervals, p-values, and verdict against `summary.txt`)
