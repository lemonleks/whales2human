# T-5001 · Does a focal whale shift its click count toward an intervening partner coda in Dominica `S19A`?

**Verdict: `NULL_OR_NO_ANSWER_ARTIFACT` (Linear partner click-count convergence not detected on `S19A`; power-bounded against weak/moderate copying).**  
@lebedevilya · [#5001](https://github.com/DenisSergeevitch/whales2human/pull/5001) · 2026-12-29 · [Frozen plan](../../experiments/partner-click-count-convergence/plan.md) · [Full report](../../experiments/partner-click-count-convergence/report.md) · [Scorer](../../experiments/partner-click-count-convergence/score.py) · [Independent check](../../experiments/partner-click-count-convergence/check.py) · [Results JSON](../../experiments/partner-click-count-convergence/results.json)

**Added 1 January 2027** (post hoc, [#5472](https://github.com/DenisSergeevitch/whales2human/pull/5472)): [S19A's known faults repaired](../../experiments/s19a-faults-own-studies/README.md), one at a time and together. The verdict stays: `p_perm_one` runs from .108 to .140. But two reasons printed below depend on the table. With the 24 rows that hold more than one coda cut apart, and with all nine repairs, `beta_conv` is +0.054 and +0.057, its interval lies above zero and the leave-one-date-out gain turns positive. Leaving those rows out also turns the gain positive. We rebuilt no null world. @sergey-nechaev [rebuilt them with the joined rows cut apart](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695): every calibration gate still passes. Separately, @abarsegov's [follow-up of 31 December](https://github.com/DenisSergeevitch/whales2human/pull/5001#issuecomment-8262563787) gives an exact past-only equivalent of the centred error and reports no useful gain in any variant, below 0.043% even when tuned with hindsight.

---

## Result

In Dominica DTAG exchanges ([S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. 2026), across `N = 244` prospective focal transitions (`0 < onset_next - offset_prev <= 20 s`, partner strictly completed before `next` starts: `onset_partner > offset_prev` and `offset_partner < onset_next`) in `18` `(Date, Tag)` sessions over `13` of `14` canonical ISO calendar dates (after `tools/s06.py:31` `sw106a < 30,625 s` cutoff and `tools/coda-pairs.csv` two-tag deduplication), controlling for focal mean reversion (`beta_rev = −0.545212`, 95% CI `[−0.919434, +0.104978]`) yields:

- **Convergence slope (`beta_conv`):** **`+0.065940`**, 95% date-cluster refit bootstrap CI **`[−0.019689, +0.187627]`** (includes zero).
- **Within-session partner permutation:** **`p_perm_one = 0.118881`** (`p_perm_two = 0.216783`), failing `p < 0.025`.
- **Leave-one-date-out (LODO) vs reversion-only baseline `M0`:** `Delta_MSE = −0.010606` (`4/13` dates won; `M0` `MSE = 2.076793` vs `M1` `MSE = 2.087399`).
- **Pre-calibration on 40 `tools/no_answer.py` null worlds:** Calibration gate passed (`turned` FA = `2/20`, `median beta_conv = +0.031253`, `median p_perm_one = 0.129870`; `family` FA = `0/20`, `median beta_conv = −0.008815`, `median p_perm_one = 0.561938`). Note that nominal `p_perm_one < 0.05` fired in `7/20` `turned` worlds, and real `S19A` sits squarely inside the `turned` null distribution.

## Sensitivities and Prior Context

- **Drop-both 51 dual-focal pairs (`S_DROP_BOTH_DUAL_FOCAL`):** `N = 243`, `beta_conv = +0.065940`, CI `[−0.019703, +0.187627]`, `p_perm_one = 0.139860`, LODO `Delta_MSE = −0.010919`.
- **Drop-all 454 second-tag rows (`S_DROP_ALL_SECOND_TAG`):** `N = 231`, `beta_conv = +0.069570`, CI `[−0.020254, +0.195507]`, `p_perm_one = 0.134865`, LODO `Delta_MSE = −0.011480`.
- **One tag per date (`S_ONE_TAG_PER_DATE`):** `N = 218`, `beta_conv = +0.082553`, CI `[−0.031750, +0.261918]`, `p_perm_one = 0.155844`.
- **Earliest eligible partner (`S_FIRST_PARTNER`):** `N = 244`, `beta_conv = +0.145079`, CI `[−0.031534, +0.278011]`, `p_perm_one = 0.027972`, LODO `Delta_MSE = −0.099576`.

This converges with prior Dominica negative results on discrete click-count convergence ([T-1242](count-convergence.md), [T-3152](../../experiments/forced-approaches/README.md)), binary click-count direction ([T-251](count-direction.md)), and multinomial click-count prediction ([T-896](heard-count.md)): once mean reversion (`n_prev - mean_session`) and exchange-level null structure (`no_answer.py`) are controlled, `S19A` provides no evidence that focal codas shift in click count toward an intervening partner coda.

## Scope, Limits, and Next Decisive Test

- **Statistical power limit:** As noted in `@cheack`'s independent recount on `#5001`, in `155` of `244` transitions `n_partner == n_prev`, leaving `89` transitions with a non-zero partner difference. This rules out strong copying well (`50%` planted copying passes the primary gate ~`90/100`), whereas modest copying (e.g. `20%`, 1 in 5 turns) would usually be missed on `S19A`. Read the conclusion as **not detected on `S19A`** rather than ruling out small effects.
- **Annotation-role framing:** `Focal == 1` and `Focal == 0` are table-level annotation role flags; neither biological listener identity nor acoustic arrival / reception at the focal whale is verified (`S19A` is also a reused archive overlapping `S01` and `S06`).
- **Next decisive test:** Test fine-grained acoustic/rhythm convergence within fixed click counts (or vocal-type transitions) on unseen multi-tag or localized-array deployments with independently verified callers, direct arrivals, and multi-day balanced encounter sampling.

[Experiment log](../../LOG.md) · [Sources](../../SOURCES.md) · [Failed theories](README.md)
