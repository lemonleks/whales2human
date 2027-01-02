# T-553 | Partner buzz order

[Plan](plan.md), [all scores](results.txt) and [decision](../../theories/failed/partner-buzz-order.md).
Exploratory reanalysis by @TeaOwl with Codex. No new encounters.

## Inputs and credit

* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
  Wensveen et al. (2025), [Distance matters to sperm whales](https://doi.org/10.1016/j.marpolbul.2025.117742).
  Credit 3S-2019-OPS crews for deployment and identification and the
  study team for wearer assignments, buzz annotation and sensor summaries.
  [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
  SHA256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
  The article is CC BY 4.0. No separate data license identified.
* [S300F](../../SOURCES.md#s300f-norwegian-depth-plots).
  Kvadsheim et al. (2021), [The 3S3 experiment data report](https://www.ffi.no/en/publications-archive/the-3s3-experiment-data-report-using-operational-naval-sonars-to-study-the-effects-of-continuous-active-sonar-and-source-proximity-on-sperm-whales),
  FFI 21/00688, [separate Appendix B PDF](https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf).
  Credit field teams and acoustic auditors.
  SHA256 2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19.
  Link only. Keep files outside the checkout.

## Replay

From the repository root in an isolated Python 3.14 environment run

~~~
python -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.0.0 PyMuPDF==2.3
python -IB experiments/buzz-marks/plots.py read ../report.pdf ../pages.npz
python -IB experiments/partner-buzz-order/score.py ../Supplementary_data.Rdata ../pages.npz
~~~

Allow several minutes for alignment. No manual choices. Use the 2019
portion of [#2964](../buzz-marks/README.md) in memory using Plots.lost
and hit_dives. Expect 140 and 117 restored minutes on 244a and 255b.
Separately drop dives with five or more missing marks by masking them.
These reconstructions use the same field records. The reader checks
the PDF and table hashes. Full-page depth alignment, baseline flags
and follow-up coverage are retrospective selection and annotation steps.

## Calculation

Reuse [#553 select](../surface_budget.py) with its [minute rules](../surface-budget-plan.md).
Use both directions for 241a/b, 244a/245a, 255b/c and 259a/b.
Keep the group intact across midnight. Use first depth and fluken
for movement, BUZZ_pres for any wearer buzz start and fitBool_baseline
for coverage. Require contiguous valid depths and reset after any gap
or shallow return even if excluded. Check completed histories for
finite strokes and flags. Missing observations never count as no buzz.

Own uses duration and maximum depth since last shallow reading, missing
boundary indicator, issue depth, five-minute depth change, mean strokes
and marked minute count on B. Count adds A's last depth, depth change,
mean strokes and marked count across five minutes. Each training group
gets one third of the weight shared equally among its ascents.
Remove constant training columns. Standardize by weighted population SD
and minimize weighted squared error plus 0.2 times squared slopes.

Later subtracts a quarter reading per unit of the planned contrast.
Reverse flips that sign with the same fitted baseline. Shuffled averages
absolute errors over every subset of five positions of the same size,
including the observed subset. This is a reference, not a significance
test. Bound is the average absolute forecast change after clipping.
Gain is count MAE minus later MAE. Example columns give B tag, zero-based
minute index within tag, contrast, observed count, baseline, adjusted
forecast and gain. Omission affects evaluation only. Disjoint keeps
issue times at least 900 s apart within pair and refits. Earlier uses
A lead 90 to under 150 s and refits.
