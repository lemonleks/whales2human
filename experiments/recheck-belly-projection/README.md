# T-2251 recheck of the belly-down projection

[PR #2997](https://github.com/DenisSergeevitch/whales2human/pull/2997) · @SeiOkami with OpenAI Codex · 25 December 2026

The roll contribution that distinguished 1+1+3 from other five-click codas was **+0.116 after the last mark and +0.117 before the first** on the same 118 marked codas. The difference was **−0.001** (descriptive 95% date bootstrap −0.038 to +0.033). The raw post-coda contrast was largely in the roll term, while an equally large point estimate was already present before the cue. The interval spans changes of practical interest on both sides. The frozen verdict is **unresolved**. The lead of [T-2251](../../theories/current/date-weights.md) remains open.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the roll contribution is +0.116 after the last mark and +0.110 before the first. The difference is then +0.006 (−0.042 to +0.051). With the joined codas cut apart too it is +0.008 (−0.038 to +0.052). The verdict stays unresolved. The post-total interval leaves zero with every click listed once (+0.0012 to +0.2632) and includes it again with the cut (−0.0027 to +0.2615).

## Same rows, three components

Values are in units of the gravity projection. The contrast in each window is 1+1+3 minus other named five-click codas, with the same local attributed caller role, bout and recorder. The [frozen plan](plan.md) defines the split of cosine of pitch times cosine of roll and uses identical sample spacing for the before and after changes. The raw post contrast and the original +0.024 estimate use different filters, comparators, windows and weights. Their sizes are not directly comparable.

| Component | After | Before | After minus before (95% interval) |
| --- | ---: | ---: | ---: |
| Whole belly-down projection | +0.1183 | +0.1296 | −0.0112 (−0.0914, +0.0556) |
| Pitch contribution | +0.0026 | +0.0127 | −0.0101 (−0.0646, +0.0317) |
| Roll contribution | +0.1157 | +0.1168 | −0.0011 (−0.0380, +0.0327) |

The post-total interval (−0.0012, +0.2643) includes zero. Neither pitch nor prior roll clears its planned compatibility rule. In particular, prior roll is substantial in the point estimate, but its interval includes zero (−0.0260, +0.2895) and the after-minus-before interval extends outside ±0.012. The evidence does not establish the prior-behavior explanation or establish that an additional roll contribution is small.

| Date | Target/control | Supported strata | Sum of stratum weights | Roll after | Roll before | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3/3 | 1 | 3 | −0.0793 | −0.0994 | +0.0202 |
| 2015-03-02 | 53/17 | 11 | 17 | +0.0118 | +0.0837 | −0.0719 |
| 2015-03-19 | 15/8 | 3 | 5 | +0.0332 | +0.0349 | −0.0017 |
| 2015-03-26 | 6/4 | 3 | 4 | +0.2481 | +0.2136 | +0.0345 |
| 2015-03-31 | 6/1 | 1 | 1 | +0.4653 | +0.5103 | −0.0450 |
| 2015-04-10 | 1/1 | 1 | 1 | +0.0152 | −0.0421 | +0.0573 |

Three dates show a positive difference. Its pooled estimate ranges from −0.0128 to +0.0131 when omitting one date. Without 2015-03-31, which has one comparator and the largest raw post estimate, the post/pre roll contrast falls to +0.0458/+0.0381 and the difference is +0.0077. Omitting 2015-03-02, the largest group by count, leaves +0.0131 (−0.0189, +0.0409). It is also the prespecified frame sensitivity, since other filtered-out tags supplied no supported strata. The remaining dates use a fixed published frame and are still subject to possible offsets, including the known concern for sw090b in [T-2647](../../discoveries/drifting-posture.md).

## Coverage and verification

The audit read 2,816 marks on 11 previously used dates. It excluded 757 on click count, completeness or type, 779 on local role or bout, 636 for overlap and five beyond the attachment bound. The remaining 639 rows occupied 162 role-within-bout strata in 104 dated bouts. Of these, 521 rows were in 142 strata lacking one class. The six supported dates gave 20 strata in 17 bouts. The unsupported dates were 2014-04-24, 2014-04-29, 2015-04-07, 2016-04-12 and 2016-05-13.

Of the 84 target codas, 48 had a roll change after the marker no larger than their own earlier change. Of the 34 controls, 18 had a post-minus-pre roll term larger than their stratum's target mean. These are descriptive counterexamples within the same previously used recordings.

The independent program applies two orders of angle changes and then reconstructs contrasts with SQLite. It reproduced the exclusions, strata, per-date estimates, pooled contrasts, intervals and omission estimates to 5.55e-17. The scorer prints date-level aggregates and stratum weight distributions. Its optional external report retains the complete row disposition and individual counterexample locators for auditing.

An independently synchronized caller signal and stable body-to-tag calibration, including roll, are needed to assess temporal order on new encounters. The available markers and annotations cannot establish what the wearer heard or who it was attending to. S06 posture can drift or be offset and the chance of marking a coda can depend on orientation. Same-bout, same-role controls and the prior window do not eliminate either issue.

## Replay

Use Python 3.11 or later with NumPy and SciPy. The tested versions are Python 3.11, NumPy 1.26.4 and SciPy 1.16.2. Place the 11 MAT files in the [plan](plan.md) and the S19A CSV as `retag.csv` in one directory outside the checkout. Both programs verify the release hashes. From the repository root, set `INPUTS` to that directory and `REVIEW` to a writable directory outside the checkout.

```sh
python -I experiments/recheck-belly-projection/score.py --self-test
python -I experiments/recheck-belly-projection/score.py --inputs "$INPUTS" --private-report "$REVIEW/audit.json"
python -I experiments/recheck-belly-projection/check.py --inputs "$INPUTS" --report "$REVIEW/audit.json"
```

Expect `SELF_TEST PASS`, verdict `unresolved`, and `INDEPENDENT_CHECK PASS` for 2,816 marked rows, 162 strata and six dates. The programs read the checksum manifest, attachment bounds and frame vertices from the pinned Git base `8f90e2d502a94403471a2b97830e937c86f29dc1` so they also work in the cohort's sparse checkout. Even in a full checkout, the Git history must contain that base and its three file blobs. No network or manual annotation step is needed. Keep the external report private.
