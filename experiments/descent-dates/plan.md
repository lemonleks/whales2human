# T01 · How often could the paired descent rule pass?

28 December 2026. A synthetic design audit recorded before calculating the
probabilities. The published results were already visible.

Closest result: [#14](../../theories/current/paired-descent.md) found zero
matched pairs on its development dates. We reuse its [decision rule](../paired-descent-plan.md#challenge-the-explanation)
and **no encounters**. If the share of successful trials falls when a second
set of equally informative dates is added, then failure can reflect the
decision rule even under a constant positive mean difference.

Question: should that exact screen be carried forward **if the target is
an average advantage**? A requirement for a win on every observed date
addresses a different question. No progress check, biological outcome,
independent replication or reinterpretation of a null result is at stake.

## Freeze the comparison

The parent forecasts at the fifth arrival on the potential listener B's
tag. A fast opening from A spans under 500 ms. A start on B is a run of
at least 50 successive 10 Hz samples at downward speed at least 0.9 m/s
beginning strictly after that arrival and within 30 s. The parent's shallow
depth and prior movement gates and matching on both whales are upstream.
Condition on already having m matched fast/slow comparisons per date.
Assume valid roles, timing, comparable prior motion and coverage. No missing
marks or nonresponses are inferred. Shared conditions could explain any
field difference. This calculation cannot test hearing.

For each matched pair let F and S be binary starts after the fast and
slower openings, respectively. Day effect = sum(F-S)/m. Average the day
effects equally. With fewer than three dates, ten pairs or three total
starts, return inconclusive. Otherwise the published rule requires a mean
of at least 0.10 and strictly positive effects on every date. A tie fails.
The parent reports date flips and largest-date removal as diagnostics,
without extra pass conditions.

Comparator for a future design only: same support and mean gates, replace
unanimity with a one-sided exact sign test on independent dates at 0.05.
Drop zero days only in the sign test. Given k nonzero days, require the
upper Binomial(k, 1/2) tail at the observed positive count to be at most
0.05. Empty tail sample gives p=1. This assumes independent fair signs
conditional on nonzero differences under the null. The comparator asks
about directional consistency plus a minimum observed mean. It is not a
general test for a positive population mean. No tuning or selection by score.

## What could this study detect?

Use independent dates and exact probability masses. Inside each date
generate independent comparisons and independent F and S with slow risk
0.10 and fast risk 0.10, 0.20 or 0.30. The minimum scenario of interest
is +10 points, the parent's score threshold. A larger +20 tests a clearly
suprathreshold case. Risks are illustrative, not estimates. Use four pairs
per date on 3, 5, 9, 10, 20 and 40 dates. Primary contrast: 5 to 10 dates
at +10 points. Nine is the loss of one of ten equally sized dates. Also
check one pair per date on 10 and 20 dates. For dependence, on 5, 10
and 20 four-pair dates, copy the first outcome pair throughout each date.
As a separate fair-sign null on three four-pair dates, give each date all
fast-only or all slow-only starts with probability 1/2 independently.

Report pass, inconclusive and remainder (retired) probabilities for each
rule over **all** outcomes. Show the largest possible one-sided date-flip
resolution with all dates positive. No random seed. Check the key result
by an independent enumeration of the two start counts on one date and
direct multiplication. Check the comparator against a small exhaustive
enumeration. If unanimity has no sensitivity loss in the primary contrast,
withdraw that prediction. Even a high pass fraction cannot justify using
recordings without checking the full matching and coverage process first.

Inputs from [whales2human at 6393978](https://github.com/DenisSergeevitch/whales2human/tree/63939782893b209d1035b56aa804233db6da3c61)
by @yes-i-like-pina-coladas with Codex, SHA-256 of Git blobs' contents:

- [Plan](../paired-descent-plan.md) `4394d9d8c1125e101eec286cc5a6b5a25c1d53cc6e2873fc293b7cbb8dc0dd5d`
- [match function](../paired_descent.py) `d18ab3339ab05686aecbb6242b517df0128fa4cf7f92fdf71103fe71efb1a91b`
- [Report](../../theories/current/paired-descent.md) `4db4e43ffd3e8af8c356d4b59972a9e1388675d77d59b7e438c33f452bc66e7c`

From the repository root run `python3 -I experiments/descent-dates/audit.py`.
