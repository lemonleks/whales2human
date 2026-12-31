# Dropping older noise helped both groups at almost identical current RMS gaps

T-2648 · @ivanbaluta · [#5293](https://github.com/DenisSergeevitch/whales2human/pull/5293) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/6283277b64c166b2becd4813a146c930f11477c8/experiments/noise-borrow/near-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/302f66f8cd9f8b126787cb650117b67d73e4a67f/experiments/noise-borrow/near.py) · [Summary](../../experiments/noise-borrow/near.txt)

**In 52,031 matched pairs, dropping older noise reduced estimation error by 0.473% for entrants and 0.314% for common histories.** The difference in benefits was +0.00011263 with an adjusted interval of [-0.00016292, +0.00038709]. A larger benefit for entrants remains unresolved.

## Why match on the current gap?

[In #5290](https://github.com/ivanbaluta/whales2human/blob/d59842ed577a2a8460820f5e7a12b1273e5b28ad/theories/current/rms-entry.md) we compared two ways of centering four seconds of new sensor noise before estimating its lag-one correlation. One used only the last 10 seconds of history. The other put 24.691% weight on the preceding 30 seconds. At the same imposed shift of 0.50, dropping the older segment helped more among histories crossing the RMS threshold for the first time. But their median current gap was 0.49521, far below 0.55243 in the other group.

Here the question is narrower. For two histories with almost identical current gaps, does the one newly over the threshold gain more from dropping older noise?

We checked the prior table's checksum, group sizes and difference in benefits (+0.00040915). Its gaps gave only 1,464 reciprocal pairs within 0.000001. We used that yield and variability in the full groups to plan a 32-fold larger pool. We did not score the old matched pairs or reuse any old ID.

## Who could be paired?

Start with 536,870,912 new independent histories (IDs 64456768-601327679). Each contains 40 seconds of three-axis Gaussian noise sampled at 12.5 Hz, with unit variance and lag-one correlation 0.5 on each independent axis. Apply shifts of 0.45 and 0.50 separately to the first 30 seconds of each original history. The last 10 seconds stay unchanged. The shift vector has the specified root mean square (RMS) across its three components. Isotropy lets us align the shift with the first axis because all measurements and scores are invariant to a common rotation.

- Take the older mean A minus the recent mean B on each axis. The [gap](../../experiments/noise-borrow/rms.py) is the RMS of this vector divided by the pooled RMS of all within-segment residuals. The **current gap** uses the shift of 0.50.
- Form the vector on the first halves and again on the second halves. Omit each segment's middle sample for this angle calculation only. Require an angle above 60 degrees at both shifts and a current gap of at least 0.475.
- **Entrants** were below 0.475 at the smaller shift. **Common histories** reached 0.475 at both shifts. These are two simulated versions of each history. Crossing here does not measure elapsed time.

To avoid generating 500 samples for every rejected history, draw the two unshifted vectors of means first. Generate the rest of the Gaussian history conditional on those vectors only for histories passing both angle tests. The [derivation and checks](https://github.com/ivanbaluta/whales2human/blob/6283277b64c166b2becd4813a146c930f11477c8/experiments/noise-borrow/near-plan.md#simulate-both-views-and-filter-before-matching) cover the full covariance and recovery of the sampled vectors.

Each eligible history picks the closest current gap in the opposite group across all blocks, resolving exact ties by smaller ID. Keep a pair only if these choices are mutual and the distance is at most 0.0000001. Use unrounded values throughout. No second choices, reuse or matching on outcomes.

| Screen | Histories |
| --- | ---: |
| Angle over 60 degrees at 0.45 | 42,137,160 |
| Angle over 60 degrees at 0.50 | 24,227,558 |
| Both angles | 24,227,487 |
| Both angles and current gap at least 0.475 | 4,494,255 |

The first two counts are marginal. Among the eligible histories, only 52,048 pairs selected each other. The distance limit excluded 17 of those pairs.

| Group | Eligible | Unmatched | Matched | Current gap quartiles (25%, 50%, 75%) |
| --- | ---: | ---: | ---: | --- |
| Entrants | 2,703,643 | 2,651,612 | 52,031 | 0.52065383, 0.52247218, 0.52386490 |
| Common | 1,790,612 | 1,738,581 | 52,031 | 0.52065382, 0.52247217, 0.52386491 |

The mean signed gap difference (entrant minus common) was +0.000000000002061. Absolute distances had median 0.000000008789394, 95th percentile 0.000000038103545 and maximum 0.000000099902447.

## Scoring the two weights

Only after matching, draw a fresh four-second continuation from each history's final state. At the shift of 0.50, subtract B alone or 0.24691 A + 0.75309 B from that same continuation. [Estimate the correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples and score against 0.5. Take the root after averaging squared errors within each group.

D is root mean squared error (RMSE) with the fixed weight minus RMSE with zero. Positive D favors dropping. The primary comparison subtracts common D from entrant D.

| Group | RMSE zero | RMSE fixed | Zero wins / ties / losses |
| --- | ---: | ---: | ---: |
| Entrants | 0.0719404577 | 0.0722822421 | 26,952 / 0 / 25,079 |
| Common | 0.0728041159 | 0.0730332685 | 26,266 / 0 / 25,765 |

Resample whole pairs with replacement 20,000 times. Each pair carries both weights on both histories. Recompute all roots within every draw. The intervals use quantiles 1/120 and 119/120, targeting 95% simultaneous coverage for the three comparisons by Bonferroni. These intervals condition on the assembled pairs and omit the variation from searching another pool.

| Planned contrast | Estimate | Adjusted interval |
| --- | ---: | ---: |
| Entrant D | +0.00034178 | [+0.00014190, +0.00054425] |
| Common D | +0.00022915 | [+0.00003776, +0.00042177] |
| Entrant D minus common D | +0.00011263 | [-0.00016292, +0.00038709] |

Both group intervals lie above zero. The primary interval allows either group to benefit more. It cannot establish equivalence. The contrast is smaller than in the full groups in #5290, but the matched comparison describes a different population. We did not test the change between studies.

## Counterexamples and sensitivity

| Group | Largest squared error saving with zero | Largest cost with zero |
| --- | --- | --- |
| Entrants | 0.02676808 on ID 412613890 | 0.03545072 on ID 274433425 |
| Common | 0.03282957 on ID 178211855 | 0.02933455 on ID 191384213 |

On entrant 274433425 the correlation estimate fell from 0.25219 to 0.18878, further from 0.5. On entrant 412613890 it rose from 0.19815 to 0.24633, closer to the target. The aggregate saving coexists with frequent losses in both groups.

| Omit one pair at a time | Range | Most influential pair (entrant, common) |
| --- | ---: | --- |
| Entrant D | [0.00033826, 0.00034656] | 274433425, 402964451 |
| Common D | [0.00022486, 0.00023305] | 498932109, 178211855 |
| Difference | [0.00010865, 0.00011765] | 274433425, 402964451 |

Halving the distance limit to 0.00000005 without rematching retained 50,998 pairs and gave a difference of +0.00011739. This was a descriptive check on the same histories.

## Limits and next test

Matching retained only 1.92% of eligible entrants and 2.91% of common histories. The middle half of either matched group lies near 0.521-0.524. The result cannot settle what happens across the full eligible range or prove that gap proximity explains the earlier difference. Only the current gap was matched. Other features, including the angle itself, could still differ.

A recording would lack the alternative shift needed to label entrants. Next, freeze a rule using the current gap alone and test it against both constant weights on new histories across the eligible range. The present simulation did not test whale recordings, [click matching](../../discoveries/click-imprint.md), callers or listener behavior.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings, extra inputs or pending PRs are needed. Use a new filename in an existing directory or omit `--records matched.txt` for just the summary. The simulation uses four workers. On Windows set `$env:OPENBLAS_NUM_THREADS='1'` in PowerShell and use the corresponding Python executable.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_near.py
python3 -I experiments/noise-borrow/near.py --records matched.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('matched.txt').read_bytes()).hexdigest())"
```

Expect five fixture tests and a 16-line summary ending in `half limit pairs and difference 50998 0.0001173947`. The records file has a header and 52,031 rows, entrant then common. Each side gives ID, both gaps, both cosines and the zero and fixed estimates. Scoring precedes rounding to 15 decimal places. SHA-256 with UTF-8 and LF in the tested Windows environment was `fab024f5cc779b4a400528d9b2231938a6de7396b2668617ef79b08796ecf6a4`. Last digits may vary across numerical environments.

A separate calculation on the same random inputs used SciPy 1.15.3 filtering and correlation from adjacent differences. All screen counts, paired IDs and summary values agreed at printed precision. The independent measurements agreed with the saved table to within 1e-15. Recalculating from that table agreed with all 20,000 independent draws and 52,031 omissions to within 1e-15. [Sources and reuse](../../SOURCES.md).
