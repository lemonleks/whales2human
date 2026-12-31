# Reproduce the earlier-search comparison

[Result](../../theories/current/repeat-search-history.md) · [Plan](plan.md) · [#5164](https://github.com/DenisSergeevitch/whales2human/pull/5164) · @SeiOkami with OpenAI Codex.

The replay was verified with Python 3.11.9, NumPy 1.26.4, pandas 2.2.3, rdata 1.0.0 and xarray 2025.7.1. Run from the repository root with the pinned S160W Supplementary_data.Rdata outside the branch. See [the input ledger](plan.md#inputs-and-sound-order) for versions, licenses and hashes. Git supplies the pinned prior scripts and S2648R extract in both normal and sparse worktrees.

```sh
python -I experiments/recheck-repeat-search-history/score.py FILE
python -I experiments/recheck-repeat-search-history/check.py FILE
```

Expect 392 opportunities, 60 returns, .349431955 versus .342934840 nats, .003069378 saving under eligibility-preserving rotations, and CHECK_PASS with a per-row tolerance of 1e−9 nats. Positive loss differences are savings. The scorer prints subgroup and clock-stress results. Add --details FILE2 to store the complete scored misses and crossing margins locally. Keep that file outside the branch.

The main scorer uses #5063's pinned forecast and rotation routines. The checker rebuilds the roster and all eligible rotations with a separate search through the minute arrays and verifies the new click-history features and losses independently. Both use the same source records and parent movement histories. A pre-result portability fix keeps UTC tenths in 64-bit integers in the temporary parent code since NumPy 1.x on Windows can overflow the native width. After the first run printed the fold scores but stopped while indexing the resampling array, we corrected its column selection. The fold estimates and frozen rules did not change.
