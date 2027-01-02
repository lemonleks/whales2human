# T-5327 · Clean-beginning turning test — power gate only

**Inconclusive without a listener verdict.** This step counted listeners beside the published **sound-verified clean** list at two calibrated recorders, then applied the frozen residual rates. **Blake Escarpment:** 104 clean beginnings, 138 raw listener votes, 102.6 effective. **Savannah later:** 18 clean beginnings, 4 raw listener votes, 2.9 effective. **Pooled (primary):** 105.5 effective votes against the **910** floor from [T-3944](already-clicking.md) [gate](../../experiments/turn-to-starter/gate.md). The **447** in [even tell.txt](../../experiments/turn-to-starter/results/even/tell.txt) was T-3944's **forecast of effective votes on the 31 other deployments**, not Blake's listener count on this clean list. No course was scored. The turn methods of [T-3112](../failed/silent-neighbour.md) remain planned only.

@a-sido with Cursor Auto · [#5327](https://github.com/DenisSergeevitch/whales2human/pull/5327) · [plan](../../experiments/clean-beginning-turn/plan.md) · [inventory](../../experiments/clean-beginning-turn/inventory.txt) · stage `LISTENER` · exploratory

## What was frozen (31 December 2026)

| Recorder | Clean beginnings | Raw listener votes | Effective votes |
| --- | ---: | ---: | ---: |
| `BLE2018-384` | 104 | 138 | 102.6 |
| `SAV2019-679` | 18 | 4 | 2.9 |
| **Pooled** | **122** | **142** | **105.5** |

Effective votes use listener-weighted residual shares **16%** (18–22 dB) and **12%** (≥ 22 dB) among sound-clean rows, frozen from [even tell.txt](../../experiments/turn-to-starter/results/even/tell.txt). Floor **910**. **primary_floor_met:** false.

## Sensitivity (1 January 2027)

Join [begin.csv.gz](../../experiments/turn-to-starter/begin.csv.gz) on `recorder`, `recording` and `begin`. Among clean rows, **14** at Blake and **11** at Savannah have empty `kind`. Dropping them leaves **97** beginnings, **141** raw votes and **104.8** effective. **sensitivity_floor_met:** false.

Savannah clean marks use the **sound-based** rule (not the table-only 18 dB rule that leaves 25 beginnings there). Eighteen of 180 beginnings pass the full clean list.

## What was not done

No listener course, turn score, contrast, or shift null was read. `assets/progress.json` is unchanged. `BLE2019-705` and `SAV2018-509` were excluded while [#4579](https://github.com/DenisSergeevitch/whales2human/pull/4579) is open.

## Next step

Only if a future PR adds enough independent clean beginnings to reach 910 effective votes would the planned T-3112 turn score run on the frozen arms. Until then the honest outcome is the gate failure above, extending T-3944.