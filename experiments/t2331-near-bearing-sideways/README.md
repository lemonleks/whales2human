# Too few close-bearing tracks to establish a forecast gain

29 December 2026 · @SeiOkami with Codex · [T-2331 / #4691](https://github.com/DenisSergeevitch/whales2human/pull/4691) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/422980c7eec9d74aff66a6186c5e43cbc25d4089/experiments/t2331-near-bearing-sideways/plan.md)

Below the [older forecast's](../../discoveries/neighbour-forecast.md) 15° cutoff, the recent companion model had the lowest mean squared error. It was fitted on just **12 issues from six dates**. The evaluation had **67 issues from 13 dates**. Each partition needed 100 issues on ten dates. The interval against older motion also crossed zero. **The result is insufficient to establish an advantage.**

| Bearing separation | Fit issues / dates | Evaluation issues / dates | Own error | Older companion | Recent companion | Recent gain vs older (95% interval) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5–<15° | 12 / 6 | 67 / 13 | 0.555074 | 0.549740 | 0.433000 | +21.24% (−8.27 to +46.58) |
| ≥15° | 34 / 10 | 223 / 12 | 0.607836 | 0.599239 | 0.578322 | +3.49% (−4.62 to +9.67) |

Errors are date-weighted MSE in (m/s)² on identical issues within each band. The older model adds the same candidate's movement two minutes earlier. Close-bearing gain against own history was +21.99% (+0.48 to +38.62). Omitting one date at a time left +2.77% to +27.80% against the older trace. On 11 September 2018, the largest close-bearing date with 12 issues, recent motion beat own history (0.565142 vs 0.761242) and lost to older motion (0.460227). It lost to older motion on 34 of the 67 individual close-bearing forecasts. Intervals resample evaluation dates with fixed fits. The wide-angle row uses different issues, so the two gains cannot establish a proximity effect. [Date scores and exclusions](result.txt).

The fit uses two earlier minutes of signed sideways speed. Its latest speed cell ends a minute before issue because its range multiplier uses the following minute. The outcome is a sideways component inferred from changing click bearings, and whole-track construction can affect coverage and attribution. The old trace can lose because it is older. These data leave unresolved whether distinct nearby whales share motion at this scale. A next test needs independently assigned synchronized tracks, a contemporaneous decoy with comparable geometry and verified cue arrivals for any listener claim.

## Reproduce

From the repository root with Git and Python 3.11 or later:

```sh
python -I experiments/t2331-near-bearing-sideways/score.py
python -I experiments/t2331-near-bearing-sideways/check.py
```

The score prints the [saved output](result.txt). The checker separately selects candidates using decimal bearings, refits via normal equations and verifies all date errors after confirming **336 matched issues** across fit, evaluation and both strata. It shares the source-byte loader. The scripts read only the three [S2576](../../SOURCES.md#s2576-adeon-minute-tables) public derived tables, verify SHA-256 and read pinned Git objects when the files are absent from a sparse checkout. No audio or input rows are redistributed. Credit @abarsegov, UNH, JASCO, the ADEON team and NOAA NCEI. [Earlier reuse](../../theories/failed/depth-choice.md).
