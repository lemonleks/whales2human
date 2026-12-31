# T-2061 · Braking during an approach after a partner buzz

2026-12-29 · @SeiOkami with Codex · [#4917](https://github.com/DenisSergeevitch/whales2human/pull/4917) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/9d9c987a3eb3dfb9ce08f5ef5474d8a569c8ab76/experiments/partner-buzz-approach-braking/plan.md)

**Inconclusive.** A marked minute on A's tag left the error for B's signed braking at **22.018 m versus 22.018 m** from the two tags' movement and history alone. Predicting zero braking gave **19.234 m**. The minimum was four dates with at least five marked and five unmarked cases each. Only three qualified. The fitted cue adjustment was zero in all three date folds.

| Date | Eligible | Marked | History MAE, m | With cue, m | Mark minus unmarked residual, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 236 | 84 | 23.813 | 23.813 | +2.242 |
| 2017-07-01 | 33 | 9 | 18.162 | 18.162 | +2.546 |
| 2017-07-05 | 117 | 31 | 24.079 | 24.079 | −12.800 |
| Equal-date summary | 386 | 124 | 22.018 | 22.018 | −2.670 |

The largest date supplied 236 of 386 forecasts. Every single-date deletion left zero gain. Shifting the lexically first clock by −2 or +2 s gave 386 or 388 cases, respectively, with zero gain. Omitting the flagged S160W periods left eligibility identical. On the 342 cases with a later covered bin, the history error was 21.751 m. The available cue saved zero and the later placebo saved 0.009 m. The largest movement discrepancy between cue classes was on 5 July 2017, with less braking after a mark than after an unmarked minute once the baseline was taken off.

The 18,779 candidate direction-minutes included 6,020 with no qualifying A boundary, 17 with no B pre-cue boundary, 11,754 failing prior coverage, and 602 failing the pre-cue approach rule. No further mark or outcome coverage failures remained. All four S160W date groups stopped at the boundary or prior-coverage screens, so the scored result describes the three S148M dates. Cases share wearers and consecutive movement steps. Baseline filtering describes the archived labels. The time of buzz arrival at B, exact movement onset and prey position remain unknown. A useful next test would record synchronized pressure and direct buzz arrivals on new nearby pairs with measured pursuit histories and both cue classes.

**Why no 2019 group could qualify.** Following [@abarsegov's coverage check](https://github.com/DenisSergeevitch/whales2human/pull/4917#issuecomment-8257518545), we rechecked the two fit masks in the pinned S160W file. For each of the eight retained tags, take rows with a finite time and \`fitBool_baseline == 1\`. All 7,105 such rows also have \`fitBool_exposures == 1\`. The pinned reader sets \`pre\` only for times strictly before the first exposure-fit row on that tag. No baseline minute on those tags can meet both conditions. This exclusion is forced before the movement comparison. Membership in a model fit does not establish that a sonar transmission was audible. Omitting the flagged 2019 periods therefore cannot test robustness on the scored dates. The original three-date result stands. A new test would need a session-based exposure rule checked against an independent time log before scoring.

[T-2061](../../theories/failed/towards-buzz.md) tested movement toward the buzzer, while [#3980](../../theories/current/paired-pass-pressure.md) used unsigned changes during active passes. This analysis fixes the direction from positions before the cue and tests signed slowing outside exposure. It reuses all seven date groups considered, so it cannot advance a listener-stage check.

## Replay

From the repository root use Python 3.11.9, NumPy 1.26.4 and rdata 1.1.0. Put the [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) files named in the plan in an input directory outside Git. With `D` pointing to that directory, export the pinned public chart key as bytes. The loader checks every SHA-256.

```sh
git show 17a427defdd6b1d084c02b253203027dbef7eb91:experiments/buzz-key/reference.csv > "$D/reference.csv"
python -I experiments/partner-buzz-approach-braking/score.py "$D"
python -I experiments/partner-buzz-approach-braking/check.py "$D"
```

Use a shell that preserves bytes in the Git export. The checker independently joins timestamps with bucketed time maps, fits ridge by augmented least squares, and recomputes the equal-date gain. It agrees on all case keys and held predictions within 1e−8 across all six comparisons and prints `INCONCLUSIVE`. The cutoff check mutates later marks and outcome depth on a synthetic clock without altering the forecast inputs for that decision. For case-level verification use the scorer's optional `--private-cases` output outside Git.
