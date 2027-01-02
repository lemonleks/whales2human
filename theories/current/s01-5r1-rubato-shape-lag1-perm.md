# T-4206 · Fixed-type lag-1 rubato-shape persistence ln(ICI4 / ICI1) in Dominica 5R1 codas (S01) (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S01` data** (Stage 2; fixed-type `5R1` excess lag-1 persistence met `p < 0.01` across `P1` and `G1`–`G4` incl. social-unit clustering; zero listener or causation claim)
- **PR:** [#4206](https://github.com/DenisSergeevitch/whales2human/pull/4206)
- **Frozen plan:** [`experiments/s01-5r1-rubato-shape-lag1-perm/plan.md`](../../experiments/s01-5r1-rubato-shape-lag1-perm/plan.md) (committed in `99374df98` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s01-5r1-rubato-shape-lag1-perm/score.py) · [`check.py`](../../experiments/s01-5r1-rubato-shape-lag1-perm/check.py) (`CHECK_PASS counts_exact=True`)
- **Dataset & earlier looks:** Reused `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, `5R1` subset; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier looks: W01, W04, T-2631, T-3074, T-4158–T-4162, T-4179–T-4183.

## Plain-language summary

Strictly within `5R1` codas in `S01`, does final-to-opening ratio `ln(ICI4 / ICI1)` show positive lag-1 Spearman persistence above 200 within-date permutations? Across `48` qualifying calendar dates (`1364` items), `P1` is **`0.2436`** (`37/48` positive, `p = 0.0001`, 95% CI `[0.1658, 0.3173]`). Guards: `G1` `0.2665` (`U=43`, `p=0.0001`), `G2` `0.2817` (`U=10`, `p=0.0013`), `G3` `0.2456` (`U=46`, `p=0.0001`), `G4` `0.2436` (`U=48`, `p=0.0001`). Outcome: **`EXPLORATORY_SIGNAL`**.

## Observed results vs. pre-registered guards

| Spec | Units | Lag-1 pairs | `mean_excess_rho` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `5R1` codas (`nClicks == 5`, 4 positive ICIs), ordered by `codaNUM2018` within `Date` (`>= 8` codas/date).) | 48 | 1364 | `0.2436` | `0.0001` | `37/48` | `[0.1658, 0.3173]` |
| **`G1`** (High-sample dates (`>= 10` codas/date).) | 43 | 1326 | `0.2665` | `0.0001` | `34/43` | `[0.1883, 0.3473]` |
| **`G2`** (Clustered by social `Unit` (mean of per-date excess lag-1 Spearman per `Unit`, excluding empty/`UNK`).) | 10 | 1360 | `0.2817` | `0.0013` | `10/10` | `[0.2049, 0.3624]` |
| **`G3`** (Trimmed duration `0.3 <= Duration <= 1.5` s (`>= 8` codas/date).) | 46 | 1298 | `0.2456` | `0.0001` | `37/46` | `[0.1672, 0.3205]` |
| **`G4`** (Known social units only (`Unit` non-empty and `!= 'UNK'`, by `Date`).) | 48 | 1364 | `0.2436` | `0.0001` | `37/48` | `[0.1665, 0.3201]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Individual caller rubato style or bout-level behavioral state.
- **Next decisive test:** Test whether `5R1` rubato shape persists across distinct callers on independent deployments.



**Date normalization, `G2` unit-date grouping, one-copy sensitivity, and catalogue-order scope:** Both `score.py` and `check.py` normalize `/` and `-` date separators (`48` calendar dates, `1364` pairs, `P1 = 0.2436`) and compute `G2` within each `(unit, calendar_date)` before averaging across dates within unit (`10` units, `1360` pairs, `G2 = 0.2817`, `p = 0.0013`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`100` later-listed duplicate rows dropped) yields `P1 = 0.2438` across `1264` pairs (`48` calendar dates, `p = 0.0001`). Because `codaNUM2018` need not follow acoustic onset order, all lag-1 findings are strictly bounded to adjacency in the filtered catalogue.

**By the clock (added 29 December 2026, [#4716](https://github.com/DenisSergeevitch/whales2human/pull/4716)).** `S01` is not in time order. Its rows of 2005 to 2010 are sorted by number of clicks ([T-1459](../failed/session-trend.md)), those of 2014 to 2016 by whale inside a bout ([#4681](https://github.com/DenisSergeevitch/whales2human/pull/4681)). On 353 matched `5R1` calls of 2014 to 2016 (10 dates, one tag per date) the date-level score `P1` is **`0.321` by the clock of `S19A`** and `0.413` in list order. It stays above zero by the clock (exact sign flips, p = 0.0020). On 10 dates the difference between the two orders is less sure (p = 0.0605). We have no clock for the earlier years. `G2` was not repeated. [Check](../../experiments/s01-clock-neighbors/README.md)

**Within the same wearer and minute (31 December 2026, [#5399](https://github.com/DenisSergeevitch/whales2human/pull/5399)).** The [local-control follow-up](../failed/wearer-5r1-shape.md) found a mean shape difference of 0.145371 for 93 adjacent wearer pairs and 0.140058 when ratios were reassigned within the same wearer's one-minute bout blocks. The improvement was −0.005313 (95% date interval −0.016861 to +0.003738), below the frozen +0.02 target. This estimates excess similarity over a local control on eight reused S19A dates.

## Reproduction

```bash
python3 -I experiments/s01-5r1-rubato-shape-lag1-perm/score.py --self-test
python3 -I experiments/s01-5r1-rubato-shape-lag1-perm/score.py --data-dir "$D" --json-out "$D/t4206.json"
python3 -I experiments/s01-5r1-rubato-shape-lag1-perm/check.py --data-dir "$D" --score-json "$D/t4206.json"
```
