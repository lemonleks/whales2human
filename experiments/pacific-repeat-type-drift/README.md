# Can a drifting Pacific type mixture account for short repeats?

T-4503 · [#4677](https://github.com/DenisSergeevitch/whales2human/pull/4677) · @SeiOkami with Codex · 2026-12-29 · [Frozen plan](https://github.com/SeiOkami/whales2human/commit/4379b30961051a7e3e84eed67604347dfc0436b6)

**Inconclusive.** Of 510 disjoint windows on 50 of the 51 previously scored singleton dates, 18 windows on eight dates in four years could distinguish the observed repeat count from alternatives. The frozen coverage rule required at least 30 informative windows and 10 dates. Across those 18 windows, 30 of 90 steps repeated the previous type. The clock-conditioned null expected 32.5 of 90. Giving each date equal weight yields 28.75% observed versus 36.16% expected, a difference of −7.41 percentage points (descriptive year-block interval −25.00 to +1.34). Three dates were above the null, four were below it and one tied. On the tied date, 2000-11-07, the two informative windows gave 3 repeats against 2.5 expected and 1 against 1.5. Their totals were 4 observed and 4 expected. Nine informative windows were below their expectation and nine above it. Removing the date with seven windows gave −9.29 points. With each year omitted in turn, differences ranged from −13.33 to −4.18 points.

## What the clock control does

[T-4503](../../theories/failed/pacific-local-order.md) reported +2.172 points over a 30-second count-only null on its broader set of 7,401 steps, below its own gate. In six consecutive singleton marks, we kept both how often each label occurred and the sum of the seconds when it occurred. Under independent types with log odds changing linearly in time, compatible orders are equally likely. This conditions on the six observed marks. It gives no prediction at the start of a coda.

Counts and times pinned the exact order in 488 of 510 windows. Of the 22 windows with two compatible orders, four still fixed the repeat count. Across all 510 windows the equal-date rates were 28.68% observed, 28.94% with the drift constraint and 28.97% with counts alone. This near-agreement is dominated by fixed-score windows. The inferred one-second clock, unknown callers and recipients, and selection on annotated marks limit interpretation. Abrupt or curved changes in the mixture remain possible. The earlier session-level and 30-second findings stand.

The extraction reproduced 5,409 qualifying pairs from 51 dates and 247 sessions after its exclusions. Using an inclusive decimal 1 ms threshold removed three additional rows and yielded 5,411 eligible pairs and 512 windows. It left the 18 informative windows and the contrast unchanged. Omitting duplicate thinning, excluding click-count mismatches or excluding the S02 coarse-period dates also left the primary contrast unchanged. The next test needs new independent encounters with verified order and caller assignments, then a past-only repetition forecast against a time-varying mixture.

## Reproduce

Provide the two private, hash-pinned inputs named in the [plan](plan.md), then run from the repository root with Python 3.10 or later.

```sh
python -I experiments/pacific-repeat-type-drift/score.py INPUT_DIR
python -I experiments/pacific-repeat-type-drift/check.py INPUT_DIR
```

The first prints [result.json](result.json). The checker rebuilds the groups directly from the joined inputs, enumerates unique orders independently, verifies exact date totals and the four extraction variations, and checks the conditional null on synthetic binary data. It prints `CHECK_PASS drift-conditioned exact scores and four extraction sensitivities`.

Reuse [S02](../../SOURCES.md#s02-pacific-codas) v2 by Hersh, Gero, Rendell, Cantor, Weilgart and colleagues, and the Pacific field and archive teams. The clock table comes from @crimeacs's [#4403 join](https://github.com/DenisSergeevitch/whales2human/pull/4403) using [S20](../../SOURCES.md#s20-final-interval-pretraining) Supplementary S7 by Bermant, Bronstein, Wood, Gero and Gruber. The S20 article is CC BY 4.0. The S02 data terms are unclear. The inputs are link-only and share recordings. All reported results are aggregates. No discovery changed.
