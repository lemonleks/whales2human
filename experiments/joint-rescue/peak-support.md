# Four peaks gave no extra weak hits at equal cost

31 December 2026 · [T-4992](../../theories/current/joint-rescue.md) · [#5264](https://github.com/DenisSergeevitch/whales2human/pull/5264) · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m), project MIT. Synthetic methods only.

**Reject this rule.** At **67 alarms per 32,000 background views**, both rules found the same **34 of 16,000 weak targets**. All 15,966 remaining weak views were joint misses. There were no changes in strong hits or in which backgrounds triggered. Each offset in V Free had **zero hits in 1,000 weak views**. An apparently stable result here includes complete failure in a critical condition.

## What changed

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/b3762cc8c1bfab8f0926cd871db0a7f8675b425c/experiments/joint-rescue/peak-support-plan.md) · [Control](support-control.md) · [Development](support-dev.txt) · [Frozen check](support-check.txt)

A shared detector E sums four local peaks with narrow gaps. A second detector allows wider gaps. B adds the wide sum U. H instead adds the largest attainable minimum K, so one low peak limits each candidate path. R uses a minimum with shorter gaps as a negative control. The two detectors in each pair vote by strict OR. All use the same four-channel input, steering, guarded local background and single-band path geometry except for the stated gap ranges. No upper clipping or model fitting.

A single large spike can dominate a sum. Requiring four supported peaks can reject it, but it can also reward a consistent rival train. If one weak mark is masked, K can drop below its cut while timing drift or interference defeats E. Unlike the [earlier polarity control](pulse-sign.md#calibration-exposed-a-ceiling), U was active beyond E. The [noise-scaled comparison](https://github.com/eugeneasib/whales2human/pull/5148) and [historical Linux discrepancy](cutoff.md) concern different scores and indices.

## Frozen check

| Rule | Weak hits / 16,000 | Weak misses | Strong hits / 16,000 | Alarms / 32,000 | Weak background / 16,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| B, wide sum | 37 | 15,963 | 45 | 81 | 40 |
| H, wide minimum | 34 | 15,966 | 40 | 67 | 37 |
| R, short gaps | 52 | 15,948 | 89 | 81 | 45 |
| B at H's cost | 34 | 15,966 | 40 | 67 | 37 |
| R at H's cost | 38 | 15,962 | 55 | 67 | 39 |

- **Original cuts.** H lost three weak hits in N Double at offsets 1–3 and five strong hits (one N Double and four V Double). It gained none and removed 14 alarms. Relative miss reduction was −0.0188% (paired 95% interval −0.0564% to 0%). E found 34 weak targets. All seven K hits overlapped E. U added three beyond E. With zero H-only weak hits among 9,656 unchanged-background and 6,344 replacement views, the fraction disappearing on the paired background is undefined. The majority criterion cannot pass.
- **Equal alarms.** Raising only U from 23.48278275343907 to 25.49383336241178 removed the three weak hits, five strong hits and 14 alarms that distinguished B from H. Weak changes were +0/−0. Reduction was 0% (0–0% conditional interval because the two decisions agreed everywhere). The 30% target would require at least 4,790 net recoveries at this cost. Against R, raising only J to 3.240208912992735 gave H four fewer weak hits, +0/−4. These retrospective cuts use evaluation backgrounds and are unsuitable for deployment.
- **Costs and coverage.** Both B and H met the pooled, per-cell and weak-background caps at both comparisons. The largest B and H alarm counts at the original cuts were 13 and 11 per 2,000 respectively, both in N Double at offset 2. Silent had zero alarms in each offset per 285 retained N and 306 V backgrounds after 215 and 194 exclusions. No primary exclusions or refusals in 64,000 windows, with the two labels counted separately. Only 4,000 panel-indices generated these windows. No claim about time in continuous recordings or animal behavior.

## Development and calibration

At the original cuts B found 21 weak targets, H 23, per 8,000. Both found 33 strong targets. They raised 55 and 54 alarms per 16,000 backgrounds. At 54 alarms H gained four and lost two weak hits. The reduction of 2/7,979 was 0.0251% (−0.0753% to 0.1502%). The four additions were all offsets of **one** V Free group. All four persisted on its unchanged background without the target. The two losses were in N Double. R found 12 versus H's 17 at their shared cost of 49. No refusals in 32,000 windows. Silent had zero alarms per offset on 295 N and 314 V retained backgrounds. We kept the original design after development.

The calibration cutoffs for E, U, K and J were 17.6046271849812, 23.48278275343907, 5.21533368921069 and 2.8162406112993157. One tie per component was excluded. B, H and R raised 98, 87 and 83 alarms per 32,000. The highest allowed per component was five per 2,000. A tie excluded at one component can still be covered by another vote.

## Recount and reproduce

For a compact arithmetic check put [support_audit.py](support_audit.py) beside [support-tails.txt](support-tails.txt) and run `python -IB support_audit.py` with NumPy 2.3.5. The reader uses sets of keys, frequency counts of unsplit ties and complete even-index rosters for the 2,000 paired draws per split. The same index supplies both arms, four offsets and both labels. The intervals condition on calibration and the selected thresholds. No threshold is re-estimated inside a draw.

The table includes both labels when eligible, one row per view meeting or equaling at least one component cut. Unlisted views are below all four cuts. The columns give split, panel, F or D arm, absolute scene index, offset, label (0 background, 1 target), replacement flag and four round-trip scores. The reader supplies all missing negative views by the [planned ranges](peak-support-plan.md). Its totals, paired changes, unchanged-background counts, matched cuts and intervals agree with the full-array calculation on both splits. It checks the published arithmetic, not the generator or Silent. An independent machine replay remains open.

For the full run put [peak_support.py](peak_support.py) and [support_report.py](support_report.py) beside the [pinned simulator and steering code](https://github.com/DenisSergeevitch/whales2human/tree/6c6ff7689021c54df0a56fc9f8f7b45845eff8bd/experiments/joint-rescue). Use a fresh private writable DIR. Windows x64, CPython 3.12.16 for generation, NumPy 2.3.5, SciPy 1.17.0, default dispatch, six processes with one numerical thread each. The local launcher verified source hashes. The reports and table recount used CPython 3.12.14 and the same NumPy. No manual choices between steps.

```text
python -IB peak_support.py DIR identity
python -IB peak_support.py DIR cal
python -IB support_report.py DIR cal
python -IB peak_support.py DIR dev
python -IB support_report.py DIR dev
python -IB peak_support.py DIR check
python -IB support_report.py DIR check
```

Compare the SHA-256 digests of C-order arrays and counts to the linked reports. The final command also writes a local support-tails.txt. Each cell is panel, arm and offset. The four count blocks are weak, strong, all backgrounds and weak-index backgrounds. Each gives E, second, both and union. The last column is weak misses. HB and BH are H and B at matched cost. HR and RH compare H with R at their own matched cost. Paired rows list additions and removals in this same order. A future study would need fresh groups and evidence that separates target from rival direction before aggregating peak heights.
