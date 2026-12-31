# T-4064 · Within-buzz pitch shift (pitch_mean - pitch_first) in S299R (`12` day-clusters, `15` whales)

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4064](https://github.com/DenisSergeevitch/whales2human/pull/4064)
- **Frozen plan:** [`experiments/s299r-buzz-pitch-change-within-train/plan.md`](../../experiments/s299r-buzz-pitch-change-within-train/plan.md) (committed in `22bf46779` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-pitch-change-within-train/score.py) · [`check.py`](../../experiments/s299r-buzz-pitch-change-within-train/check.py) (pure Python stdlib, max diff `2.776e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within foraging buzzes (`label == 'BUZZ'`) before the first active sonar in `S299R`, does mean body pitch shift upward or downward relative to buzz-start pitch (`pitch_mean - pitch_first`, rad)? **Yes (`SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `1,074` observations), `P1` averages **`+0.1491`** (`12/12` positive days, exact two-sided `p_day = 0.00049`, 95% CI `[+0.0998, +0.1995]`), and every pre-registered guard passes `p_day < 0.01` with the same sign: `G1` `+0.1749` (`p = 0.00098`), `G2` `+0.1374` (`p = 0.00049`), `G3` `+0.1504` (`p = 0.00049`), `G4` `+0.1446` (`p = 0.00049`).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (rad) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), `BUZZ` trains) | 12 | 15 | 1,074 | `+0.1491` | `0.00049` | `12/12` | `[+0.0998, +0.1995]` |
| **`G1`** (Deep buzzes (`depth_first >= 200 m`)) | 12 | 14 | 815 | `+0.1749` | `0.00098` | `11/12` | `[+0.1114, +0.2363]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 808 | `+0.1374` | `0.00049` | `12/12` | `[+0.0893, +0.1855]` |
| **`G3`** (Longer buzzes (`duration >= 5.0 s`)) | 12 | 15 | 1,011 | `+0.1504` | `0.00049` | `12/12` | `[+0.1019, +0.1998]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 1,651 | `+0.1446` | `0.00049` | `12/12` | `[+0.0964, +0.1920]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `pitch_mean - pitch_first` compares the buzz-wide mean against the initial sample rather than resolving start-to-end pitch curves, and all `15` whales (`12` day-clusters) are Norwegian males.
- **Next decisive test:** Compare high-rate (`>= 5 Hz`) pitch trajectories from buzz onset to buzz end across pelagic and benthic foraging dives on multi-region DTAGs.



**Exploratory matched regular-train control (@sergey-nechaev):** Regular click trains (`RC`) also level out slightly (`+0.0478 rad`, `11/12` days), but matching each buzz to same-whale `RC` trains within `0.1 rad` starting pitch, `150 m` starting depth, and `0.5x–2x` duration (`745` matched buzzes across all `15` whales) yields `+0.1375 rad` (`12/12` days, `p = 0.0005`) for buzzes vs. `+0.0013 rad` (`8/12` days, `p = 0.96`) for matched `RC` trains — a difference of `+0.1362 rad` (`11/12` days, `p = 0.0015`).

## Reproduction

```bash
python3 -I experiments/s299r-buzz-pitch-change-within-train/score.py --self-test
python3 -I experiments/s299r-buzz-pitch-change-within-train/score.py --data-dir "$D" --json-out "$D/t4064.json"
python3 -I experiments/s299r-buzz-pitch-change-within-train/check.py --data-dir "$D" --score-json "$D/t4064.json"
```

## When deep regular clicking resumes

A follow-up on the same tags compared mean-minus-opening pitch with matched regular click trains after subtracting the previous search train's pitch shift. The excess was −0.0665 rad in the only retained block after requiring resumed deep clicking (7 of 135 eligible buzzes). Without that requirement, it was +0.0406 rad (44 of 378, three blocks). The main comparison required six blocks, and the support changed between screens. The role of final ascent remains unresolved. Test continuous pitch and pressure on new tags with pursuit and ascent marked independently. [#4693](https://github.com/DenisSergeevitch/whales2human/pull/4693) · [Results and replay](../../experiments/s299r-nonterminal-buzz-pitch/README.md).
