# T-5205 · S-ONC-BOX Click-Pace Listener Test (Replay)

Reproducible code, frozen pre-scoring plan, blinded calibration, scored results, zero-dependency independent verification, and post-review sensitivity checks for [T-5205](../../theories/failed/pacific-pace-follow.md) ([#5205](https://github.com/DenisSergeevitch/whales2human/pull/5205)).

- **Owner:** `@iegorov553` (analysis and verification by Antigravity / Gemini)
- **Frozen plan commit (pre-scoring):** `e9d8c8f0f6156a3db8b18944fb1ce022f5a7d6e5` — [`plan.md`](plan.md)
- **Inputs:** `31` committed gzipped click tables in `experiments/pacific-boxes/gate/clicks-{BACNH,CQSH,CBCH,KEMFH}-*.csv.gz` (Ocean Networks Canada Society, [`S-ONC-BOX`](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays), CC BY 4.0; derived by `@abarsegov` in `#4259`), pinned by SHA-256 in [`inputs.sha256`](inputs.sha256). No internet access, API key, or raw audio required.
- **Cutoff & scope note (revised 2026-12-31 after review):** The zero-leak cutoff guarantee applies strictly to the simultaneous pair's pre-cutoff features (`ms < t_s * 1000`). Upstream 600-second track construction (`gate/`), target-dependent row exclusions (`B_missing_target_*`, `target_step_gt_030`), and the two-sided hour-mate (`733 / 1,890` 10 s and `955 / 2,469` 60 s rows from later stretches) and circular-shift controls are retrospective rather than a live forecast.

## Files

| File | Purpose |
| --- | --- |
| [`plan.md`](plan.md) | Frozen pre-scoring method, constants, power paragraph, and decision rules (`e9d8c8f0f6156a3db8b18944fb1ce022f5a7d6e5`). |
| [`inputs.sha256`](inputs.sha256) | SHA-256 checksums for all `31` `S-ONC-BOX` click tables. |
| [`power.py`](power.py), [`power.txt`](power.txt) | Outcome-blind Monte Carlo calibration & power simulation (`N_MC = 250`, `seed = 20261231`, `0` real click intervals read). |
| [`score.py`](score.py), [`score.txt`](score.txt), [`results.json`](results.json) | Frozen scorer (`--cutoff-check` + full scoring run) and exact saved outputs. |
| [`check.py`](check.py), [`check.txt`](check.txt) | Independent from-scratch verifier written from `plan.md` alone using Python standard library only (`0` imports from `score.py`). |
| [`review_checks.py`](review_checks.py), [`review_checks.txt`](review_checks.txt) | Post-review stdlib-only audit: refit-CV jackknife for `T4` (`SE = 0.264%`, `98.75%` upper bound `+0.902%`), retrospective hour-mate direction counts, past-only hour-mate sensitivity, and `60 s` prefix-echo listing. |

## Exact replay commands

Run from the repository root. No manual steps are required.

```sh
# 1. Independent zero-dependency verification (Python 3.11+ standard library only, ~30 s)
python3 -I experiments/pacific-pace-follow/check.py

# 2. Post-review refit-CV jackknife & retrospective-control audit (standard library only, ~30 s)
python3 -I experiments/pacific-pace-follow/review_checks.py

# 3. Synthetic pre-cutoff pair-feature check (requires NumPy + SciPy, ~15 s)
python3 experiments/pacific-pace-follow/score.py --cutoff-check

# 4. Full frozen scoring run (requires NumPy + SciPy, ~50 s)
python3 experiments/pacific-pace-follow/score.py --json experiments/pacific-pace-follow/results.json

# 5. Outcome-blind Monte Carlo power simulation (requires NumPy + SciPy, ~2 min)
python3 experiments/pacific-pace-follow/power.py
```

## Expected outputs

- `check.py`: `CHECK_PASS: 102 scalar metrics verified against results.json, max_abs_diff=8.904e-13`, `VERDICT match: NOT_SUPPORTED`, exact raw count (`410270` kept clicks, `1040` tracks), scored counts (`2089` 10 s rows / `1813` moments, `2826` 60 s rows / `2011` moments), and exclusions.
- `review_checks.py`: `733/1890` (`38.8%`) 10 s and `955/2469` (`38.7%`) 60 s later-stretch hour-mates; past-only hour-mate `T2 = +0.01142` (`p = 0.6084`) and `T4 = −0.240%` (refit `p_1 = 0.7873`); `T4` stored-error jackknife `SE = 0.174%` (`98.75% [−0.450%, +0.624%]`) vs refit-CV jackknife `SE = 0.264%` (`p_1 = 0.3750`, `98.75% [−0.729%, +0.902%]`); `2` 60 s prefix-echo rows (`BACNH 20240701T013000 m=1`).
- `score.py --cutoff-check`: `SYNTHETIC CUTOFF CHECK (400 cases across 10s & 60s cutoffs): future_leaks=0, past_sensitivity_misses=0`.
- `score.py`: `REAL-DATA CUTOFF CHECK (100 pair-cutoffs): future_leaks=0`, `VERDICT: NOT_SUPPORTED (sample floor ok=True)`, `T1 = −0.01716` (`p = 0.3549`, `p_shift = 0.3993`), `T2 = +0.00437` (`p = 0.7473`), `T3 = −0.00872` (`p = 0.2489`), `T4 = +0.087%` (stored-error `p_1 = 0.3149`), and context shared-pace `r = +0.181` all (`+0.259` at `15°–45°`).
- `power.py`: `0` failed draws across all `11` scenarios; FWER `2.8% / 4.8% / 3.2%` under `H0a / H0b / H0c`; `93.6%` power at `Follow = 0.06` and `89.2%` at closing `20%` of a pace gap per `60 s` (`78.8%` without dominant run).
