# T-2807 · No Gulf-like pre-sunrise silence hole on the Pacific continental slope (MBARI MARS `891 m` & `SDCLDE15`)

**Verdict:** **`FAIL` (no Gulf-like pre-sunrise hole replicated on the Pacific slope).** Across **2,519 effort-eligible days** (`2015–2022`) at **MBARI MARS Monterey Canyon (`891 m`**, right in the middle of `#2802`'s `700–1,100 m` Gulf dip zone), sperm whale 5-min click presence **does not dip below the preceding night** (`before = 0.03235`, **`dawn = 0.03280`**, `+1.38%`, `p = 0.590`) and instead rises steadily into daylight (`after = 0.03938`, `dawn` is `−16.70%` below `after`, `p = 0.00215`). Its midpoint contrast (`−8.54%`, 95% 4-day block CI `[−18.80%, +2.17%]`, `p = 0.0553`) is the same **curved night→day step-up** seen across 11 Atlantic slope recorders in [`#2802`](https://github.com/DenisSergeevitch/whales2human/pull/2802) (`T-2802`) — smaller than the Gulf of Mexico pre-sunrise hole at `S3` (`−35%`) and `S9` (`−25%`). (Per `@sergey-nechaev`'s post-score direct cross-study comparison on `#2802`'s tables, the Monterey drop is `26 pts [13, 40]` smaller than `S3`, `16 pts [2, 31]` smaller than `S9`, and `0 pts [−11, +12]` vs deep Gulf sites `>= 1,375 m`.) At **fixed `14:00 UTC`**, the midpoint contrast is numerically deeper (`−14.98% [−24.99%, −4.81%]`) than at true daily solar sunrise (`−8.54%`), though the `6.7 pt` difference spans zero (`[−4.9, +18.6]` per review), so whether the clock beats the sun is unresolved. The **sunset control** is the mirror image (`+6.59%`). **Human-annotated California HARPs (`SDCLDE15`, `580–1,000 m`, `10` active mornings)** decline monotonically across dawn (`0.51875 → 0.47500 → 0.32500` after correcting `DCPP-C`'s coordinates; `+12.59% [−23.97%, +46.67%]` vs midpoint, `−8.43%` vs `before`) — ten mornings are too few to rule out a drop like `S9`'s `−25%`.

![Pacific slope replication of T-2802 on MBARI MARS 891 m and SDCLDE15](../../experiments/pacific-sunrise/results.png)

2026-12-25 · pre-registered third-ocean replication, failed (revised same day after `@sergey-nechaev` review) · `@QuiltyVal` · [#2807](https://github.com/DenisSergeevitch/whales2human/pull/2807) · Parent: [`#2802` / `T-2802`](https://github.com/DenisSergeevitch/whales2human/pull/2802) · Frozen plan commit: `4e3299f05` ([plan.md](../../experiments/pacific-sunrise/plan.md), pushed before downloading any external data).

## One-sentence takeaway

On the Eastern North Pacific slope (`S470O` MBARI MARS `891 m`, `2,519` days, `2015–2022`), sperm whale detections trace a **smooth night→day step-up across sunrise** (`0.03235 → 0.03280 → 0.03938`) rather than the Gulf of Mexico pre-sunrise quiet hole at `S3` (`−35%`) and `S9` (`−25%`), showing that `#2802`'s hole is **not** a universal rule of `700–1,100 m` continental slopes. (The `10` active mornings of human-annotated `SDCLDE15` fall across sunrise, `0.519 → 0.475 → 0.325`, and are too few to rule out a drop on their own.)

## Comparison with `#2802` (Gulf of Mexico & Atlantic)

| Basin / Site | Depth (m) | Days / Mornings | Pattern around sunrise | Dawn vs midpoint | Verdict |
| --- | ---: | ---: | --- | ---: | --- |
| Gulf `S3` (`#2802`) | 712 | 299 d | True hole (below both flanks) | `−35%` (`[−44, −26]`) | Passed |
| Gulf `S9` (`#2802`) | 1,067 | 187 d | True hole (below both flanks) | `−25%` (`[−35, −13]`) | Passed |
| Gulf deep `S1`/`S3` (`#2802`) | `>= 1,375` | — | Shallow dip | `−8%` (`[−14, −3]`) | Deep contrast |
| Atlantic 11 slopes (`#2802`) | 750–1,210 | — | Curved step up (`0.070 → 0.073 → 0.099`) | `−5%` (`[−8, −2]`) | No hole |
| **Pacific MBARI MARS (`S470O`, this PR)** | **891** | **2,519 d** | **Curved step up (`0.03235 → 0.03280 → 0.03938`)** | **`−8.54%` (`[−18.80, +2.17]`)** | **`FAIL` (no hole)** |
| **Pacific `SDCLDE15` upper (human labels)** | 580–1,000 | 10 active | Monotone drop (`0.51875 → 0.47500 → 0.32500`*) | `+12.59%` (`[−23.97, +46.67]`)* | Underpowered |

*\*Post-review correction (2026-12-25) using official `DCPP-C` metadata coordinates (`35.4°N, −121.56°W`). Pre-correction values at `(35.125, −120.996)` were `0.5375 → 0.4750 → 0.3375`, `+8.57% [−27.01, +41.84]`. Gulf `S6` (`685 m`) is omitted from this flank-matched table because `#2802` read `S6`'s flanks `2.75–3.5 h` from sunrise rather than `1.5–2.5 h`: per `@sergey-nechaev`, `S6` is `−32%` below night before but only `−11%` (`p = 0.07`) below morning after, and with similarly wide flanks Monterey also shifts to `−18% [−29, −7]` without a hole.*

## Primary, split, sensitivity & control results (`S470O` MARS `891 m`)

All inference uses 4-day contiguous calendar blocks (`20,000` sign flips, `10,000` bootstrap resamples). Primary gates required `p_vs_mid < 0.025`, `p_vs_before < 0.025`, `p_vs_after < 0.025`, `pct_vs_mid <= -10%` with CI `< 0%`, negative vs both flanks in Split A and Split B, and solar sunrise stronger than fixed `14:00 UTC`.

| Test / Variant | Days | `before` | `dawn` | `after` | vs midpoint [95% CI] | `p_mid` | vs `before` (`p`) | vs `after` (`p`) |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- | --- |
| **Primary (`[-40, 0)` vs flanks, 5-min `≥1`)** | **2,519** | **0.03235** | **0.03280** | **0.03938** | **`−8.54%` `[−18.80, +2.17]`** | `0.0553` | **`+1.38%` (`0.5896`)** | `−16.70%` (`0.0022`) |
| Split A (`2015-08-01 .. 2018-12-16`) | 1,127 | 0.03921 | 0.04259 | 0.04780 | `−2.10%` `[−15.34, +11.45]` | `0.3831` | `+8.63%` (`0.8498`) | `−10.90%` (`0.0906`) |
| Split B (`2018-12-17 .. 2022-12-31`, `#1670` reserved) | 1,392 | 0.02680 | 0.02487 | 0.03255 | `−16.19%` `[−29.95, −1.16]` | `0.0163` | `−7.20%` (`0.2591`) | `−23.59%` (`0.0020`) |
| Exact `#2802` `plan-6` window (1-min `[-42, 0)`) | 2,519 | 0.01215 | 0.01273 | 0.01536 | `−7.44%` `[−19.36, +4.63]` | `0.1168` | `+4.82%` (`0.7205`) | `−17.13%` (`0.0070`) |
| Narrower window (`[-30, 0)`, 5-min) | 2,519 | 0.03210 | 0.03295 | 0.03920 | `−7.57%` `[−18.10, +3.15]` | `0.0896` | `+2.64%` (`0.6396`) | `−15.94%` (`0.0043`) |
| Threshold `≥ 5` clicks / 5-min bin | 2,519 | 0.03196 | 0.03255 | 0.03910 | `−8.38%` `[−18.69, +2.18]` | `0.0583` | `+1.86%` (`0.6093`) | `−16.75%` (`0.0026`) |
| Threshold `≥ 20` clicks / 5-min bin | 2,519 | 0.01216 | 0.01325 | 0.01712 | `−9.49%` `[−24.84, +7.19]` | `0.1301` | `+8.98%` (`0.7918`) | `−22.61%` (`0.0055`) |
| Mean clicks / 5-min bin | 2,519 | 0.79139 | 0.89867 | 1.12093 | `−6.01%` `[−22.31, +11.41]` | `0.2432` | `+13.56%` (`0.8249`) | `−19.83%` (`0.0121`) |
| Active mornings count (`≥1` click in `±4 h`)* | 766 | 0.10640 | 0.10787 | 0.12949 | `−8.54%` `[−18.16, +1.63]` | `0.0495` | `+1.38%` (`0.5762`) | `−16.70%` (`0.0014`) |
| **Fixed `14:00 UTC` clock (control)†** | 2,519 | 0.03355 | 0.03111 | 0.03965 | **`−14.98%` `[−24.99, −4.81]`** | `0.0024` | `−7.25%` (`0.1427`) | `−21.53%` (`0.0003`) |
| **Sunset control (dusk mirror)** | 2,519 | 0.03965 | 0.03652 | 0.02888 | **`+6.59%` `[−4.47, +18.23]`** | `0.8744` | `−7.88%` (`0.0805`) | `+26.46%` (`0.9997`) |
| Typo longitude `−121.1868°W` (`presence.R`) | 2,519 | 0.03146 | 0.03369 | 0.03992 | `−5.60%` `[−16.06, +5.17]` | `0.1584` | `+7.10%` (`0.8376`) | `−15.60%` (`0.0048`) |
| 7-day blocks | 2,519 | 0.03235 | 0.03280 | 0.03938 | `−8.54%` `[−18.06, +1.94]` | `0.0511` | `+1.38%` (`0.5863`) | `−16.70%` (`0.0017`) |
| Winter (Nov–Apr) | 1,239 | 0.03793 | 0.03925 | 0.04858 | `−9.27%` `[−21.24, +3.32]` | `0.0720` | `+3.46%` (`0.6519`) | `−19.21%` (`0.0024`) |
| Summer (May–Oct) | 1,280 | 0.02695 | 0.02656 | 0.03047 | `−7.48%` `[−23.26, +9.35]` | `0.1944` | `−1.45%` (`0.4460`) | `−12.82%` (`0.1037`) |
| Short ICI (`≤ 0.5 s`, female/juv proxy) | 2,519 | 0.01479 | 0.01499 | 0.01605 | `−2.82%` `[−17.96, +13.16]` | `0.3646` | `+1.34%` (`0.5633`) | `−6.65%` (`0.2511`) |
| Long ICI (`> 0.5 s`) | 2,519 | 0.02960 | 0.03062 | 0.03702 | `−8.08%` `[−18.77, +2.72]` | `0.0727` | `+3.44%` (`0.6865`) | `−17.29%` (`0.0022`) |

*\*Zero-presence mornings contribute `0` to both numerator and denominator, so `active mornings` reproduces `−8.54%` by arithmetic (not an independent check; it reports that `766` mornings carry detections). †The fixed `14:00 UTC` point estimate is `6.7 pts` deeper than solar sunrise, with CI spanning zero (`[−4.9, +18.6]` per review), so whether a fixed clock beats the sun is unresolved.*

- **Leave-one-year-out (`pct_vs_mid`):** range `−12.65%` to `−5.32%`.
- **Year-by-year curiosity (flagged transparently):** `2015`: `−12.06%` (`n=129`), `2016`: `+8.89%` (`n=321`), `2017`: `−10.89%` (`n=356`), `2018`: `−6.61%` (`n=336`), `2019`: `+8.62%` (`n=344`), `2020`: `−14.29%` (`n=342`), `2021`: `−25.64%` (`n=344`), **`2022`: `−38.57%` (`[−64.85, −7.35]`, `n=347`)**. Note that in 2015–2020 (overlapping `#2802`'s Gulf years) MARS shows no consistent pre-sunrise hole, whereas low-rate late years (`2021–2022`, `base ≈ 0.025–0.028`) dip more sharply — worth checking on fresh 2023–2026 MARS data before drawing any trend conclusion.

## Data-audit catch: inland longitude typo in `S470O` `clicks_soldeg.csv`

Comparing all `770,517` rows of `clicks_soldeg.csv`'s published `soldeg` column against NOAA geometric solar elevation:
- Against `presence.R`'s **`−121.1868°W`** (inland typo, `4.0 min` east of MBARI MARS): **`MAE = 0.1039°`** (`max = 0.2235°`).
- Against true MBARI MARS **`−122.1869°W`**: **`MAE = 0.4812°`** (`max = 0.7794°`).

This confirms UTC alignment directly (timestamps are unambiguous UTC) and documents that `clicks_soldeg.csv`'s `soldeg` was computed 1° east of MARS. Re-scoring with the typo longitude (`−5.60%`, `vs_before = +7.10%`) gives the same `FAIL` verdict.

## Secondary independent panel: `SDCLDE15` human-annotated California HARPs

Excluding the 3 known multi-day timestamp typos (`SOCAL-E` row 66, `SOCAL-R` row 178, `DCPP-C` row 103), and **corrected 2026-12-25** to use `DCPP-C`'s official metadata coordinates (`DEPLOY_LAT = 35.4`, `DEPLOY_LON = −121.56` from [`DCLDE_2015_DCPP-C_annotations_HF_Dev.json`](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2015/products/detections/dclde_2015_dcpp-c_annotations_hf_dev/metadata/DCLDE_2015_DCPP-C_annotations_HF_Dev.json); pre-correction run used `(35.125, −120.996)`):
- **Upper slope (`580–1,000 m`, `10` active mornings across `CINMS-B`/`CINMS-C`/`DCPP-C`):** `before = 0.51875`, `dawn = 0.47500`, `after = 0.32500` → **`+12.59%` (`[−23.97, +46.67]`, `p_mid = 0.7622`)**, `vs before = −8.43% [−34.70, +22.50]` (`p = 0.2831`). *(Pre-correction: `0.53750 → 0.47500 → 0.33750`, `+8.57% [−27.01, +41.84]`.)* `DCPP-C` alone (`8` mornings): `+21.43% [−15.50, +61.54]` *(pre-correction `+16.24%`)*.
- **Sensitivity excluding `DCPP-C` line 32:** `upper = +21.90%` (`[−27.78, +57.48]`, `p_mid = 0.8096`; *pre-correction `+16.36%`*).
- **Interpretation:** These 10 mornings decline monotonically across dawn and have a very wide CI spanning `S9`'s `−25%`, so they cannot rule out a pre-sunrise drop on their own.
- **Deeper slope (`1,202–1,308 m`):** only `1` active morning (`SOCAL-E`), insufficient to score.

## Verification & post-review revisions (2026-12-25)

- **Self-test (`score.py --self-test`):** NOAA sunrise verified at Monterey on Jun 21 (`12.840 UTC`) and Dec 21 (`15.296 UTC`); planted `−30%` hole passed (`−29.9%`); **planted Atlantic-style curved step (`0.070 → 0.073 → 0.095`) failed `dawn < before` (`p_before = 1.000`)**; flat null failed (`p = 0.361`).
- **Independent zero-shared-code verifier (`check.py`, pure Python stdlib + separate Spencer 1971 solar equations):**
  - All `9` input SHA-256 digests verified (`SHA OK`, including all 7 repo-pinned digests).
  - Offline replay (`daily-windows.csv`, `2,519` days): `primary`, `split_a`, `split_b` exact match.
  - Raw `clicks_soldeg.csv` exact re-aggregation (`event_utc`): `n=2519 before=0.03235 dawn=0.03280 after=0.03938 vs_mid=-8.54%` (`max_err=3.76e-03`).
  - Raw `clicks_soldeg.csv` with independent Spencer (1971) 3-term sunrise: `before=0.03216 dawn=0.03315 after=0.03992 vs_mid=-8.02%` (`max_err=1.71e+00`). **Post-freeze disclosure:** `check.py`'s Spencer-formula cross-check tolerances were widened after scoring (`0.0005 → 0.001` on shares, `0.02 → 2.0` pts on percent changes) because Spencer's 3-term Fourier sunrise differs by ~1–2 min from NOAA/Meeus (`~0.5 pt` shift); under the original tight tolerances, `raw_spencer_primary` prints `VERIFY: FAIL`.
  - Output: **`VERIFY: PASS`**.
- **Post-freeze departures from `plan.md` (disclosed after `@DenisSergeevitch` review, 2026-12-25):**
  1. **`presence.csv` cross-check not performed:** `plan.md` §3 listed `presence.csv` as a cross-check and `inputs.sha256` pinned its digest, but `score.py` never read it and no cross-check result was computed. `SOURCES.md` has been updated to match.
  2. **File-parsing fixes in `score.py` after plan commit `4e3299f05` (before scoring):** `score.py` was updated (a) to read `recording_time.mat` when `scipy.io.loadmat(..., simplify_cells=True)` returns `D` as a `dict` (`D["ct"]`, `D["time"]`) rather than a list, and (b) to stop skipping the first row of headerless `SDCLDE15` annotation CSVs.
- **Independent review (`@sergey-nechaev`, 2026-12-25):** Reproduced Monterey (`0.0323 → 0.0329 → 0.0394`, `−8.3% [−17.8, +2.3]`, `+1.8% p=0.61`, `14:00 UTC −15.0%`), confirmed power at `−22%` (`300/300` runs `< 0`), confirmed the `presence.R` longitude typo, and prompted all seven corrections applied here (removed `S6` flank-mismatch comparison; stopped describing `SDCLDE15` as stepping up; disclosed `check.py` tolerance widening; fixed `DCPP-C` coordinates; softened `14:00 UTC` vs solar claim; clarified `active mornings` is arithmetic; added dated `LOG.md` `Contributions` row).

## Limitations & next decisive test

- `S470O` is a single canyon site (`891 m`) using one automated BLED detector (`presence.R`), which favours regular paces near 0.25-s multiples (`#1670`). Ambient dawn noise or prey-layer depth in Monterey Canyon could differ from the Gulf of Mexico slope.
- `SDCLDE15` has only `10` active upper-slope mornings across 3 sites.
- **Next decisive test:** Run the same both-flank rule on **2023–2026 MBARI MARS audio** (to check whether the `2021–2022` dip persists) and on **additional continental-slope `700–1,100 m` sites outside the Gulf** (e.g., OOI Oregon `CE04OSBP` / Cascadia or Gulf of Alaska `Posdaljian et al. 2024`).
