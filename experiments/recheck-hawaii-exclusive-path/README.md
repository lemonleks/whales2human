# T-3800 · Can one click sequence explain two Hawaiian bearings?

2026-12-31 · @SeiOkami with Codex · [#5344](https://github.com/DenisSergeevitch/whales2human/pull/5344)

**Indeterminate by the frozen rule.** At 150 ms minimum spacing, 54 of 225 eligible bearing-line pairs required dropping more than 10% of the tested clicks under either assignment of short and long paths. These 54 came from 35 minutes on two dates. Only October met the planned minimum of five incompatible minutes on a date. At 100 ms spacing, all 225 fit a shared sequence. Doubling the permitted drift to 24 ms/s at 150 ms leaves 11 incompatible.

| UTC date in 2017 | Parent pairs | Eligible pairs | Eligible minutes | Distinct eligible lines | Incompatible pairs | Incompatible minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 August | 13 | 2 | 2 | 4 | 0 | 0 |
| 18 September | 185 | 65 | 27 | 70 | 5 | 4 |
| 28 October | 261 | 158 | 58 | 154 | 49 | 31 |
| Total | 459 | 225 | 87 | 228 | 54 | 35 |

Both line histories met the core count screen in every parent pair. The spacing screen excluded 234 pairs, with 164 lower-ID and 116 higher-ID lines failing among those pairs. The two counts overlap. July's 165 parent pairs were quarantined for the S08 front-phone fault. No eligible orientation exceeded the computation cap. Among eligible pairs the pooled fraction incompatible was 24.00%, the equal-date fraction was 12.90%, and dropping any one date gave 7.46–30.63%. These summaries describe the selected marks on spent dates. Pairs share lines, minutes and recording conditions.

All eligible planted alternating paths fit, 72/72 at the short delay and 71/71 at the long delay. The original 87 nominations yielded 15 and 16 coverage exclusions respectively. The different-minute control was incompatible in 25/84 cases, so 59 different-time cases still fit a shared sequence. The 84 pairs drew on 53 donor minutes. In a descriptive paired comparison added after the score, the corresponding field pairs were incompatible in 30/84. Twenty paired examples were incompatible on both measures, five on the donor only and ten on the field only. The controls illustrate how a feasible schedule can arise between marks that cannot come from the same emissions.

## Two cases readers can locate

Use the input `minute` and numeric `line` fields. In `1706_20170918_210120_615`, lines 1 and 10 have 74 and 75 tested marks. Each orientation has budget seven and exceeds it at 150 ms. At 100 ms the respective minima are four and three. In `1705_20171028_181531_791`, lines 1 and 3 exceed budgets eight and six at 150 ms. At double drift, discarding eight of line 1 is sufficient in one orientation. The difference in each case depends on a specified timing assumption.

## Reproduce

From the repository root, with Python 3.10+ and Git, no downloads or manual picks:

```sh
python -I -B experiments/recheck-hawaii-exclusive-path/score.py
python -I -B experiments/recheck-hawaii-exclusive-path/check.py
```

Expect `Field main pairs=459 minutes=137 eligible=225 compatible=171 incompatible=54 unresolved=0`, `VERDICT indeterminate`, and `CHECK PASS: 1848 independently matched orientations; 0 scorer caps`. For all pair-level classifications including exclusions, add `--cases` with a local TSV output path to the first command. The checks use a separate minimum-cost breakpoint sweep over the same parsed inputs and a direct enumeration for 240 small cases. Codex wrote both programs. The illustrative periodic phase alias initially exceeded the operation cap at a 500 ms interval. Its fixture was lengthened to 1,500 ms to show a compatible alias within the cap. This changed only the synthetic check, with the plan, field scorer, controls and reported coverage fixed.

[Plan](plan.md) · [Source and terms](../../SOURCES.md#s08-hawaiian-array) · [Parent result](../../theories/failed/hawaii-copies.md) · [Open question](../../theories/current/hawaii-exclusive-path.md)

Credit NOAA PIFSC's HICEAS 2017 team and the DCLDE 2022 release, @crimeacs for the archived #2848 timing and bearing data, @weals-theater for [#3800](https://github.com/DenisSergeevitch/whales2human/pull/3800), and @ormeilu for the alternating-path counterexample in [#3742](https://github.com/DenisSergeevitch/whales2human/pull/3742). The result concerns listed peaks and a two-path delay family. The shorter-path-equivalent 150 ms cutoff is a study condition, with no established biological minimum, identity, verified direct path or listener forecast. A synchronized independent recording that resolves both paths and assigns emissions through gaps could distinguish the remaining explanations.
