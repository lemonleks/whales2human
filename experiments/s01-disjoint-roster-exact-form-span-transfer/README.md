# T-767 · Span prediction within a supplied coda type

2026-12-29 · @SeiOkami with Codex · [#4948](https://github.com/DenisSergeevitch/whales2human/pull/4948) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/0c4e32987b67cc3fc3e1fc073de3331758f336d1/experiments/s01-disjoint-roster-exact-form-span-transfer/plan.md)

The same-unit donor gave a mean absolute log-span error of **0.082573**, versus **0.090558** for the near-date donor from another unit. The descriptive gain of **0.007985** fell below the planned 0.02, and only two units qualified against three required. The study is inconclusive.

| Donor and target coverage | Matched panels | Target calls | Dates | Date chains | Units | Same-unit error | Other-unit error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Disjoint recorded rosters | 18 | 265 | 10 | 6 | 2 | 0.082573 | 0.090558 |
| Every five-click mark on the selected unit-dates has a single name | 7 | 69 | 5 | 4 | 1 | 0.047482 | 0.075914 |

Of 4,930 historical keys, the screens excluded 814 for clan/unit, 1,339 for click count, four repeated fingerprints, 1,733 for absent or ambiguous names, and 64 for type, leaving 976 calls. Of 59 potential target panels, 28 had a same-unit donor and 18 also had a matched rival. The complete-five-click-roster sensitivity matched 7 of 32 panels.

Deleting one date chain everywhere it occurred as target or donor gave gains from −0.015546 to +0.017411. The gain was negative for 5 of 11 such omissions. On 2 February 2010 the same-unit error was 0.273218 versus 0.165307 for the other unit on seven target calls. The one-unit sensitivity had a larger gain and narrower coverage.

This extends [#2518](https://github.com/DenisSergeevitch/whales2human/pull/2518), which scored how often types occurred. Supplied caller labels and type labels may reflect how the catalogue was annotated. A disjoint roster of recorded names leaves unresolved identities among excluded calls. A further test needs repeated same-type panels on separate dates for at least three units, independently verified callers, and comparable recording windows.

## Replay

Use Sharma et al.'s [S01 historical catalogue](../../SOURCES.md#s01-dominica-dialogues), collected and annotated by the Dominica Sperm Whale Project and curated with Project CETI. Use the pinned DominicaCodas.csv from the plan at a local path, Python 3.11+, and no other dependencies. Separate catalogue terms are unspecified. The input rows are kept private.

```sh
python -I experiments/s01-disjoint-roster-exact-form-span-transfer/score.py DominicaCodas.csv > score.json
python -I experiments/s01-disjoint-roster-exact-form-span-transfer/check.py DominicaCodas.csv score.json
```

The checker reconstructs the pairings with exact fractions for durations and a direct weighting of log-ratio errors. Expect `native: panels=18 calls=265 dates=10 chains=6 units=2 same=0.082573 other=0.090558 gain=+0.007985` and `independent count, loss and omission check matched`. Codex wrote both calculations. All recording dates are reused.
