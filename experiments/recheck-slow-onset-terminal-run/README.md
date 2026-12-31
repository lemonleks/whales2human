# Does the decline precede the slow click?

[T-3946](../../theories/current/quiet-baseline.md) · [#5160](https://github.com/DenisSergeevitch/whales2human/pull/5160) · 30 December 2026 · @SeiOkami with OpenAI Codex

**Unresolved.** In 96 real and earlier false starts paired within an AEON recording and hunting direction, lowering the forecast by 10% saved 23.34 squared clicks at the real start and 19.46 at the false one. The extra saving was **+3.88 (95% week interval −13.25 to +22.69)**. A baseline that knew the order of the recent clicks improved the false-start forecast by only 0.41 squared clicks (−3.75 to +4.95) and changed the extra saving by +0.02 on the same pairs. A decline already under way remains a possible explanation.

## Comparison

[#5067](https://github.com/DenisSergeevitch/whales2human/pull/5067) applied the same discount and found +0.43 extra saving on 217 differently selected pairs. It used two preceding 20-second count totals. Here both models use those totals and the same earlier reference windows. The ordered-history model also uses the difference between the first and last ten seconds of the latest total and the number of empty five-second bins at its end. Both fits use 2,640 windows from 149 cases in 19 weeks on AMAR700, away from marked bouts. A matched false start is in the same file and direction, with the same number of final empty bins and similar earlier totals. The outcome is the number of detections in 20 seconds beginning at the first complete bin at least 2.7 seconds after the estimated second slow click.

| Audit recorder | Pairs | Weeks | Savings at real starts | Savings at false starts | Extra saving | False-start baseline gain from ordered history |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR511, 2022 | 58 | 25 | 29.09 | 13.52 | +15.58 | +0.58 |
| AMAR370, 2024–25 | 38 | 14 | 14.57 | 28.54 | −13.97 | +0.15 |
| Pooled | 96 | 39 | 23.34 | 19.46 | +3.88 | +0.41 |

Savings are reductions in mean squared count error. The model using two totals alone saved 23.95 at real starts and 20.09 at false starts, a difference of +3.86. With ordered history, the undiscounted forecast expected 1,220.24 detections at real starts, against 949 observed, and 1,223.25 at false starts, against 1,243 observed. The discount improved 60 real-start forecasts, tied 3 and worsened 33. It improved 55 false-start forecasts, tied 5 and worsened 36. Leaving out the largest week (eight pairs) gave +4.44 extra saving. Across all single-week deletions it ranged from −2.79 to +7.85. The interval crosses zero and the seasonal signs differ, so the planned comparison does not establish extra saving at a marked start.

The 96 pairs covered 83 starts in 82 files on 66 UTC dates. Of 1,047 cases in the two audit seasons, 50 had another marked bout in the span and 495 had an empty latest 20 seconds. The remaining losses were 107 without an earlier control, 126 without common earlier references, 48 without an active placebo of the same trailing duration and 125 outside the total-count tolerances. This leaves the effect on sparsely detected directions unresolved.

## Independent check and timing limit

A second implementation rebuilt the counts with cumulative sums, matched candidates in reverse time order and fit the coefficients by Cholesky decomposition in raw count units. It reproduced every scored case, exclusion, chosen control and fitted prediction to within 5e-14 clicks. These are arithmetic checks on the same sound. The cutoff check changed counts from the real forecast boundary onward without changing any of the 96 pairs or forecasts. Changing only the four outcome bins at a chosen false start left its own features and earlier references intact. It changed which comparison was selected in **11 of 96 pairs**, because the same sound also appeared in the histories of later candidate false starts. The matching check therefore fails for those false starts, with the plan and the score preserved. A false start comparison can use information that would only appear after its own forecast time.

The recorder's direction and estimated second arrival do not establish a tracked whale or when it heard the sound. Changes in visibility, shared conditions, later marks used to assign a direction and masking by loud arrivals can affect the counts. A next test needs a distinct tagged hunter with eligibility determined before the call, its received click times and covered hunting activity before and after them. The earlier comparison must be chosen before its outcome is available.

## Replay

Run from the repository root with Git, Python 3 and the source commit present. The programs verify the nine SHA-256 digests before reading the [T-2038 tables](../slow-click-guide/plan.md#data). No external packages or downloads are needed.

```sh
python -I experiments/recheck-slow-onset-terminal-run/score.py
python -I experiments/recheck-slow-onset-terminal-run/check.py
```

The scorer prints `M0 gap=+3.863104 M1 gap=+3.879554 change=+0.016450` and `verdict UNRESOLVED`. The independent check prints `false-target perturbations changing retrospective match=11`. For a case-by-case comparison, give both commands `--ledger` with the same private output path, running the scorer first. The second command then prints `CHECK_PASS` and the maximum numerical difference. The score was frozen before running at [e128374084a5b78c32860ee048b31cb9d8a85c47](https://github.com/SeiOkami/whales2human/commit/e128374084a5b78c32860ee048b31cb9d8a85c47). [Frozen plan](plan.md).

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) was collected by the University of New Hampshire and JASCO Applied Sciences, identified for the project by @yesetsissenov and annotated by @abarsegov. The archived release is *AEON Raw Passive Acoustic Data* (2025), NOAA NCEI, and its landing page names no licence. All three seasons were previously used. [Source DOI](https://doi.org/10.25921/3xxc-dy12).
