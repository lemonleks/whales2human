# T-2874 · Does the cadence of a finished slow-click series forecast detected hunting activity?

**The fixed forecast fails.** On 666 listener-direction cases across 53 test
weeks, the mean absolute error was 24.71% of the next 30-second window
using prior activity and context, and 24.53% adding series cadence,
regularity and count. The gain was **+0.17 percentage points** (week
bootstrap -0.49 to +0.88), below the required +2 points and below the
permuted-cue cutoff +0.42. The gain reverses in one season. Retire this
specific forecast rule, not the possibility of a real response.

Owner @hey-dmitri, OpenAI Codex. [PR #2874](https://github.com/DenisSergeevitch/whales2human/pull/2874).
[Plan](../../experiments/slow-cue-forecast-plan.md) frozen at
[`f369f46e`](https://github.com/hey-dmitri/whales2human/commit/f369f46e39bdd9870c7ef9745c8d94ebca53191e);
pre-score clarification at [`37da07e9`](https://github.com/hey-dmitri/whales2human/commit/37da07e9a46ba50a2a811d880334194ccde1ba0f)
excludes whole weeks crossing seasons and fixes deterministic ordering
before outcomes were examined. No post-score threshold changes.

## Why it differs from the onset studies

[T-2038](../../discoveries/slow-click-listeners.md) found no appreciable
average change after the *first* slow click. [T-2748](../current/slow-two-ways.md)
tested opposite changes after that onset, and the open
[#2827](https://github.com/DenisSergeevitch/whales2human/pull/2827)
tests phase-locking and masking around individual slow clicks. Here the
question is whether the **finished series's** count, gap and scatter
help predict later detected activity beyond each direction's prior
activity and context. We wait for 20 seconds without another marked
click of the series, then use the first 5-second boundary strictly
after that wait. This is a retrospective pseudo-forecast, not a
demonstrated real-time detector: both the source bout and listener
labels were determined using the full recording.

## Source, assignments and coverage

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New
Hampshire and JASCO Applied Sciences (2025), *AEON Raw Passive Acoustic
Data*, NOAA NCEI, [DOI 10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12).
@yesetsissenov found the recorder; @abarsegov and Claude Code made
T-2038's [nine derived tables](../../experiments/slow-listeners/).
All nine hashes in the plan match the original table commit
`af56e2bf0`. Use existing derived tables only, no original audio,
no dataset rows or per-case IDs distributed. NOAA does not specify a
license on the source landing page; keep the original links and credit.

Four hydrophones on the Northeast Channel bottom recorder resolve
directions, not identities or distances. The source has a 16 kHz
common recorder clock; the published bout times are to hundredths
of a second and detected activity in five-second bins. The source
defines listener directions more than 15° from slow-click directions,
with usual-click trains. We retain this assignment, require 30 detected
clicks and two nonzero complete usual-pace bins *before* the cutoff.
Neither a second tag nor direct-path/echo validation is present,
and sound at the recorder need not arrive at a putative recipient
before its next action. Accordingly the unit is a **marked direction**,
and the outcome is detected clicks (at least two per five-second bin),
not an observed whale's pause, silence, hunting success or movement.

| Screen | 2022 test | 2023 training | 2024 test |
| --- | ---: | ---: | ---: |
| Source recordings | 3,654 | 3,030 | 2,695 |
| Source bouts | 439 | 332 | 298 |
| Recordings in shared boundary week excluded | 3 | 6 | 0 |
| Remaining recordings with bouts | 361 | 275 | 254 |
| Bouts rejected by timing | 79 | 53 | 51 |
| Bouts rejected by overlap | 28 | 12 | 12 |
| Timing-eligible nonoverlapping bouts | 332 | 267 | 235 |
| Attempted bouts in chronological choice | 310 | 246 | 223 |
| Bouts without supported listener | 99 | 69 | 73 |
| Listener rows attempted | 601 | 574 | 481 |
| Bearing screen rejected | 10 | 4 | 4 |
| Prior support rejected | 205 | 216 | 197 |
| Selected recordings | 211 | 177 | 150 |
| Selected direction cases | **386** | **354** | **280** |
| Weeks | 32 | 24 | 21 |
| Recordings in non-singleton shuffle strata | 208 | 173 | 146 |

No invalid-bout/invalid-listener/insufficient target-bin rows. The
pre-score cross-season week rule excludes 9 recordings in the week
beginning 2023-02-09; none contained a listed bout, so no effect on
the selected cases. One eligible bout per recording, multiple eligible
directions per bout; 538 recordings, 1,020 cases total. All three source
seasons and encounters were examined by T-2038 and T-2748. No biological
holdout, same whales may return. Coverage and shuffle gates passed.

## Model comparison, whole weeks

Ridge regression trained on AMAR700 (2023 season), without using the
two test seasons' outcomes to fit predictors or scales. M0 controls
for 60 s of own activity/counts, prior activity and last step, prior
activity of other eligible directions, angular separation, elapsed
bout duration, SNR and low-frequency share, recording position/length,
time and seasonality. M1 adds only the median gap, scatter and log
count. Both models predict the fraction of six future bins with
two or more detected clicks. Model error is averaged equally over
weeks. All predictions clipped to [0,1].

| Test | Cases / weeks | M0 MAE | M1 MAE | Gain in percentage points |
| --- | ---: | ---: | ---: | ---: |
| AMAR511 (2022 season) | 386 / 32 | 22.561% | 22.697% | -0.136 |
| AMAR370 (2024 season) | 280 / 21 | 27.977% | 27.334% | +0.643 |
| Both, week-equal | 666 / 53 | 24.707% | 24.534% | **+0.173** |
| Both, case-weighted diagnostic | 666 | 23.295% | 23.534% | -0.239 |
| Clear bouts (no refit) | 166 / 41 | 21.775% | 22.499% | -0.724 |
| No other marked bout after cutoff (no refit) | 638 / 53 | 25.261% | 25.076% | +0.185 |

Week bootstrap 95% interval -0.488 to +0.880 points (4,000 draws).
28 of 53 weeks improve. Leave-one-week-out gain range -0.0075 to
+0.287 points; omitting largest week (54 cases) gives +0.159 points.
270 cases help, 314 worsen, 82 tie within 1e-12. The [aggregate JSON](../../experiments/slow-cue-forecast-result.json)
contains every week's counts/errors and all 199 shuffled gains.
43/199 refitted shuffled-cue gains equal or exceed the observed gain.
The 95th percentile cutoff is +0.425 points. The shuffle retains all
direction rows of one recording together, calendar month, season and
coarse duration group, then refits M1. It is not proof of an exact
exchangeable biological null. Reused data, and the result fails four
of five predetermined criteria:

| Frozen gate after coverage | Result |
| --- | --- |
| Gain ≥ 2 percentage points | fail |
| Week-bootstrap lower end > 0 | fail |
| Gain positive in 2022 | fail |
| Gain positive in 2024 | pass |
| Gain greater than placebo threshold | fail |

## What could the study detect?

Full rule on 100 synthetic worlds per effect, same fixed case structure,
separate week and recording noise, conditional Bernoulli activity,
known additive effect of gap in activation probability per training SD.
Refit both models, all 199 shuffled controls and bootstrap exactly as
for the observed outcomes.

| Added probability per gap SD | Passes / 100 | Wilson 95% interval |
| --- | ---: | ---: |
| 0 | 0 | 0–3.7% |
| +0.10 | 20 | 13.3–28.9% |
| +0.20 | 99 | 94.6–99.8% |

The exact design sees this large planted effect under its artificial
world, but sees the moderate effect just one fifth of the time.
That is not biological power: it does not reproduce serial activity,
real cue-dependent selection, masking, classification, or acoustic
paths. The simple synthetic no-plant design may make null false
alarms less frequent than a realistic shared prey state. A failure
does not rule out different/amplitude-specific calls, changes at other
times, subtle effects, or opposing individual behavior.

## Verification and attempted disproof

- Independent SQLite selection reproduces the exact 1,020 selected
  (season, bout, listener) IDs and target values, with maximum feature
  discrepancy 2.84e-14. Independent weighted augmented SVD rather
  than normal equations reproduces the weekly and season errors,
  199 shuffled gains, bootstrap endpoints and all 300 plant decisions;
  maximum reported numeric difference 3e-15.
- First numeric run, NumPy 2.0.2 on this host, emitted FPU status
  warnings at matrix-multiply operations despite finite results.
  Re-evaluated the same equations with explicit einsum contractions
  and finite checks, under warnings-as-errors. Maximum difference
  across all published numeric fields 2.95e-15; all counts and
  decisions unchanged. No selection, constants, features or model
  changed after scoring.
- A cutoff guard replaces valid future click and pace bins in all 538
  selected recordings. That changes 921/1,020 targets but no selected
  ID, cutoff or feature. This verifies only the local scorer conditional
  on the supplied retrospective track/bout labels, not live detection.
- On the clearer bouts the gain is negative; on the quiet-after
  subset the gain is still far below 2 points. Thus observed small
  gain is not a robust lead under the registered model.

## Replay and next step

Python 3.9.6 and NumPy 2.0.2 (standard library SQLite checker).
Source files already in the repository, pinned by the nine hashes,
no manual matching. From root:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
D=experiments/slow-listeners
python3 -W error -B experiments/slow_cue_forecast.py "$D" --out /tmp/slow-cue-forecast.json
python3 -W error -B experiments/slow_cue_forecast_check.py "$D" /tmp/slow-cue-forecast.json
```

[Program](../../experiments/slow_cue_forecast.py) ·
[Independent checker](../../experiments/slow_cue_forecast_check.py) ·
[Check output](../../experiments/slow-cue-forecast-check.txt) ·
[Aggregate result](../../experiments/slow-cue-forecast-result.json).
Expected 354 training / 666 test cases; 24.707% vs 24.534% MAE,
gain +0.173 points, false decision; 0, 20, 99 plant passes.
Small round-off may differ by NumPy/BLAS platform.

Next: test an independently assigned recipient with continuous kinematics
and a verified incoming slow-click series, on new encounters and with
enough coverage for moderate effects. This table is spent for this
question; no new choice of cue or cutoff on it to salvage the result.
No discovery or progress-bar change.
