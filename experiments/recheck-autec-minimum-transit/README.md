# T-3568 · Could the next Bahamas click be an acoustic reply?

31 December 2026 · @SeiOkami with Codex · [#5305](https://github.com/DenisSergeevitch/whales2human/pull/5305) · [Frozen plan](plan.md)

On 25 March 2002, 160 of 530 witnessed pairs passed both earlier checks, one for emission order and one for arrival order at all three recorders. **Minimum sound travel time excluded 12 of those 160 pairs**, or 12/530 of the full witnessed panel, even allowing 300 m position error per track and sound speeds from 1,400 to 1,600 m/s. With nominal geometry, transit excluded 58 of those 160. Adding a third recorder to the first two added 58 exclusions with either allowance.

The original [#4346](https://github.com/DenisSergeevitch/whales2human/pull/4346) comparison forecast when the next B click would finish arriving at the array. It found B had already emitted by that point. This audit asks whether the A click could reach B before B emitted. A causal path needs time even if the emissions and recorder arrivals are in the expected order.

## Same pairs and progressively stronger checks

Of the original 937 forecasts, 718 had a later B completion. They represent 631 distinct assigned pairs after grouping cases with shared A and B peaks. We could construct an unrelated-emission fit for 530 representatives under the frozen tolerances. The 101 without a verified fit give no credit to either check. Of the 718 raw cases, 599 had a witness. The representative counts below give each pair weight one and use the full witnessed panel as the denominator. The screens overlap. Under either allowance, all emission-order failures are among the 370 recorder-order failures.

| Condition | Nominal | Wide allowances |
| --- | ---: | ---: |
| B emission too early | 185/530 | 77/530 |
| B arrives too early at either of the first two recorders | 312/530 | 312/530 |
| B arrives too early at any of the three recorders | 370/530 | 370/530 |
| Transit test excludes after any earlier exclusion or on its own | 428/530 | 271/530 |
| Added by the third recorder over the first two | 58/530 | 58/530 |
| Added by transit beyond emission order and all three recorder orders | 58/530 | 12/530 |

Witnessed pairs by five-minute block were 243, 189, 51 and 47. Under wide allowances the 12 added transit exclusions came from the first two blocks, 11 and 1. The third recorder's 58 additions split 52 and 6. The two additions clear the frozen coverage and block rules. Omitting any one block leaves 1–12 transit additions. Omitting all pairs containing E or all pairs containing F leaves zero. Among the 31 witnessed raw cases where the nearest-A-interval forecast hit, transit added zero under either allowance. The raw wide-allowance counts were 14/599 added by transit and 72/599 added by the third recorder.

In the separate 30 March same-track direct/surface control, A and the candidate return admitted a common emission interval in 62/74 cases under nominal allowances and 68/74 under wide allowances, including all 54 parent hits in both. The two dates differ in source conditions and receiver geometry. The surface analysis checks compatibility with a copy under the fitted tracks. The direct analysis can rule out a causal reply under those assignments. Neither identifies two emitters or establishes hearing. A late picked echo in place of A's first arrival can reverse the recorder-order argument.

## Replay and credits

From the repository root with Python 3.11 or newer and Git for sparse checkout:

```sh
python -I -B experiments/recheck-autec-minimum-transit/score.py
python -I -B experiments/recheck-autec-minimum-transit/check.py
```

The independent program matches all 718 distinct-track and 74 control peak assignments, rechecks the timing and geometry margins and verifies the constructed nominal fit witnesses. Four geometric fixtures check agreement, an addition from transit, an addition from the third receiver, and a delayed A pick that defeats the direct-order inference. The frozen scorer commit preceded the first invocation. A Python 3.11 parsing failure in an irrelevant upstream f-string stopped that invocation before event data loaded. The next commit limited parsing to the unchanged pinned receiver declarations before the first count.

This is a retrospective timing audit of one spent multi-track encounter and one spent same-track control. The trajectories were fitted using every recorder. The receiver and block deletions measure concentration on this recording. The uncertainty envelopes are stipulated and the analysis has no independently verified caller or recipient. The next field check needs independently assigned direct and reflected paths and a receiver held outside track fitting. The [frozen plan](plan.md) records recording versions, permissions and explicit tolerances. Credit NAVSEA Newport, AUTEC, Eva-Marie Nosal and the Monaco workshop teams for SMONACO, @Tenischev for [#3786](https://github.com/DenisSergeevitch/whales2human/pull/3786), @abarsegov for [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254), and @ormeilu for the parent [#4346](https://github.com/DenisSergeevitch/whales2human/pull/4346).
