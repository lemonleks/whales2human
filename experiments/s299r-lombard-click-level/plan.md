# Frozen Plan · Within-Whale Lombard Effect in Regular Search-Click Level (`S299R` Strictly Pre-Exposure Baseline)

- **Branch:** `research/s299r-lombard-click-level`
- **Stage:** Stage 3 (within-whale acoustic source-level compensation to ambient noise; zero listener claim)
- **Source:** [S299R](../../SOURCES.md#s299r-regular-search-trains) (`s299r_supplement.csv` / `Supplement_data.csv`, Isojunno et al. 2021), SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d` (kept outside Git, verified at runtime). Reuses the same 15 Norway tags / 12 day-clusters from [T-2472](../../theories/current/s299r-search-to-buzz.md) and [T-2674](https://github.com/DenisSergeevitch/whales2human/pull/2674) on an untested acoustic variable pair (`zpeak0` vs. ambient noise `rms2_25` / `rms1_25`).
- **Question:** During strictly pre-exposure baseline foraging, do sperm whales exhibit a **Lombard effect** — increasing regular search-click peak level (`zpeak0`, dB) when background ambient noise (`rms2_25`, 2–25 kHz RMS dB) rises — beyond full concurrent 3D body kinematics (`depth_first`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken`), click pace (`ln ICI_med`), and train duration (`ln duration`), and after guarding against hydrodynamic flow noise and same-train click-reverberation leakage?

## 1. Eligibility & Strict Pre-Exposure Filtering (Frozen)

1. For each tag (`ind`), find `first_sonar = min(sfromtot)` across all rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (`+inf` if none). Retain **only** strictly pre-exposure baseline rows with `ExposureType == 'BP'`, `sfromtot < first_sonar`, and `label == 'RC'`, sorted by ascending `sfromtot` within each tag.
2. Require finite `zpeak0`, `rms2_25`, `rms1_25`, `depth_first`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken`, `duration > 0`, and `0.20 <= ICI_med <= 2.50 s`.
3. **Day-clusters:** Group tags sharing the 8-character deployment-date prefix `ind[:8]` (`sw16_134a/b`, `sw17_182a/b`, `sw17_186a/b` kept in the same day-cluster). Require `>= 20` eligible trains per tag.

## 2. Primary Tests, Nulls, Placebos, and Guards (Frozen)

- **Covariates `X0`:** `[depth_first, vspeed_mean, pitch_mean, odba_rms, fluken, ln(ICI_med), ln(duration)]`.
- **`P1` (Within-tag partial Lombard slope `beta_Lombard`, dB / dB):**
  - Within each eligible tag `t`, fit OLS `zpeak0 ~ 1 + X0 + rms2_25` (tag intercept removes tag-placement gain offsets).
  - Aggregate tag slopes to **equal-day-cluster mean `b_cluster`** (average same-day paired tags first, then average across day-clusters).
  - Inference: exact two-sided day-cluster sign-flip `p_cluster` (`2^C` exact for `C <= 16`), `2,000`-resample day-cluster bootstrap 95% CI (linear quantiles, seed `20261224`), and **500-shift within-tag circular-shift null (`p_shift`, seed `20261224`)** shifting `rms2_25` circularly inside each tag (preserving noise autocorrelation and all kinematic-to-level correlations).
- **`P2` (Strictly causal first-difference LODCO ridge, `lambda = 1.0`):**
  - On consecutive eligible `RC` trains `(i-1, i)` within the same tag separated by `0 <= prev_gap <= 120.0 s` (`prev_gap = sfromtot[i] - (sfromtot[i-1] + duration[i-1])`), predict `dzpeak0_i = zpeak0_i - zpeak0_{i-1}` (canceling tag-placement gain and slow drift strictly causally) from `dX0_i = X0_i - X0_{i-1}` (`M0`) vs. `dX0_i + [drms_i]` (`M1`, `drms_i = rms2_25_i - rms2_25_{i-1}`), using Leave-One-Day-Cluster-Out (LODCO) ridge (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring `ddof = 1`).
  - Report equal-day-cluster `rel_gain` (`%`), exact `p_cluster`, 95% bootstrap CI, and `500`-shift circular-shift `p_shift`.
- **Guards & Secondary Checks:**
  - **`G1` (Low-flow-noise guard):** Restrict `P1` to trains with `odba_rms <= median_tag(odba_rms)` (low swimming/stroking acceleration) to guard against hydrodynamic flow noise.
  - **`G2` (Lag-1 causal noise vs. strictly-future noise placebo):** On consecutive `RC` trains (`0 <= prev_gap <= 120.0 s` and `0 <= next_gap <= 120.0 s`), fit within-tag OLS `zpeak0[i] ~ 1 + X0[i] + zpeak0[i-1] + rms2_25[i-1]` (eliminating any same-train click-reverberation leakage into `rms2_25[i]`) and compare against strictly-future `rms2_25[i+1]` placebo (`zpeak0[i] ~ 1 + X0[i] + zpeak0[i-1] + rms2_25[i+1]`).
  - **`G3` (Within-dive demeaning):** Split each tag into dives at `> 600 s` gaps, demean `zpeak0`, `rms2_25`, and `X0` within every dive (`>= 10` trains/dive), and refit `P1` to rule out slow weather or tag-slip drift.
  - **`S1` (1–25 kHz band):** Repeat `P1` using `rms1_25` instead of `rms2_25`.
- **Verification:** `--self-test` (independent AR(1) noise + kinematics gives `p_shift > 0.10` and `P2 rel_gain <= 0`; planted `+0.40 dB/dB` Lombard slope recovers `~+0.40`, `p_shift < 0.01`, `P2 rel_gain > +5%`) + independent pure-Python stdlib `check.py` (Gaussian elimination, zero `numpy`/`scipy`) verifying counts, all `P1`/`G1`/`G2`/`G3`/`S1` slopes, and `P2` LODCO MSEs to `< 1e-9`.

## 3. Frozen Decision Rules

- **`LOMBARD_SUPPORTED`:** `P1` `b_cluster >= +0.10 dB/dB`, `p_cluster <= 0.01`, `p_shift <= 0.01`, positive on `>= 75%` of day-clusters, `P2` LODCO `rel_gain >= +1.0%` (`p_shift <= 0.01`), AND persists (`b > 0`, `p_shift <= 0.025`) under BOTH `G1` (low flow noise) and `G3` (within-dive demeaning).
- **`NOT_SUPPORTED`:** `P1` `b_cluster <= 0` OR `p_cluster > 0.05` OR `p_shift > 0.05`.
- **`INCONCLUSIVE_OR_CONFOUNDED`:** Otherwise (e.g., `P1` positive but fails `G1`, `G3`, or `P2`, or `0 < b_cluster < +0.10`).
