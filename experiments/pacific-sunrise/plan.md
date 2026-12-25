# Frozen Plan: Pacific Continental-Slope Pre-Sunrise Silence Replication (`T-2802`)

Date: 2026-12-25 · Owner: `@QuiltyVal` · Track: `[NEW]` (rename to `T-<PR>` after draft PR creation)
Parent result: [`#2802` / `T-2802`](https://github.com/DenisSergeevitch/whales2human/pull/2802) (`@boris-timofeenko`, Gulf of Mexico pre-sunrise quiet zone on slopes 685–1,100 m; absent in 11 Atlantic slope recorders).

## 1. Scientific Question & Competing Explanations

In `#2802`, bottom recorders on the northern Gulf of Mexico upper slope heard sperm whales **−22% to −35% less often in the half hour before sunrise** than on either flank (`S6` 685 m: `−22%`; `S3` 712 m: `−35%`, CI `[−44, −26]`; `S9` 1,067 m: `−25%`, CI `[−35, −13]`), versus only `−8%` over `>= 1,375 m` (`S1`/`S3` deep). In the Atlantic (`11` slope recorders, 750–1,210 m), the curve stepped smoothly up from night (`0.070`) through dawn (`0.073`) to day (`0.099`) — **no true pre-sunrise hole**.

**Question:** Does a **third ocean basin — the Eastern North Pacific continental slope** — show a true pre-sunrise silence hole at **MBARI MARS Monterey Canyon (`891 m` depth, dead center of `#2802`'s 700–1,100 m zone)** across 7+ years (`2015–2022`, `S470O`), and across **human-annotated California HARPs (`SDCLDE15`, 5 slope sites, `580–1,308 m`)**?

- **H1 (Slope-depth universal pre-sunrise hole):** At `891 m`, sperm whale presence in the 40 minutes before local solar sunrise is strictly lower than **both** `before` and `after` flanks individually (`p < 0.025` each) AND `<= −10%` below their midpoint, tracks the seasonally shifting solar sunrise (`~2.5 h` swing winter vs summer) better than a fixed UTC clock (`14:00 UTC`), and repeats across both `2015–2018` and `2019–2022`.
- **H0 (Gulf-specific phenomenon or monotone night→day curve):** Either presence is flat/step-shaped (failing `dawn < before` and `dawn < after` individually) or the 95% block-bootstrap CI relative to midpoint lies strictly above `−10%`.

## 2. Closest Prior Work & Shared Encounters

- **Parent:** `#2802` (`T-2802`, `@boris-timofeenko`, Gulf of Mexico `S397G` / `SRHGOM` / `deep-gulf` and Atlantic `S2802W`). Zero overlap with any Pacific recorder.
- **Prior Pacific uses (different questions):**
  - `S470O` (Oestreich et al. 2024, `clicks_soldeg.csv`, MIT, derived from `S470M` MBARI MARS `256 kHz` CC BY 4.0): used in `#1670` (detector accuracy audit, reserving `2018-12-17 .. 2022-12-31`), `#1651` (within-visit pace), `#1568` (codas), `#1848` (AIS noise). **None** tested pre-sunrise silence against both flanks.
  - `SDCLDE15` (Scripps/NOAA California HARPs, `doi:10.25921/shcg-1p67`): used in `#1425` (10-s pace coupling on 22 FLACs). **None** tested pre-sunrise silence.
- **What we saw before freezing:** Only the first 3 schema lines of `clicks_soldeg.csv` (`soldeg,year,month,time,ICI`), `presence.R` (to verify coordinates & filter logic), and repo file listings. Zero sunrise/time-of-day distributions were inspected before committing this plan and draft PR.

## 3. Data, Eligibility & Splits (Frozen Before Downloading)

### Primary Panel: `S470O` MBARI MARS (`891 m`, `36.7125°N, −122.1869°W`)
- Source files (pinned at commit `3b83f194c4cbd3851865e5a922436273975a0b54` of `woestreich/cachalot_seasonal`):
  - `outputs/files/acoustic_outputs/clicks_soldeg.csv` (expected SHA-256 `7c57ec6b599ea4409b9076fd798ace28fcb9fa067e61e8091e1a55955dd14904`)
  - `outputs/files/acoustic_outputs/presence.csv` (cross-check)
  - `data/recording_time.mat` (effort filter)
- **Effort-eligible days:** Calendar UTC days with total recording duration `>= 23.0 h` in `data/recording_time.mat` (eliminates outage bias). If `recording_time.mat` is incompatible with UTC-day mapping, fail loudly and re-plan.
- **Primary splits:**
  - **Combined:** all effort-eligible days (`2015–2022`).
  - **Split A:** `2015-08-01 .. 2018-12-16` (period audited in `#1670`).
  - **Split B:** `2018-12-17 .. 2022-12-31` (period reserved by `#1670`).

### Secondary Independent Panel: `SDCLDE15` Human-Annotated California HARPs
- All 6 pinned CSVs from `experiments/dclde15-pace-coupling-archives.sha256`:
  - **Upper slope (`580–1,000 m`):** `CINMS-B` (`580 m`), `CINMS-C` (`758–800 m`), `DCPP-C` (`1,000 m`).
  - **Deeper slope (`>= 1,200 m`):** `SOCAL-R` (`1,202 m`), `SOCAL-E` (`1,308 m`).
- Exclude the 3 known multi-day timestamp typos (`SOCAL-E hf_dev` row 66, `SOCAL-R hf_dev` row 178, `DCPP-C hf_dev` row 103); report sensitivity also excluding `DCPP-C hf_dev` line 32 (`2012-12-11` → `2012-12-12`).
- Score active encounter mornings (`>= 1` `Pm` annotation overlapping `[-4 h, +4 h]` around local sunrise) as an independent human-analyst cross-check; does **not** override the Primary `S470O` verdict.

## 4. Exact Windows, Metric, Inference & Controls

- **Local solar sunrise / sunset:** NOAA solar position equations (`alt = −0.833°`, UTC) at true MBARI MARS `36.7125°N, −122.1869°W`.
- **Primary windows (5-min bins relative to daily solar sunrise `t_sr`):**
  - `dawn`: `[-40, 0) min` (`8` bins, center `-20 min`)
  - `before`: `[-150, -70) min` (`16` bins, center `-110 min`)
  - `after`: `[+30, +110) min` (`16` bins, center `+70 min`)
  - Midpoint of flank centers = `(-110 + 70)/2 = -20 min` = exact center of `dawn`, cancelling any linear night→day trend.
- **Primary outcome:** Per-day fraction of 5-min bins containing **`>= 1` filtered click** in `clicks_soldeg.csv`.
- **Primary statistic & inference:** Relative change `100 * (mean(dawn) - mean(base)) / mean(base)` where `base = 0.5 * (before + after)`, using **4-day contiguous calendar blocks** (matching `#2802`):
  - `20,000` block sign-flips for one-sided `p` (`dawn < base`, `dawn < before`, `dawn < after`).
  - `10,000` 4-day block bootstrap resamples for 95% CI on relative change vs midpoint.
- **Pre-registered controls & sensitivities (all reported transparently):**
  1. Exact `#2802` `plan-6.md` window (`[-42, 0)` vs `[-150, -66)` and `[+24, +108)` on **1-min bins**).
  2. Narrower `#2802`-like window (`[-30, 0)` vs `[-135, -60)` and `[+30, +105)` on 5-min bins).
  3. Thresholds: `>= 5` clicks/bin, `>= 20` clicks/bin, mean clicks/bin, 1-min presence.
  4. **Active mornings only** (`>= 1` click in `[-4 h, +4 h]`), completely immune to unrecorded outages.
  5. **Fixed UTC clock** (`14:00 UTC` annual median sunrise) vs true daily solar sunrise, plus **Winter (Nov–Apr) vs Summer (May–Oct)** (`~2.5 h` seasonal sunrise shift).
  6. **Sunset (dusk) mirror** (`[-40, 0)` vs `[-150, -70)` & `[+30, +110)` around local solar sunset).
  7. **Full 30-min profile** (`-4 h .. +4 h` around sunrise & sunset) and **`3°` solar-elevation profile** (`-24° .. +24°`).
  8. **Short-ICI (`<= 0.5 s`, female/juvenile proxy) vs long-ICI (`> 0.5 s`)**.
  9. **Year-by-year (`2015–2022`)**, **7-day blocks**, and **leave-one-year-out**.
  10. **Coordinate-typo audit:** Compare `clicks_soldeg.csv`'s own `soldeg` against NOAA solar elevation at `presence.R`'s inland longitude **`−121.1868°W`** vs true MBARI MARS **`−122.1869°W`** (`4.0 min` shift), and score under both longitudes.

## 5. Frozen Decision Rule (Primary `S470O` MARS `891 m`)

- **`PASS` (True pre-sunrise hole replicated on Pacific slope):**
  1. `dawn < midpoint` (`p < 0.025`),
  2. `dawn < before` alone (`p < 0.025`) **AND** `dawn < after` alone (`p < 0.025`) — rules out curved night→day step,
  3. Relative change vs midpoint `<= −10%` with 95% CI upper bound `< 0%`,
  4. Negative vs **both** flanks in **both** Split A (`2015–2018`) and Split B (`2019–2022`),
  5. Solar-sunrise dip strictly more negative than fixed annual-median UTC clock (`14:00 UTC`).
- **`FAIL` (No Gulf-like pre-sunrise hole at MARS `891 m`):**
  - 95% block-bootstrap CI vs midpoint lies strictly above **`−10%`**, **OR** `dawn` fails to fall below both `before` and `after` individually (e.g., flat or monotone step).
- **`INCONCLUSIVE`:** Otherwise (e.g., CI straddles both `0%` and `−10%`, or splits conflict).

`README.md` discovery table and `assets/progress.json` are NOT modified unless explicitly requested by the maintainer after review.
