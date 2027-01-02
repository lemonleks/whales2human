# M44 · Why the March overlap gain changed sign

@eugeneasib with OpenAI Codex. Codex acted as C1 researcher, read the scorer, wrote the local replay and arithmetic checks, and drafted the audit. This exploratory retrospective analysis uses the supplied unchanged [local plan](plan.md). No public preregistration is claimed.

## Question and decision

[SeiOkami and OpenAI Codex, #5306](https://github.com/DenisSergeevitch/whales2human/pull/5306) already reported March overlap MAE 6.777 to 9.523 min, gain −2.746 (26 decisions), and +1.337 (11) after omitting 4405963 in both roles. The known rounded difference was +4.083. The hypothesis was that discarded decisions had poor gains. Reassignment could also alter predictions or gap categories. Require 26 and 11 overlaps and reconciliation within 0.001 min. Duplicate receiver keys or an empty common overlap set leave accounting unresolved.

The added analysis joins both scored rosters by receiver tag and one-based chronological index **before** restricting to overlaps. Use equal decision weights and gain = own absolute error minus adjusted absolute error in minutes. For original A, reduced B and common C, take the following steps in the planned order.

| Step | Overlaps | Mean gain (min) | Increment (min) |
|---|---:|---:|---:|
| Original | 26 | −2.746474359 | |
| Keep C with old forecasts | 11 | +0.505303030 | +3.251777389 |
| Reforecast C | 11 | +1.337121212 | +0.831818182 |
| Include new overlaps | 11 | +1.337121212 | 0 |

Expected total +4.083595571 min, residual zero. Rounding the full shift gives +4.084 at three decimals. The 15 lost overlaps averaged −5.131111 min. Selection alone crosses zero. Two of 11 retained overlaps changed companion and forecast. Across both strata 131 and 71 scored decisions share 69 keys, with 16 companion changes, zero category changes and zero joint changes. Two newly scored decisions were disjoint. The fixed hypothesis, thresholds and accounting are unchanged.

## Exact offline layout and replay

Place this directory at `experiments/w2h50-m44/`. Its sibling `experiments/inputs/public/` is the input root. Use the exact bytes of each linked GitHub blob in DenisSergeevitch/whales2human at the indicated commit. Preserve the entire path in the first column below the input root, including the leading experiments directory. Use binary copies without line-ending conversion. SHA-256 values below are from the supplied manifest.

| Path | Git blob SHA | SHA-256 |
|---|---|---|
| [experiments/recheck-companion-return-at-departure/score.py](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/recheck-companion-return-at-departure/score.py) | 263bf9e5a90283f15b43fc860183cc5e0fdaa709 | d25ab9048f8fd946a5742e6fcaae034285f39557fccba4016f0b2fbf2ca88f08 |
| [experiments/up-together/dives.csv](https://github.com/DenisSergeevitch/whales2human/blob/39df4cc25ff3271bc66df2bb73a8aa34e459c36d/experiments/up-together/dives.csv) | 4a411f06f7d357f8de3f5b77b8747a4f639fc557 | 9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6 |
| [experiments/recheck-companion-return-at-departure/README.md](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/experiments/recheck-companion-return-at-departure/README.md) (optional background) | 0a859d8a3eab2a95295526c1712087fbeddc51bf | 217ea1fa65f0d9809a647b5ba1c41ae761d15ca8597aaf9b0dabd3483c95b324 |

The scorer and its README use commit `a51690aabe843a498875925174fefc6266130ea3`. The table uses `39df4cc25ff3271bc66df2bb73a8aa34e459c36d`. From the repository root with Python 3.10+ and the standard library only, run

```sh
python -I -B experiments/w2h50-m44/run.py
python -I -B experiments/w2h50-m44/check.py
```

In the supplied staging layout use `bundle/` in place of `experiments/w2h50-m44/`. The replay reads score.py as verified text, checks its DIGEST against all 2,106 rows, then uses only March tags. It prints aggregate CSV. The read-only check compares [summary.csv](summary.csv), reconstructs decisions in departure order with quarter-second units, checks exact rational accounting, boundary cases, planted changes and a shuffled identical-roster negative control. Success ends with `W2H_OK_M44`. Neither command needs the private join.

## Scope and credit

[S-GOC](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/SOURCES.md#s-goc-gulf-of-california-depth-tags) derives from [Irvine, Mate, Palacios and Follett 2019](https://doi.org/10.5441/001/1.rj857167), Movebank, CC0 1.0, with [field paper](https://doi.org/10.1002/ece3.3322). Original project work carries [MIT terms](https://github.com/DenisSergeevitch/whales2human/blob/a51690aabe843a498875925174fefc6266130ea3/LICENSE). Preserve the license and copyright notice for covered copies. Keep event rows and working tables local. Share aggregates only.

[NikitaZhidkov et al. #2405](https://github.com/DenisSergeevitch/whales2human/pull/2405) supplied the derived roster and studied joint returns. The closest work #5306 supplied both scenarios and the departure rule. [#5350](https://github.com/DenisSergeevitch/whales2human/pull/5350) studied hindsight selection on 52 March cases with equal tag weights. Here the latest eligible diver is selected at departure. Only the recent-history endpoint is needed. Older-history diagnostics, other cohorts and sensitivity scans are outside M44. No Git lookup or project execution was used.

The same completed dives, overlapping histories and one close group limit inference. Accounting depends on step order. Gap overlap under the clock guard establishes neither contact nor listening. The original prediction missed its target and T-2405 remains unresolved. Test the fixed rule prospectively in a separate synchronized group with continuous depth and direct observations of surface interaction.
