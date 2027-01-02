# Post-overlap acoustic and coda-type perturbation in focal annotation roles (`S19A`)

**Verdict:** `NULL_OR_NO_ANSWER_ARTIFACT` (exploratory reanalysis of familiar Dominica DTAG exchanges `S19A`, Assayag et al., 2026; no discovery or progress-bar check changed).
**Author:** @lebedevilya · **Frozen plan:** [`experiments/post-overlap-perturbation/plan.md`](../../experiments/post-overlap-perturbation/plan.md) (`9db184f471`) · **Full report:** [`report.md`](../../experiments/post-overlap-perturbation/report.md) · **Scorer / verifier:** [`score.py`](../../experiments/post-overlap-perturbation/score.py) · [`check.py`](../../experiments/post-overlap-perturbation/check.py)

**Added 1 January 2027** (post hoc, [#5472](https://github.com/DenisSergeevitch/whales2human/pull/5472)): [S19A's known faults repaired](../../experiments/s19a-faults-own-studies/README.md), one at a time and together. The verdict stays: no p falls below .088 and no interval excludes zero. The point values below depend on 24 rows that hold more than one coda. With those rows cut apart, P1 is +0.0028 (here +0.0156), P2 −0.0158 (+0.0041) and P3 −0.0061 (+0.0102), so the signs of P2 and P3 are not stable. We rebuilt no null world. @sergey-nechaev [rebuilt them with the joined rows cut apart](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695): every calibration gate still passes.

## Question and Method

In `S19A` (Assayag et al., 2026; Dominica Sperm Whale Project), `Focal == 1.0` and `Focal != 1.0` are **annotation roles** on a single tag recorder; timestamp overlap on one recorder cannot independently verify a second caller or acoustic arrival at the tag wearer. When a focal-role (`Focal == 1.0`) coda `i` is overlapped in time by a non-focal-role coda on the same tag (`TsTo_other < TsTo_i + Dur_i` and `TsTo_other + Dur_other > TsTo_i`), does the immediately following focal-role coda `i+1` (`0 < gap <= 10.0 s` within the same normalized `(Date, Tag, Bout, Whale)`) shift in tempo (`P1`), show larger absolute tempo perturbation (`P2`), or switch coda type more often (`P3`) than matched non-overlapped focal-role codas in the same `(Date, Tag, CodaType_i)` stratum?

- **Date normalization:** Published `S19A` splits March 2015 across numeric `03` and Hebrew `מרץ` strings (including `sw061b` across `02-03-2015` and `02-מרץ-2015`). Dates are normalized to canonical calendar dates BEFORE forming sequences, strata, and date clusters (`14` calendar days, `53` informative strata, `988` informative transitions; the original 17-raw-string run with `979` informative transitions is retained in `report.md` for transparency).
- Two-tag copies from `tools/coda-pairs.csv` (`454` S19A lines mapped via unique `codaNUM2018`) are retained when detecting overlap on each tag and excluded when counting focal-role transitions (`103` transitions excluded; `0` single-tag near-duplicates).
- Eligible deduplicated transitions: `1090` (`545` overlapped, `545` non-overlapped).
- Pre-calibrated BEFORE unblinding on 20 `--world turned` and 20 `--world family` `tools/no_answer.py` null worlds (recomputing timestamp overlap from moved non-focal-role calls).
- **Post-hoc `sw106a` attachment-cutoff sensitivity (`tools/s06.py:31`, `TsTo < 30625.0 s`):** Excludes `65` post-detachment rows (`18` eligible transitions, leaving `1072` eligible / `975` informative transitions) on BOTH real `S19A` and all 40 `tools/no_answer.py` calibration worlds.

## Results (Normalized Calendar Dates: 14 Days, 988 Informative Transitions)

| Estimand | `Delta` | Date-Cluster 95% CI | `p_perm` | `turned` FA | `family` FA | LODO Range | Supported? |
| --- | ---: | --- | ---: | ---: | ---: | --- | --- |
| P1 (`Delta_tempo`) | +0.015563 | `[-0.006859, +0.047026]` | `0.1824` | `0/20` | `0/20` | `[+0.006791, +0.021092]` | No |
| P2 (`Delta_abs_tempo`) | +0.004057 | `[-0.012886, +0.024931]` | `0.7016` | `1/20` | `0/20` | `[-0.001017, +0.006847]` | No |
| P3 (`Delta_switch`) | +0.010177 | `[-0.021209, +0.051508]` | `0.6352` | `0/20` | `0/20` | `[+0.003212, +0.020255]` | No |

All three estimands passed null-world calibration (`<= 2/20` false alarms in both `turned` and `family` worlds), and all three real-data contrasts are null (every 95% CI spans `0`, every `p_perm >= 0.1824` vs Bonferroni `alpha = 0.0167`). Post-hoc `sw106a` attachment-cutoff screening (`-18` transitions; `P1 = +0.014617`, `p = 0.2129`; `P2 = +0.004897`, `p = 0.6592`; `P3 = +0.014611`, `p = 0.4643`; calibration `<= 2/20` on all 40 worlds), original 17-raw-date-string grouping (`979` informative transitions; `P3 = +0.008696`, `p = 0.7186`), and secondary sensitivity checks (`decision_tree_coda_type`, `gap <= 5.0 s`) all agree. Next: test sub-coda click-level timing or inter-coda gap shifts on independent paired-tag recordings with verified caller identity and measured arrival rather than single-recorder annotation roles in `S19A`.
