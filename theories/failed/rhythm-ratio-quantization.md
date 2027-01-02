# T-3544 · Do neighbouring gaps in sperm whale codas stand in simple ratios?

- **Track:** T-3544, [#3544](https://github.com/DenisSergeevitch/whales2human/pull/3544) · **Owner:** @lebedevilya with Antigravity, corrected with an AI agent · **Date:** 2026-12-26, corrected 2026-12-27
- **Pre-registered plan:** [`experiments/rhythm-ratio-quantization/plan.md`](../../experiments/rhythm-ratio-quantization/plan.md) (frozen in commit `73216c615` before any scoring code was written).
- **Data & code:** [`score.py`](../../experiments/rhythm-ratio-quantization/score.py), [`check.py`](../../experiments/rhythm-ratio-quantization/check.py), [`results.json`](../../experiments/rhythm-ratio-quantization/results.json), [`after_scoring.json`](../../experiments/rhythm-ratio-quantization/after_scoring.json) (analyses added after scoring).
- **Planned verdict:** `ISOCHRONY_ONLY`. The four other ratios (1:3, 1:2, 2:1, 3:1) taken together did not pass in any catalogue: `0/5` for H2, on `25,771` codas with uneven gaps (`86,905` ratios). The planned sum of five ratios (H1) passed in 4 of 5 (`S02, S782M, S01, S19A`), on `38,068` codas (`127,678` ratios). Equal gaps alone pass in 5 of 5, added after scoring.
- **What this does not say.** Tested alone, after scoring, 1:2 meets the limits in the Mediterranean (`S782M`). There the planned test of the four ratios together is undecided at its limit: `p = 0.060` with the 199 planned shuffles, `0.045` with 9,999. With the second number it would pass, and the program would print `MIXED`. [Details](#7-added-after-scoring-27-december-2026).
- **Added 1 January 2027.** Without the 33 codas that stand twice in `S782M` (T-3340), this test gives `p = 0.040` with 199 shuffles, and the program prints `MIXED`. It does so too when 33 other rows are left out in one of three draws. With 9,999 shuffles p is 0.045 with these codas and 0.049 without them, so the word hangs on the number of shuffles and not on the copies. The planned result stands. [Check](../../experiments/mediterranean-repeats-pooled/README.md).

## 1. Research Question, Reanalysis Framing, and Prior Work

Following [Roeske et al. (2020)](https://doi.org/10.1016/j.cub.2020.06.072), for every coda with `nClicks >= 3` and inter-click intervals $\mathrm{ICI}_1, \dots, \mathrm{ICI}_{n-1} \ge 0.015\,\mathrm{s}$, we compute adjacent-click rhythm ratios $r_k = \mathrm{ICI}_k / (\mathrm{ICI}_k + \mathrm{ICI}_{k+1}) \in (0, 1)$ and measure excess probability mass in fixed-width (`W = 0.040`, half-width `delta = 0.020`) on-integer bins relative to strictly disjoint flanking off-integer bins centered at $t \pm 1/24$.

- **Explicit reanalysis qualification:** All five catalogues ([`S02`](../../SOURCES.md#s02-pacific-codas), [`S782M`](../../SOURCES.md#s782m-mediterranean-dialects), [`S01`](../../SOURCES.md#s01-dominica-dialogues), [`S03`](../../SOURCES.md#s03-galapagos-codas), [`S19A`](../../SOURCES.md#s19a-retagged-deployment)) have been used extensively in prior `whales2human` analyses, `S01` and `S19A` overlap on Dominica 2014–2016 recordings, and `S02` and `S03` both include Galápagos recordings from different eras. This is a **pre-registered cross-catalogue reanalysis**, not an independent biological replication.
- **Earlier work.** [T-1644](ratios.md) by @boris-timofeenko asked the same question first and found no sign of simple ratios in `S02`, `S782M` and `S01`: 15% of unequal neighbours stand near 3:2, 2:1 or 3:1 in the Pacific, against 24% on a moved grid, and 24% against 23% in the two other seas. Its main test used the median gaps of call types, its second program single calls. New here: two more catalogues (`S03`, `S19A`), equal gaps as a test of their own, short-long kept apart from long-short, each date with one vote, and a second comparison that shuffles gaps between codas. We did not test 3:2.
- **What the shuffle breaks.** The gaps at one position are shuffled between codas of the same date and click count (`199` draws, seed `20261226`). [T-2578](../current/cross-ocean-gap-shuffle-audit.md) showed that such a shuffle also breaks the tempo that the gaps of one coda share, and [T-2631](../current/cross-ocean-gap-elasticity.md) showed that they do share it. So a low p says that the gaps of a coda belong together. It does not say that a simple ratio is the reason. The comparison with nearby ratios speaks to that.

## 2. Datasets, Checksums, and Sample Sizes

Sections 2 to 6 were written by hand from [`results.json`](../../experiments/rhythm-ratio-quantization/results.json), section 7 from [`after_scoring.json`](../../experiments/rhythm-ratio-quantization/after_scoring.json).

`S19A` is not a separate vote. 1,058 of its 1,172 codas (90%) also stand in `S01`: same date, same click count, every gap within 2 ms. The total of `38,068` codas counts them twice.

| Source | Region / Basin | SHA-256 (prefix) | Raw rows | Codas kept | Regular (`< 1.3`) | Non-regular (`>= 1.3`) | H1 dates / ratios | H2 dates / ratios |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [`S02`](../../SOURCES.md#s02-pacific-codas) | Pacific (7 clans) | `96bbf264286e…` | 24,237 | 23,341 | 9,916 (42.48%) | 13,425 (57.52%) | 196 / 83,279 | 192 / 49,209 |
| [`S782M`](../../SOURCES.md#s782m-mediterranean-dialects) | Mediterranean | `67148f6eed6d…` | 5,291 | 4,775 | 412 (8.63%) | 4,363 (91.37%) | 110 / 11,530 | 110 / 10,640 |
| [`S01`](../../SOURCES.md#s01-dominica-dialogues) | Caribbean (Dominica) | `53dd44fbfb00…` | 8,719 | 8,106 | 1,721 (21.23%) | 6,385 (78.77%) | 97 / 26,303 | 96 / 21,077 |
| [`S03`](../../SOURCES.md#s03-galapagos-codas) | Pacific (Galapagos 2023) | `7836c5e6c051…` | 687 | 674 | 135 (20.03%) | 539 (79.97%) | 23 / 2,163 | 23 / 1,935 |
| [`S19A`](../../SOURCES.md#s19a-retagged-deployment) | Caribbean (Dominica focal tags) | `17b37605e56a…` | 3,933 | 1,172 | 113 (9.64%) | 1,059 (90.36%) | 14 / 4,403 | 13 / 4,044 |

## 3. Primary Results: H1 (`all_5`) vs H2 (`noniso_4`)

### H1 (`all_5`: all qualifying codas, targets `{1:3, 1:2, 1:1, 2:1, 3:1}`)

Pre-registered pass rule: equal-date excess `> +2.00 pp`, equal-date bootstrap 95% CI lower bound `> 0`, and cross-coda null `p <= 0.05`.

| Source | Equal-date excess | 95% boot CI (eq-date) | Pooled excess | Pooled on/off | Null mean (`p_null`) | Null-adj. excess | LODO eq-date excess (dropped) | Pass? |
| --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- |
| `S02` | `+27.80 pp` | `[+23.42, +32.13] pp` | `+33.13 pp` | `2.810×` | `+11.29 pp` (`p = 0.005`) | `+16.51 pp` | `+27.79 pp` (`2000-04-09`, 1,962) | **PASS** |
| `S782M` | `+20.40 pp` | `[+14.56, +25.92] pp` | `+10.78 pp` | `1.466×` | `+12.49 pp` (`p = 0.005`) | `+7.91 pp` | `+20.55 pp` (`2005-07-19`, 275) | **PASS** |
| `S01` | `+16.96 pp` | `[+12.84, +21.50] pp` | `+24.51 pp` | `2.139×` | `+6.22 pp` (`p = 0.005`) | `+10.74 pp` | `+16.92 pp` (`2015-03-02`, 1,086) | **PASS** |
| `S03` | `+8.06 pp` | `[+1.76, +15.24] pp` | `+7.42 pp` | `1.315×` | `+6.29 pp` (`p = 0.085`) | `+1.77 pp` | `+8.13 pp` (`2023-02-15`, 52) | FAIL |
| `S19A` | `+27.95 pp` | `[+15.76, +41.46] pp` | `+26.49 pp` | `2.220×` | `+15.26 pp` (`p = 0.005`) | `+12.69 pp` | `+28.63 pp` (`sw061`, 404) | **PASS** |

### H2 (`noniso_4`, primary test: non-regular codas `max(ICI)/min(ICI) >= 1.3`, targets `{1:3, 1:2, 2:1, 3:1}`)

Pre-registered pass rule: equal-date excess `> +1.00 pp`, equal-date bootstrap 95% CI lower bound `> 0`, and cross-coda null `p <= 0.05`.

| Source | Equal-date excess | 95% boot CI (eq-date) | Pooled excess | Pooled on/off | Null mean (`p_null`) | Null-adj. excess | LODO eq-date excess (dropped) | Pass? |
| --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- |
| `S02` | `-1.13 pp` | `[-2.01, -0.27] pp` | `-1.08 pp` | `0.884×` | `-0.93 pp` (`p = 0.850`) | `-0.20 pp` | `-1.09 pp` (`2000-10-03`, 791) | FAIL |
| `S782M` | `+5.65 pp` | `[+2.04, +9.33] pp` | `+1.35 pp` | `1.111×` | `+4.26 pp` (`p = 0.060`) | `+1.39 pp` | `+5.71 pp` (`2005-07-19`, 263) | FAIL |
| `S01` | `-1.27 pp` | `[-2.72, +0.22] pp` | `+0.51 pp` | `1.067×` | `-1.34 pp` (`p = 0.435`) | `+0.08 pp` | `-1.28 pp` (`2015-03-02`, 868) | FAIL |
| `S03` | `+0.41 pp` | `[-2.56, +3.40] pp` | `-0.18 pp` | `0.984×` | `-0.11 pp` (`p = 0.305`) | `+0.53 pp` | `+0.59 pp` (`2023-02-15`, 40) | FAIL |
| `S19A` | `+6.40 pp` | `[-2.43, +20.27] pp` | `+1.35 pp` | `1.178×` | `+4.09 pp` (`p = 0.080`) | `+2.32 pp` | `+6.97 pp` (`sw061`, 404) | FAIL |

## 4. Per-Target Decomposition (`1:1` Isochrony vs Non-Isochronous Ratios)

Equal-date (and pooled) excess probability mass by target ratio:

| Source | H1 `1:1` (`0.50`) eq-date (pooled) | H2 `1:3` (`0.25`) eq-date (pooled) | H2 `1:2` (`0.333`) eq-date (pooled) | H2 `2:1` (`0.667`) eq-date (pooled) | H2 `3:1` (`0.75`) eq-date (pooled) |
| --- | --- | --- | --- | --- | --- |
| `S02` | `+28.66 pp` (`+33.77 pp`) | `+0.08 pp` (`-0.03 pp`) | `-0.64 pp` (`-0.53 pp`) | `-0.65 pp` (`-0.50 pp`) | `+0.08 pp` (`-0.03 pp`) |
| `S782M` | `+14.65 pp` (`+9.54 pp`) | `-1.35 pp` (`-1.10 pp`) | `+6.91 pp` (`+2.46 pp`) | `-0.01 pp` (`-0.08 pp`) | `+0.10 pp` (`+0.07 pp`) |
| `S01` | `+18.33 pp` (`+24.11 pp`) | `-0.09 pp` (`-0.09 pp`) | `-0.22 pp` (`-0.17 pp`) | `-0.53 pp` (`+1.95 pp`) | `-0.42 pp` (`-1.19 pp`) |
| `S03` | `+8.01 pp` (`+7.58 pp`) | `+1.22 pp` (`+0.80 pp`) | `-0.05 pp` (`-0.21 pp`) | `-0.87 pp` (`-0.90 pp`) | `+0.11 pp` (`+0.13 pp`) |
| `S19A` | `+22.08 pp` (`+25.26 pp`) | `-0.06 pp` (`-0.06 pp`) | `-0.23 pp` (`-0.22 pp`) | `+7.94 pp` (`+2.97 pp`) | `-1.24 pp` (`-1.34 pp`) |

**Reading the table.** Most of the H1 excess comes from equal gaps (1:1), but not all of it. The 1:1 excess as a share of the H1 excess (over 100% where the other ratios are negative together):

| Source | Each date alike | Pooled |
| --- | ---: | ---: |
| `S02` | 103% | 102% |
| `S782M` | 72% | 88% |
| `S01` | 108% | 98% |
| `S03` | 99% | 102% |
| `S19A` | 79% | 95% |

Three other ratios stand more than 1 pp above their neighbours: 1:2 in `S782M` (`+6.91 pp`), 2:1 in `S19A` (`+7.94 pp`) and 1:3 in `S03` (`+1.22 pp`). `S02`, `S782M` and `S03` also have positive values of about 0.1 pp. In `S782M` the shuffled gaps give `+4.26 pp` of the `+5.65 pp` for the four ratios together (`p = 0.060`). In `S19A` they give `+4.09 pp` of `+6.40 pp` (`p = 0.080`), and the interval over 13 tag-days includes zero. In `S01`, which holds most of the same codas and many more, the four ratios together are below their neighbours (`-1.27 pp`). In `S02` they are, too (`-1.13 pp`, 95% CI `[-2.01, -0.27] pp`).

## 5. Per-Clan Heterogeneity in Pacific `S02`

| Clan | Total codas | Non-regular codas | H2 dates | H1 equal-date excess | H2 equal-date excess | H2 pooled excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `FP` | 2,585 | 2,264 | 27 | `+10.37 pp` | `-0.65 pp` | `-1.29 pp` |
| `PALI` | 2,101 | 1,947 | 15 | `-0.42 pp` | `+0.26 pp` | `-0.56 pp` |
| `PO` | 2,083 | 1,921 | 16 | `+27.51 pp` | `-0.33 pp` | `-0.45 pp` |
| `REG` | 8,285 | 1,191 | 47 | `+74.18 pp` | `-0.32 pp` | `-0.61 pp` |
| `RI` | 1,766 | 1,565 | 19 | `+8.45 pp` | `+0.93 pp` | `-0.05 pp` |
| `SH` | 5,257 | 3,572 | 52 | `+6.41 pp` | `-2.33 pp` | `-1.70 pp` |
| `SI` | 1,264 | 965 | 16 | `+32.81 pp` | `-4.96 pp` | `-4.73 pp` |

Pacific H1 excess varies enormously by clan — from `+74.18 pp` in the Regular (`REG`) clan to `-0.42 pp` in `PALI` — reflecting each clan's share of regular (`1:1`) codas. On non-regular codas (`H2`), **0 of 7** clans have positive pooled excess (`-4.73 pp` in `SI` to `-0.05 pp` in `RI`), and equal-date H2 excess is negative in 5/7 clans and below `+1.00 pp` in all 7.

## 6. Secondary Bandwidth Sensitivity (`delta = 0.015, 0.020, 0.025`)

At `delta = 0.015` and `delta = 0.020` (primary), on-integer and flanking bins are strictly disjoint (`2 * delta < 1/24 = 0.04167`). At `delta = 0.025`, adjacent on- and flanking bins overlap by `0.00833` and are counted symmetrically with independent bin tests. Across all three half-widths, the qualitative separation between strong H1 isochrony and weak/absent H2 non-isochronous excess is unchanged.

| Source | H1 `delta=0.015` eq-date | H1 `delta=0.020` (primary) | H1 `delta=0.025` eq-date | H2 `delta=0.015` eq-date | H2 `delta=0.020` (primary) | H2 `delta=0.025` eq-date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02` | `+25.32 pp` | `+27.80 pp` | `+28.93 pp` | `-0.82 pp` | `-1.13 pp` | `-1.20 pp` |
| `S782M` | `+17.89 pp` | `+20.40 pp` | `+21.37 pp` | `+4.10 pp` | `+5.65 pp` | `+4.84 pp` |
| `S01` | `+14.19 pp` | `+16.96 pp` | `+18.10 pp` | `-0.88 pp` | `-1.27 pp` | `-1.59 pp` |
| `S03` | `+6.45 pp` | `+8.06 pp` | `+7.80 pp` | `-0.54 pp` | `+0.41 pp` | `+0.56 pp` |
| `S19A` | `+25.34 pp` | `+27.95 pp` | `+30.31 pp` | `+6.76 pp` | `+6.40 pp` | `+6.81 pp` |

## 7. Added after scoring (27 December 2026)

Nothing in this section was in the plan. We ran it after a review, with the results above known. It uses new shuffles (seed `20261227`) and does not change the planned result.

### Each ratio alone

The plan tested sums. H2 adds four ratios, so a peak at one can hide behind a gap at another. Here each ratio stands alone, with the limits of its sum: 1:1 on all codas (more than 2 pp), the others on codas with uneven gaps (more than 1 pp). In both cases the interval must lie above zero and p must be at most .05. 999 shuffles, 9,999 for the four ratios of `S782M`.

| Source | Ratio | Excess | 95% CI | Shuffled | p | Meets the limits |
| --- | --- | ---: | --- | ---: | ---: | --- |
| `S02` | 1:1 | +28.66 pp | +24.46 to +32.95 | +12.34 pp | .001 | yes |
| `S782M` | 1:1 | +14.65 pp | +11.43 to +17.86 | +7.94 pp | .001 | yes |
| `S01` | 1:1 | +18.33 pp | +14.77 to +22.65 | +7.63 pp | .001 | yes |
| `S03` | 1:1 | +8.01 pp | +1.94 to +14.55 | +6.18 pp | .007 | yes |
| `S19A` | 1:1 | +22.08 pp | +12.03 to +34.68 | +11.82 pp | .001 | yes |
| `S782M` | 1:2 | +6.91 pp | +3.50 to +10.57 | +5.36 pp | .007 | yes |
| `S19A` | 2:1 | +7.94 pp | -0.60 to +21.42 | +4.26 pp | .002 | no, the interval includes zero |
| `S03` | 1:3 | +1.22 pp | -0.29 to +2.78 | +0.44 pp | .035 | no, the interval includes zero |

The 17 other pairs of catalogue and ratio stay below 1 pp.

- **Equal gaps pass in all five catalogues,** also in `S03`, where the planned sum of five ratios did not (`p = 0.085`, `0.054` with 999 shuffles).
- **One of 20 tests of another ratio meets the limits:** 1:2 in the Mediterranean. If we allow for 20 tests, the limit for p is .0025, and .007 misses it. So this is a lead and not a result.

### The planned test of `S782M` hangs on the number of shuffles

199 shuffles gave `p = 0.060` for H2, just above the limit of .05. 9,999 new shuffles give .045. The two other limits are met. With so many shuffles H2 would pass in `S782M`, and the program would print `MIXED` and not `ISOCHRONY_ONLY`. The planned result stands as it was scored, `FAIL`. We call `S782M` undecided at the limit.

### Can the shuffle tell a fixed ratio from a mix of long and short gaps?

Not when the calls of a day have nearly the same tempo. The first version of this page said that the peaks come from typical long and short gaps and not from a fixed ratio within each coda. That does not follow. We put made-up codas with an exact ratio on the dates of `S782M` and shuffled them in the same way. If the calls of a day are almost alike in tempo, a gap of another coda fits as well as the own one, and the excess stays:

| Made-up codas | Spread of tempo | Share of the 1:2 excess that stays after the shuffle |
| --- | ---: | ---: |
| 1:2 | 3% | 97% |
| 1:2 | 5% | 76% |
| 1:2 | 10% | 35% |
| 1:1:2 | 3% | 97% |
| 1:1:2 | 5% | 79% |
| 1:1:2 | 10% | 38% |
| 1:1:2 | as long as the real four-click codas | 38% |

In the real `S782M` data 75% stays for the four ratios together and 78% for 1:2 alone. Codas with an exact ratio and a tempo spread of 5% would look the same. With the durations of the real codas less would stay, but these mix whales and types of calls. So a large share that stays is no evidence against a fixed ratio, and none for it.

### Which dates carry it

H2 with each date left out in turn: `S02` -1.28 to -0.98 pp, `S782M` +5.15 to +6.01, `S01` -1.47 to -1.02, `S03` -0.38 to +1.09, `S19A` +0.39 to +7.60. The low end of `S19A` is without `sw115`, a tag-day with 7 uneven codas of three clicks: 7 of 4,044 ratios, with the same vote as 404 codas of `sw061`. Without it H2 is +0.39 pp (95% CI -2.97 to +4.29, p .55), and 2:1 falls from +7.94 to +2.05 pp. Its p is still .002, but the interval includes zero (-1.21 to +5.77). The planned check left out only the largest date and did not show this.

### Codas measured in steps

On 21 days of 1992 and 1993 the gaps of `S02` were measured in steps of 12.5 ms ([#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399) by @sergey-nechaev, open). Without all 2,632 codas from June 1992 to April 1993 H1 is +29.54 pp (p .005) and H2 -1.12 pp (p .68). Nothing changes.

## 8. Limits and next test

- **Known catalogues.** All five have served other studies. `S19A` repeats `S01`, and `S02` and `S03` both hold Galápagos codas of different years. This is no new observation of whales.
- **Equal gaps are no surprise.** Regular calls are a known type of coda. The size of the H1 excess mostly shows how many of them a catalogue has.
- **Errors of measurement.** The first version named a marking error of 2 to 10 ms. We have no source for it. Errors blur a peak, most of all in fast calls.
- **Not tested:** 3:2, pauses between codas, gaps that are not neighbours.
- **Next test.** Does the ratio of one known whale stay at 1:2 in one type of call when the call gets faster? [T-2459](tempo-rhythm-invariance.md) compared tempo with the overall spread of the gaps, mostly without known callers, and was inconclusive. It did not ask whether one ratio stays at 1:2. The new test needs recordings that are in none of these catalogues, and a comparison that keeps the tempo of each coda, as in [T-2673](residual-profile-tempo-coupling.md).

## 9. Where we left the plan (27 December 2026)

The [plan](../../experiments/rhythm-ratio-quantization/plan.md) is unchanged. These points differ from it or correct it:

- **Labels.** The plan names `ISOCHRONY_ONLY`, `MIXED` and `NULL` but gives no rule that separates them. The rule was written with `score.py`, after the plan: `ISOCHRONY_ONLY` if H1 passes in at least four catalogues and H2 in none, `MIXED` if H2 passes in one or more, else `NULL`.
- **Check.** The plan promises exact agreement of intervals and p values. The first `check.py` used another seed and fewer draws and compared only pass or fail. It now uses the seed and the number of draws of the plan. All compared values agree within 1e-11. It takes the order of the random calls from `score.py`, since the plan does not fix it.
- **This page.** The plan says that a program makes the page from `results.json`. It was written by hand.
- **T-1644.** The plan says that it tested medians of call types. It also ran single calls.

## 10. Reproduce

Python 3.11+, standard library only. Place the five verified CSVs under `$INPUTS_DIR` (`S02/`, `S782M/`, `S01/`, `S03/`, `S19A/`). Both scripts verify the SHA-256 checksums first. `check.py` imports nothing from `score.py`. The first two commands take a few minutes. The last two are for section 7 and took about six minutes (`score.py --after`) and two to four minutes (`check.py --after`) on a busy laptop. There `check.py` compares scores and intervals within 1e-11, and p values and means of the shuffles against 199 shuffles with another seed.

```sh
python3 -I experiments/rhythm-ratio-quantization/score.py \
  --inputs-dir "$INPUTS_DIR" \
  --out experiments/rhythm-ratio-quantization/results.json

python3 -I experiments/rhythm-ratio-quantization/check.py \
  --inputs-dir "$INPUTS_DIR" \
  --results experiments/rhythm-ratio-quantization/results.json

python3 -I experiments/rhythm-ratio-quantization/score.py --after \
  --inputs-dir "$INPUTS_DIR" \
  --out experiments/rhythm-ratio-quantization/after_scoring.json

python3 -I experiments/rhythm-ratio-quantization/check.py \
  --inputs-dir "$INPUTS_DIR" \
  --after experiments/rhythm-ratio-quantization/after_scoring.json
```
