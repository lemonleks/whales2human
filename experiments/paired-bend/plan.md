# T-4219 Does the direction of a tempo change predict the other tag's depth?

31 December 2026, @TeaOwl with Codex. Exploratory. I know the
[41 closures](../deep-coda-gap-attribution/README.md), the
[57 advance classifications](../pre-coda-closure/README.md) and
[#5415](https://github.com/DenisSergeevitch/whales2human/pull/5415)
on other-labelled codas, including use of the 100b record.
On the same three paired dates as #5245, a smaller endpoint error
for the other wearer after shortening gaps than after reversing
the sound rule would distinguish a directional cue from the
already predictable approach. I have not scored these residuals.

## Forecast

Use [#4662 settings](../deep-coda-gap-attribution/settings.py),
S19A, S06 v2 and S5064R as in its masked screens. Focal credit
is provisional, the companion tag a possible recipient. Use the
same coverage, conflict and clock rules, including both tags at
least 5 m deep and separated vertically by at least 10 m. Preserve
nearest-sample eligibility for comparison, then floor both end
times to 10 Hz samples for forecasting and scoring. Repeat eligibility
with floored depths as a leakage check. Report missing coverage.
No verified direct arrival. Overlap and echoes may confuse credits.

At the listed final click, project the other tag's preceding 10 s
change forward 10 s. Add 1 m toward the caller's current depth
if the final gap is shorter than the first, 1 m away if longer,
zero for equal gaps or fewer than three clicks. Clip each forecast
at zero. This tests a symmetric change of 0.1 m/s over a short
interval before much of the minute-scale closure. A constant
one-metre adjustment in either direction can imitate a sound rule
if one shape dominates. Compare both constants, the reverse rule
and uncorrected travel. Also predict with the most recent five
seconds doubled as an alternative movement baseline.

Report mean absolute error by date then average dates equally.
One coda is a forecast. Keep all overlapping views within date.
No training. Require improvement over all five alternatives overall
and after deleting any date. Repeat at both camera edges and on
the first nonoverlapping histories and outcomes (chronological
on A clock, then line, minimum spacing 21 s across both directions).
Repeat at issue 30 seconds earlier on the same sample with the
future rhythm as a placebo, updating depths and direction then.
If the nominal gain over travel is no larger than placebo or
changes sign on either edge or spacing check, reject specificity.
Print individual costs and count same-shape calls. Verify errors
independently by scalar calculation and test synthetic wins and losses.

## What could this study detect?

The question is whether this fixed correction helps on these
recordings. Even a perfect result on three dates would leave
at most three independent signs (one-sided 1/8 under fair signs).
Failure retires the forecast here, with no inference of an absent
response. Shared dive phase or an earlier turn may generate both
rhythm and forecast errors. Independent synchronized pairs with
verified paths and repeated dive stages are needed for confirmation.

Run python -IB experiments/paired-bend/test.py RETAG_CSV S06_DIR.
