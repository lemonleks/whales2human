# T-3592 · Order and direction of coda types: all numbers

@lebedevilya, corrected with an AI agent · [#3592](https://github.com/DenisSergeevitch/whales2human/pull/3592) · 2026-12-26, corrected 2026-12-27 · frozen plan `2e1b1c598` ([plan](plan.md)) · [result page](../../theories/failed/coda-transition-irreversibility.md)

**Verdict of the plan:** `PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV`. It stays on record and is **invalid**, because it rests on a faulty shuffle. See section 1.

> **Scope note:** Exploratory reanalysis of four familiar public catalogues (`S19A`, `S782M`, `S01`, `S02`). No discovery-table row or progress bar changes; no listener or semantic-meaning claim is made.

## 1. Added after scoring, 27 December 2026

Nothing in this section is in the frozen plan. Added after review.

**The fault.** The plan says the shuffle keeps `X_t != X_(t+1)`. It does not. It puts equal types side by side and then drops these pairs. The new shuffle swaps two calls, or turns a stretch round, only if no equal types meet. The swaps are those of [T-1852](../coda_order_reversibility.py). Swaps alone miss some orders when near types are forbidden too.

**Test on random order.** Each sequence was put in random order without repeats. A sound test gives p < .05 in about 5% of such sets.

| Set | Pairs the planned shuffle lost | Planned shuffle, p < .05 | New shuffle, p < .05 |
| --- | ---: | ---: | ---: |
| `S19A` | 17% | 1 of 200 | 12 of 200 |
| `S782M` | 15% | 37 of 40 | 3 of 40 |
| `S02` | 11% | 5 of 5 | 1 of 5 |

**Excess of `I_off` in bits.** 1,000 shuffles, 200 for `S02` and its clans, so the lowest possible p is .001 and .005. In the last column each call within one click of the last kept call is cut, and the shuffle never puts such types side by side.

| Set | Jumps | Planned excess, **invalid** | New shuffle | Without the top date | Inside blocks of ten | Jumps within one click | Types over one click apart: jumps, excess, p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Dominica, `S19A` | 222 | +0.206 | +0.231 (p 0.001) | +0.220 (p 0.001) | +0.231 (p 0.001) | 66% | 77, +0.078, 0.099 |
| `S19A_FOCAL_DROP_BOTH` | 219 | +0.217 | +0.243 (p 0.001) | +0.233 (p 0.001) | +0.243 (p 0.001) | 67% | 75, +0.090, 0.090 |
| `S19A_FOCAL_RAW` | 226 | +0.214 | +0.238 (p 0.001) | +0.228 (p 0.001) | +0.238 (p 0.001) | 66% | 79, +0.085, 0.072 |
| `S19A_FOCAL_GAP15S` | 202 | +0.181 | +0.191 (p 0.001) | +0.184 (p 0.001) | +0.191 (p 0.001) | 67% | 69, +0.055, 0.170 |
| Mediterranean, `S782M` | 2,603 | +0.244 | +0.188 (p 0.001) | +0.181 (p 0.001) | +0.132 (p 0.001) | 80% | 559, +0.018, 0.227 |
| `S782M_CLEAN_CONF80` | 1,710 | +0.200 | +0.160 (p 0.001) | +0.148 (p 0.001) | +0.132 (p 0.001) | 72% | 501, +0.030, 0.131 |
| `S782M`, Balearic | 1,140 | +0.192 | +0.167 (p 0.001) | +0.143 (p 0.001) | +0.091 (p 0.001) | 94% | 71, -0.034, 0.747 |
| `S782M`, Hellenic | 1,463 | +0.156 | +0.161 (p 0.001) | +0.162 (p 0.001) | +0.131 (p 0.001) | 69% | 488, +0.007, 0.387 |
| Pacific, `S02` | 14,722 | +0.282 | +0.190 (p 0.005) | +0.183 (p 0.005) | +0.098 (p 0.005) | 59% | 5,962, +0.069, 0.005 |
| `S02_FP` | 1,465 | +0.074 | +0.135 (p 0.005) | +0.132 (p 0.005) | +0.106 (p 0.005) | 66% | 460, +0.103, 0.005 |
| `S02_PALI` | 1,340 | +0.045 | +0.111 (p 0.005) | +0.098 (p 0.005) | +0.034 (p 0.055) | 50% | 674, +0.037, 0.119 |
| `S02_PO` | 1,428 | +0.039 | +0.083 (p 0.005) | +0.077 (p 0.005) | +0.042 (p 0.010) | 50% | 698, +0.026, 0.174 |
| `S02_REG` | 5,063 | +0.194 | +0.115 (p 0.005) | +0.085 (p 0.005) | +0.048 (p 0.005) | 63% | 1,866, +0.037, 0.010 |
| `S02_RI` | 1,313 | +0.076 | +0.159 (p 0.005) | +0.119 (p 0.005) | +0.083 (p 0.005) | 56% | 572, +0.089, 0.005 |
| `S02_SH` | 3,273 | +0.176 | +0.204 (p 0.005) | +0.199 (p 0.005) | +0.130 (p 0.005) | 60% | 1,306, +0.068, 0.005 |
| `S02_SI` | 840 | +0.197 | +0.271 (p 0.005) | +0.254 (p 0.005) | +0.128 (p 0.005) | 56% | 386, +0.055, 0.075 |

**The label `10i` in `S19A`** means ten clicks or more. The table above counts it as 10. Most of these calls have 15 or more clicks. Counted as 18:

| Set | Jumps over one click apart | Excess | p |
| --- | ---: | ---: | ---: |
| `S19A_FOCAL_DEDUP` | 85 | +0.171 | 0.012 |
| `S19A_FOCAL_DROP_BOTH` | 83 | +0.184 | 0.009 |
| `S19A_FOCAL_RAW` | 87 | +0.178 | 0.010 |
| `S19A_FOCAL_GAP15S` | 77 | +0.121 | 0.035 |

## 2. Pinned Inputs and Hygiene Summary

| Source | File | Verified SHA-256 | Hygiene / Dedup Summary |
| --- | --- | --- | --- |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 3933 rows -> 1410 valid focal -> 1353 keep-one (57 removed across 58 cross-tag pairs), 1301 drop-both |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 5291 rows -> 412 contaminated dropped -> 4878 valid clean -> 17 exact dups removed -> 4861 clean dedup (3487 with `codamax >= 0.80`; `BAL` 2562, `HEL` 2299) |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 8719 rows -> 8106 valid non-noise (4581 pre-2014); lacks `TsTo` timestamps |
| `S02` | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 24237 rows -> 725 exact dups removed -> 22021 valid dedup across 7 clans; encounter-level order only |

## 3. Planned results (jumps `X_t != X_{t+1}`)

**Invalid here:** `Excess I_off run`, its interval, `p_mi_run` and `p_mi_raw`. Both shuffles drop pairs of equal types. The order of rows in `S01` is not time from 2005 to 2010. The direction columns of the other sets stand.

| Cohort | Dates | Bouts w/ jumps | Off-diag `N` | Self rate | `TV_asym` | Excess `TV` [95% CI] | `p_rev_tv` | `p_rev_chi2` | `I_off` (bits) | Excess `I_off` run [95% CI] | `p_mi_run` | `p_mi_raw` |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| `S19A_FOCAL_DEDUP` | 13 | 61 | 222 | 82.11% | 0.3243 | +0.0375 [-0.0381, +0.0896] | 0.0769 | 0.0539 | 1.2947 | +0.2059 [+0.0689, +0.5524] | 0.0010 | 0.0010 |
| `S19A_FOCAL_DROP_BOTH` | 13 | 60 | 219 | 81.63% | 0.3242 | +0.0370 [-0.0385, +0.0820] | 0.0809 | 0.0280 | 1.2962 | +0.2172 [+0.0795, +0.5609] | 0.0010 | 0.0010 |
| `S19A_FOCAL_RAW` | 13 | 64 | 226 | 82.55% | 0.3274 | +0.0377 [-0.0411, +0.0903] | 0.1009 | 0.0629 | 1.3019 | +0.2145 [+0.1095, +0.5706] | 0.0010 | 0.0010 |
| `S19A_FOCAL_GAP15S` | 13 | 81 | 202 | 82.68% | 0.3267 | +0.0270 [-0.0496, +0.0782] | 0.1279 | 0.0569 | 1.3728 | +0.1808 [+0.0401, +0.5490] | 0.0030 | 0.0010 |
| `S782M_CLEAN_DEDUP` | 92 | 277 | 2603 | 42.25% | 0.1879 | +0.0097 [-0.0236, +0.0350] | 0.1698 | 0.1788 | 1.1581 | +0.2437 [+0.2621, +0.4168] | 0.0010 | 0.0010 |
| `S782M_CLEAN_CONF80` | 79 | 229 | 1710 | 45.77% | 0.2327 | +0.0047 [-0.0333, +0.0340] | 0.3526 | 0.3497 | 1.1835 | +0.1999 [+0.2423, +0.4423] | 0.0010 | 0.0010 |
| `S782M_BAL` | 53 | 161 | 1140 | 51.28% | 0.1702 | +0.0231 [-0.0231, +0.0553] | 0.0430 | 0.0390 | 0.7962 | +0.1920 [+0.1530, +0.3842] | 0.0010 | 0.0010 |
| `S782M_HEL` | 41 | 116 | 1463 | 32.49% | 0.2344 | -0.0010 [-0.0400, +0.0413] | 0.5345 | 0.3277 | 0.8652 | +0.1559 [+0.2242, +0.4112] | 0.0010 | 0.0010 |
| `S01_ALL` | 88 | 97 | 1712 | 78.59% | 0.2757 | +0.1057 [+0.0398, +0.1591] | 0.0010 | 0.0010 | 1.2574 | +0.5711 [+0.5610, +0.7984] | 0.0010 | 0.0010 |
| `S01_PRE2014` | 74 | 80 | 1055 | 76.50% | 0.3991 | +0.1819 [+0.0765, +0.2372] | 0.0010 | 0.0010 | 1.5810 | +0.6953 [+0.6212, +0.9863] | 0.0010 | 0.0010 |
| `S02_ALL` | 195 | 196 | 14722 | 32.55% | 0.2126 | -0.0025 [-0.0145, +0.0095] | 0.7313 | 0.6803 | 1.5762 | +0.2822 [+0.3710, +0.4837] | 0.0010 | 0.0010 |

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired `p_rev_tv` of `S19A_FOCAL_GAP15S` is .0979, and with the joined codas cut apart too .0260. It is one of several variants, and the study's word stays.

> **The intervals for `I_off` give no support.** Those of `S782M`, `S782M_CLEAN_CONF80`, `S782M_HEL` and `S02` lie above their own estimate. A date drawn twice repeats its bouts and raises `I_off`, and the faulty shuffle was used here too.

## 4. Planned results without the top date

The last two columns use the faulty shuffle and are **invalid**.

| Cohort | `TV_asym` LODO `[min, max]` | Top `TV` date | Drop-top `p_rev_tv` | Drop-top `p_rev_chi2` | `I_off` LODO `[min, max]` | Top `I_off` date | Drop-top excess `I_off` | Drop-top `p_mi_run` |
| --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: |
| `S19A_FOCAL_DEDUP` | [0.3089, 0.3971] | `2014-04-16` | 0.1109 | 0.0220 | [1.2577, 1.5710] | `2016-04-12` | +0.1903 | 0.0030 |
| `S19A_FOCAL_DROP_BOTH` | [0.3085, 0.3985] | `2014-04-16` | 0.1289 | 0.0120 | [1.2596, 1.5714] | `2016-04-12` | +0.2032 | 0.0010 |
| `S19A_FOCAL_RAW` | [0.3128, 0.4000] | `2014-04-16` | 0.1319 | 0.0310 | [1.2647, 1.5715] | `2016-04-12` | +0.1940 | 0.0010 |
| `S19A_FOCAL_GAP15S` | [0.3161, 0.4194] | `2016-04-12` | 0.1638 | 0.1029 | [1.3436, 1.6671] | `2016-04-12` | +0.1657 | 0.0050 |
| `S782M_CLEAN_DEDUP` | [0.1841, 0.1974] | `2007-07-27` | 0.2697 | 0.2108 | [1.1190, 1.1906] | `2005-07-19` | +0.2246 | 0.0010 |
| `S782M_CLEAN_CONF80` | [0.2271, 0.2442] | `2009-08-07` | 0.5664 | 0.4256 | [1.1172, 1.2149] | `2005-07-19` | +0.1729 | 0.0010 |
| `S782M_BAL` | [0.1627, 0.1850] | `2019-05-15` | 0.0739 | 0.0829 | [0.7489, 0.8529] | `2019-05-15` | +0.1713 | 0.0010 |
| `S782M_HEL` | [0.2299, 0.2532] | `2009-08-11` | 0.6444 | 0.3556 | [0.8415, 0.9077] | `2019-07-24` | +0.1563 | 0.0010 |
| `S01_PRE2014` | [0.3915, 0.4247] | `2010-01-26` | 0.0010 | 0.0010 | [1.5492, 1.6262] | `2011-03-05` | +0.7112 | 0.0010 |
| `S02_ALL` | [0.2116, 0.2254] | `2003-07-01` | 0.7932 | 0.7682 | [1.5167, 1.5947] | `2000-04-09` | +0.2543 | 0.0010 |

## 5. Planned results by clan in `S02`

The last two columns use the faulty shuffle and are **invalid**.

| Clan | Dates | Off-diag `N` | `TV_asym` | Excess `TV` | `p_rev_tv` | `p_rev_chi2` | `I_off` (bits) | Excess `I_off` run | `p_mi_run` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `FP` | 27 | 1465 | 0.3474 | -0.0027 | 0.6214 | 0.4595 | 1.4892 | +0.0738 | 0.0030 |
| `PALI` | 15 | 1340 | 0.3403 | -0.0211 | 0.9780 | 0.9520 | 1.1314 | +0.0450 | 0.0260 |
| `PO` | 15 | 1428 | 0.2857 | -0.0055 | 0.6424 | 0.7213 | 0.7482 | +0.0395 | 0.0160 |
| `REG` | 50 | 5063 | 0.1566 | -0.0023 | 0.6593 | 0.2418 | 0.9814 | +0.1937 | 0.0010 |
| `RI` | 19 | 1313 | 0.3785 | -0.0059 | 0.7333 | 0.7902 | 1.6336 | +0.0762 | 0.0040 |
| `SH` | 53 | 3273 | 0.3492 | +0.0070 | 0.1958 | 0.1818 | 1.2914 | +0.1756 | 0.0010 |
| `SI` | 16 | 840 | 0.4071 | +0.0263 | 0.0260 | 0.0529 | 1.5558 | +0.1974 | 0.0010 |

## 6. Pairs with the most uneven order

### `S19A_FOCAL_DEDUP`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `5R1` <-> `8R` | 0 | 5 | 5.00 | 0 / 5 / 0 |
| `1+1+3` <-> `8R` | 3 | 0 | 3.00 | 2 / 0 / 0 |
| `10R` <-> `5R2` | 0 | 2 | 2.00 | 0 / 1 / 0 |
| `7D2` <-> `9R` | 2 | 0 | 2.00 | 2 / 0 / 0 |
| `8R` <-> `9R` | 2 | 0 | 2.00 | 2 / 0 / 0 |

### `S782M_CLEAN_DEDUP`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `41` <-> `52` | 0 | 6 | 6.00 | 0 / 4 / 0 |
| `31` <-> `32` | 0 | 5 | 5.00 | 0 / 4 / 0 |
| `42` <-> `53` | 1 | 7 | 4.50 | 0 / 4 / 1 |
| `54` <-> `81` | 0 | 4 | 4.00 | 0 / 4 / 0 |
| `54` <-> `55` | 3 | 10 | 3.77 | 1 / 7 / 2 |

### `S782M_BAL`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `41` <-> `52` | 0 | 6 | 6.00 | 0 / 4 / 0 |
| `41` <-> `46` | 8 | 2 | 3.60 | 5 / 1 / 1 |
| `33` <-> `42` | 0 | 3 | 3.00 | 0 / 3 / 0 |
| `43` <-> `54` | 1 | 5 | 2.67 | 0 / 3 / 1 |
| `31` <-> `43` | 16 | 26 | 2.38 | 4 / 10 / 4 |

### `S01_PRE2014`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `8i` <-> `9i` | 34 | 0 | 34.00 | 27 / 0 / 0 |
| `5R1` <-> `6i` | 30 | 1 | 27.13 | 21 / 0 / 1 |
| `6i` <-> `7i` | 30 | 2 | 24.50 | 24 / 1 / 1 |
| `1+1+3` <-> `6i` | 24 | 0 | 24.00 | 15 / 0 / 0 |
| `7i` <-> `8i` | 26 | 1 | 23.15 | 18 / 0 / 0 |

### `S02_ALL`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `108` <-> `66` | 0 | 7 | 7.00 | 0 / 7 / 0 |
| `109` <-> `62` | 0 | 6 | 6.00 | 0 / 6 / 0 |
| `311` <-> `72` | 0 | 6 | 6.00 | 0 / 6 / 0 |
| `33` <-> `55` | 6 | 0 | 6.00 | 4 / 0 / 0 |
| `53` <-> `71` | 0 | 6 | 6.00 | 0 / 6 / 0 |

## 7. Verdict of the plan, as scored (invalid)

- `S19A_FOCAL_DEDUP` passes Time-Irreversibility: **`False`**
- `S782M_CLEAN_DEDUP` passes Time-Irreversibility: **`False`**
- `S19A_FOCAL_DEDUP` passes Off-Diagonal Markov MI: **`True`**
- `S782M_CLEAN_DEDUP` passes Off-Diagonal Markov MI: **`True`**
- Verdict of the plan: **`PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV`**, planned folder `theories/current/coda-transition-irreversibility.md`. The page now stands in `theories/failed/coda-transition-irreversibility.md`.

## 8. Replay

From the repository root. `$D` holds the source tables outside the repository. The first command writes the planned numbers, the second adds the rest.

```sh
python3 -I experiments/coda-transition-irreversibility/score.py --inputs-dir "$D" --json-out experiments/coda-transition-irreversibility/results.json
python3 -I experiments/coda-transition-irreversibility/score.py --inputs-dir "$D" --added-only
python3 -I experiments/coda-transition-irreversibility/render_report.py
python3 -I experiments/coda-transition-irreversibility/check.py --inputs-dir "$D" --results experiments/coda-transition-irreversibility/results.json
```
