# Mid-water three-ear recovery on FRAM F5-17 (T-4438, Wave 1 + Wave 2 blind tests)

**Verdict: Wave 2 primary `FAIL` against pre-registered Gates 1 and 2 (`a68a22891a`), secondary sensitivity `PARTIAL`. Real `3-ear` solutions beat both time-jitter and cross-file swap nulls across windows (`15/499` vs `0/499`), spaced files (`10/151` files `>= 6.01 h` apart, `p = 9.77e-4`), UTC dates (`9/93` active dates, `p = 1.95e-3`), and Wave 2 excluding all `120` Wave 1 manifest UTC dates (`11/324` windows on `7/57` active dates, `p = 7.81e-3`). However, primary fell short of the frozen `>= 20`-window floor (`15` vs `20`) and the physical bottom-ceiling cliff (`Zone B / Zone C = 3 / 0`, `p = 0.217`) remained underpowered.**

- **Accountable owner:** `@kirill-developer` (scripted execution and checks with Antigravity).
- **Plans (frozen before downloading any audio):** Wave 1 [plan.md](../../experiments/midwater-three-ears/plan.md) (`b2dd7f7ba5`) · Wave 2 addendum [plan.md §6](../../experiments/midwater-three-ears/plan.md#6-pre-registered-wave-2-addendum-active-season-powered-replication) (`a68a22891a`).
- **Wave 1 artifacts (untouched windows/manifest):** [manifest.csv](../../experiments/midwater-three-ears/manifest.csv) · [test_windows.csv](../../experiments/midwater-three-ears/test_windows.csv) · [results.txt](../../experiments/midwater-three-ears/results.txt) · [score.py](../../experiments/midwater-three-ears/score.py).
- **Wave 2 artifacts:** [manifest_wave2.csv](../../experiments/midwater-three-ears/manifest_wave2.csv) · [test_windows_wave2.csv](../../experiments/midwater-three-ears/test_windows_wave2.csv) · [results_wave2.txt](../../experiments/midwater-three-ears/results_wave2.txt) · [score_wave2.py](../../experiments/midwater-three-ears/score_wave2.py).
- **Decisive audio SHA-256 pins (`23/23` primary + secondary hit files):** [decisive_recordings.sha256](../../experiments/midwater-three-ears/decisive_recordings.sha256).
- **Independent verification:** [recount.py](../../experiments/midwater-three-ears/recount.py) (standard library only, verifies both waves, UTC-date overlap, Wave-1-date-excluded checks, and SHA-256 pin coverage).
- **Source:** [S-FRAM-F517](../../SOURCES.md#s-fram-f517-fram-strait-mid-water-mooring-f5-17) (`doi:10.1594/PANGAEA.956286`, `48 kHz / 24-bit`, `z_s = 808 m`, `H = 2,100 m`, `c = 1,475 m/s`), completely untouched prior to this branch.
- **Progress bar:** No change (`assets/progress.json` untouched).

## Closest results & why this test differs

- [T-3786](../../discoveries/echo-ears.md) (`#3786`, @Tenischev) used surface echoes on **seafloor** arrays as extra virtual ears (`3 mics -> 6 ears`). On a seafloor hydrophone, the bottom bounce merges into the direct click (`0 ms`).
- [T-3412](../../discoveries/dual-viewpoint-ipi.md) (`#3412`, @rskvazh) tracked `(direct, surface)` delay lines on single seafloor hydrophones across two oceans for IPI agreement.
- [T-2591](echo-image-constraint.md) (`#2591`, @eugeneasib) noted that *"no joint bottom and surface return was verified here."*

Moving the hydrophone into the **water column** (`z_s = 808 m` over `H = 2,100 m`) separates both boundaries (`2 z_s / c = 1,095.6 ms`, `2(H - z_s) / c = 1,751.9 ms`), yielding **two independent delay equations for two unknowns `(r, z_w)`** on a single channel, plus a built-in unphysical control band beyond the seafloor ceiling (`Zone B [1120, 1752] ms` vs `Zone C [1780, 2200] ms`, `p0 = 632 / 1052 = 0.6008`).

## Side-by-side Wave 1 & Wave 2 blind test results

All `120` Wave 1 files (`12` months, `120` UTC dates) and all `420` filename-disjoint Wave 2 files (`6` active months, `161` UTC dates, `0` filename overlap, minimum UTC gap `6.01 h`) decoded with `0` errors. **Date overlap & eligible-donor swap disclosures:** `manifest.csv` and `manifest_wave2.csv` share **`60` UTC dates**, and two Wave 2 primary hit files fall on `2016-11-12` (`20161112-001839.flac` and `20161112-204959.flac`), giving `10/151` spaced files vs **`9/93` active UTC dates**. On Wave 1, two pairs of active files sit `< 24 h` apart across midnight (`2016-08-31/09-01`, `10.0 min` apart, non-hit; and `2016-10-31/11-01`, `10.5 min` apart, `3 + 1 = 4` primary hits), yielding `24` `< 24 h` clusters from `26` active files. In the `W2 excl. W1 dates` rows below, `swap` was recomputed **strictly from eligible non-Wave-1-date donor files** (`excl_w1_swap_*` columns in `test_windows_wave2.csv`, `0/324` Wave-1-date donors; the earlier pre-filter swap drew donors from Wave 1 dates for `104/324` retained windows), while keeping the original full-wave scores intact.

| Sample & threshold | Active wins (files; dates) | Real `1e` | Real `rz` (months) | Jitter `1e` / `rz` (`p`) | Swap `1e` / `rz` (`p`) | Spaced files `real` vs `jit` / `swap` (`p`) | UTC dates `real` vs `jit` / `swap` (`p`) | Zone B / C (`p`) | Adj. cont. vs xfile | Bound `r>=19.99 km` | Gate 1 / 2 | Verdict |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- | ---: | :---: | --- |
| **W1 Primary (`z>=7.5`)** | 84 (26f; 26d) | 25 (29.8%) | **6 (7.1%, 3 m)** | 0 / 0 (`0.0156`) | 1 / 0 (`0.0156`) | 4/26 vs 0 / 0 (`0.0625`) | 4/26 vs 0 / 0 (`0.0625`) | 0 / 0 (`1.000`) | 1/6 vs 0/12 | 0/6 | FAIL / FAIL | `FAIL/UNDERPOWERED` |
| W1 Secondary (`z>=6.5`) | 84 (26f; 26d) | 29 (34.5%) | 7 (8.3%, 4 m) | 1 / 0 (`0.0078`) | 1 / 0 (`0.0078`) | 5/26 vs 0 / 0 (`0.0312`) | 5/26 vs 0 / 0 (`0.0312`) | 1 / 0 (`0.601`) | 1/7 vs 0/18 | 1/7 | FAIL / FAIL | `FAIL/UNDERPOWERED` |
| **W2 Primary (`z>=7.5`)** | 499 (151f; 93d) | 138 (27.7%) | **15 (3.0%, 5 m)** | 2 / 0 (`3.05e-5`) | 1 / 0 (`3.05e-5`) | **10/151 vs 0 / 0 (`9.77e-4`)** | **9/93 vs 0 / 0 (`1.95e-3`)** | 3 / 0 (`0.217`) | **4/15 vs 1/97** | 1/15 | **FAIL / FAIL** | **`FAIL`** |
| W2 Secondary (`z>=6.5`) | 499 (151f; 93d) | 175 (35.1%) | 24 (4.8%, 6 m) | 18 / 1 (`7.75e-7`) | 7 / 0 (`5.96e-8`) | 18/151 vs 1 (`7.63e-6`) / 0 (`3.82e-6`) | 15/93 vs 1 (`6.10e-5`) / 0 (`3.05e-5`) | 7 / 2 (`0.233`) | 4/24 vs 7/267 | 1/24 | PASS / FAIL | `PARTIAL` |
| **W2 excl. W1 dates Pri** | 324 (96f; 57d) | 89 (27.5%) | **11 (3.4%, 4 m)** | 2 / 0 (`4.88e-4`) | 1 / 0 (`4.88e-4`)* | 8/96 vs 0 / 0 (`3.91e-3`)* | **7/57 vs 0 / 0 (`7.81e-3`)*** | 3 / 0 (`0.217`) | 3/11 vs 0/49 | 1/11 | FAIL / FAIL | `FAIL/UNDERPOWERED` |
| W2 excl. W1 dates Sec | 324 (96f; 57d) | 108 (33.3%) | 16 (4.9%, 5 m) | 10 / 1 (`1.37e-4`) | 4 / 0 (`1.53e-5`)* | 13/96 vs 1 (`2.44e-4`) / 0 (`1.22e-4`)* | 10/57 vs 1 (`1.95e-3`) / 0 (`9.77e-4`)* | 4 / 1 (`0.338`) | 3/16 vs 4/114 | 1/16 | FAIL / FAIL | `FAIL/UNDERPOWERED` |
| *Pooled W1+W2 Pri (desc.)* | *583 (177f; 99d)* | *163 (28.0%)* | *21 (3.6%, 5 m)* | *2 / 0 (`4.77e-7`)* | *2 / 0 (`4.77e-7`)* | *14/177 vs 0 / 0 (`6.10e-5`)* | *13/99 vs 0 / 0 (`1.22e-4`)* | *3 / 0 (`0.217`)* | *5/21 vs 6/199* | *1/21* | *PASS / FAIL* | *`PARTIAL` (desc.)* |
| *Pooled W1+W2 Sec (desc.)* | *583 (177f; 99d)* | *204 (35.0%)* | *31 (5.3%, 6 m)* | *19 / 1 (`7.68e-9`)* | *8 / 0 (`4.66e-10`)* | *23/177 vs 1 (`2.38e-7`) / 0 (`1.19e-7`)* | *18/99 vs 1 (`7.63e-6`) / 0 (`3.82e-6`)* | *8 / 2 (`0.169`)* | *5/31 vs 13/453* | *2/31* | *PASS / FAIL* | *`PARTIAL` (desc.)* |

*\*`W2 excl. W1 dates` swap columns (`excl_w1_swap_*`) use **only** eligible non-Wave-1-date donor files (`0/324` Wave-1-date donors; verified `324/324` exact parity with original real scores). Note: Pooled `W1+W2` rows are descriptive only and do not override the pre-registered Wave 2 verdict.*

- **Wave 1 `< 24 h` midnight-cluster grouping:** Grouping the two `< 24 h` cross-midnight file pairs (`2016-08-31/09-01`, `10.0 min` apart, non-hit; `2016-10-31/11-01`, `10.5 min` apart, `3 + 1 = 4` hits) reduces `26` active files/dates to `24` clusters: Primary `3/24` vs `0/24` jitter and `0/24` swap (`p = 0.125`); Secondary `4/24` vs `0/24` jitter and `0/24` swap (`p = 0.0625`).

- **LOMO minimums:** Wave 2 Primary excess `10` (ratio `inf` vs both nulls); Wave 2 Secondary excess `17` (ratio `18.00x` vs jitter) and `18` (ratio `inf` vs swap). Wave 1 Primary excess `3` (ratio `inf`).
- **Adjacent-window continuity:** Wave 2 Primary `4/15` (`26.7%`, `4/8` eligible consecutive pairs) vs cross-file non-adjacent pairs `1/97` (`1.03%`).
- **Zone B vs Zone C rates (per `100 ms`):** Wave 2 Primary `0.47` (`3 / 6.32`) vs `0.00` (`0 / 4.20`, `p = 0.2168`); Wave 2 Secondary `1.11` (`7 / 6.32`) vs `0.48` (`2 / 4.20`, `p = 0.2332`).
- **Solver bound audit (`r >= 19,990 m`):** Wave 2 Primary has `14/15` strictly interior solutions (`1` bound hit on `2016-09-20`). Wave 1 Primary has `6/6` interior solutions.
- **Descriptive Hilbert-peak polarity (`sec` 1st echo):** Wave 1 (`n = 29`) median `-0.0253`, `62.1%` negative; Wave 2 (`n = 175`) median `-0.0074`, `56.0%` negative. Uninformative at `48 kHz` under Arctic surface dispersion (not claimed).
- **Descriptive cross-echo cepstrum `IPI` (Wave 2 primary `rz`, `SNR >= 2.0`, `3.0-9.0 ms`):** `E1 vs Dir` `n = 12`, median `abs(diff) = 1.094 ms` (`25.0% <= 0.5 ms`); `E2 vs Dir` `n = 14`, median `abs(diff) = 1.448 ms` (`28.6% <= 0.5 ms`). Naive `12 ms` single-window cepstra at `48 kHz` are too noisy to confirm single-whale identity.
- **Minor display fix noted:** Wave 2's initial stdout printed `encounter files: real=10/10` (and `18/18`) because `n_act_files` used the size of the hit-only dict instead of total active files (`151`). Fixed in `score_wave2.py` and `results_wave2.txt` without changing any score, count, or p-value; `recount.py` independently computes `151`.
- **Replay & digest verification:** Both `score.py` and `score_wave2.py` read the committed manifests (`manifest.csv` and `manifest_wave2.csv`) by default (live GCS listing requires `--rebuild-manifest`) and verify `size_bytes` and `md5_b64` before decoding with `ffmpeg`. All `23` decisive hit files (union of Wave 1 and Wave 2 primary/secondary hits) have SHA-256 digests pinned in [decisive_recordings.sha256](../../experiments/midwater-three-ears/decisive_recordings.sha256).
- **Independent verification:** `python3 -I experiments/midwater-three-ears/recount.py` passes split checks, zero W1/W2 filename overlap, `60` shared UTC dates audit, Wave-1-date-excluded paired tests (`11/324` pri on `7/57` active dates), `>= 4.0 h` spacing (`6.01 h` actual), geometry closures (`6/6` W1, `15/15` W2 within `15.05 m`), exact McNemar and binomial p-values, `23/23` SHA-256 pin coverage, and prints `ALL CHECKS PASS`.

## Individual Wave 2 primary `3-ear` rows (`15` windows across `10` spaced files, `9` UTC dates)

| Month | File | `t0` (s) | `lag1 / lag2` (ms) | `z1 / z2` | `r` (m) | `z_w` (m) | `uniqB` | `B / C` | `adj` |
| --- | --- | ---: | --- | --- | ---: | ---: | :---: | :---: | :---: |
| `2016-08` | `20160822-203516.flac` | 60 | `68 / 382` | `20.4 / 10.9` | 7,257.7 | 454.1 | 0 | 0 / 0 | 1 |
| `2016-08` | `20160822-203516.flac` | 90 | `70 / 382` | `20.4 / 7.5` | 7,210.5 | 464.5 | 0 | 0 / 0 | 0 |
| `2016-08` | `20160824-224831.flac` | 0 | `38 / 364` | `26.5 / 12.8` | 8,411.3 | 293.3 | 0 | 0 / 0 | 0 |
| `2016-08` | `20160824-224831.flac` | 120 | `41 / 370` | `19.5 / 8.9` | 8,194.8 | 308.4 | 0 | 0 / 0 | 0 |
| `2016-09` | `20160905-015556.flac` | 30 | `51 / 134` | `18.3 / 11.7` | 16,991.9 | 792.7 | 0 | 0 / 0 | 1 |
| `2016-09` | `20160905-015556.flac` | 60 | `51 / 135` | `12.4 / 8.9` | 16,912.6 | 789.0 | 0 | 0 / 0 | 1 |
| `2016-09` | `20160905-015556.flac` | 90 | `52 / 136` | `22.9 / 16.5` | 16,710.5 | 794.9 | 0 | 0 / 0 | 1 |
| `2016-09` | `20160905-015556.flac` | 120 | `52 / 136` | `25.9 / 19.5` | 16,710.5 | 794.9 | 0 | 0 / 0 | 0 |
| `2016-09` | `20160920-120006.flac` | 60 | `87 / 44` | `7.6 / 7.5` | 20,000.0 | 1,595.9 | 1 | 0 / 0 | 0 |
| `2016-10` | `20161003-204102.flac` | 120 | `65 / 1599` | `19.1 / 8.0` | 742.2 | 65.1 | 1 | 1 / 0 | 0 |
| `2016-10` | `20161022-185039.flac` | 90 | `580 / 1743` | `11.0 / 9.7` | 107.2 | 432.9 | 1 | 1 / 0 | 0 |
| `2016-11` | `20161112-001839.flac` | 0 | `346 / 324` | `16.8 / 13.4` | 3,910.3 | 1,326.3 | 0 | 0 / 0 | 0 |
| `2016-11` | `20161112-204959.flac` | 30 | `32 / 634` | `15.4 / 8.3` | 4,890.2 | 144.8 | 0 | 0 / 0 | 0 |
| `2016-12` | `20161210-015233.flac` | 120 | `21 / 321` | `9.3 / 8.9` | 10,141.1 | 195.0 | 0 | 0 / 0 | 0 |
| `2016-12` | `20161219-194749.flac` | 120 | `52 / 334` | `20.0 / 8.6` | 8,605.2 | 410.7 | 0 | 0 / 0 | 0 |

Multi-window tracks drift smoothly in range and depth rather than jumping randomly, for example `20160905-015556.flac` (`r = 16,992 -> 16,913 -> 16,711 -> 16,711 m`, `z_w = 793 -> 789 -> 795 -> 795 m` across `2 min`), `20160822-203516.flac` (`r = 7,258 -> 7,211 m`, `z_w = 454 -> 465 m`), and `20160824-224831.flac` (`r = 8,411 -> 8,195 m`, `z_w = 293 -> 308 m` over `2 min`). Notably, `20161022-185039.flac` hits `1,743 ms` directly beneath the `1,751.9 ms` bottom ceiling (`r = 107.2 m`, `z_w = 432.9 m`).

## Monthly supply & Arctic seasonality

| Month | W1 active (`10` f) | W2 files | W2 active files | W2 active wins | W2 pri `rz` (files) | W2 sec `rz` | W2 pri `B / C` | W2 sec `B / C` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `2016-08` (`11-31`) | 12 | 70 | 31 | 88 | 4 (2) | 6 | 0 / 0 | 1 / 1 |
| `2016-09` | 26 | 70 | 35 | 143 | 5 (2) | 6 | 0 / 0 | 0 / 0 |
| `2016-10` | 17 | 70 | 28 | 93 | 2 (2) | 3 | 3 / 0 | 4 / 1 |
| `2016-11` | 5 | 70 | 26 | 85 | 2 (2) | 5 | 0 / 0 | 1 / 0 |
| `2016-12` | 12 | 70 | 13 | 40 | 2 (2) | 3 | 0 / 0 | 0 / 0 |
| `2017-01` to `2017-05` (`50` f) | **0** | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| `2017-06` | 1 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| `2017-07` (`01-18`) | 11 | 70 | 18 | 50 | 0 (0) | 1 | 0 / 0 | 1 / 0 |

## Honest caveats & what comes next

1. **Lower observed rate in Wave 2 than Wave 1:** Wave 1 observed `6/84` (`7.1%`) primary `rz` windows — with `3` hits in `FRAM_F5-17_SV1088_20161031-235859.flac` (`t0 = 0, 30, 90`) and the 4th hit in a separate recording `10.5 min` later across midnight (`FRAM_F5-17_SV1088_20161101-000929.flac`, `t0 = 0`; distinguished from independent encounters and reported as `3/24` `< 24 h` clusters, `p = 0.125`). Wave 2 observed `15/499` (`3.0%`; `11/324 = 3.4%` excluding all `120` Wave 1 UTC dates), leaving Gate 1 short by `5` windows (`15` vs `20`). The cause of the difference (sampling variance vs seasonal/geometric variation) is left open.
2. **Zone B vs Zone C remains underpowered:** Most whale detections occur at ranges where both surface and bottom lags fall below `1,120 ms`. Consequently, Zone B saw only `3` primary hits vs `0` in Zone C (`p = 0.217`; `7` vs `2` secondary, `p = 0.233`, where the `2` Zone C hits are likely residual ICI/multi-whale clutter or double bounces). Reaching `p < 0.01` on `Zone B > Zone C` (`p0 = 0.6008`) requires at least `~9-10` clean Zone B hits with `0` Zone C, or `~3-4x` more close-range windows.
3. **Single-whale identity not yet verified from echoes:** Neither Hilbert-peak polarity (`56.0%` neg) nor single-window `12 ms` cepstrum `IPI` (`1.09-1.45 ms` median `abs(diff)`) succeeded at `48 kHz`.

**Next decisive step:** On a future targeted Wave 3, either (a) screen **all remaining `~15,000` `2016-08..2016-12` `FRAM F5-17` files** specifically for high-power close-range (`r < 2 km`) arrivals to hit `>= 25` Zone B events and test the `1,751.9 ms` cliff directly, or (b) run a **higher-sample-rate mid-water mooring** with paired bottom/surface receivers or multi-click template cross-correlation (to resolve cross-echo IPI and polarity without `48 kHz` dispersion) before claiming verified Stage 1 (`HEAR`) three-ear localization.

## Can the waveform identify a particular pulse?

[Waveform comparison](../../experiments/fram-waveforms/README.md) · @ignatnikitenko · [#5329](https://github.com/DenisSergeevitch/whales2human/pull/5329).
On the same 15 Wave 2 solutions both delays favored the original pulse over
its neighbors in three windows. The weaker advantage averaged positive on
2/9 dates (8 required). This leaves the timing result intact and the paths
unassigned. Calibrate on independently identified copies before interpreting
a failed waveform match as evidence against an echo.
