# Plan: Upper-Tail and Reacting-Minority Audit of Air-Gun Responses in T-2565

Written on 31 December 2026 before computing any quantiles, upper-tail exceedance shares, minority mixtures, station tails, or bootstrap/permutation distributions on the T-2565 score tables.

- **Parent finding:** [T-2565](../../discoveries/air-guns.md) ([plan](../air-gun-pause/plan.md), [score](../air-gun-pause/score.txt), [limits](../air-gun-pause/limits.txt)).
- **Source:** [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) (JASCO Applied Sciences ESRF recordings off eastern Canada, 2015 to 2017, test stations `stn13`, `stn15`, `stn17`, `stn19`), accessed solely through the published offline score tables committed in `experiments/air-gun-pause/scores/`.
- **Known-faults check:** Checked [known-faults.csv](../../tools/known-faults.csv) (`sha256: ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049`): 0 rows reference `S2184E`, `T-2565`, or `air-gun-pause`.
- **Pre-freeze data exposure:** Before freezing this plan, we read only the published T-2565 summaries (`score.txt`, `limits.txt`, `counts.txt`), T-2565 code (`air_gun_pause.py`, `replay.py`, `limits.py`, `rule.py`, `air_gun_beat.py`), `tools/known-faults.csv`, and file-level metadata (SHA-256 checksums, column headers, row counts, filename uniqueness, and row 0 of each `.csv.gz`). Because the T-2565 cohort means were already public, this is a pre-specified secondary distributional reanalysis of T-2565, not an independent biological sample. Any positive finding would require confirmation on independent deployments.

---

## 1. Scientific Question and Design

T-2565 established that, **on average** across 7,965 eleven-minute recordings (48 calendar weeks) in which a hunting sperm whale kept clicking during periodic seismic air-gun shooting, the whales did not shift their click rhythm by 8 ms (or 5 ms) after every shot and did not pause for 1.5 to 5 s after 1 shot in 20 (or 1 shot in 25). T-2565 explicitly noted as a limit: *"An average. A few whales that react, or a reaction at one station only, can be missed."*

This study asks two pre-specified questions on the pinned T-2565 score tables:

1. **Upper-tail excess (`heard` vs `deaf`):** Do recordings of whales that heard shots (`heard`) exhibit excess positive mass in the upper tail (`Q90`, `Q95`, and the share exceeding the `deaf` 95th percentile `E95`; with `Q99` secondary) relative to control recordings of whales laid into real shot sound (`deaf`)?
2. **Reacting-minority exclusion curve (`p*`):** If only a fraction `p` of recordings (`p in {0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00}`) carried the T-2565 planted reaction (8 ms delay after every shot, or a 1.5 to 5 s pause after 1 shot in 20), which minority fractions `p` are excluded by the T-2565 rule (`> 2.24` week-clustered standard errors), which smaller fractions remain open, and how does the sensitivity of the **mean** compare against upper-tail statistics (`Q90`, `Q95`, `E95`)?

### Study Elements

- **Acoustic distinction:** Seismic air-gun shot trains (40 to 160 Hz, 6 to 16 s period, >= 20 shots) present in `heard` recordings versus control `deaf` click trains recorded without shots and overlaid onto real shot-bearing recordings without whales. Primary clean cohort requires click-band shot leakage `leak <= 0.1 dB`.
- **Subject and behavior:** Hunting sperm whales that kept clicking (2 to 3.8 kHz click chains, >= 100 click intervals spanning >= 20 shots within an 11-minute recording).
- **Per-recording outcomes:**
  - **Delay score (`d`):** Cycle-phase modulation of inter-click intervals across 24 parts of the shot cycle minus eight neighbouring shot intervals (`k in {-5, -4, -3, -2, +2, +3, +4, +5}`). Stored in the tables as `(s0, s1)` where `s0 = d * w` and `s1 = w` (thousands of intervals, `w > 0`), so `d = s0 / s1`.
  - **Pause score (`p_score`):** Phase clustering of 1.5 to 10 s pauses (> 2.5x local median interval) minus the same eight neighbouring intervals. Stored as `(s2, s3)` where `s2 = p_score` (weight `1.0`) and `s3 = n_pauses` (`p_score = 0.0` when `n_pauses < 2`).
- **Expected direction:** Under a reacting minority, both `delay` and `pause` reactions shift scores **upward** (positive right tail), as confirmed by the positive planted-reaction deltas in T-2565.
- **Unit of observation and clustering:** Individual recording (`heard`) or whale-stage pair (`deaf`) is the scoring unit; **calendar week** (`date.toordinal() // 7`, Sunday-based, pooled across all four stations simultaneously and across both shot week and donor-whale week of `deaf` pairs) is the clustering unit for all standard errors, leave-one-week-out (LOWO) checks, and resampling controls.
- **Strongest competing explanations:**
  - *For a positive upper-tail contrast:* Differences in sampling variance or sparsity between `heard` and `deaf` (for example, shorter click trains with smaller interval weight `w` inflate delay-score spread symmetrically, or higher rates of `n_pauses >= 2` widen the pause distribution), sub-threshold click-band leakage (`<= 0.1 dB`), or a single outlier week/station. We directly test these with symmetric lower-tail controls (`Q05`, `Q10`), interval-weighted delay quantiles, active-pause (`n_pauses >= 2`) diagnostics, station consistency, and 48-week LOWO bounds.
  - *For a null result:* Whales that stopped clicking for > 10 s or left are absent from these recordings; single non-repeating responses or responses whose arrival phase drifts by > 1.2 s are attenuated; and a reacting minority smaller than the excluded bound `p*` remains unexcluded.

---

## 2. Pinned Inputs and Checksums

All analyses are strictly offline and use Python 3.11+ standard library only (`csv`, `gzip`, `hashlib`, `math`, `random`, `pathlib`, `argparse`, `collections`). Every run verifies exact SHA-256 digests of all 10 files below before scoring:

| File (relative to repo root) | Data rows | SHA-256 |
| --- | ---: | --- |
| `experiments/air-gun-pause/scores/heard-stn13.csv.gz` | 1,147 | `64c1dbcfd53be76f27ca73c55f6f89755ed8dc9e1e1536b2af11b1bbd7509999` |
| `experiments/air-gun-pause/scores/heard-stn15.csv.gz` | 4,126 | `40ba2293e971f345ea380602b158212a9c18564eccacf12b7ab42f83ab2813ac` |
| `experiments/air-gun-pause/scores/heard-stn17.csv.gz` | 3,381 | `8b06e817b37c01b5e318a87a5f881c1235da47888b7219cd69fa95eecede6638` |
| `experiments/air-gun-pause/scores/heard-stn19.csv.gz` | 7,651 | `a016ec68575eb1c0593bda3fb284936ce0d950bc1d3bef60a0673cb20ae1540d` |
| `experiments/air-gun-pause/scores/deaf.csv.gz` | 10,000 | `db8192fd8ac8a978f95680fb1eae7b908af09f45cf22b70b323b843b5321a519` |
| `experiments/air-gun-pause/scores/planted/stn13.csv.gz` | 557 | `5029d8a46a657314800fb0cf4f6159c6f257dfb0bd94abbdaf3adc5cf5ad1d5f` |
| `experiments/air-gun-pause/scores/planted/stn15.csv.gz` | 2,002 | `501d61d0267f8da67d32bb1afac669bc2a4dc0d49a8e115cd7e6d2d028dd81ec` |
| `experiments/air-gun-pause/scores/planted/stn17.csv.gz` | 1,977 | `98c43f5cd792cef0a8e901b0f7e9fee93081d90db7ebca4e51c28e473fbd7596` |
| `experiments/air-gun-pause/scores/planted/stn19.csv.gz` | 3,429 | `be98c96d4154db2f12c3d3b87539f70a2b3ea55e8c1fea757f7f696f4d635bb5` |
| `tools/known-faults.csv` | 122 | `ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049` |

`experiments/air-gun-pause/sound.csv` is a 14-row spot-check manifest of raw FLAC URLs and is not needed here because shot loudness (`loud`, dB) is stored directly in every row of `scores/heard-stn*.csv.gz` and `scores/deaf.csv.gz`.

---

## 3. Exact Parsing, Eligibility, and Score Definitions

Copied directly from [air_gun_pause.py](../air-gun-pause/air_gun_pause.py), [replay.py](../air-gun-pause/replay.py), and [limits.py](../air-gun-pause/limits.py):

1. **Row parsing:**
   - Read all four `heard-stn*.csv.gz` files and `deaf.csv.gz` via `csv.DictReader`.
   - Columns: `file`, `station`, `weeks` (space-separated integers: 1 integer for `heard`, 2 integers `[week_shot, week_whale]` for `deaf`), `leak` (float, dB), `loud` (float, dB), `as it was`, `later` (8 ms delay planted), `pauses` (1-in-20 pause planted).
   - Each score cell splits on `|` into draws (`1` draw for `as it was`, `2` draws for `heard` planted columns, `1` draw for `deaf` planted columns). Each draw trims whitespace; if empty, it parses as `None`; otherwise it parses as 4 floats `[s0, s1, s2, s3]`.
   - Read all four `scores/planted/stn*.csv.gz` files (`csv.DictReader`), keyed by `file`. Columns after `file` are the 7 smaller planted sizes:
     - `3 ms later after every shot`, `4 ms later after every shot`, `5 ms later after every shot`, `6 ms later after every shot`
     - `a pause after 1 shot in 40`, `a pause after 1 shot in 30`, `a pause after 1 shot in 25`
     Each cell splits on `|` into 2 draws of the same 4-float-or-`None` format.
2. **Primary clean eligibility:**
   - A row is **quiet** iff `leak <= 0.1` (`LEAK = 0.1`).
   - A row is **eligible** (scored in the primary cohort) iff `leak <= 0.1` AND `as it was` draw 0 is not `None` (with `s1 > 0`).
   - Sort eligible `heard` rows strictly ascending by `file`, and eligible `deaf` rows strictly ascending by `file`. Verify exact 1-to-1 key match between eligible `heard` files and `scores/planted/stn*.csv.gz` files (`7,965` rows expected).
3. **Louder-half threshold (`L_med`):**
   - Exactly matching `air_gun_pause.py` line 502: compute `L_med` as the linear-interpolation median (Section 4.2, `q = 0.5`) of `loud` across **all** quiet `heard` rows (`leak <= 0.1`, including rows whose `as it was` is `None`).
   - The **louder half** subset consists of eligible `heard` and eligible `deaf` rows with `loud >= L_med`.
4. **Click-band leakage subset (secondary, non-verdict):**
   - Rows with `leak > 0.1` and non-empty `as it was` draw 0, sorted ascending by `file`.
5. **Per-recording score extraction for an eligible row:**
   - Let `[s0, s1, s2, s3]` be `as it was` draw 0.
   - **Delay:** weighted numerator `v_d = s0`, interval weight `w_d = s1`, per-recording score `d = s0 / s1`.
   - **Pause:** score `p_score = s2`, weight `w_p = 1.0`, pause count `n_p = int(round(s3))`.
   - **Planted reaction draw `s` (draw `m in {0, 1}` for `heard`, draw `0` for `deaf`):**
     - For **delay**:
       - If `s is not None`: `d_plant = s[0] / s[1]`, weighted added delta `dv_d = s[0] * (w_d / s[1]) - v_d`, per-recording delta `delta_d = d_plant - d`.
       - If `s is None` (whale not re-found after planting): `d_plant = d`, `dv_d = 0.0`, `delta_d = 0.0` (exact T-2565 "a lost one counts as zero" rule).
     - For **pause**:
       - If `s is not None`: `p_plant = s[2]`, added delta `dv_p = s[2] - p_score`, `delta_p = dv_p`.
       - If `s is None`: `p_plant = p_score`, `dv_p = 0.0`, `delta_p = 0.0`.

---

## 4. Exact Statistical Formulas

### 4.1 Leave-One-Week-Out (LOWO) Jackknife (Exact T-2565 Method)

Copied from [air_gun_beat.py](../air-gun-beat/air_gun_beat.py) (`contrast`):

- Given any functional `T` evaluated on a collection of groups of tagged items (each item carries `weeks_tuple`, length 1 for `heard` or length 2 for `deaf`):
  - Let `W = sorted(union of all week integers appearing in any item across the groups in the contrast)` and `n_w = len(W)`.
  - Compute the full-sample value `theta = T(all groups)`.
  - For each week `wk in W`, remove from every group every item where `wk in set(item.weeks_tuple)` (a `deaf` row with `weeks[0] == weeks[1] == wk` is removed once), and recompute `theta_{-wk} = T(groups without wk)`.
  - Jackknife mean: `theta_bar = math.fsum(theta_{-wk} for wk in W) / n_w`.
  - Jackknife SE: `SE_jack = math.sqrt(((n_w - 1) / n_w) * math.fsum((theta_{-wk} - theta_bar) ** 2 for wk in W))`.
  - z-score: `z_jack = theta / max(SE_jack, 1e-12)` (for Section A T-2565 replay, use `max(SE_jack, 1e-9)` to match `air_gun_pause.py`).
  - LOWO range: `LOWO_min = min(theta_{-wk})`, `LOWO_max = max(theta_{-wk})`, and most influential week `wk_infl = argmax_{wk in W} abs(theta_{-wk} - theta)` (smallest `wk` on exact ties).

For weighted means (`T = sum_g factor_g * (fsum(v_g) / max(fsum(w_g), 1e-9))`), this formula is mathematically identical to `air_gun_beat.contrast`.

### 4.2 Unweighted Linear-Interpolation Quantile (R Type 7)

Given a non-empty list of real values `x` of length `n`:
- Sort ascending: `x_(0) <= x_(1) <= ... <= x_(n-1)`.
- For `q in (0, 1)`:
  - `pos = q * (n - 1)`
  - `lo = math.floor(pos)`, `hi = math.ceil(pos)`, `frac = pos - lo`
  - `Q(x; q) = x_(lo) + frac * (x_(hi) - x_(lo))`.

Used for all unweighted quantiles in Sections B, C2, C3, and D (`Q05`, `Q10`, `Q90`, `Q95`, `Q99`, and `L_med` at `q = 0.50`).

When rows carry non-negative integer multiplicities `m_i` (in the week-block bootstrap), the expanded multiset has size `N = sum(m_i)`, and `Q` is computed identically on the sorted expanded multiset (implemented without re-sorting by scanning the pre-sorted row order and locating indices `lo` and `hi` via cumulative `m_i`).

### 4.3 Continuous-Weight Midpoint Linear-Interpolation Quantile

Used for (i) the interval-weighted delay quantile diagnostic in Section D, and (ii) the exact deterministic 3-point minority-mixture CDF `mix_heard(p)` in Section C1 and C4:

- Given non-empty weighted items `(value, weight, sort_key)` with `weight > 0` (items with `weight == 0` are omitted):
  - Sort ascending by `(value, sort_key)` (keeping individual entries unmerged so mass points such as `p_score = 0.0` are not distorted).
  - Let `W_tot = math.fsum(w_i)` and cumulative weight before entry `k` be `cum_k = sum_{j < k} w_j`.
  - Midpoint probability of entry `k`: `c_k = (cum_k + 0.5 * w_k) / W_tot`.
  - For `q in (0, 1)`:
    - If `q <= c_0`, return `value_0`.
    - If `q >= c_{m-1}`, return `value_{m-1}`.
    - Otherwise locate the unique index `k` with `c_k <= q <= c_{k+1}` (taking the first such `k` if `c_k == c_{k+1}`) and return `value_k + ((q - c_k) / (c_{k+1} - c_k)) * (value_{k+1} - value_k)`.

### 4.4 Upper-Tail Exceedance Share (`E95`)

For any pair of score collections `(H, D)` (full data, jackknife deletion, bootstrap resample, or permutation):
- Compute threshold `tau(D) = Q(D; 0.95)` (using R Type 7 in Sections B, C2, C3, D; using the Section 4.3 midpoint quantile in Section C1/C4 so `heard` and `mix_heard(p)` share the exact same operator).
- `E95(H; tau) = (sum_{i in H} weight_i * I(x_i > tau)) / sum_{i in H} weight_i` (strict inequality `>`).
- `E95(D; tau) = (sum_{j in D} weight_j * I(y_j > tau)) / sum_{j in D} weight_j`.
- Contrast: `Delta_E95(H, D) = E95(H; tau(D)) - E95(D; tau(D))`.
- Recomputing `tau(D)` inside each jackknife deletion and bootstrap replicate propagates uncertainty in the estimated `deaf` threshold `tau`. Full-sample `tau_full = Q(D_full; 0.95)`, `E95(H_full; tau_full)`, and `E95(D_full; tau_full)` are reported explicitly.

---

## 5. Analysis Modules

### Module A: Exact T-2565 Replay

Reproduce from `scores/*.csv.gz` and `scores/planted/*.csv.gz` without importing T-2565 code:
1. Primary clean cohort (`leak <= 0.1`): `delay` and `pause` means, counts, week counts, largest-week share, all 7 contrasts (`heard over nothing`, `heard over deaf`, `planted adds more than shots over nothing`, `planted adds more than shots over deaf`, `planted adds`, `planted adds in deaf whales`, `deaf over nothing`), station-level `heard over deaf`, and T-2565 verdicts (`Z = 2.24`, `MIN_FILES = 500`, `MIN_WEEKS = 20`).
2. Louder half (`loud >= L_med`): same summary table.
3. Smaller planted reaction sizes from `scores/planted/` (`3, 4, 5, 6 ms` delay; `1-in-40, 1-in-30, 1-in-25` pause) plus `8 ms` and `1-in-20`, including worst single-week LOWO `z`, matching `limits.txt`.
4. Verification gate: every replayed mean and SE must agree with `experiments/air-gun-pause/score.txt` to within `0.00015` and every z-score to within `0.02`, and every `limits.txt` size must yield the identical `ruled out` / `NOT ruled out` status.

### Module B: Primary Upper-Tail Tests (`heard` vs `deaf`)

On the primary clean cohort (`leak <= 0.1`), for both `delay` (`d = s0 / s1`) and `pause` (`p_score = s2`):
- **6 primary upper-tail contrasts (`heard - deaf`):**
  - `delay`: `Delta_Q90`, `Delta_Q95`, `Delta_E95`
  - `pause`: `Delta_Q90`, `Delta_Q95`, `Delta_E95`
- **Secondary distributional contrasts (`heard - deaf`):**
  - `Delta_Q99` (extreme upper tail), `Delta_Q05` and `Delta_Q10` (symmetric lower-tail controls).
- For every contrast above, report:
  1. `heard` value, `deaf` value, difference `Delta = heard - deaf`.
  2. Two-way LOWO jackknife `SE_jack`, `z_jack`, `LOWO_min`, `LOWO_max`, and `wk_infl`.
  3. **Week-block bootstrap (`B = 2,000`, `random.Random(2026123101)`):**
     - Let `W_shot` be the sorted list of all `n_s` unique shot calendar weeks (`weeks[0]`) across eligible `heard` and eligible `deaf`.
     - For `b = 0, ..., 1999`: draw `n_s` week indices with replacement (`counts[rng.randrange(n_s)] += 1` repeated `n_s` times).
     - Each `heard` row receives multiplicity `counts[week_index(weeks[0])]`.
     - Each `deaf` row receives multiplicity `counts[week_index(weeks[0])]` (its shot-recording week, preserving shared survey-week covariance with `heard` and uniform expected weight `1.0` per row).
     - Compute all `delay` and `pause` contrasts (`Q90`, `Q95`, `Q99`, `E95`, `Q05`, `Q10`) on the same week draw `counts`.
     - Report bootstrap `SE_boot` (sample SD with `B - 1` denominator), 95% percentile CI `[Q(boot; 0.025), Q(boot; 0.975)]`, and one-sided empirical p-value `p_boot = (1 + count(boot_val <= 0.0)) / (B + 1)`.
     - Note: because `deaf` pairs also carry a donor-whale week `weeks[1]`, two-way LOWO jackknife `SE_jack` is the primary SE; `p_boot` provides an independent non-parametric check free of quantile-jackknife instability.

### Module C: Minority-Mixture Exclusion Curve (`p*`)

Test grid of reacting-minority fractions: `p in {0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00}`.

#### C1. Primary Exact Deterministic Recording-Level Mixture (8 ms delay, 1-in-20 pause)

For each eligible `heard` recording `i` (sorted ascending by `file`) and each fraction `p`, construct the exact 3-point recording-level mixture `mix_heard(p)`:
- Original score `y_i` with mixture share `(1 - p)`, `sort_key = (file_i, 0)`
- Planted draw 0 `y_{i,0}^{plant}` with mixture share `p / 2`, `sort_key = (file_i, 1)`
- Planted draw 1 `y_{i,1}^{plant}` with mixture share `p / 2`, `sort_key = (file_i, 2)`
All three entries inherit recording `i`'s week `(week_i,)`.

Evaluate four statistics for each reaction (`delay` 8 ms, `pause` 1-in-20) and each `p`:
1. **`mean`** (weighted by `w_i` for `delay`, `1.0` for `pause` — at `p = 1.00`, identically reproduces T-2565 `planted adds`):
   - `add(p) = mean(mix_heard(p)) - mean(heard)` (`= p * mean(adds)`).
   - `margin_zero(p) = add(p) - mean(heard)` (exclusion over 0).
   - `margin_deaf(p) = add(p) - (mean(heard) - mean(deaf))` (exclusion over `deaf`).
   - All three with exact two-way LOWO jackknife `SE_jack`, `z_jack`, and worst single-week LOWO `min_wk z_{-wk}`.
   - **T-2565 exclusion rule (`Z = 2.24`):** fraction `p` is **excluded by `mean`** iff `z_zero > 2.24` AND `z_deaf > 2.24` AND `z_add > 2.24` AND `z_heard_over_zero > -2.24`.
2. **`Q90` and `Q95`** (unweighted across recordings, using the Section 4.3 continuous-weight midpoint quantile for `mix_heard(p)`, `heard`, and `deaf` so `add(0) == 0` identically):
   - Because pure-noise upper quantiles are strictly positive rather than zero, `deaf` is the null baseline; we report both the pure planted lift `add(p) = Q_q(mix_heard(p)) - Q_q(heard)` (detectability over zero lift) and the exclusion margin over `deaf`:
     `margin_deaf(p) = [Q_q(mix_heard(p)) - Q_q(heard)] - [Q_q(heard) - Q_q(deaf)] = Q_q(mix_heard(p)) - 2 * Q_q(heard) + Q_q(deaf)`.
   - Compute exact two-way LOWO jackknife `SE_jack`, `z_jack`, and worst single-week LOWO `min_wk z_{-wk}`.
   - **T-2565 exclusion rule (`Z = 2.24`):** fraction `p` is **excluded by `Q_q`** iff `z_deaf > 2.24` AND `z_add > 2.24` AND `z(Q_q(heard) - Q_q(deaf)) > -2.24`.
3. **`E95`** (weighted exceedance share strictly above `tau(deaf) = Q_midpoint(deaf; 0.95)`):
   - `add(p) = E95(mix_heard(p); tau) - E95(heard; tau)`.
   - `margin_zero(p) = add(p) - (E95(heard; tau) - 0.05)` (over nominal 5% baseline).
   - `margin_deaf(p) = add(p) - (E95(heard; tau) - E95(deaf; tau))` (over empirical `deaf` exceedance).
   - **T-2565 exclusion rule (`Z = 2.24`):** fraction `p` is **excluded by `E95`** iff `z_zero > 2.24` AND `z_deaf > 2.24` AND `z_add > 2.24` AND `z(E95(heard) - E95(deaf)) > -2.24`.

For each reaction and each statistic (`mean`, `Q90`, `Q95`, `E95`), define the **smallest excluded minority fraction `p*`** as the smallest `p` in `{0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00}` such that every `p' >= p` in the grid is excluded (`NONE` if `p = 1.00` is not excluded). Also report `p*_lowo`, where every `p' >= p` additionally satisfies `min_wk z_{-wk} > 2.24` across all 48 single-week deletions.

#### C2. Finite-Sample Recording-Level Bernoulli(`p`) Monte Carlo Cross-Check (`R = 50`, `random.Random(2026123105)`)

For each score in `("delay", "pause")`, each `p in {0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00}`, and each `rep in range(50)`:
- Loop over eligible `heard` rows sorted ascending by `file`: draw `u = rng.random()` and `draw_idx = rng.randrange(2)`. If `u < p`, assign `y_{i,draw_idx}^{plant}`; else assign `y_i`.
- Compute unweighted R Type 7 `Q90`, `Q95`, `E95`, and T-2565 weighted `mean` exclusion `z_deaf` (two-way LOWO jackknife) and pass indicator under the Section C1 rule.
- Report median `z_deaf` and fraction of the 50 realizations excluded.

#### C3. Week-Clustered Reacting Minority Stress Test (`R = 50`, `random.Random(2026123106)`)

Tests the harder biological case where reactions occur in a minority `p` of **calendar weeks** (all recordings in active weeks react; 0% in inactive weeks) rather than evenly across all 48 weeks:
- Let `W_heard = sorted(unique weeks in eligible heard)` (`48` weeks).
- For each score in `("delay", "pause")`, each `p in {0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00}`:
  - `k_w = max(1, round(len(W_heard) * p))` (Python round-half-to-even: `5, 7, 10, 12, 17, 24, 48` weeks).
  - For `rep in range(50)`: copy `W_heard`, call `rng.shuffle(w_list)`, take `active = set(w_list[:k_w])`. Loop over eligible `heard` rows sorted ascending by `file`, draw `draw_idx = rng.randrange(2)`, assign `y_{i,draw_idx}^{plant}` if `weeks[0] in active` else `y_i`.
  - Compute two-way LOWO jackknife `z_deaf` and exclusion pass indicator for `mean`, `Q90`, `Q95`, `E95`.
  - Report median `z_deaf` and fraction of the 50 realizations excluded.

#### C4. Smaller Planted Effect Sizes (`scores/planted/`)

Repeat the exact C1 deterministic recording-level mixture (`p in {0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00}`) for four additional planted sizes from `scores/planted/`:
- Delay: `6 ms`, `5 ms`, `4 ms`
- Pause: `1-in-25`, `1-in-30`
Report `p*` for `mean`, `Q90`, `Q95`, and `E95` to map the joint `(effect size, minority fraction)` exclusion frontier.

### Module D: Secondary Strata, Covariate Diagnostics, and Calibrated Negative Controls

1. **By station (`stn13`, `stn15`, `stn17`, `stn19`):**
   - For each station and both scores (`delay`, `pause`), report counts (`n_heard`, `n_deaf`), `heard(stn) - deaf(all)` (matching T-2565) and `heard(stn) - deaf(stn)` for `mean`, `Q90`, `Q95`, and `E95`, with LOWO jackknife SE and `z_jack`.
2. **Louder half of shots (`loud >= L_med`):**
   - Full Module B upper-tail table (`Q90`, `Q95`, `Q99`, `E95`, `Q05`, `Q10`) with LOWO jackknife SE and week-block bootstrap (`B = 2,000`, `random.Random(2026123104)`), plus C1 minority-mixture exclusion `p*` for 8 ms delay and 1-in-20 pause.
3. **Click-band leakage cohort (`leak > 0.1 dB`, explicitly non-verdict):**
   - Report `Q90`, `Q95`, `E95` for `heard` vs `deaf` with LOWO jackknife SE to verify whether shot-leakage artifacts affect tails symmetrically between `heard` and `deaf`.
4. **Variance and covariate balance diagnostics:**
   - Compare `w_d` (thousands of intervals: mean, median, `Q10`, `Q90`) and active-pause share (`P(n_p >= 2)`) between `heard` and `deaf` in the primary clean cohort.
   - Report interval-weighted `Q90` and `Q95` (`heard - deaf`, Section 4.3 weighted by `w_d`) for `delay`, and active-pause-subset (`n_p >= 2`) `Q90` and `Q95` (`heard - deaf`) for `pause`, each with LOWO jackknife SE.
5. **Negative Control D1: Within-week `heard`/`deaf` block-swap permutation (`B_perm = 1,000`, `random.Random(2026123102)`):**
   - Let `W_shot = sorted(unique weeks[0] across eligible heard and deaf)`.
   - For `b = 0, ..., 999`: iterate `w in W_shot` ascending; draw `swap = (rng.random() < 0.5)`. If `swap`, assign week `w`'s `heard` rows to pseudo-`deaf` and week `w`'s `deaf` rows (`weeks[0] == w`) to pseudo-`heard`; else keep original labels.
   - Compute `Delta_Q90`, `Delta_Q95`, `Delta_E95` for `delay` and `pause` on each permutation.
   - Report permutation mean, SD, and one-sided p-value `p_perm = (1 + count(perm_val >= obs_val)) / (B_perm + 1)`.
6. **Negative Control D2: True-null `deaf`-vs-`deaf` week-split jackknife calibration (`B_split = 200`, `random.Random(2026123103)`):**
   - Let `W_deaf_shot = sorted(unique weeks[0] in eligible deaf)`, `k_half = len(W_deaf_shot) // 2`.
   - For `b = 0, ..., 199`: copy `W_deaf_shot`, call `rng.shuffle(perm_w)`, let `group_a = set(perm_w[:k_half])`. Label `deaf` rows with `weeks[0] in group_a` as pseudo-`heard` and remaining `deaf` rows as pseudo-`deaf`.
   - Compute exact two-way LOWO jackknife `z_jack` (over the union of all weeks in `deaf`) for `Delta_Q90`, `Delta_Q95`, `Delta_E95` on `delay` and `pause`.
   - Report mean `z_jack`, SD of `z_jack`, empirical false-positive rate `share(z_jack > 2.24)`, and `share(z_jack > 2.64)`.

---

## 6. Pre-Registered Verdict Rule

### Primary Upper-Tail Verdict (`TAIL_EXCESS_FOUND` / `NO_TAIL_EXCESS` / `UNRESOLVED`)

Evaluated strictly on the 6 primary upper-tail contrasts (`heard - deaf` for `Q90`, `Q95`, `E95` across `delay` and `pause` in the primary `leak <= 0.1 dB` cohort):

- **`TAIL_EXCESS_FOUND`** iff **at least one** of the 6 primary contrasts satisfies ALL FIVE gates:
  1. `z_jack > 2.64` (Bonferroni-adjusted one-sided alpha = `0.025 / 6 = 0.00417`),
  2. Week-block bootstrap `p_boot < 0.00417` (`<= 8` of `2,000` bootstrap replicates `<= 0`),
  3. Week-swap permutation `p_perm < 0.00417` (`<= 4` of `1,000` permutations `>= obs`),
  4. Station consistency: positive point contrast (`heard(stn) - deaf(all) > 0`) at >= 3 of the 4 stations (`stn13`, `stn15`, `stn17`, `stn19`),
  5. Leave-one-week-out stability AND right-tail asymmetry: `LOWO_min > 0` across all 48 weeks, AND the right-tail shift exceeds any opposing lower-tail expansion (`Delta_Q95 > abs(min(0.0, Delta_Q05))` for `Q95`/`E95`, or `Delta_Q90 > abs(min(0.0, Delta_Q10))` for `Q90`).
- **`NO_TAIL_EXCESS`** iff:
  1. Zero of the 6 primary contrasts satisfy `TAIL_EXCESS_FOUND`, AND
  2. Zero of the 6 primary contrasts satisfy the nominal unadjusted T-2565 joint screen (`z_jack > 2.24` AND `p_boot < 0.0125`), AND
  3. Power check passes: at `p = 1.00` in Module C1, at least one upper-tail statistic (`Q90`, `Q95`, or `E95`) excludes the full planted reaction (`margin_deaf > 2.24 SE_jack` AND `add > 2.24 SE_jack`) for **both** `delay` (8 ms) and `pause` (1-in-20).
- **`UNRESOLVED`** otherwise (for example, a nominal signal passes `z_jack > 2.24` and `p_boot < 0.0125` without passing all five `TAIL_EXCESS_FOUND` gates, or the upper-tail power check fails at `p = 1.00`).

### Minority-Mixture Exclusion Reporting

Independently of the upper-tail verdict, report for each reaction (8 ms delay, 1-in-20 pause) and each statistic (`mean`, `Q90`, `Q95`, `E95`):
- The smallest excluded minority fraction `p*` on `{0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00}` (and LOWO-stable `p*_lowo`),
- Explicitly stating which reacting-minority fractions (`p >= p*`) the T-2565 data exclude and which smaller fractions (`p < p*`) remain open,
- Alongside the Monte Carlo recording-level (C2) and week-clustered (C3) stress tests.

---

## 7. Planned Deliverables and Independent Verification

After freezing this plan in commit `C1` (never modifying `plan.md` thereafter), commit `C2` will add:

1. `experiments/air-gun-minority-tail/analyze.py`: stdlib Python 3.11+ script verifying all 10 SHA-256 checksums, running Modules A through D, supporting `--no-write` (verifies byte-for-byte identity against `summary.txt`), and writing `summary.txt`.
2. `experiments/air-gun-minority-tail/recount.py`: independent stdlib Python 3.11+ verifier with **zero imports from `analyze.py`**, recomputing every module from raw `.csv.gz` inputs and checking 100% of every data line in `summary.txt` without skips (`RECOUNT PASS`).
3. `experiments/air-gun-minority-tail/summary.txt`: machine-readable key-value / structured table output containing every metric specified in Modules A through D and the final verdict.
4. `experiments/air-gun-minority-tail/results.md`: plain, non-causal summary of the verdict, exact numbers, minority exclusion bounds, limits, and exact offline replay commands.
5. One entry in `experiments/README.md` pointing to the plan, results, and replay commands.
