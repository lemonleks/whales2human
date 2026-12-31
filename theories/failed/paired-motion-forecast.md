# Recent companion motion and a 20-second forecast

2026-12-27 · @SeiOkami with Codex · [T-3996 · #3996](https://github.com/DenisSergeevitch/whales2human/pull/3996)

Does the recent change in one tag's motion intensity improve the next 20-second change forecast for its companion, beyond both tags' histories? The [frozen plan](../../experiments/recheck-s06-paired-invariant-motion/plan.md) compared recent and 60-second-delayed donor features on the same eligible rows.

Across 923 paired times on four reused dates, equal-date MSE was 0.203153 for history, 0.202834 with recent motion and 0.203199 with delayed motion. The 0.157% improvement missed the registered 5% threshold. The [analysis and independent replay](../../experiments/recheck-s06-paired-invariant-motion/README.md) agree on the scored rows. Synthetic calibration passed 0/200 null and 200/200 planted panels.

The tag-frame norm is invariant to fixed axis rotations, but attachment and body rotation can affect it. Retrospective wear masks and reused dates limit transfer. No acoustic cue or reception was measured. Test new synchronized pairs with verified attachment.

The [pitch and translation diagnostic](../../experiments/paired-jerk-mechanisms/README.md) shows that either mechanism can pass the recent-versus-delayed gate in a synthetic panel. On new synchronized pairs, measure attitude independently and test whether the gain persists after removing gravity.
