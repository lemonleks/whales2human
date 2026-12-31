# T-2893 · Does upward acceleration warn that regular search will end?

2026-12-31 · @SeiOkami with Codex · [#5289](https://github.com/DenisSergeevitch/whales2human/pull/5289) · [Frozen plan](plan.md) · [Retired prediction](../../theories/failed/ascent-speed-search-end.md)

**Unsupported under the planned rule.** On 212 forecasts from 31 dives in five reused Dominica encounter groups, recent upward acceleration lowered weighted Brier loss from **0.084211 to 0.084033**, a gain of **0.000178** (whole-group bootstrap −0.004898 to +0.005255). The planned gain was 0.005. An acceleration measurement from the preceding minute gave 0.084131. The recent coefficient was positive in every fit, but the gain was positive in only three of the five groups and changed sign in three single-group omissions.

| Analysis | Windows | Dives | Groups | Rival | Recent acceleration | Earlier acceleration | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 212 | 31 | 5 | 0.084211 | 0.084033 | 0.084131 | +0.000178 |
| Possible shared runs removed | 185 | 30 | 5 | 0.101537 | 0.103043 | 0.102403 | −0.001506 |
| Dives with long listed gaps omitted | 205 | 30 | 5 | 0.084695 | 0.084052 | 0.084744 | +0.000643 |

Each comparison uses the same windows for its three forecasts. The primary score contained 28 terminal windows, each on a different dive. The rival missed 21 windows at probability 0.5 and the recent-acceleration model missed 23. With predictions fixed, removing one scored group gave gains from −0.001343 to +0.002331. The interval bootstraps the observed groups with predictions held fixed. It remains compatible with a modest gain.

The forecasts were issued during an ascent observed in earlier pressure samples and while the wearer had just been listed as clicking. Both models knew the depth, dive age, upward speed and click history. The added cue was the change in speed between two ten-second intervals ending at release. The endpoint was the last regular mark within the pressure-bounded dive. Training used only preceding encounter groups. The question reverses the predictor and endpoint from the climb forecast in [#3468](https://github.com/DenisSergeevitch/whales2human/pull/3468). [T-2893](../../theories/current/own-clock.md) and [T-3097](../../theories/failed/hunt-gap-timing.md) tested the last listed click at a ten-minute horizon.

## Coverage and limits

Nine of ten tag records passed the frozen elapsed-time depth check. The Dominica alias for 134a still gave 8.44 m median absolute discrepancy, above the 2 m gate. The 441 primary release candidates with qualifying acoustic history included 78 without catalogue bracketing, 32 without the shallow brackets and one whose terminal mark had already passed. Of the 330 eligible releases, 212 received forward predictions. The remaining 118 fall in the initial training groups. Across all eligible dates, the shared-run quarantine removed 47 release keys, added zero and changed the final mark for 49 of the common keys. This screen detects possible duplicate marks from gap fingerprints. It cannot resolve authorship of every mark or guarantee continuous detection.

The result limits this particular short-term forecast on the reused recordings. A recorded ending can precede the wearer's true last click. Additional records with independently checked acoustic coverage and synchronized pressure could separate this source uncertainty from a movement effect.

## Replay

Use Python 3.11+ with NumPy and SciPy. Supply the ten pinned [S06](../../SOURCES.md#s06-depth-and-posture) files in `../private/S06` and the pinned [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) catalogue as `../private/clall.txt`. The pressure files are by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, CC BY 4.0. Credit Marques and the cue-rate collaborators and Dominica Sperm Whale Project for the acoustic source. The catalogue terms permit local analysis here. No source rows are included.

~~~sh
python -I -B experiments/recheck-ascent-speed-search-end/score.py --clicks ../private/clall.txt --sensors ../private/S06 --cases ../private/cases.csv
python -I -B experiments/recheck-ascent-speed-search-end/check.py --clicks ../private/clall.txt --sensors ../private/S06 --cases ../private/cases.csv
~~~

Expect `primary: 212 forecasts, 31 dives, 5 groups; Brier 0.084211 / 0.084033 / 0.084131` and `UNSUPPORTED`. The second implementation independently rebuilds pressure windows, regular runs and labels and fits with Newton's method. It matched all 1,269 release rows across the three analyses, including exclusions and labels, with at most 2.84×10⁻⁸ difference in weights or probabilities. A direct calculation from the case weights reproduced all three primary Brier values. Synthetic checks exercised known acceleration information, equal predictions when that cue was constant, an isolated trailing mark and a truncated dive. The scorer took about eight seconds. The independent replay took less than a minute.
