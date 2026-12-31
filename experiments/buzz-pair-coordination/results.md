# T-4258 - Do two separated neighbours coordinate their bearing shifts after a rapid run of clicks?

**Verdict: FAIL (no large buzz-locked pairwise coordination on these tracks).** Giving each of the 13 shared Blake Escarpment date stretches equal weight (stretch-weighted means, as pre-specified in [plan.md](plan.md)), two simultaneously audible neighbours separated by at least 20 degrees shifted their bearings in the same direction relative to whale `A` at **48.67%** after a rapid click run (`buzz`) versus **50.90%** during ordinary clicking (`calm`), a paired stretch-weighted difference of **-2.23 percentage points** (95% stretch-block bootstrap CI **-14.93 to +9.99 pp**, exact one-sided paired sign-flip *p* = 0.6238). For transparency, the raw pooled pair proportions across those exact same 13 stretches (where busier stretches carry more weight) have the opposite sign: **49.53%** (`159/321`) for `buzz` versus **48.04%** (`528/1,099`) for `calm` (**+1.49 pp**). Against an **event-locked cross-event control** pairing each neighbour with neighbours from *other* rapid runs on the same recorder and date stretch (14 stretches, 169 events, 364 pairs), same-event pairs agreed **less**, not more, than cross-event pairs (**47.81%** vs **54.22%** stretch-weighted, excess **-6.41 pp**, 95% CI **-13.51 to +1.09 pp**, Monte Carlo shuffle one-sided *p* = 0.9910). Both primary 95% upper bounds lie well below the pre-registered +20.0 pp threshold, and all five frozen `PASS` gates failed.

31 December 2026 - @antonakulov with Gemini Neon - Exploratory reanalysis of [T-4258](../../theories/failed/turn-to-hunter.md) (`SADEON` Blake Escarpment).
[Frozen plan](plan.md) - [Full numerical output](summary.txt) - [Analysis script](analyze.py) - [Independent recount](recount.py) - [Movement guide](../../theories/current/listener-summary.md)

## Why test pairs of neighbours?

Earlier T-4258 tests on the same Blake Escarpment records asked what a single neighbour `B` does after a rapid click run by `A`: [T-4258](../../theories/failed/turn-to-hunter.md) found no large prompt turn toward `A`, and [#5024](../../theories/failed/blake-reversals.md) found no excess bearing-direction reversals. Neither test checked whether **two separated neighbours (`B` and `C`) heard at the same moment** react in lockstep with each other (for example, both shifting toward `A` on some events and both shifting away on others, or reversing together). Because `experiments/turn-to-hunter/minutes.csv` contains 171 Blake `buzz` events with at least one neighbour pair separated by `>= 20` degrees (`367` pairs across 23 UTC dates and 16 consecutive-date stretches), we tested pairwise agreement directly under a [plan frozen before scoring](plan.md).

## Primary results

All filtering, bearing-separation checks, per-pair indicators, and four-level hierarchical averages (`pairs -> events -> UTC dates -> consecutive-date stretches`, equal stretch weight) followed [plan.md](plan.md) without post-hoc edits.

| Primary contrast (`same_sign_delta`, `sep >= 20 deg`, equal stretch weight) | Stretches | Arm 1 | Arm 2 | Difference | 95% boot CI | Exact sign-flip *p* (1-sided / 2-sided) | LOSO range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **A. `buzz` vs `calm` (paired stretches)** | 13 | 48.67% | 50.90% | **-2.23 pp** | -14.93 to +9.99 pp | 0.6238 / 0.7529 | -4.90 to +2.21 pp |
| **B. Event-locked `buzz` vs cross-event baseline** | 14 | 47.81% | 54.22% | **-6.41 pp** | -13.51 to +1.09 pp | 0.9362 / 0.1278 | -8.61 to -4.74 pp |

On the 13 shared stretches, raw pooled pair proportions were `159/321` (**49.53%**) for `buzz` vs `528/1,099` (**48.04%**) for `calm` (`+1.49 pp`), showing why equal stretch weighting matters when a few busy stretches hold many pairs. In the 2,000-replicate fixed-seed Monte Carlo event shuffle (`seed = 2026123101`), the cross-event null mean was **54.19%** (95% null range **48.74% to 59.65%**), matching the exact analytical cross-event expectation (**54.22%**), with `1,982 / 2,000` shuffled replicates at or above the observed same-event rate (`p_shuf = 0.9910`).

**Why the cross-event control matters.** On several date stretches (`20190410`, `20191003`, `20200703`, `20200706`), cross-event agreement exceeded 60%, yielding an observed cross-event background of **54.22%** across pairs drawn from different rapid runs on the same recorder and date stretch (these tracks alone do not establish the cause of that background). Conditioning on the specific `buzz` event did not increase pairwise agreement above that cross-event background; same-event pairs agreed less than cross-event pairs across every leave-one-stretch-out subset (`-8.61` to `-4.74 pp`). As an exploratory post-scoring check noted in review by `@cheack`, scoring the same pairs by recorder rotation direction (`slope * side of A`) rather than toward-`A` sign reduced the cross-event gap from `-6.41 pp` to `-2.08 pp` (LOSO `-3.56` to `+0.21 pp`) while leaving `buzz` vs `calm` null (`-7.1 pp`, `-18.2` to `+4.6 pp`), indicating that most of the negative cross-event offset reflects the toward-`A` sign convention rather than active avoidance between neighbours, with the `FAIL` verdict unchanged.

### Frozen gate evaluation

| Gate | Requirement in [plan.md](plan.md) | Observed | Status |
| --- | --- | --- | --- |
| Support | `n_shared >= 10`, `n_el >= 10`, `n_firm >= 10` | `13`, `14`, `13` stretches | PASS |
| G1 (`buzz` vs `calm`) | `diff >= +5.0 pp`, `CI_lo > 0`, `p_1s <= 0.05` | `-2.23 pp`, `CI_lo = -14.93`, `p_1s = 0.6238` | FAIL |
| G2 (event-locked) | `excess >= +5.0 pp`, `CI_lo > 0`, `p_shuf <= 0.05` | `-6.41 pp`, `CI_lo = -13.51`, `p_shuf = 0.9910` | FAIL |
| G3 (`both_say_buzz == "yes"`) | `diff > 0` vs `calm` | `-4.34 pp` | FAIL |
| G4 (LOSO stability) | `min(LOSO) > 0` for both primary contrasts | `-4.90 pp` and `-8.61 pp` | FAIL |
| G5 (exceeds silent pauses) | `buzz - calm > silent - calm` | `-2.23 pp` vs `+11.47 pp` | FAIL |
| Exclusion bound | Either primary `CI_hi < +20.0 pp` | `+9.99 pp` and `+1.09 pp` | **FAIL** (rules out `>= +20 pp`) |

## Secondary contrasts and sensitivity checks

| Contrast (equal stretch weight) | Stretches | Arm 1 | Arm 2 | Diff (pp) | 95% boot CI (pp) | Sign-flip *p* (1s / 2s) | LOSO (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `both_toward` (`delta_B > 0` and `delta_C > 0`) | 13 | 29.74% | 32.22% | -2.48 | -18.29 to +12.23 | 0.6162 / 0.7686 | -6.83 to +2.99 |
| `both_away` (`delta_B < 0` and `delta_C < 0`) | 13 | 18.93% | 18.68% | +0.25 | -9.43 to +10.60 | 0.4810 / 0.9619 | -2.96 to +2.36 |
| `both_rev` (both neighbours reverse bearing sign) | 13 | 8.69% | 8.75% | -0.05 | -9.34 to +8.78 | 0.5068 / 0.9873 | -2.99 to +3.23 |
| `firm` (`both_say_buzz == "yes"`) vs `calm` | 13 | 46.56% | 50.90% | -4.34 | -18.59 to +8.84 | 0.7104 / 0.5796 | -7.88 to +0.61 |
| `silent` pauses vs `calm` | 13 | 59.29% | 47.83% | +11.47 | +1.04 to +24.09 | 0.0371 / 0.0742 | +6.87 to +13.18 |
| `buzz` vs `silent` | 13 | 49.63% | 55.45% | -5.82 | -18.37 to +4.77 | 0.7974 / 0.4058 | -7.72 to -1.44 |
| Sensitivity: `sep >= 30 deg` (`buzz` vs `calm`) | 13 | 49.75% | 51.83% | -2.08 | -16.86 to +11.61 | 0.6089 / 0.7832 | -5.73 to +2.88 |
| Sensitivity: `sep >= 0 deg` unfiltered (`buzz` vs `calm`) | 14 | 48.17% | 50.16% | -1.99 | -14.37 to +9.09 | 0.6197 / 0.7607 | -4.58 to +2.00 |
| Sensitivity: 7-day stretch grouping (`gap <= 7`) | 8 | 47.95% | 52.81% | -4.87 | -24.22 to +12.62 | 0.6875 / 0.6328 | -9.83 to +2.36 |
| Sensitivity: `no-hum` (`BLE2018-384` min 46 dropped) | 12 | 47.85% | 52.84% | -4.99 | -20.84 to +8.68 | 0.7310 / 0.5391 | -7.91 to -0.20 |
| Sensitivity: zero-delta excluded (`0` pairs dropped) | 13 | 48.67% | 50.90% | -2.23 | -15.54 to +9.58 | 0.6238 / 0.7529 | -4.90 to +2.21 |
| Sensitivity: unpaired all stretches (`16` vs `14`) | 16/14 | 51.21% | 51.55% | -0.34 | -12.61 to +11.64 | unpaired (`seed=20261246`) | -3.60 to +3.83 |

The unpaired all-stretches CI resamples 16 `buzz` stretches and 14 `calm` stretches independently (`M = 10,000`, `seed = 20261246`, added during implementation because `plan.md` assigned seeds only to paired contrasts), and its LOSO range omits each of the 17 union stretches in turn.

**Symmetric pairwise correlation `r_sym(delta_B, delta_C)` (13 shared stretches):**

| Variant | `buzz` `r_sym` | `calm` `r_sym` | Diff | 95% boot CI | Exact arm-swap sign-flip *p* (1s / 2s) | LOSO diff | All stretches (`buzz` / `calm` / diff) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw slopes | -0.0870 | -0.0372 | -0.0498 | -0.1389 to +0.0561 | 0.8004 / 0.3994 | -0.0929 to +0.0011 | -0.0931 / -0.0296 / -0.0635 |
| Clipped `[-5, +5]` deg/min | -0.0589 | -0.0341 | -0.0248 | -0.1795 to +0.0569 | 0.6868 / 0.6267 | -0.0948 to +0.0054 | -0.0792 / -0.0260 / -0.0531 |

The `r_sym` sign-flip p-values enumerate all `2^13 = 8,192` paired arm swaps (`buzz` vs `calm`) across the 13 shared stretches in exact rational arithmetic, and its LOSO range omits each shared stretch in turn before recomputing pooled `r_sym(buzz) - r_sym(calm)`.

**Note on the `silent` pause control:** Ordinary silent pauses of 10 to 40 s showed higher stretch-weighted same-sign agreement than `calm` minutes (`+11.47 pp`, 95% CI `+1.04` to `+24.09 pp`, two-sided sign-flip *p* = 0.0742) and higher agreement than `buzz` events (`buzz - silent = -5.82 pp`). Here `silent` served only as an acoustic specificity control for `buzz`, not as a pre-registered claim; any apparent pause excess is strictly exploratory and could reflect shared group pauses, tracking continuity, or recording geometry rather than an acoustic response.

## Data accounting, faults, and limits

- **Input accounting:** Of `6,457` rows in [minutes.csv](../turn-to-hunter/minutes.csv), `467` were excluded from non-Blake sites and `2` `calm` rows failed the `days.csv` `kind == "sperm"` screen, leaving `5,988` Blake Escarpment rows (`762` `buzz`, `4,432` `calm`, `794` `silent`) across `37` UTC dates (`24` consecutive-date stretches, `14` seven-day stretches). At `sep >= 20` degrees, zero qualifying pairs had `delta_i == 0` (`0/367` `buzz`, `0/1104` `calm`, `0/478` `silent`).
- **What these tracks can and cannot establish:**
  - This is a retrospective reanalysis of reused Blake Escarpment bearing slopes from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), not a real-time forecast and not new biological encounters.
  - Slopes measure horizontal bearing changes of detected click trains from a seafloor lander (`[-95, -5]` s vs `[5, 95]` s around `A`'s anchor), not 3D whale trajectories. Motion directly toward or away from the recorder produces no bearing change.
  - Qualifying requires both `B` and `C` to keep clicking long enough after the event to fit `[5, 95]` s slopes; click loudness and tracks that fall silent or leave the detection sector are missing from `minutes.csv`.
  - Rapid click runs are automated detections without human audio verification, and `minutes.csv` cannot establish whether `B` or `C` heard `A` or whether a coordinated response occurred more slowly, later than 95 s, or among whales within a few hundred metres.
- **Next step:** Testing coordinated responses among multiple listeners requires synchronized multi-whale movement tags (or closely spaced arrays tracking whales continuously even through silence) on independent encounters with verified buzz arrivals.

## Replay and independent verification

Run offline with Python 3.11+ standard library only from the repository root:

```sh
python3 -I experiments/buzz-pair-coordination/analyze.py
python3 -I experiments/buzz-pair-coordination/recount.py
```

`analyze.py` verifies the SHA-256 digests of all three input files, reproduces [summary.txt](summary.txt), and prints the verdict (`FAIL`). `recount.py` implements the full specification independently from [plan.md](plan.md) without importing `analyze.py` (using `Decimal` parsing, bitmask sign-flip enumeration, exact rational `r_sym` arm-swaps, and direct hierarchical aggregation inside every Monte Carlo replicate) and asserts exact agreement on every data line of [summary.txt](summary.txt), including all 17 per-stretch rows, all secondary/sensitivity rows, all correlations, and every frozen gate.
