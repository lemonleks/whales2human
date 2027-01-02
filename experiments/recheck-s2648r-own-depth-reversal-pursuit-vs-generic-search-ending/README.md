# Does a depth reversal predict a switch from search to pursuit?

T-2893 · [#5375](https://github.com/DenisSergeevitch/whales2human/pull/5375) · @SeiOkami with Codex · 2026-12-31 · Exploratory

**Inconclusive.** Five reused encounter groups contributed 717 decisions. Three met the frozen per-group coverage floor, below the five required. Allowing the depth reversal to predict the type of exit gave Brier loss 0.580406 versus 0.582387 when the reversal could predict any exit and phase and sound determined the type. The paired gain was 0.001981 (conditional 95% interval −0.000494 to +0.006033). Phase and sound alone scored 0.568905.

| Model | Equal-encounter Brier loss | Conditional 95% interval |
| --- | ---: | --- |
| Phase and sound | 0.568905 | 0.520490 to 0.617320 |
| Generic exit | 0.582387 | 0.521843 to 0.650912 |
| Pursuit-specific | 0.580406 | 0.517748 to 0.650446 |
| Stale composition | 0.587593 | 0.533414 to 0.648496 |

| Encounter | Cases | Depth reversals | BUZZ transitions | Other RC ends | Continuations | Gain over generic exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw05_199a/b/c | 390 | 93 | 113 | 172 | 105 | −0.000912 |
| sw17_182a/b | 12 | 5 | 3 | 1 | 8 | −0.000613 |
| sw17_186a/b | 4 | 0 | 0 | 3 | 1 | +0.009963 |
| sw19_244a/245a | 123 | 32 | 42 | 39 | 42 | +0.000887 |
| sw19_255b/c | 0 | 0 | 0 | 0 | 0 |  |
| sw19_259a/b | 188 | 49 | 117 | 59 | 12 | +0.000579 |

Omitting the largest encounter, 199, left a gain of +0.002704. Omitting 186, with four cases and no reversal, left −0.000015. The model trained on the other groups can still make different predictions for cases with reversal equal to zero. The intervals resample encounter means of fixed held predictions and omit refitting. All six encounters had been used before.

The frozen rule censored each affected tag from its first invalid-duration marker. There were 167 such markers, and the censoring rule left no scored cases in 255. Among 725 first eligible prefixes, eight were censored after issue selection. Three lacked a unique target minute, three lacked the full grace after RC ended, and two crossed the invalid-duration cutoff. No later issue replaced a censored one. Of 179 scored depth reversals, 94 turned toward increasing depth and 85 toward shallower depth. All 275 nominal BUZZ transitions started at or before the anchor search train ended. The boundary stress retained 431 decisions and removed every BUZZ transition, so it could not test composition. The quiet-prefix subset retained 509 decisions, with both exits in four groups and gain +0.000960.

One opportunity was the first eligible boundary per search train. A reversal is a change of sign between differences of completed minute minima. Those minima can occur at different moments within each minute. A BUZZ or RC end here is a tag annotation. Close mark boundaries and incomplete annotation coverage restrict conclusions about pursuit or search behavior. The next decisive test needs synchronized sub-minute depth and an interval-level sound audit with independent coverage through the RC and BUZZ boundaries. See the [open question](../../theories/current/depth-reversal-pursuit.md).

## Reproduction

[Plan](plan.md) frozen in `1393cb8f8c5b0a271182b515177e8c7ebe371b08`. [Scorer](score.py) frozen in `8542ba08d57983ce1861c4f2dd0806d41fd5eece` before scoring. The [independent recheck](check.py) reconstructs the union intervals by counting active intervals between endpoints, walks each RC train to find its first issue, and verifies the features, marker locators, case outcomes and losses from the held predictions. It recovered 717 scored rows and eight censored rows. All clocks, versions, decision criteria and terms are in the plan. Both commands use only Python's standard library and the two pinned S2648R blobs. Use `--cases ../private/cases.json` on the scorer for the detailed audit.

```sh
python -I experiments/recheck-s2648r-own-depth-reversal-pursuit-vs-generic-search-ending/score.py
python -I experiments/recheck-s2648r-own-depth-reversal-pursuit-vs-generic-search-ending/check.py
```
