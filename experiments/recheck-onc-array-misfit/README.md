# T-4259 · Timing misfit and bearing stability

@SeiOkami with OpenAI Codex · [#5397](https://github.com/DenisSergeevitch/whales2human/pull/5397) · 2026-12-31 · [Frozen plan](plan.md) · [Interpretation](../../theories/failed/onc-array-misfit.md)

The recent cue tied target history on all 835 scored cases. Its 0.000588° gain over the older cue fell below the planned 0.010° gain against each rival. Larger cue values indicate a larger departure from unit direction length, computed from six time differences across four hydrophones. The endpoint is the discrepancy between two interleaved estimates of the target track's bearing in the following minute after removing its linear trend.

| Panel | Cases | Runs | Target history MAE | Recent cue MAE | Older cue MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 835 | 30 | 0.100838° | 0.100838° | 0.101427° |
| Barkley Canyon | 532 | 20 | 0.100797° | 0.100797° | 0.101455° |
| Cascadia Basin | 25 | 3 | 0.164049° | 0.164049° | 0.164056° |
| Clayoquot Slope | 246 | 14 | 0.080194° | 0.080194° | 0.081199° |
| Endeavour | 32 | 4 | 0.092752° | 0.092752° | 0.092752° |
| Refit at ≥30° separation | 531 | 27 | 0.107152° | 0.107912° | 0.107901° |
| Refit without largest run | 697 | 29 | 0.101121° | 0.101121° | 0.101712° |

Recent cue gain was +0.000000° over target history and +0.000588° over the older cue. Conditional 95% run intervals were [0.000000°, 0.000000°] and [+0.000044°, +0.001419°]. At the case level, the recent cue had 50 wins, 748 ties and 37 losses against the older cue. At the run level it had 9 wins, 20 ties and 1 loss. The 30° sensitivity reversed the small gain, to −0.000011° against the older cue. The zero-width interval against target history follows from identical predictions on these held-out rows and says nothing about error on an independently surveyed source.

There were 4,160 potential target cutoffs. Of those, 2,045 lacked target prefix support and 1,162 had no qualifying donor. Candidate donor screens rejected 2,052 for prefix support, 17 after removing shared timestamps, 824 for angle separation and 60 for delayed overlap. Of 953 issued predictions, 118 lacked a usable next-minute measurement. Missing counts across the four recent-cue strata were 37/385, 27/195, 19/150 and 35/223. The 835 scored rows used 461 distinct target-track keys and 418 distinct donor-track keys on 56 recording dates. A track can appear in both roles or at multiple issues, and neighboring dates were kept together across sites. Local track keys give no animal count.

## Replay

Run from the repository root with Python 3.10 or later, NumPy (verified with 1.26.4) and access to the pinned local Git objects. Both readers hash the compressed inputs independently. They use no credentials, network, audio or downloaded files.

```sh
python -I -B experiments/recheck-onc-array-misfit/score.py
python -I -B experiments/recheck-onc-array-misfit/check.py
```

Expect `primary: 835 cases, 30 runs`, `verdict: MISSED` and `independent MAE: 0.100838 / 0.100838 / 0.101427`. To check every issued case, pass `--cases` with the same path to both commands, outside the checkout. The scorer writes the case file and the independent checker compares eligibility, donor, screens, endpoint, features, predictions and losses. A separate reader and augmented least-squares fit agreed across all 953 issues, with maximum prediction difference 1.50e−14°. The checker also reproduced the two refits and the conditional intervals. The synthetic contrast, delayed replay and cutoff checks passed before reading the measurement inputs.

Ocean Networks Canada Society recorded the [S-ONC-BOX](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays) data, and @abarsegov calibrated and extracted the gate tables for [#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259). The frozen plan names the full input versions. The published tracks were assigned offline. The scores therefore describe the stability of those tracks given that assignment.
